"""Fresh research adapter for the universal task protocol, separate from history.

Receipt evidence describes pipeline output, NOT durable task persistence. A
transport/request id alone is never evidence of findings. Budget applies to the
whole pipeline, not individually to each document or LLM call.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from html.parser import HTMLParser
from typing import Awaitable, Callable
from urllib.parse import urlsplit

from intelx.core.owner_briefing import (
    assess_live_briefing,
    render_change_conditions,
    render_headline_block,
)


def public_source(source: object) -> bool:
    if not isinstance(source, dict):
        return False
    try:
        url = urlsplit(str(source.get("url") or source.get("source_url") or ""))
        return url.scheme in {"http", "https"} and bool(url.hostname) and not url.username and not url.password
    except ValueError:
        return False


class DocumentText(HTMLParser):
    """HTML-to-text extractor for retrieved pages (paragraph breaks kept).

    Module-level since TASK-INT-009 so the re-audit script
    (scripts/reaudit_live_research.py) extracts text from a live page with
    exactly the same rules the brief collector used at storage time —
    a quote must survive the same extraction to count as re-verified.
    """

    def __init__(self):
        super().__init__()
        self.hidden = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript", "pre", "nav", "header", "footer"}:
            self.hidden += 1
        if tag in {"p", "div", "li", "h1", "h2", "h3", "br"} and not self.hidden:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript", "pre", "nav", "header", "footer"}:
            self.hidden = max(0, self.hidden - 1)
        if tag in {"p", "div", "li"} and not self.hidden:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.hidden:
            # Source formatting newlines are not paragraph boundaries.
            # Splitting on them returned isolated sentence tails in live docs.
            self.parts.append(data.replace("\r", " ").replace("\n", " "))


async def run_live_research(task_id: str, query: str, run: Callable[[], Awaitable[dict]]) -> dict:
    try:
        result = await asyncio.wait_for(run(), timeout=100.0)
    except TimeoutError:
        return {"task_id": task_id, "target_agent": "intelx", "status": "DEGRADED",
                "result": {}, "error": "research_deadline_exceeded",
                "summary": "Research exceeded its deadline; no completed brief is being claimed."}
    if not isinstance(result, dict):
        return {"task_id": task_id, "target_agent": "intelx", "status": "DEGRADED",
                "result": {}, "error": "invalid_pipeline_response", "summary": "Research returned an invalid response."}
    sources = result.get("sources")
    findings = result.get("findings")
    source_urls = {str(s.get("url") or s.get("source_url") or "")
                   for s in sources if public_source(s)} if isinstance(sources, list) else set()
    findings_cited = isinstance(findings, list) and bool(findings) and all(
        isinstance(f, dict) and isinstance(f.get("statement"), str) and bool(f["statement"].strip())
        and isinstance(f.get("citations"), list) and bool(f["citations"])
        and all(isinstance(c, dict) and c.get("source_url") in source_urls for c in f["citations"])
        for f in findings)
    evidence_ok = (str(result.get("status", "")).upper() == "SUCCESS"
                   and isinstance(sources, list) and bool(sources) and all(public_source(s) for s in sources)
                   and findings_cited)
    # TASK-P22-09: fully cited extractive findings whose only failing gate
    # conjunct is status==SUCCESS (synthesis timed out / was refused) are
    # NOT "unverified" — every finding cites a retrieved public source.
    # The envelope distinguishes that case with its own error code so
    # consumers can render the labelled unsynthesised brief instead of
    # discarding retrieved evidence (TASK-REL-016). It stays DEGRADED
    # with no receipt: raw excerpts are never certified as a brief.
    cited_raw_findings = (isinstance(sources, list) and bool(sources)
                          and all(public_source(s) for s in sources) and findings_cited
                          and str(result.get("answer_kind", "")) == "unsynthesised_raw_findings")
    payload = dict(result)
    payload["query"] = query
    payload["citations_count"] = len(sources) if isinstance(sources, list) else 0
    payload["fresh_research"] = True
    payload["durable_run"] = False  # the current synchronous pipeline is ephemeral
    if not evidence_ok:
        if cited_raw_findings:
            reason = "synthesis_failed_cited_findings"
            receipt = {
                "requested_action": "research_live",
                "target": "intelx",
                "authorization_decision": "AUTHORIZED",
                "failure_reason": reason,
                "execution_timestamp": datetime.now(timezone.utc).isoformat(),
                "result": {
                    "fresh_research": True,
                    "question_answered": False,
                    "answer_kind": "unsynthesised_raw_findings",
                    "synthesis_status": "failed",
                    "newly_verified_claims": 0,
                },
                "verification_evidence": {
                    "pipeline": "friday.research",
                    "source_count": len(sources),
                    "findings_count": len(findings),
                    "answer_kind": "unsynthesised_raw_findings",
                    "synthesis_status": "failed",
                    "newly_verified_claims": 0,
                    "durable_run": False,
                },
            }
            return {"task_id": task_id, "target_agent": "intelx", "status": "DEGRADED", "result": payload,
                    "error": "synthesis_failed_cited_findings", "receipt": receipt,
                    "summary": "Fresh research retrieved fully cited findings but synthesis failed; returning labelled unsynthesised raw findings. No synthesised brief or verified claim is being asserted."}
        return {"task_id": task_id, "target_agent": "intelx", "status": "DEGRADED", "result": payload,
                "error": "sourced_findings_unverified",
                "summary": "Fresh research ran but did not return verifiable sourced findings. No completed sourced brief is being claimed."}
    return {"task_id": task_id, "target_agent": "intelx", "status": "SUCCESS", "result": payload,
            "summary": str(result.get("summary") or "Fresh sourced research completed."),
            "receipt": {"requested_action": "research_live", "target": "intelx",
                        "authorization_decision": "AUTHORIZED", "failure_reason": None,
                        "execution_timestamp": datetime.now(timezone.utc).isoformat(),
                        "result": {"run_id": result.get("run_id"), "fresh_research": True},
                        "verification_evidence": {"pipeline": "friday.research", "source_count": len(sources),
                                                  "findings_count": len(findings), "durable_run": False}}}


async def collect_live_brief(query: str, search, fetch, max_sources: int = 5, synthesize=None,
                             synthesis_deadline: float | None = None,
                             synthesis_reserve: float = 15.0) -> dict:
    """Fetch real documents and quote relevant passages without mock extraction.

    Without a synthesis callback this is explicitly extractive. A configured
    callback may produce a source-attributed model draft, never independent fact
    verification. A search snippet alone is never promoted to a
    retrieved-document finding. Existing SSRF/robots/byte guards belong to fetch.

    TASK-REL-016: if the synthesis callback fails or returns a non-success
    draft, the extractive findings already retrieved are returned labelled
    unsynthesised (answer_kind "unsynthesised_raw_findings", status DEGRADED,
    synthesis error recorded) — retrieved evidence is never silently discarded,
    and it is never certified as a synthesised brief either.
    """
    import hashlib
    import re

    from intelx.api.grounded_live_research import (
        is_boilerplate_text,
        reverify_findings_against_texts,
    )

    # DocumentText (the HTML extractor) is module-level since TASK-INT-009;
    # see its docstring for why the re-audit script shares it.

    # TASK-INT-003 follow-up (the D2 lever, designed in the INT-003 D2
    # root-cause investigation): originator-likely labelling. A host is
    # originator-likely when it is an originator-class TLD host (.gov,
    # .gov.<cc>, .edu, .int) or when the registrable domain's
    # distinguishing label matches a content token of the query — the
    # originator the question is about (NASA -> nasa.gov, WHO -> who.int,
    # CrowdStrike -> crowdstrike.com, ITER -> iter.org). The label is a
    # labelling of the ordering heuristic below, NOT a claim that it
    # equals the rubric's hand classification; acceptance re-runs still
    # hand-verify. (Stopword set mirrors the `terms` computation below.)
    _query_content_tokens = {w for w in re.findall(r"\w{3,}", query.lower())} - {
        "the", "and", "for", "what", "with", "from", "research", "summarize",
        "explain", "how", "does", "works", "handles", "give", "highlights",
        "cite", "actual", "source", "sources", "urls", "not", "build", "code",
        "publish", "anything", "please", "tell", "about", "this", "that", "only", "directly", "relevant", "passages",
        "excerpts", "answer", "question", "using", "based"}

    def _registrable_label(host):
        labels = [part for part in host.split(".") if part]
        if len(labels) < 2:
            return ""
        # Common two-level public suffixes (gov.uk, co.uk, com.au, ...):
        # the distinguishing label sits one level further left.
        if ".".join(labels[-2:]) in {"ac.uk", "co.uk", "gov.uk", "org.uk",
                                     "ac.in", "co.in", "gov.in", "com.au",
                                     "net.au", "org.au", "co.jp", "co.kr",
                                     "com.br", "com.cn", "com.hk", "com.mx",
                                     "com.sg", "com.tw", "co.nz", "co.za"}:
            return labels[-3] if len(labels) >= 3 else ""
        return labels[-2]

    def _originator_likely_url(raw_url):
        host = (urlsplit(str(raw_url or "")).hostname or "").lower()
        if not host:
            return False
        if host.endswith((".gov", ".edu", ".int")) or re.search(r"(^|\.)gov\.[a-z]{2}$", host):
            return True
        label = _registrable_label(host)
        return bool(label) and label in _query_content_tokens

    # Explicit source URLs are fetched directly; they are still subject to the
    # hardened connector's SSRF, redirect, robots, MIME and byte limits.
    from types import SimpleNamespace
    direct_urls = re.findall(r"https?://[^\s<>\"']+", query)
    if direct_urls:
        results = [SimpleNamespace(url=u.rstrip(".,;"), title=u.rstrip(".,;")) for u in direct_urls[:max_sources]]
    else:
        # TASK-INT-003 (2026-11-15): the candidate pool is the depth ceiling.
        # Baseline measurement on the fixed six-question set: 59 of ~74
        # candidate fetches failed (45x HTTP 403 — IP-level bot management,
        # identical under the production and a plain Chrome user-agent), and
        # one question exhausted all 15 candidates with zero sources while
        # its primary source (nasa.gov, HTTP 200 from the same host) never
        # entered the pool. The pool is therefore widened (15 -> 30
        # candidates requested) and fully iterated below instead of being
        # sliced at 15, so a high fetch-failure rate no longer caps how many
        # sources a brief can reach. max_sources still bounds accepted
        # sources, and every failure is still recorded per candidate.
        results = await search.fetch(query, max_results=min(30, max_sources * 6))
        # TASK-INT-003: news.google.com RSS article URLs are redirectors
        # that refuse automated fetches (TASK-REL-038 finding; INT-003
        # baseline: 7 of one question's 15 slots, every one HTTP 403).
        # They are demoted to last-resort — tried only after every direct
        # article URL — never dropped: if nothing else succeeds they are
        # still attempted and their failure recorded, exactly as before.
        def _is_news_redirector(candidate):
            host = urlsplit(str(getattr(candidate, "url", "") or "")).hostname or ""
            return host == "news.google.com" or host.endswith(".news.google.com")
        results = sorted(results, key=_is_news_redirector)
        # TASK-INT-003 follow-up (the D2 lever): mirror-image promotion.
        # The demotion above leaves every redirector in the tail; within
        # the non-redirector prefix only, originator-likely candidates are
        # stable-sorted ahead of the rest, so the originator is TRIED
        # first instead of reaching a source slot only when search rank
        # and fetch mortality happen to align. Ordering only: same pool,
        # same fetch, same passage filters, same max_sources cap — and a
        # redirector can never be promoted, because the sort never
        # crosses the split.
        _prefix_end = next((i for i, c in enumerate(results) if _is_news_redirector(c)), len(results))
        results = (sorted(results[:_prefix_end],
                          key=lambda c: not _originator_likely_url(getattr(c, "url", "")))
                   + results[_prefix_end:])
    findings, sources, failures, seen = [], [], [], set()
    seen_final_urls = set()
    source_documents = []
    topical_query = re.sub(r"https?://[^\s]+", " ", query.lower())
    def normalized_words(text):
        # Treat serialize/serialization as the same topic, not URL tokens.
        return {"serializ" if word.startswith("serializ") else
                "quot" if word.startswith("quot") else word
                for word in re.findall(r"\w{3,}", text.lower())}
    terms = normalized_words(topical_query) - {"the", "and", "for", "what", "with", "from", "research", "summarize",
        "explain", "how", "does", "works", "handles", "give", "highlights",
        "cite", "actual", "source", "sources", "urls", "not", "build", "code",
        "publish", "anything", "please", "tell", "about", "this", "that", "only", "directly", "relevant", "passages",
        "excerpts", "answer", "question", "using", "based"}
    for candidate in results:
        if len(sources) >= max_sources:
            break
        url = str(getattr(candidate, "url", ""))
        if url in seen or not public_source({"url": url}):
            continue
        seen.add(url)
        try:
            # TASK-REL-007: 250KB was below the real size of modern article
            # pages — live evidence (2026-11-14) showed CNET/NBC/YouTube
            # candidates dying on ContentSizeExceededError before any prose
            # was captured, leaving too few source documents to synthesize
            # from. The connector still hard-caps at MAX_PAGE_BYTES (2MB)
            # and streams with abort, so the guard remains; this only stops
            # the brief pipeline from imposing a second, smaller cap.
            document = await fetch.fetch(url, max_bytes=1_000_000)
            if document.status_code != 200:
                failures.append({"url": url, "reason": f"http_{document.status_code}",
                                 "status_code": document.status_code})
                continue
            content_type = str(document.content_type).lower()
            if not any(t in content_type for t in ("text/html", "text/plain", "text/markdown")):
                failures.append({"url": url, "reason": "unsupported_document_type"})
                continue
            final_url = str(document.final_url or url)
            if not public_source({"url": final_url}):
                continue
            # TASK-INT-003: candidate URLs are deduped above, final URLs
            # were not — the widened pool surfaces URL variants of one
            # document (tracking parameters, redirect targets) that resolve
            # to the same final URL, and each one consumed a source slot
            # and synthesis budget (candidate probe: one brief held the
            # same document twice among five sources). A duplicate final
            # URL is now skipped and recorded, freeing the slot for a
            # distinct document.
            if final_url in seen_final_urls:
                failures.append({"url": url, "reason": "duplicate_final_url"})
                continue
            seen_final_urls.add(final_url)
            text = document.content.decode("utf-8", "replace")
            if "text/html" in content_type:
                parser = DocumentText()
                parser.feed(text)
                text = "".join(parser.parts)
            paragraphs = [" ".join(p.split()) for p in text.splitlines()]
            # Titles, function signatures and navigation are not useful sourced
            # answers. Require a prose sentence; version-number dots don't count.
            paragraphs = [p for p in paragraphs if 40 <= len(p) <= 4000
                          and re.search(r"[.!?](?:\s|$)", p)]
            # TASK-INT-005 verification pass: the fact-check audit found page
            # chrome stored as findings (two copies of a page title, a
            # "Home »" breadcrumb, a title + "Skip to main content"). Titles
            # pass the prose filter when they contain sentence punctuation
            # ("...live longer?"), so drop title/breadcrumb/accessibility
            # passages explicitly before they can be ranked as findings.
            page_title = str(getattr(candidate, "title", "") or "")

            def _is_chrome(p: str) -> bool:
                # TASK-INT-009: the predicate lives in grounded_live_research
                # (is_boilerplate_text) and is shared with the re-audit
                # classifier, so storage and audit can never disagree about
                # what counts as page chrome.
                return is_boilerplate_text(p, page_title)

            paragraphs = [p for p in paragraphs if not _is_chrome(p)]
            document_terms = set().union(*(normalized_words(p) for p in paragraphs))
            if len(terms) >= 3 and len(terms & document_terms) < 2:
                failures.append({"url": url, "reason": "insufficient_topic_overlap"})
                continue
            ranked = sorted(enumerate(paragraphs), key=lambda p: (-len(terms & normalized_words(p[1])), p[0]))
            if terms:
                ranked = [p for p in ranked if terms & normalized_words(p[1])]
            if not ranked:
                failures.append({"url": url, "reason": "no_topical_passage" if paragraphs else "no_readable_passage"})
                continue
            # Keep separate contiguous passages; never label disjoint text as
            # a single verbatim quote or let one long paragraph erase the rest.
            passages = list(dict.fromkeys(passage for _, passage in ranked))[:3]
            sid = hashlib.sha256(final_url.encode()).hexdigest()[:16]
            title = str(getattr(candidate, "title", "") or final_url)[:160]
            source = {"id": sid, "title": title, "url": final_url,
                      "retrieved_at": datetime.now(timezone.utc).isoformat(),
                      "evidence_kind": "retrieved_document", "independently_verified": False,
                      # TASK-INT-003 follow-up: D2 made mechanically
                      # measurable — see primary_source_count on the result.
                      "originator_likely": _originator_likely_url(final_url)}
            sources.append(source)
            source_documents.append({"source_id": sid, "title": title, "url": final_url,
                                     "text": "\n".join(paragraphs)[:18_000]})
            for passage in passages:
                excerpt = passage[:1200]
                findings.append({"statement": excerpt, "status": "source_excerpt", "quote": excerpt,
                                 "truncated": len(passage) > len(excerpt),
                                 # TASK-INT-009 (INT-005 §6 item 4): surface the
                                 # corroboration state on every finding, not
                                 # just on the source record — an excerpt cites
                                 # exactly one source and is never
                                 # independently verified.
                                 "independently_verified": False, "single_source": True,
                                 "citations": [{"source_id": sid, "source_title": title, "source_url": final_url}]})
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            # TASK-REL-038: record the precise skip reason, not just the
            # exception class. The hardened fetcher raises on HTTP errors;
            # surface the status code, and name the known Google News case:
            # news.google.com RSS article links are redirector URLs that
            # refuse automated fetches (typically 403) — an honest skip
            # with that reason, never a silent drop or a weakened guard.
            status_code = getattr(getattr(exc, "response", None), "status_code", None)
            if isinstance(status_code, int):
                host = urlsplit(url).hostname or ""
                reason = (
                    f"google_news_redirect_http_{status_code}"
                    if host == "news.google.com" or host.endswith(".news.google.com")
                    else f"http_{status_code}"
                )
                failures.append({"url": url, "reason": reason, "status_code": status_code})
            else:
                failures.append({"url": url, "reason": type(exc).__name__})
    answer_kind = "source_excerpts"
    synthesis_metadata = {}
    synthesis_failure = None
    downgraded_findings: list = []
    live_reverification = None

    async def _reverify_against_live(draft_findings):
        """TASK-INT-009: independently re-retrieve each cited source and
        re-check every draft quote against the page as retrieved NOW.

        The synthesis gates verify quotes against the snapshot supplied to
        the model. The INT-005 audit's Bruker finding passed those gates
        with quotes_verified=true while its quote does not exist on the
        live cited page — snapshot-vs-live divergence. This second,
        independent retrieval is what a stored quotes_verified may claim;
        a source that cannot be retrieved yields no text, which downgrades
        its findings (fail closed) instead of passing them."""
        urls: list[str] = []
        for f in draft_findings:
            for c in f.get("citations") or []:
                u = str(c.get("source_url") or "")
                if u and u not in urls:
                    urls.append(u)
        texts: dict = {}
        for url in urls:
            try:
                document = await fetch.fetch(url, max_bytes=1_000_000)
                if document.status_code != 200:
                    texts[url] = None
                    continue
                content_type = str(document.content_type).lower()
                if not any(t in content_type for t in ("text/html", "text/plain", "text/markdown")):
                    texts[url] = None
                    continue
                text = document.content.decode("utf-8", "replace")
                if "text/html" in content_type:
                    parser = DocumentText()
                    parser.feed(text)
                    text = "".join(parser.parts)
                texts[url] = text
            except asyncio.CancelledError:
                raise
            except Exception:
                texts[url] = None
        return reverify_findings_against_texts(draft_findings, texts)

    # TASK-INT-004: pre-synthesis source-diversity check. Near-duplicate
    # documents (the same wire copy republished by several outlets) collapse
    # to ONE independent source, and the synthesizer is handed only the
    # cluster representatives — syndicated copies must not masquerade as
    # independent corroboration. Findings are annotated with their
    # independent-source count after the synthesis step below, and the
    # run-level report is attached to the result as "source_diversity".
    from intelx.api.source_diversity import (
        annotate_findings, build_diversity_report, cluster_documents, collapse_documents)
    _cluster_of, _collapsed_groups = cluster_documents(source_documents)
    synthesis_documents = collapse_documents(source_documents, _cluster_of)
    if synthesize is not None and source_documents:
        async def _synthesize_bounded():
            # TASK-P22-09: synthesis is bounded by the remaining pipeline
            # budget (minus a reserve for live re-verification + rendering)
            # with one retry on timeout. Unbounded, a slow gateway draw
            # (60s/call, up to 2 draws) overran the 100s pipeline deadline
            # and the whole run — cited findings included — was discarded
            # as a dispatch timeout (TASK-P22-04 run 2). Bounding synthesis
            # keeps the TASK-REL-016 raw-findings path reachable: a timeout
            # here degrades to labelled excerpts instead of losing the run.
            if synthesis_deadline is None:
                return await synthesize(query, synthesis_documents)
            loop = asyncio.get_running_loop()
            for attempt in (1, 2):
                budget = synthesis_deadline - loop.time() - synthesis_reserve
                if budget <= 0:
                    raise TimeoutError("synthesis budget exhausted")
                if attempt == 1:
                    # Cap the first draw so one retry fits the same budget.
                    budget = min(budget, 45.0)
                try:
                    return await asyncio.wait_for(
                        synthesize(query, synthesis_documents), timeout=budget)
                except TimeoutError:
                    if attempt == 2:
                        raise
            raise AssertionError("unreachable")

        try:
            draft = await _synthesize_bounded()
            if draft.get("status") != "SUCCESS":
                # TASK-REL-016: a refused/unverified draft is a synthesis
                # failure, not a reason to destroy evidence already retrieved.
                # Keep the extractive findings; they are labelled
                # unsynthesised below and the result stays DEGRADED.
                synthesis_failure = {"reason": str(draft.get("error") or "synthesis_unverified")}
                # TASK-INT-053: carry the per-finding entailment reasons
                # into the stored run — synthesis_error and source_failures
                # ride the envelope into the archive — so the next failure
                # names its failing leg instead of only the generic code.
                # The reason string itself is untouched: contract tests pin
                # it, and the spoken summary quotes it.
                if isinstance(draft.get("entailment_failures"), list) and draft["entailment_failures"]:
                    synthesis_failure["entailment_failures"] = draft["entailment_failures"]
                failures.append(dict(synthesis_failure))
            else:
                # Stage the draft separately. Only replace the retrieved
                # excerpts after validation and re-verification both finish.
                draft_findings = draft["findings"]
                draft_kind = draft["answer_kind"]
                draft_metadata = {k: draft[k] for k in ["quotes_verified", "semantic_entailment_verified", "synthesis_provider"]}
                excluded = draft.get("excluded_findings")
                if isinstance(excluded, list) and excluded:
                    failures.append({"reason": "unsupported_draft_findings_excluded",
                                     "excluded_findings": excluded})
                kept, downgraded = await _reverify_against_live(draft_findings)
                if downgraded:
                    downgraded_findings = downgraded
                    live_reverification = {"checked": len(draft_findings), "kept": len(kept),
                                           "downgraded": len(downgraded)}
                    for entry in downgraded:
                        entry_url = str((entry.get("citations") or [{}])[0].get("source_url") or "")
                        failures.append({"url": entry_url, "reason": entry["downgrade_reason"]})
                    # The run as synthesised claimed every quote verified;
                    # after live re-verification that claim no longer holds.
                    draft_metadata["quotes_verified"] = False
                if kept:
                    used_ids = {c["source_id"] for f in kept for c in f["citations"]}
                    kept_sources = [s for s in sources if s["id"] in used_ids]
                    findings, sources = kept, kept_sources
                    answer_kind, synthesis_metadata = draft_kind, draft_metadata
                else:
                    # Every draft finding failed live re-verification: fail
                    # closed exactly like a synthesis failure (TASK-REL-016)
                    # — extractive findings, labelled unsynthesised, no
                    # verified brief claimed.
                    synthesis_failure = {"reason": "quote_live_reverification_failed"}
                    failures.append(dict(synthesis_failure))
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            # Same rule on the exception path: record the failure, keep the
            # extractive findings, never certify them as a synthesised brief.
            failure = {"reason": "synthesis_" + type(exc).__name__}
            # Explicit diagnostic codes only, never arbitrary exception strings,
            # model deliberation, prompts, credentials or response bodies.
            details = getattr(exc, "public_details", {})
            if isinstance(details, dict):
                failure.update({k: details[k] for k in ["reason_code", "finish_reason", "output_characters"] if k in details})
            synthesis_failure = failure
            failures.append(failure)
    if synthesis_failure is not None:
        answer_kind = "unsynthesised_raw_findings"
        synthesis_metadata = {
            "quotes_verified": False,
            "semantic_entailment_verified": False,
        }
    # TASK-INT-004: annotate the final findings (extractive or synthesised)
    # with independent-source counts from the pre-synthesis clustering and
    # build the run-level diversity report. A finding whose citations reach
    # fewer than two independent sources is flagged "single_source" on the
    # result itself — visible to every consumer, never silently upgraded.
    findings = annotate_findings(findings, source_documents, _cluster_of)
    source_diversity = build_diversity_report(findings, source_documents, _cluster_of, _collapsed_groups)
    spoken_body = " ".join(f"According to {f['citations'][0]['source_title']}, {f['statement']}" for f in findings[:3])
    if synthesis_failure is not None:
        spoken = (f"Unsynthesised raw findings — synthesis failed ({synthesis_failure['reason']}). {spoken_body}"
                  if spoken_body else
                  "Synthesis failed and no source excerpts could be extracted. No completed brief is being claimed.")
    elif spoken_body:
        spoken = spoken_body
    else:
        spoken = ("I retrieved sources but could not produce a source-grounded answer. No completed brief is being claimed."
                  if sources else "I could not retrieve topical readable sources for that query. I will not invent a research brief.")
    # TASK-INT-006 (with the INT-006 contract fix): owner-briefing format.
    # The REL-016 status label remains the FIRST line of the delivered
    # text — tests/test_live_research_task_contract.py pins those exact
    # openings, because the label is how any reader of the text knows
    # whether it is holding raw excerpts, a model draft, or no answer at
    # all. The owner-briefing headline block (headline answer, then plain
    # confidence with its measured basis) follows immediately, then cited
    # evidence, then what would change the conclusion. The draft label
    # keeps only its pinned prefix: its original disclaimer tail
    # ("quotations checked, claims not independently verified") is not
    # repeated, because that honesty content now lives in the confidence
    # basis and the change conditions (see intelx/core/owner_briefing.py).
    # Nothing about retrieval, synthesis or the grounding gates changes.
    assessment = assess_live_briefing(
        answer_kind=answer_kind,
        synthesis_status=("failed" if synthesis_failure is not None else
                          "succeeded" if synthesize is not None and source_documents
                          else "not_attempted"),
        synthesis_error_reason=(synthesis_failure or {}).get("reason"),
        quotes_verified=bool(synthesis_metadata.get("quotes_verified")),
        source_urls=[str(s.get("url") or "") for s in sources],
        findings_count=len(findings))
    if synthesis_failure is not None:
        label = (f"Unsynthesised — raw findings: synthesis failed ({synthesis_failure['reason']}); "
                 "the excerpts below are verbatim retrieved source passages, NOT a synthesised answer.")
        headline = f"No conclusion — synthesis failed ({synthesis_failure['reason']})."
    elif not findings:
        headline = ("No grounded answer could be produced from the retrieved sources."
                    if sources else
                    "No sources could be retrieved for that query, so no brief can be offered.")
        label = ("Source-attributed model draft" if answer_kind != "source_excerpts"
                 else "Retrieved-source excerpts — not independently verified facts or a "
                      "verified answer to every part of the question.")
    elif answer_kind != "source_excerpts":
        label = "Source-attributed model draft"
        headline = findings[0]["statement"]
    else:
        label = ("Retrieved-source excerpts — not independently verified facts or a "
                 "verified answer to every part of the question.")
        lead = findings[0]["statement"]
        headline = ("Strongest retrieved passage (verbatim — not a synthesised answer): "
                    + (lead[:280] + "…" if len(lead) > 280 else lead))
    briefing = {"headline": headline, "confidence_level": assessment.level,
                "confidence_basis": assessment.basis,
                "change_conditions": list(assessment.change_conditions)}
    lines = [label, render_headline_block(headline, assessment)]
    for finding in findings:
        citation = finding["citations"][0]
        lines.extend([f"\n{citation['source_title']}: {finding['statement']}", citation["source_url"]])
        if synthesis_failure is None and answer_kind != "source_excerpts":
            lines.append(f"Supporting source quotation: {finding['quote']}")
    conditions_block = render_change_conditions(assessment, markdown=False)
    if conditions_block:
        lines.append("\n" + conditions_block)
    if findings and synthesis_failure is not None:
        summary = (f"Retrieved {len(sources)} source document(s); synthesis failed ({synthesis_failure['reason']}) — "
                   f"returning {len(findings)} unsynthesised raw finding(s) (verbatim source excerpts), not a synthesised brief.")
    elif findings:
        summary = f"Retrieved {len(sources)} source document(s); findings are source-attributed, not independent verification."
    else:
        summary = f"Retrieved {len(sources)} source document(s), but no grounded answer was verified."
    return {"status": "SUCCESS" if findings and synthesis_failure is None else "DEGRADED", "query": query,
            "answer_kind": answer_kind, "question_answered": False, **synthesis_metadata,
            "synthesis_status": ("failed" if synthesis_failure is not None else
                                 "succeeded" if synthesize is not None and source_documents else "not_attempted"),
            **({"synthesis_error": synthesis_failure} if synthesis_failure is not None else {}),
            **({"downgraded_findings": downgraded_findings} if downgraded_findings else {}),
            **({"live_reverification": live_reverification} if live_reverification else {}),
            # TASK-INT-011: the raw material for the canonical-store
            # projection. The router captures and REMOVES this key before
            # the brief is enveloped/archived — page text (up to ~90 KB
            # per run) belongs in neither the envelope nor the archive.
            "source_documents": source_documents,
            "findings": findings, "sources": sources, "spoken_summary": spoken,
            "text_response": "\n".join(lines), "briefing": briefing,
            "source_failures": failures,
            "source_diversity": source_diversity,
            # TASK-INT-003 follow-up: the D2 inputs on every brief, counted
            # on the final (post-synthesis-filter) source list, so an
            # acceptance re-run scores the primary-source ratio from the
            # envelope instead of by hand.
            "source_count": len(sources),
            "primary_source_count": sum(1 for s in sources if s.get("originator_likely")),
            "summary": summary}
