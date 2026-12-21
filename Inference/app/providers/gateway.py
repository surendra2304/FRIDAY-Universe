[... 59131 earlier characters omitted ...]
onic()) if deadline else 60.0
        if remaining <= 0:
            if last_error:
                raise last_error
            raise TimeoutError("Request deadline exceeded before fallback execution.")

        # The OpenRouter rung needs credentials, like every other rung. It used to run without
        # them ("some free routes permit unauthenticated calls"), which meant a live
        # ``get_best_free_model`` discovery request per fallback. [FACT] once the ladder became
        # reachable for unconfigured primaries (see the pre-flight in ``execute``), that
        # discovery call to openrouter.ai added seconds to every request in an egress-blocked
        # host: test_every_declared_operation_is_routed 0.6s -> 21.5s. The primary gate already
        # refuses to attempt an unconfigured provider on exactly this reasoning.
        openrouter_pool_for_gate = self.key_pools.get("openrouter")
        openrouter_has_credentials = provider_has_credentials("openrouter") and (
            openrouter_pool_for_gate is None or openrouter_pool_for_gate.total_keys_count > 0
        )
        if failed_provider != "openrouter" and openrouter_has_credentials:
            openrouter_key: str | None = None
            dynamic_model: str | None = None
            openrouter_pool = self.key_pools.get("openrouter")
            try:
                import app.providers

                configured_keys = settings.get_provider_keys("openrouter")
                if openrouter_pool is None:
                    openrouter_pool = KeyPool("openrouter", configured_keys)
                    self.key_pools["openrouter"] = openrouter_pool
                elif openrouter_pool.total_keys_count == 0 and configured_keys:
                    openrouter_pool.set_keys(configured_keys)

                if openrouter_pool.total_keys_count:
                    openrouter_key = openrouter_pool.choose()
                    if openrouter_key is None:
                        raise TemporaryUnavailableError(
                            "All OpenRouter credentials are currently quarantined.",
                            provider="openrouter",
                        )
                    openrouter_prov = app.providers.get_provider(
                        "openrouter", api_key=openrouter_key
                    )
                else:
                    # Some free OpenRouter routes permit unauthenticated calls.
                    openrouter_prov = app.providers.get_provider("openrouter")
                if hasattr(openrouter_prov, "get_best_free_model"):
                    discovery_coro = openrouter_prov.get_best_free_model(capability)
                elif hasattr(openrouter_prov, "find_model_by_capability"):
                    discovery_coro = openrouter_prov.find_model_by_capability(capability)
                else:
                    discovery_coro = None
                if discovery_coro is None:
                    dynamic_model = "nvidia/nemotron-3.5-lightning:free"
                else:
                    # The discovery call is an upstream HTTP request like any
                    # other and must live inside the same request deadline.
                    # It was the one unbounded await in the ladder (TASK-INF-008
                    # drill: a hung discovery blew an 8s request budget past
                    # 38s; in production the only bound was the adapter's own
                    # 60s HTTP timeout). On timeout the rung fails typed and
                    # the waterfall below still gets its reserved budget.
                    remaining = (deadline - time.monotonic()) if deadline else 60.0
                    if remaining <= 0:
                        discovery_coro.close()
                        raise ProviderTimeoutError(
                            "Request deadline exceeded before OpenRouter model discovery.",
                            provider="openrouter",
                            model=request.model,
                        )
                    # When there is real budget left, discovery gets at most
                    # half of it: the waterfall below is the ladder's actual
                    # answer path and must not be starved by a metadata call
                    # (the same reservation doctrine as PRIMARY_ATTEMPT_FRACTION
                    # for primaries). With a sliver left, discovery may use it
                    # all — the waterfall would have no usable time anyway.
                    discovery_budget = remaining / 2 if remaining > 2.0 else remaining
                    try:
                        dynamic_model = await asyncio.wait_for(discovery_coro, timeout=discovery_budget)
                    except (asyncio.TimeoutError, TimeoutError) as exc:
                        raise ProviderTimeoutError(
                            f"OpenRouter model discovery exceeded the remaining request "
                            f"budget ({discovery_budget:.1f}s).",
                            provider="openrouter",
                            model=request.model,
                        ) from exc

                logger.info(
                    "GATEWAY FALLBACK: Routed to OpenRouter (Dynamic Model: %s) for capability '%s'",
                    dynamic_model,
                    capability,
                )

                fallback_req = ProviderRequest(
                    messages=request.messages,
                    system_instruction=request.system_instruction,
                    model=dynamic_model,
                    temperature=request.temperature,
                    max_tokens=request.max_tokens or 1024,
                    response_schema=request.response_schema,
                    extra_params=request.extra_params,
                    deadline_monotonic=deadline,
                )

                openrouter_limiter = self.rate_limiters.get("openrouter")
                if not openrouter_limiter:
                    openrouter_limiter = ProviderRateLimiter("openrouter")
                    self.rate_limiters["openrouter"] = openrouter_limiter

                acquire_timeout = (deadline - time.monotonic()) if deadline else 60.0
                if acquire_timeout <= 0:
                    raise TimeoutError("Deadline exceeded while waiting for OpenRouter limiter.")
                await asyncio.wait_for(openrouter_limiter.acquire(), timeout=acquire_timeout)
                try:
                    rem = (deadline - time.monotonic()) if deadline else 60.0
                    if rem <= 0:
                        raise TimeoutError("Deadline exceeded before OpenRouter fallback call.")
                    resp = await asyncio.wait_for(openrouter_prov.generate(fallback_req), timeout=rem)
                finally:
                    openrouter_limiter.release()

                if _is_empty_completion(resp):
                    # Same rule as the primary path: a structural non-answer
                    # fails this rung (the except below records it) and the
                    # waterfall still gets its turn.
                    raise TemporaryUnavailableError(
                        "OpenRouter returned an empty completion "
                        "(no candidates/choices in the upstream response).",
                        provider="openrouter",
                        model=dynamic_model,
                    )

                # Attach fallback provenance
                if not resp.raw_response:
                    resp.raw_response = {}
                resp.raw_response["fallback_provenance"] = {
                    "requested_provider": failed_provider,
                    "requested_model": request.model,
                    "actual_provider": "openrouter",
                    "actual_model": dynamic_model,
                    "capability": capability,
                    "fallback_reason": scrub_credentials(str(last_error)) if last_error else "primary_exhausted",
                }

                self.health_tracker.record_success("openrouter", resp.latency_seconds)
                _quota_record("openrouter", dynamic_model, openrouter_key, "success", resp)
                _record_ladder_rung_outcome(request.model, dynamic_model, served=True)
                return resp

            except Exception as fb_exc:
                typed_error = normalize_provider_exception(
                    fb_exc, provider="openrouter", model=request.model
                )
                self.health_tracker.record_failure(
                    "openrouter",
                    type(typed_error).__name__,
                    is_429=isinstance(typed_error, RateLimitError),
                    is_503=isinstance(typed_error, TemporaryUnavailableError),
                )
                _record_ladder_rung_outcome(request.model, dynamic_model, served=False)
                _quota_record(
                    "openrouter", dynamic_model or request.model, openrouter_key, _quota_outcome(typed_error)
                )
                if openrouter_key and typed_error.is_retryable() and openrouter_pool:
                    openrouter_pool.quarantine(openrouter_key, duration_seconds=60.0)
                logger.error(
                    "OpenRouter dynamic fallback failed (%s)", type(typed_error).__name__
                )

        # 2. Deterministic Failover Waterfall: Groq -> OpenRouter -> Gemini -> APInex (TASK-INF-030)
        remaining = (deadline - time.monotonic()) if deadline else 60.0
        if remaining > 0:
            waterfall_sequence = ProviderSwitchingPolicy.get_waterfall_sequence(failed_provider)
            fallback_route = ProviderSwitchingPolicy.get_fallback_provider(
                failed_provider, SwitchReason.TIMEOUT, stage=stage_name
            )
            candidate_rungs: list[tuple[str, str]] = []
            if fallback_route and fallback_route.fallback_provider != failed_provider:
                candidate_rungs.append((fallback_route.fallback_provider, fallback_route.fallback_model))
                for item in waterfall_sequence:
                    if item not in candidate_rungs and item[0] != failed_provider:
                        candidate_rungs.append(item)

            for sec_name, sec_model in candidate_rungs:
                rem = (deadline - time.monotonic()) if deadline else 60.0
                if rem <= 0:
                    break
                # TASK-REL-047 guards, same as the primary gate in execute():
                # an oversized prompt must not reach a Groq rung here either
                # (the waterfall cycles back to Groq for non-Groq primaries),
                # and a disabled NVIDIA rung is never attempted.
                if sec_name == "groq" and groq_prompt_over_limit(request):
                    logger.info(
                        "GATEWAY FALLBACK: Skipping 'groq' — prompt over the %d-token guard (TASK-REL-047).",
                        GROQ_PROMPT_TOKEN_LIMIT,
                    )
                    continue
                if sec_name == "nvidia" and not nvidia_rung_enabled():
                    logger.info(
                        "GATEWAY FALLBACK: Skipping 'nvidia' — rung disabled by configuration (TASK-REL-047)."
                    )
                    continue
                if not provider_has_credentials(sec_name):
                    logger.debug("GATEWAY FALLBACK: Skipping '%s' — no credentials configured.", sec_name)
                    continue

                try:
                    import app.providers

                    sec_prov = app.providers.get_provider(sec_name)
                    if not sec_prov:
                        continue

                    sec_limiter = self.rate_limiters.get(sec_name)
                    if not sec_limiter:
                        sec_limiter = ProviderRateLimiter(sec_name)
                        self.rate_limiters[sec_name] = sec_limiter

                    sec_req = ProviderRequest(
                        messages=request.messages,
                        system_instruction=request.system_instruction,
                        model=sec_model,
                        temperature=request.temperature,
                        max_tokens=request.max_tokens or 1024,
                        deadline_monotonic=deadline,
                    )
                    acquire_timeout = (deadline - time.monotonic()) if deadline else 60.0
                    if acquire_timeout <= 0:
                        break
                    await asyncio.wait_for(sec_limiter.acquire(), timeout=acquire_timeout)
                    try:
                        rem = (deadline - time.monotonic()) if deadline else 60.0
                        if rem <= 0:
                            raise TimeoutError(f"Deadline exceeded for waterfall fallback {sec_name}.")
                        resp = await asyncio.wait_for(sec_prov.generate(sec_req), timeout=rem)
                    finally:
                        sec_limiter.release()

                    if _is_empty_completion(resp):
                        # Structural non-answer: fail this rung (the except
                        # below logs it) and let the next rung try.
                        raise TemporaryUnavailableError(
                            f"Waterfall provider '{sec_name}' returned an empty completion "
                            "(no candidates/choices in the upstream response).",
                            provider=sec_name,
                            model=sec_model,
                        )

                    if not resp.raw_response:
                        resp.raw_response = {}
                    clean_reason = scrub_credentials(str(last_error)) if last_error else "primary_exhausted"
                    resp.raw_response["fallback_provenance"] = {
                        "requested_provider": failed_provider,
                        "requested_model": request.model,
                        "actual_provider": sec_name,
                        "actual_model": sec_model,
                        "capability": capability,
                        "fallback_reason": clean_reason,
                    }
                    self.health_tracker.record_success(sec_name, resp.latency_seconds)
                    _quota_record(sec_name, sec_model, None, "success", resp)
                    _record_ladder_rung_outcome(request.model, sec_model, served=True)
                    return resp
                except Exception as sec_exc:
                    _quota_record(
                        sec_name,
                        sec_model,
                        None,
                        _quota_outcome(normalize_provider_exception(sec_exc, provider=sec_name, model=sec_model)),
                    )
                    _record_ladder_rung_outcome(request.model, sec_model, served=False)
                    scrubbed_exc = scrub_credentials(str(sec_exc))
                    logger.warning(
                        "Waterfall fallback provider '%s' failed: %s", sec_name, scrubbed_exc
                    )
        # 3. Self-hosted terminal tier. If a local server is running it has no quota,
        #    no key, and no network dependency, which makes it the most reliable rung
        #    of the ladder — but also usually the slowest, so it is tried after the
        #    free cloud peers and before LiteLLM (which itself needs cloud credentials).
        if skip_local_tier:
            logger.info(
                "GATEWAY FALLBACK: Self-hosted tier already attempted as primary choice; "
                "not repeating it at the end of the ladder."
            )
        else:
            local_resp = await self._execute_local_tier(
                failed_provider, request, capability, last_error, deadline
            )
            if local_resp is not None:
                return local_resp

        # 4. Optional LiteLLM unified transport fallback if enabled
        remaining = (deadline - time.monotonic()) if deadline else 60.0
        if (
            remaining > 0
            and settings.INFERENCE_LITELLM_FALLBACK_ENABLED
            and settings.INFERENCE_LITELLM_ENABLED
            and failed_provider != "litellm"
        ):
            try:
                from app.providers.gateway_litellm import execute_via_litellm

                litellm_resp = await asyncio.wait_for(execute_via_litellm(request), timeout=remaining)
                if _is_empty_completion(litellm_resp):
                    raise TemporaryUnavailableError(
                        "LiteLLM transport returned an empty completion "
                        "(no candidates/choices in the upstream response).",
                        provider="litellm",
                        model=request.model,
                    )
                if not litellm_resp.raw_response:
                    litellm_resp.raw_response = {}
                litellm_resp.raw_response["fallback_provenance"] = {
                    "requested_provider": failed_provider,
                    "requested_model": request.model,
                    "actual_provider": "litellm",
                    "actual_model": litellm_resp.model,
                    "capability": capability,
                    "fallback_reason": scrub_credentials(str(last_error)) if last_error else "primary_exhausted",
                }
                self.health_tracker.record_success("litellm", litellm_resp.latency_seconds)
                _quota_record("litellm", litellm_resp.model, None, "success", litellm_resp)
                return litellm_resp
            except Exception as litellm_exc:
                _quota_record("litellm", request.model, None, "error")
                logger.error("LiteLLM fallback failed: %s", str(litellm_exc))

        # If all fallbacks failed, raise the original error
        if last_error:
            raise last_error
        raise GatewayError(f"Provider {failed_provider} and all fallback routes failed.", provider=failed_provider)

    async def execute_speculative(
        self,
        providers: list[str],
        request: ProviderRequest,
        stage_name: str = "speculative_race",
        timeout: float = 10.0,
    ) -> ProviderResponse:
        """
        Ultra-low latency speculative racing:
        Launches parallel requests to specified providers concurrently.
        Returns the first successful response and cancels remaining slower tasks.
        """
        if not providers:
            raise GatewayError("No providers provided for speculative race.")
        # TASK-REL-047: the Groq size guard applies to raced candidates too —
        # racing an oversized prompt to Groq only buys a faster 413.
        if "groq" in providers and groq_prompt_over_limit(request):
            providers = [p for p in providers if p != "groq"]
            logger.info(
                "SPECULATIVE RACE: Removed 'groq' from candidates — prompt over the %d-token guard (TASK-REL-047).",
                GROQ_PROMPT_TOKEN_LIMIT,
            )
            if not providers:
                raise GatewayError(
                    "All speculative race candidates were removed by the Groq prompt-size guard.",
                    provider="groq",
                    model=request.model,
                )
        if len(providers) == 1:
            request.extra_params["timeout"] = timeout
            return await self.execute(providers[0], request, stage_name=stage_name)

        start_time = time.monotonic()

        async def _call_provider(prov: str) -> tuple[str, ProviderResponse]:
            prov_req = request
            # Auto-select appropriate model for each provider if needed
            if prov == "groq" and (not request.model or "gemini" in request.model):
                prov_req = ProviderRequest(
                    messages=request.messages,
                    system_instruction=request.system_instruction,
                    model="openai/gpt-oss-120b",
                    temperature=request.temperature,
                    max_tokens=request.max_tokens,
                    extra_params={"timeout": timeout},
                )
            elif prov == "gemini" and (not request.model or "groq" in request.model or "gpt" in request.model):
                prov_req = ProviderRequest(
                    messages=request.messages,
                    system_instruction=request.system_instruction,
                    model="gemini-3.8-flash",
                    temperature=request.temperature,
                    max_tokens=request.max_tokens,
                    extra_params={"timeout": timeout},
                )
            else:
                prov_req.extra_params["timeout"] = timeout
            resp = await self.execute(prov, prov_req, stage_name=stage_name)
            return prov, resp

        tasks = [asyncio.create_task(_call_provider(p)) for p in providers]
        first_error: Exception | None = None

        while tasks:
            done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            for d in done:
                try:
                    winning_prov, winning_resp = d.result()
                    if _is_empty_completion(winning_resp):
                        # A racer that returns instantly with a structural
                        # non-answer has not answered: keep the slower racers
                        # running instead of crowning the empty response.
                        logger.warning(
                            "SPECULATIVE RACE: '%s' returned an empty completion; discarding it.",
                            winning_prov,
                        )
                        if first_error is None:
                            first_error = TemporaryUnavailableError(
                                f"Provider '{winning_prov}' returned an empty completion "
                                "(no candidates/choices in the upstream response).",
                                provider=winning_prov,
                            )
                        continue
                    for p in pending:
                        p.cancel()
                    elapsed = time.monotonic() - start_time
                    # The candidate LABEL that returned first is not necessarily the
                    # provider that produced the text. When a raced candidate has no
                    # usable credential (or the self-hosted tier is preferred) the call is
                    # served locally, yet callers were told the winning *label* answered:
                    # an instant request served by the local rig reported
                    # provider="groq"/model="gemini-3.8-flash". Recording the true
                    # serving provider alongside the label is what makes the race
                    # metadata usable for cost attribution instead of misleading.
                    served_by = winning_resp.provider or winning_prov
                    logger.info(
                        "SPECULATIVE RACE: '%s' returned first among %s in %.3fs; served_by=%s",
                        winning_prov,
                        providers,
                        elapsed,
                        served_by,
                    )
                    if not winning_resp.raw_response:
                        winning_resp.raw_response = {}
                    winning_resp.raw_response["speculative_race"] = {
                        "winner": winning_prov,
                        "served_by": served_by,
                        "fell_back": served_by != winning_prov,
                        "competitors": providers,
                        "elapsed_seconds": round(elapsed, 4),
                    }
                    return winning_resp
                except Exception as exc:
                    logger.warning("SPECULATIVE RACE: Provider attempt failed: %s", exc)
                    first_error = exc
            tasks = list(pending)

        if first_error:
            raise first_error
        raise GatewayError("All speculative race candidates failed.")

    async def stream(
        self,
        provider: str,
        request: ProviderRequest,
        stage_name: str = "general_stream",
    ) -> AsyncIterator[str]:
        """Stream from one provider while enforcing the request deadline and limits."""
        prov_name = provider.lower().strip()
        timeout_budget = _request_timeout_budget(request)
        deadline = time.monotonic() + timeout_budget

        # TASK-IG2-INF-04: same compression stage as execute() — streaming
        # spends the same free-tier quota, so it gets the same savings.
        try:
            from app.providers.token_compression import compress_provider_request

            request = compress_provider_request(request)
        except Exception:  # noqa: BLE001 - compression must never break serving
            logger.warning("GATEWAY: Token compression failed; streaming the original prompt.")

        # TASK-REL-047 guards (same rules as execute()): streaming has no
        # ladder to escalate to, so a guarded provider is refused up front
        # with the reason, instead of drawing a deterministic 413 (Groq) or
        # 404 (disabled NVIDIA rung) from the provider.
        if prov_name == "groq" and groq_prompt_over_limit(request):
            raise GatewayError(
                f"Prompt estimated at {estimate_prompt_tokens(request)} tokens exceeds the "
                f"{GROQ_PROMPT_TOKEN_LIMIT}-token Groq guard; streaming via Groq was not attempted.",
                provider=prov_name,
                model=request.model,
            )
        if prov_name == "nvidia" and not nvidia_rung_enabled():
            raise ProviderUnconfiguredError(
                "Provider 'nvidia' is disabled by configuration "
                "(INFERENCE_NVIDIA_RUNG_ENABLED is off; TASK-REL-047); streaming was not attempted.",
                provider=prov_name,
                model=request.model,
            )
        if prov_name == "bytez" and not bytez_rung_enabled():
            raise ProviderUnconfiguredError(
                "Provider 'bytez' is disabled by configuration "
                "(INFERENCE_BYTEZ_RUNG_ENABLED is off; TASK-IG2-INF-01); streaming was not attempted.",
                provider=prov_name,
                model=request.model,
            )

        if not provider_has_credentials(prov_name):
            raise ProviderUnconfiguredError(
                f"Provider '{prov_name}' has no configured credential; streaming was not attempted.",
                provider=prov_name,
                model=request.model,
            )

        pool = self.key_pools.get(prov_name)
        current_key = pool.choose() if pool else None
        limiter = self.rate_limiters.get(prov_name)
        if limiter is None:
            limiter = ProviderRateLimiter(prov_name)
            self.rate_limiters[prov_name] = limiter

        started = time.perf_counter()
        acquired = False
        iterator: AsyncIterator[str] | None = None
        try:
            import app.providers

            provider_instance = (
                app.providers.get_provider(prov_name, api_key=current_key)
                if current_key
                else app.providers.get_provider(prov_name)
            )
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise ProviderTimeoutError(f"Stream deadline exceeded for provider '{prov_name}'.")
            await asyncio.wait_for(limiter.acquire(), timeout=remaining)
            acquired = True
            iterator = provider_instance.stream(request).__aiter__()

            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise ProviderTimeoutError(f"Stream deadline exceeded for provider '{prov_name}'.")
                try:
                    chunk = await asyncio.wait_for(iterator.__anext__(), timeout=remaining)
                except StopAsyncIteration:
                    self.health_tracker.record_success(prov_name, time.perf_counter() - started)
                    _quota_record(prov_name, request.model, current_key, "success")
                    return
                yield chunk
        except asyncio.CancelledError:
            raise
        except (asyncio.TimeoutError, ProviderTimeoutError) as exc:
            typed_error: Exception = ProviderTimeoutError(
                f"Stream deadline exceeded for provider '{prov_name}' after "
                f"{time.perf_counter() - started:.2f}s.",
                provider=prov_name,
                model=request.model,
                raw_error=exc,
            )
            self.health_tracker.record_failure(
                prov_name,
                str(typed_error),
                is_429=False,
                is_503=True,
                latency_seconds=time.perf_counter() - started,
            )
            _quota_record(prov_name, request.model, current_key, "timeout")
            raise typed_error from exc
        except Exception as exc:
            typed_error = normalize_provider_exception(exc, provider=prov_name, model=request.model)
            self.health_tracker.record_failure(
                prov_name,
                str(typed_error),
                is_429=isinstance(typed_error, RateLimitError),
                is_503=isinstance(typed_error, TemporaryUnavailableError),
                latency_seconds=time.perf_counter() - started,
            )
            _quota_record(prov_name, request.model, current_key, _quota_outcome(typed_error))
            raise typed_error from exc
        finally:
            try:
                if iterator is not None:
                    close = getattr(iterator, "aclose", None)
                    if close is not None:
                        await close()
            finally:
                if acquired:
                    limiter.release()


# Global default gateway instance
model_gateway = ModelGateway()
