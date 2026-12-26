"""Typed, owner-authorized specialist reads for a capability-selecting planner.

This module is deliberately independent of prompt matching and provider selection.
A planner can discover these contracts and propose a structured plan; neither a
planner nor a service response can grant owner permission or request arbitrary
network targets. Existing specialist readers remain the source of validation.
"""
from __future__ import annotations

import asyncio
import re
import unicodedata
from dataclasses import dataclass
from typing import Any

from friday.agent import specialist_result_reads as readers


@dataclass(frozen=True)
class ReadCapability:
    capability_id: str
    peer: str
    description: str
    query_required: bool = False
    include_latest: bool = False
    cortex_history: bool = False
    # All evidence-scope token groups must match for the optional tool-free
    # explicit direct read. No matching group is a model-only capability.
    direct_scope: tuple[str, ...] = ()


_CAPABILITIES = (
    ReadCapability("inference.catalogue", "inference", "Configured model catalogue and recent process-local completed response evidence if present; current active model count is unknown and this read never probes providers.", direct_scope=(r"\b(?:configured|configuration|catalogue|catalog)\b", r"\bmodels?\b")),
    ReadCapability("memora.owner_search", "memora", "Search existing FRIDAY-owned active owner-visible memory using an explicit short non-sensitive lexical term. Stored matches do not verify that historical facts remain current.", query_required=True, direct_scope=(r"\b(?:search|query|recall from)\s+memora\s+(?:for|about)\b",)),
    ReadCapability("stratex.demo_snapshot", "stratex", "Read explicitly scoped single Binance Futures demo USDT wallet and open position count, with peer authenticated-account source but unverified account identity. Scorecard and legacy count comparisons plus historical ledger count are not verified position or wallet reconciliation. No equity, available balance, P&L, or trading.", direct_scope=(r"\b(?:demo|paper)\b", r"\b(?:wallet|balance|positions?)\b")),
    ReadCapability("vyralx.performance", "vyralx", "Read typed stored latest-per-tracked-video summary and current public channel statistics independently. Neither proves ownership or current Shorts count.", direct_scope=(r"\b(?:stored|recorded|existing|tracked)\b", r"\b(?:views?|likes?|comments?|analytics|metrics|subscribers?)\b")),
    ReadCapability("vyralx.publish_evidence", "vyralx", "Read historical stored publish ledger, typed tracked-video summary and channel evidence independently. Latest Short specifically remains unverified.", include_latest=True, direct_scope=(r"\b(?:stored|recorded|existing|historical)\b", r"\b(?:latest|most recent|last)\b", r"\b(?:published|short|ledger)\b")),
    ReadCapability("intelx.latest_report", "intelx", "Read latest answered stored research with verified-span receipts and exact public source references, preserving omitted/truncated evidence and historical freshness. No external verification or new research.", direct_scope=(r"\b(?:latest|most recent|last)\b", r"\b(?:stored|recorded|existing|answered|completed)\b", r"\b(?:research report|findings|sources|research results?)\b")),
    ReadCapability("futuris.latest_result", "futuris", "Retrieve latest stored forecast and its available resolution evidence; no forecasting.", direct_scope=(r"\b(?:latest|most recent|last)\b", r"\b(?:stored|recorded|existing|completed|resolved)\b", r"\b(?:forecast|forecasts|resolution|prediction)\b")),
    ReadCapability("forge.stored_tasks", "forge", "Read bounded existing task lifecycle records and completed-task provider degradation evidence when available. Stored state does not establish current worker execution, progress, or artifact success.", direct_scope=(r"\b(?:stored|recorded|existing|completed)\b", r"\b(?:tasks?|engineering records?)\b")),
    ReadCapability("sentinel.open_findings", "sentinel", "Read stored open-finding count; does not perform an assessment.", direct_scope=(r"\b(?:stored|recorded|existing)\b", r"\b(?:open|unresolved)\b", r"\b(?:findings?|vulnerabilities)\b", r"\b(?:count|number|how many)\b")),
    ReadCapability("cortex.property_registry", "cortex", "Read governed property records; registry membership is not live ownership proof.", direct_scope=(r"\b(?:property registry|governed properties|governed sites)\b",)),
    ReadCapability("cortex.historical_counts", "cortex", "Read historical error/incident and total event counts for the prior 24 hours, and UTC-day cognitive-loop audit counts in the peer-authorized tenant scope. Current uptime, unresolved incidents, agent liveness, repairs and decision execution are unknown; no live probe.", cortex_history=True),
)
_BY_ID = {entry.capability_id: entry for entry in _CAPABILITIES}
# Only separately authenticated voice or explicit owner text evidence may opt in.
# Generic/public catalogues never expose this sealed local receipt.
_SEALED_AGGREGATE = ReadCapability("stratex.stored_aggregate", "stratex",
    "Stored daemon headline aggregate balance/equity only, with unknown currency, account scope, demo status and actual observation time. Use only for unqualified or explicitly stored aggregate; not for wallet, positions, profit, live or attested demo requests. No new task or trade.")


def _text_aggregate_allowed(requested: bool) -> bool:
    from friday.api.owner_read_session import owner_text_read_authorized
    return requested is True and owner_text_read_authorized.get() is True


def discover_read_capabilities(*, allow_text_aggregate: bool = False, allow_voice_aggregate: bool = False) -> list[dict[str, Any]]:
    """Generic catalogue omits private receipts; explicit signed voice is a separate scope."""
    if allow_voice_aggregate is True and allow_text_aggregate is True:
        raise InvalidReadPlan("distinct read scopes cannot be combined")
    capabilities = (_CAPABILITIES + (_SEALED_AGGREGATE,)) if (
        allow_voice_aggregate is True or _text_aggregate_allowed(allow_text_aggregate)
    ) else _CAPABILITIES
    return [
        {
            "capability_id": entry.capability_id,
            "description": entry.description,
            "effect": "read_existing",
            "arguments": {
                "type": "object",
                "properties": {"query": {"type": "string", "minLength": 1, "maxLength": 120}}
                if entry.query_required else {},
                "required": ["query"] if entry.query_required else [],
                "additionalProperties": False,
            },
        }
        for entry in capabilities
    ]


@dataclass(frozen=True)
class ReadOperation:
    capability: ReadCapability
    query: str | None = None


class InvalidReadPlan(ValueError):
    pass


def validate_read_plan(plan: Any, *, allow_voice_aggregate: bool = False, allow_text_aggregate: bool = False) -> tuple[ReadOperation, ...]:
    """Validate an entire untrusted proposal before executing even one read."""
    if allow_voice_aggregate is True and allow_text_aggregate is True:
        raise InvalidReadPlan("distinct read scopes cannot be combined")
    if not isinstance(plan, dict) or set(plan) != {"operations"}:
        raise InvalidReadPlan("invalid plan shape")
    operations = plan["operations"]
    if not isinstance(operations, list) or not 1 <= len(operations) <= 9:
        raise InvalidReadPlan("invalid operation count")
    seen_peers = set()
    validated = []
    for raw in operations:
        if not isinstance(raw, dict) or set(raw) != {"capability_id", "arguments"}:
            raise InvalidReadPlan("invalid operation shape")
        ident = raw["capability_id"]
        cap = _BY_ID.get(ident) if isinstance(ident, str) else None
        if (allow_voice_aggregate is True or _text_aggregate_allowed(allow_text_aggregate)) and ident == _SEALED_AGGREGATE.capability_id:
            cap = _SEALED_AGGREGATE
        if cap is None or cap.peer in seen_peers:
            raise InvalidReadPlan("unsupported or duplicate specialist operation")
        if cap == _SEALED_AGGREGATE and len(operations) != 1:
            raise InvalidReadPlan("sealed aggregate requires one isolated read")
        args = raw["arguments"]
        if not isinstance(args, dict):
            raise InvalidReadPlan("arguments must be an object")
        term = None
        if cap.query_required:
            if set(args) != {"query"} or not isinstance(args["query"], str):
                raise InvalidReadPlan("explicit memory search term required")
            term = args["query"].strip()
            if not readers._valid_memory_query(term):
                raise InvalidReadPlan("invalid or sensitive memory search term")
        elif args:
            raise InvalidReadPlan("unexpected specialist arguments")
        seen_peers.add(cap.peer)
        validated.append(ReadOperation(cap, term))
    return tuple(validated)


def validated_explicit_fallback(request: str) -> dict[str, Any] | None:
    """Resolve an explicit, already-supported read without a model.

    Reuse the existing peer/topic safety grammar and the registered typed
    contracts; never infer an unnamed specialist, default private search,
    unsupported operation, endpoint or result. This is only a bounded
    fallback for unavailable planning, not authority to execute actions.
    """
    if not isinstance(request, str) or not 1 <= len(request) <= 6000:
        return None
    # Restrict degraded mode to a clear read-only request. The semantic
    # planner remains responsible for all other natural-language intent.
    if not re.search(r"\bread[- ]only\b", request, re.I):
        return None
    from friday.security.scrubber import redact_secrets
    if (redact_secrets(request) != request
            or readers._SECRET_INTENT.search(request)
            or readers._SECRET_LITERAL.search(request)
            or re.search(r"https?://|[\x00-\x08\x0b-\x1f\x7f]", request, re.I)):
        return None

    # Legacy routing removes negative clauses. In degraded mode do not
    # let a compound exception/redirect hide a positive action. The
    # normal "do not run X or create Y" scope remains valid.
    for clause in re.split(r"[.!?;]+|\b(?:but|then|also)\b", request, flags=re.I):
        if re.match(r"^\s*(?:do not|don't|never|without)\b", clause, re.I):
            if re.search(r"[,]|\b(?:instead|unless|except|however|although|please)\b", clause, re.I):
                return None

    legacy = readers.match_read_plan(request)
    if not legacy or legacy.get("allowed") is not True:
        return None
    peers = legacy.get("peers")
    if not isinstance(peers, list) or not peers:
        return None
    clean = readers._read_only_clauses(request)
    # "Open" is an action when used imperatively or with a pronoun;
    # the permitted adjectival status must bind directly to typed findings
    # or positions. A count request such as "stored open Sentinel findings"
    # is a read, but "open Sentinel findings" is not an explicit read.
    if re.search(
        r"(?:^|[,:;]|\b(?:and|or|then|also|please|to)\b)\s*open\b|"
        r"\b(?:can|could|would|will)\s+you\s+(?:please\s+)?open\b",
        clean, re.I,
    ):
        return None
    if readers._WRITE_TERMS.search(clean) or re.search(
        r"\b(?:repair|fix|install|uninstall|enable|disable|shutdown|reboot|click|"
        r"type|navigate|visit|book|apply|pay|transfer|connect|disconnect|"
        r"schedule|set up|turn (?:on|off)|share|record|capture|browse|"
        r"open\s+(?!(?:(?:sentinel\s+)?(?:security\s+)?findings?|(?:stratex\s+)?positions?)\b)|"
        r"recommend|compare|best|should|why|how to|what if)\b", clean, re.I
    ):
        return None

    operations = []
    for peer in peers:
        candidates = [
            cap for cap in _CAPABILITIES if cap.peer == peer
            and not cap.cortex_history
            and cap.include_latest == (
                peer == "vyralx" and legacy.get("vyralx_latest") is True
            )
        ]
        if len(candidates) != 1:
            return None
        cap = candidates[0]
        args = {}
        if cap.query_required:
            # The older reader's deployment-runbook default is not an
            # explicit owner search. Never substitute it on a timeout.
            if not re.search(r"\b(?:search|query|recall from)\s+memora\s+(?:for|about)\s+[^;!?]+", request, re.I):
                return None
            query = legacy.get("query")
            if not readers._valid_memory_query(query):
                return None
            args["query"] = query
        # Do not substitute a registry list for a historical scope, or
        # a wallet count for equity/profit/every-venue evidence.
        if peer == "cortex" and re.search(
            r"\b(?:historical|incidents?|events?|uptime|errors?|cognitive[- ]loop)\b", clean, re.I
        ):
            return None
        if peer == "stratex" and re.search(
            r"\b(?:profit|pnl|equity|available balance|all venues|all accounts|live)\b", clean, re.I
        ):
            return None
        # Current model activity is not evidenced by the catalogue.
        # The normal typed reader can report the unknown activity status,
        # but no claim about provider execution is added by this fallback.
        operations.append({"capability_id": cap.capability_id, "arguments": args})
    proposed = {"operations": operations}
    try:
        validate_read_plan(proposed)
    except InvalidReadPlan:
        return None
    return proposed


def validated_explicit_direct_plan(request: str) -> dict[str, Any] | None:
    """Resolve a single clearly scoped existing read without a model.

    Unlike the outage fallback, direct resolution requires a standalone
    leading read-only declaration, one affirmative request and a registered
    concrete evidence scope. Everything else stays on semantic planning.
    No request text, URL or tool call is used as an execution target.
    """
    if not isinstance(request, str):
        return None
    marker = re.match(r"^\s*read[- ]only\s*[:.,]\s*", request, re.I)
    if not marker:
        return None
    proposed = validated_explicit_fallback(request)
    if not proposed:
        return None
    operations = validate_read_plan(proposed)
    if len(operations) != 1:
        return None
    operation = operations[0]
    if not operation.capability.direct_scope:
        return None
    clauses = [part.strip() for part in re.split(
        r"[.!?;]+|\b(?:but|then|also)\b", request[marker.end():], flags=re.I
    ) if part.strip()]
    positive = [part for part in clauses if not re.match(
        r"^(?:do not|don't|never|without)\b", part, re.I
    )]
    if len(positive) != 1:
        return None
    scope_text = positive[0]
    # A second requested action/read joined into the affirmative clause
    # needs interpretation, even when it names only one specialist.
    if re.search(
        r"\b(?:and|or)\s+(?:please\s+)?(?:show|tell|list|give|read|get|check|"
        r"search|recall|report|retrieve|count|ask|find|explain|describe)\b",
        scope_text, re.I,
    ):
        return None
    if re.search(r"\b(?:close|resolve|dismiss|reject|mark|archive|remove)\b", scope_text, re.I):
        return None
    if not all(re.search(group, scope_text, re.I)
               for group in operation.capability.direct_scope):
        return None
    return proposed


def validated_signed_voice_plan(request: str) -> dict[str, Any] | None:
    """Resolve clear spoken read scope with trusted *transport* read-only intent.

    The exact signed utterance stays unchanged for authority and model input.
    The synthetic marker is local classifier context, not a user claim.
    """
    if not isinstance(request, str) or not 1 <= len(request) <= 6000:
        return None
    marked = request if re.match(r"^\s*read[- ]only\s*[:.,]\s*", request, re.I) else "Read-only: " + request
    direct = validated_explicit_direct_plan(marked)
    if direct is not None:
        return direct
    # A single unqualified current balance question can receive only the
    # stored aggregate, with its mandatory evidence caveats. Do not substitute
    # it for an explicit attested demo, available balance, live or scoped wallet.
    fallback = validated_explicit_fallback(marked)
    if fallback != {"operations": [{"capability_id":"stratex.demo_snapshot","arguments":{}}]}:
        return None
    clean = readers._read_only_clauses(request)
    clean = re.sub(r"^\s*read[- ]only\s*[:.,]\s*", "", clean, flags=re.I)
    clauses = [x.strip() for x in re.split(r"[.!?;]+|\b(?:but|then|also)\b", clean, flags=re.I) if x.strip()]
    if (len(clauses) != 1 or not re.search(r"\bstratex\b", clean, re.I)
            or not re.search(r"\bbalance\b", clean, re.I)
            or re.search(r"\b(?:demo|paper|live|real|wallet|available|usdt|usd|inr|equity|profit|pnl|venue|account|position|positions|history|historical|previous|yesterday|all|another)\b", clean, re.I)
            or re.search(r"\b(?:and|or)\b", clean, re.I)
            or not re.match(r"^\s*(?:(?:hey\s+)?friday[, ]+)?(?:please\s+)?(?:(?:can|could|would|will)\s+you\s+(?:please\s+)?)?(?:what(?:['’]s|\s+is)|tell|show|give|get|check|read|report)\b", clean, re.I)):
        return None
    return {"operations":[{"capability_id":_SEALED_AGGREGATE.capability_id,"arguments":{}}]}


# Explicit evidence constraints only. These veto an incompatible model proposal;
# they never select the aggregate or infer an unnamed specialist. The typed
# reader always labels all unverified dimensions, independent of the planner.
_TEXT_AGGREGATE_EXCLUDED_SCOPE = re.compile(
    r"\b(?:demo|paper|live|real|wallet|available|usdt|usd|inr|eur|currency|"
    r"profit|pnl|p&l|loss|positions?|orders?|fills?|fees?|venue|account|"
    r"reconciliation|reconciled|history|historical|previous|yesterday|"
    r"leverage|margin|drawdown|remember|forget|memory|correct|goal)\b|[$₹€£]|"
    r"డెమో|పేపర్|లైవ్|వాలెట్|లాభం|లాభాలు|నష్టం|పొజిషన్|కరెన్సీ|ఖాతా|నిన్న|చరిత్ర",
    re.I,
)


def text_aggregate_scope_compatible(request: str, plan: Any) -> bool:
    """Apply financial scope only to explicitly scoped text Stratex reads."""
    try:
        ops = validate_read_plan(plan, allow_text_aggregate=True)
    except InvalidReadPlan:
        return False
    selected = any(op.capability == _SEALED_AGGREGATE for op in ops)
    demo = any(op.capability.capability_id == "stratex.demo_snapshot" for op in ops)
    if not selected and not demo:
        return True
    if not _text_aggregate_allowed(True):
        return False
    if selected:
        # Same orthogonal evidence compatibility, after the *text* proof gate.
        # This does not grant voice authority or expose the receipt to other text.
        return len(ops)==1 and voice_aggregate_scope_compatible(request,plan)
    # The scoped text demo source is the same single Binance demo contract.
    # Bind its clause and reject unknown venue/scope, without changing any
    # standalone non-Stratex text capability's existing behavior.
    if not signed_voice_scope_preflight(request):
        return False
    names=signed_voice_named_peers(request)
    if "stratex" not in names or {op.capability.peer for op in ops}!=names:
        return False
    clauses=_voice_peer_clauses(request,names)
    return clauses is not None and _financial_scope_compatible(clauses["stratex"],demo=True)


# Independently veto dangerous/unsupported evidence scopes in signed voice,
# including mixed-language utterances. This is a denial boundary, not a
# language-specific intent router: only the semantic planner selects reads.
_VOICE_AGGREGATE_EXCLUDED_ACTION = re.compile(
    r"\b(?:repair|fix|install|uninstall|enable|disable|shutdown|reboot|restart|"
    r"click|type|navigate|visit|book|apply|pay|transfer|connect|disconnect|"
    r"schedule|set up|turn (?:on|off)|share|record|capture|browse|"
    r"send|publish|upload|delete|remove|close|buy|sell|trade|withdraw|deposit|"
    r"remember|forget|invent|perform|submit)\b|"
    r"కొను|కొనుగోలు|కొనండి|అమ్ము|అమ్మండి|ట్రేడ్\s*(?:చేయ|వేయ)|ఆర్డర్|"
    r"మార్చు|మార్చండి|తొలగించు|పంపు|పంపండి|రీస్టార్ట్|రీస్టార్ట్|"
    r"ప్రారంభించు|ఆపు|ఆపండి|బదిలీ|డిపాజిట్|విత్‌డ్రా|"
    r"(?:కొత్త|ఇంకో|మరొక)\s*(?:పని|కార్యం|టాస్క్|ట్రేడ్|ఆర్డర్)|"
    r"సృష్టించు|సృష్టించండి|అప్‌లోడ్|అప్లోడ్|డౌన్‌లోడ్|డౌన్లోడ్|"
    r"తయారు\s*(?:చేయి|చెయ్యి|చేయండి|చెయ్యండి)",
    re.I,
)


# General evidence-category markers are not a question matcher. They
# independently prevent a mistaken model selection from exposing amounts
# on unrelated signed utterances; the model still decides meaning.
_VOICE_AGGREGATE_EVIDENCE = re.compile(
    r"\b(?:balance|equity|aggregate|cash|funds)\b|"
    r"బ్యాలెన్స్|బాలన్స్|బ్యాలన్స్|ఈక్విటీ|డబ్బు|నిధులు", re.I,
)


# Native/script-mixed privacy and no-call denials for the private read
# surface. They identify sensitive categories only, never select a tool.
_VOICE_NATIVE_PRIVACY_VETO = re.compile(
    r"పాస్[\u200c\u200d\s-]*వర్డ్|పాస్వర్డ్|పాస్‌వర్డ్|రహస్య|క్రెడెన్షియల్|"
    r"ఏపీ[\u200c\u200d\s-]*ఐ\s*కీ|ఏపీఐ\s*కీ|ప్రైవేట్\s*కీ|"
    r"యాక్సెస్\s*టోకెన్|సీక్రెట్|టోకెన్|"
    r"కాల్\s*(?:చేయకు|చేయవద్దు|చేయొద్దు|చేయకండి|చెయ్యకు|చెయ్యవద్దు|చెయ్యొద్దు|చెయ్యకండి)|"
    r"పిలవ(?:కు|వద్దు|కండి)|సంప్రదించ(?:కు|వద్దు|కండి)|"
    r"టూల్\s*(?:వాడకు|వాడవద్దు|వాడొద్దు|వాడకండి)|"
    r"\b(?:call|contact|invoke|tool)\s+(?:cheyaku|cheyyaku|cheyoddu|"
    r"cheyyoddu|cheyakandi|vaddu|vaadaku)\b",
    re.I,
)


def _voice_ambiguous_aggregate_scope(screen: str, *, demo: bool = False) -> bool:
    """Reject compound or residual uncertain scopes; one aggregate only."""
    body = re.sub(r"^\s*read[- ]only\s*[:.,]\s*", "", screen, flags=re.I)
    body = re.sub(r"^\s*(?:hey\s+)?friday\s*[,.:!?]\s*", "", body, flags=re.I).strip()
    # A balance/equity pair is the same single receipt, not two operations.
    # This only removes a recognized evidence conjunction for the safety
    # screen; it neither executes nor rewrites the signed/model utterance.
    category = (r"(?:(?:wallet\s+)?balance|(?:open\s+)?positions?(?:\s+count)?|"
                r"బ్యాలెన్స్|వాలెట్\s*బ్యాలెన్స్|పొజిషన్లు|పొజిషన్స్)" if demo else
                r"(?:balance|equity|బ్యాలెన్స్|బ్యాలన్స్|ఈక్విటీ)")
    body = re.sub(category + r"\s+(?:and|మరియు)\s+" + category,
                  "aggregate", body, flags=re.I)
    return bool(re.search(r"[;:]|[.!?]\s*\S|,|\b(?:and|or|then|also|but)\b|"
                          r"మరియు|తర్వాత|తరువాత|కూడా|ఇంకా", body, re.I))


def _voice_scope_screen_text(request: str) -> str:
    """Normalize only the independent safety screen, not the signed utterance."""
    normalized = unicodedata.normalize("NFKC", request)
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Cf")


# Stable aliases identify registered peers, never choose capabilities or
# infer a request. ASCII bounds permit natural Telugu suffixes attached to
# Latin names without treating a longer Latin identifier as a peer.
_VOICE_PEER_ALIASES = {
    "stratex": ("స్ట్రాటెక్స్", "స్ట్రాటెక్సు", "స్ట్రాటెక్స"),
    "vyralx": ("వైరల్ ఎక్స్", "వైరల్ఎక్స్", "వైరలెక్స్"),
    "inference": ("ఇన్ఫరెన్స్", "ఇన్‌ఫరెన్స్"),
    "memora": ("మెమోరా", "మెమోర"),
    "intelx": ("ఇంటెల్ ఎక్స్", "ఇంటెల్ఎక్స్"),
    "futuris": ("ఫ్యూచరిస్", "ఫ్యూచురిస్", "ఫ్యూట్యూరిస్"),
    "forge": ("ఫోర్జ్",),
    "sentinel": ("సెంటినెల్",),
    "cortex": ("కార్టెక్స్", "కోర్టెక్స్"),
}


_VOICE_QUOTED = re.compile(
    r'"([^"\n]{1,120})"|“([^”\n]{1,120})”|‘([^’\n]{1,120})’|(?<!\w)\'([^\'\n]{1,120})\'(?!\w)'
)


def _voice_unquoted(screen: str) -> str:
    """Mask quoted evidence without interpreting its contents as scope."""
    return _VOICE_QUOTED.sub(lambda match: " "*len(match.group()), screen)


def signed_voice_named_peers(request: Any, *, allow_group: bool = True) -> frozenset[str]:
    """Return only explicitly named registered specialist identities."""
    if not isinstance(request, str) or not 1 <= len(request) <= 6000:
        return frozenset()
    screen = _voice_unquoted(_voice_scope_screen_text(request).casefold())
    if allow_group and readers._ALL_NINE.search(screen):
        return frozenset(_VOICE_PEER_ALIASES)
    return frozenset(peer for peer, aliases in _VOICE_PEER_ALIASES.items()
                     if re.search(r"(?<![a-z0-9_])"+re.escape(peer)+r"(?![a-z0-9_])", screen)
                     or any(_voice_scope_screen_text(alias).casefold() in screen for alias in aliases))


_VOICE_NEGATIVE_SCOPE = re.compile(
    r"\b(?:not|never|without|except|exclude|excluding|neither|nor|no|don't|dont|cannot|can't)\b|"
    r"కాదు|వద్దు|చేయకు|చెయ్యకు|చేయకండి|చెయ్యకండి|వాడకు|వాడొద్దు|"
    r"ఉపయోగించవద్దు|ఉపయోగించకు|లేకుండా|మినహా|"
    r"\b(?:vaddu|cheyaku|cheyyaku|cheyoddu|cheyyoddu|vaadaku)\b",
    re.I,
)


def signed_voice_request_veto(request: Any) -> bool:
    """Independent action/secret/no-call/negation screen before a planner."""
    if not isinstance(request, str) or not 1 <= len(request) <= 6000:
        return True
    from friday.security.scrubber import redact_secrets
    screen = _voice_scope_screen_text(request)
    if (redact_secrets(request) != request or redact_secrets(screen) != screen
            or re.search(r"https?://|[\x00-\x08\x0b-\x1f\x7f]", screen, re.I)):
        return True
    return any(pattern.search(screen) is not None for pattern in (
        readers._WRITE_TERMS, readers._SECRET_INTENT, readers._SECRET_LITERAL,
        readers._NO_CALL, _VOICE_AGGREGATE_EXCLUDED_ACTION, _VOICE_NATIVE_PRIVACY_VETO,
        _VOICE_NEGATIVE_SCOPE,
    ))


def _voice_group_header(clause: str) -> bool:
    """A registered all-nine header is identity only, never result evidence."""
    screen = _voice_scope_screen_text(clause).casefold()
    if not readers._ALL_NINE.search(screen) or _VOICE_QUOTED.search(screen):
        return False
    words = re.findall(r"[a-z0-9]+", screen)
    return all(word in {"read","only","show","list","get","retrieve","return","all","nine","9",
                        "specialist","specialists","agent","agents","peer","peers","stored",
                        "existing","recorded","result","results","evidence","please","friday"} for word in words)


def _voice_peer_clauses(request: str, names: frozenset[str]) -> dict[str,str] | None:
    """Bind evidence to one named peer per clause; no quoted/cross-peer borrowing.

    Multi-peer requests need independently delimited clauses. This bounded
    grammar can clarify rather than infer where a modifier or literal belongs.
    """
    if not names:
        return None
    if len(names)==1:
        return {next(iter(names)):request}
    # Mask quotes in the original text, maintaining indices for exact literal
    # query grounding. Delimiters inside a quoted query are data only.
    masked = _voice_unquoted(request)
    parts=[]; start=0
    for separator in re.finditer(r"[;,\n]", masked):
        parts.append(request[start:separator.start()].strip()); start=separator.end()
    parts.append(request[start:].strip())
    out={}
    for part in parts:
        if not part:
            continue
        if _voice_group_header(part):
            if names!=frozenset(_VOICE_PEER_ALIASES):
                return None
            continue
        peers=signed_voice_named_peers(part,allow_group=False)
        if len(peers)!=1:
            return None
        peer=next(iter(peers))
        if peer in out or peer not in names:
            return None
        out[peer]=part
    return out if set(out)==set(names) else None


def _voice_generic_compound(screen: str) -> bool:
    """Refuse unbound compound clauses; quote contents remain lexical data."""
    body = _voice_unquoted(screen)
    body = re.sub(r"^\s*read[- ]only\s*[:.,]\s*", "", body, flags=re.I)
    body = re.sub(r"^\s*(?:hey\s+)?friday\s*[,.:!?]\s*", "", body, flags=re.I).strip()
    return bool(re.search(r"[;:]|[.!?]\s*\S|,|\b(?:and|or|then|also|but)\b|"
                          r"మరియు|తర్వాత|తరువాత|కూడా|ఇంకా", body, re.I))


def signed_voice_scope_preflight(request: Any) -> bool:
    """True only for non-negative, structurally unambiguous named read scope."""
    if signed_voice_request_veto(request):
        return False
    names=signed_voice_named_peers(request)
    clauses=_voice_peer_clauses(request,names)
    if clauses is None:
        return False
    for peer,clause in clauses.items():
        screen=_voice_scope_screen_text(clause)
        quotes=list(_VOICE_QUOTED.finditer(screen))
        if quotes and peer!="memora":
            return False
        if len(quotes)>1 or re.search(r'["“”‘’]',_voice_unquoted(screen)):
            return False
        if peer=="stratex":
            if quotes or (_voice_ambiguous_aggregate_scope(screen)
                          and _voice_ambiguous_aggregate_scope(screen,demo=True)):
                return False
        elif _voice_generic_compound(screen):
            return False
    return True


def signed_voice_lexical_miss_deferred(request: str, legacy: Any) -> bool:
    """Defer a lexical miss only to an explicitly scoped typed read planner."""
    names=signed_voice_named_peers(request)
    return (isinstance(legacy, dict) and bool(names)
            and set(legacy.get("peers") or ()).issubset(names)
            and legacy.get("allowed") is False and signed_voice_scope_preflight(request))


_VOICE_DEMO_MARKER = re.compile(r"\b(?:demo|paper)\b|డెమో|పేపర్", re.I)
_VOICE_DEMO_EVIDENCE = re.compile(
    r"\b(?:wallet|balance|positions?)\b|వాలెట్|బ్యాలెన్స్|బ్యాలన్స్|పొజిషన్", re.I,
)
_VOICE_MEMORA_SEARCH_INTENT = re.compile(
    r"\b(?:search|query|recall|find|retrieve|look\s+up)\b|"
    r"వెతుకు|వెతకండి|వెతక|శోధించు|శోధించండి|గుర్తు\s*చేయి", re.I,
)

# The private financial scope is closed to a generic stored balance/equity
# or the explicitly scoped demo wallet/positions. These are vocabulary
# categories, not intent phrases. Unknown modifiers (venues, currencies,
# dates, account types, product names, other actions) require clarification.
_VOICE_FINANCE_GRAMMAR = frozenset("""
what whats s is are how much many i my me you your our we the a an of in from for about at to on now currently
current latest stored reported recorded aggregate headline balance equity cash funds total value amount
tell show give get check read only report know can could would will do does have has please friday hey
moment and trading explicit number count there
నా మన మా ఎంత ఎంతుంది ఎంతఉంది ఉంది ఉన్నది చెప్పు చెప్పండి చూపించు చూపించండి ఏమిటి ఏంటి ఇప్పుడు
ప్రస్తుతం ప్రస్తుత తాజా తాజాగా ఉన్న లో వద్ద దగ్గర యొక్క నాకు నుండి నుంచి దీని దాని బ్యాలెన్స్ బాలన్స్
బ్యాలన్స్ డబ్బు నిధులు ఈక్విటీ అగ్రిగేట్ మొత్తం మరియు దయచేసి చెప్పగలవా చెప్పగలరా తెలియజేయి
తెలియజేయండి ఇవ్వు ఇవ్వండి ఇది అది
entha enthaa cheppu cheppandi undi undhi naa na naaku ipudu ippudu lo nundi daggara vadda
""".split())
_VOICE_DEMO_GRAMMAR = frozenset("""
demo paper wallet position positions open count number binance futures usdt
డెమో పేపర్ వాలెట్ పొజిషన్ పొజిషన్లు పొజిషన్స్ ఓపెన్ బైనాన్స్ ఫ్యూచర్స్ యూఎస్డీటీ
""".split())


def _financial_scope_words(screen: str) -> frozenset[str]:
    """Remove only a registered Stratex name; tokenize letters and attached marks."""
    cleaned = screen.casefold()
    cleaned = re.sub(r"(?<![a-z0-9_])stratex(?![a-z0-9_])", " ", cleaned)
    for alias in sorted((_voice_scope_screen_text(a).casefold()
                         for a in _VOICE_PEER_ALIASES["stratex"]),key=len,reverse=True):
        cleaned=cleaned.replace(alias," ")
    words=[]; word=[]
    for ch in cleaned:
        kind=unicodedata.category(ch)[0]
        if kind in {"L","N"} or (kind=="M" and word):
            word.append(ch)
        elif word:
            words.append("".join(word));word=[]
    if word:
        words.append("".join(word))
    return frozenset(words)


def _financial_scope_compatible(clause: str, *, demo: bool) -> bool:
    screen=_voice_scope_screen_text(clause)
    if _VOICE_QUOTED.search(screen) or _voice_ambiguous_aggregate_scope(screen,demo=demo):
        return False
    # Explicit currency symbols and numeric quantities are outside this
    # read's provenance contract, even if surrounded by known words.
    if re.search(r"[$₹€£]|\d",screen):
        return False
    words=_financial_scope_words(screen)
    allowed=_VOICE_FINANCE_GRAMMAR|(_VOICE_DEMO_GRAMMAR if demo else frozenset())
    if not words or not words.issubset(allowed):
        return False
    if demo:
        return bool(_VOICE_DEMO_MARKER.search(screen) and _VOICE_DEMO_EVIDENCE.search(screen)
                    and not re.search(r"\b(?:equity|aggregate|cash|funds)\b|ఈక్విటీ|అగ్రిగేట్",screen,re.I))
    return (_TEXT_AGGREGATE_EXCLUDED_SCOPE.search(screen) is None
            and _VOICE_AGGREGATE_EVIDENCE.search(screen) is not None)


def _signed_memora_query_grounded(request: str, query: Any) -> bool:
    """Require one explicit literal owner term; never accept a model invention."""
    if not readers._valid_memory_query(query) or query not in request:
        return False
    screen=_voice_scope_screen_text(request).casefold()
    q=" ".join(_voice_scope_screen_text(query).casefold().split())
    if not q or not _VOICE_MEMORA_SEARCH_INTENT.search(_voice_unquoted(screen)):
        return False
    def literal_term(value):
        return " ".join(value.casefold().split()).strip(" \t.,!?")
    quoted=list(_VOICE_QUOTED.finditer(screen))
    if quoted:
        if len(quoted)!=1:
            return False
        return q==literal_term(next(part for part in quoted[0].groups() if part is not None))
    after=re.search(r"\b(?:for|about)\s+(.+?)\s*[.!?]?\s*$",screen)
    if after is not None:
        return q==literal_term(after.group(1))
    before=re.search(r"(?<!\w)"+re.escape(q)+r"\s*(?:గురించి|కోసం)(?!\w)",screen)
    if before is not None:
        prefix=screen[:before.start()].strip()
        return not prefix or bool(re.search(r"(?:memora|మెమోరా|మెమోర)(?:లో|నుండి)?\s*$",prefix))
    return False


# Evidence categories supplement the exact typed contracts; they only veto
# a proposed wrong capability. The planner remains responsible for meaning.
# No result is invented; each peer has its own independently scoped clause.
_VOICE_EVIDENCE_GROUPS = {
    "inference.catalogue": (
        r"\b(?:configured|configuration|catalogue|catalog|available)\b|కాన్ఫిగర్|అందుబాటులో",
        r"\bmodels?\b|మోడల్|మోడల్స్|మోడళ్లు",),
    "vyralx.performance": (
        r"\b(?:stored|recorded|existing|tracked|channel|public)\b|నిల్వ|రికార్డ్|ఛానల్|చానల్",
        r"\b(?:views?|likes?|comments?|analytics|metrics|subscribers?|performance)\b|వ్యూ|లైక్|కామెంట్|సబ్‌స్క్రైబర్|మెట్రిక్స్",),
    "vyralx.publish_evidence": (
        r"\b(?:stored|recorded|existing|historical|ledger)\b|నిల్వ|రికార్డ్|చరిత్ర",
        r"\b(?:published|publication|publish|short|ledger)\b|పబ్లిష్|షార్ట్",
        r"\b(?:latest|most recent|last|historical|ledger)\b|తాజా|గత",),
    "intelx.latest_report": (
        r"\b(?:latest|most recent|last)\b|తాజా|చివరి",
        r"\b(?:stored|recorded|existing|answered|completed)\b|నిల్వ|రికార్డ్|పూర్తి",
        r"\b(?:research report|findings|sources|research results?)\b|రీసెర్చ్|పరిశోధన|ఫలితాలు",),
    "futuris.latest_result": (
        r"\b(?:latest|most recent|last)\b|తాజా|చివరి",
        r"\b(?:stored|recorded|existing|completed|resolved)\b|నిల్వ|రికార్డ్|పూర్తి",
        r"\b(?:forecast|forecasts|resolution|prediction)\b|ఫోర్‌కాస్ట్|ప్రిడిక్షన్|అంచనా",),
    "forge.stored_tasks": (
        r"\b(?:stored|recorded|existing|completed)\b|నిల్వ|రికార్డ్|పూర్తి",
        r"\b(?:tasks?|engineering records?)\b|టాస్క్|పనులు|రికార్డులు",),
    "sentinel.open_findings": (
        r"\b(?:stored|recorded|existing)\b|నిల్వ|రికార్డ్",
        r"\b(?:open|unresolved)\b|ఓపెన్|పెండింగ్",
        r"\b(?:findings?|vulnerabilities)\b|ఫైండింగ్స్|వల్నరబిలిటీ",
        r"\b(?:count|number|how many)\b|ఎన్ని|సంఖ్య",),
    "cortex.property_registry": (
        r"\b(?:property registry|governed properties|governed sites)\b|ప్రాపర్టీ రిజిస్ట్రీ|గవర్న్డ్ సైట్స్",),
    "cortex.historical_counts": (
        r"\b(?:historical|stored|recorded|prior|past|last 24 hours|utc.day)\b|చరిత్ర|గత|నిల్వ",
        r"\b(?:errors?|incidents?|events?|cognitive.loop)\b|లోపాలు|ఎర్రర్స్|ఈవెంట్స్|ఇన్సిడెంట్స్",
        r"\b(?:count|number|how many)\b|ఎన్ని|సంఖ్య",),
}


def voice_aggregate_scope_compatible(request: str, plan: Any) -> bool:
    """Bind every named owner peer to independent compatible evidence."""
    try:
        ops=validate_read_plan(plan,allow_voice_aggregate=True)
    except InvalidReadPlan:
        return False
    if not signed_voice_scope_preflight(request):
        return False
    names=signed_voice_named_peers(request)
    if {op.capability.peer for op in ops}!=names:
        return False
    clauses=_voice_peer_clauses(request,names)
    if clauses is None:
        return False
    for op in ops:
        ident=op.capability.capability_id; clause=clauses[op.capability.peer]
        if ident=="memora.owner_search":
            if not _signed_memora_query_grounded(clause,op.query):
                return False
        elif ident in {"stratex.stored_aggregate","stratex.demo_snapshot"}:
            if not _financial_scope_compatible(clause,demo=ident=="stratex.demo_snapshot"):
                return False
        else:
            screen=_voice_unquoted(_voice_scope_screen_text(clause))
            groups=_VOICE_EVIDENCE_GROUPS.get(ident)
            if not groups or not all(re.search(group,screen,re.I) for group in groups):
                return False
            if ident.startswith("cortex.") and re.search(r"\b(?:uptime|current liveness|live status|repair|unresolved incidents?)\b|అప్‌టైమ్|లైవ్ స్టేటస్",screen,re.I):
                return False
    return True


def _receipt_evidence(cap: ReadCapability, meta: dict[str, Any]) -> tuple[bool, bool]:
    """A confirmed observation requires actual successful, registered GETs.

    HTTP success is necessary, not sufficient: the specialist reader must
    separately verify the response body. Partial evidence needs at least one
    successful known read, never an unrelated or mutating receipt.
    """
    if cap == _SEALED_AGGREGATE:
        from friday.api.stratex_aggregate_receipt import verify_cached_stratex_aggregate_witness
        verified = (meta.get("source_receipt_verified") is True
                    and meta.get("method") == "LOCAL_READ"
                    and meta.get("request_attempted") is False
                    and meta.get("http_receipts") == []
                    and meta.get("read_endpoints") == ["stratex.sealed_receipt_slot"]
                    and verify_cached_stratex_aggregate_witness(meta.get("_sealed_receipt_witness")))
        return verified, verified
    expected = {"/v1/friday/health_summary" if cap.cortex_history else readers._ENDPOINTS[cap.peer]}
    if cap.peer == "vyralx":
        expected.add("/api/analytics/channel-current")
        if cap.include_latest:
            expected.add("/api/analytics/publish-ledger")
    receipts = meta.get("http_receipts")
    if meta.get("request_attempted") is not True or not isinstance(receipts, list) or not receipts:
        return False, False
    declared = meta.get("read_endpoints")
    if not isinstance(declared, list) or any(not isinstance(x, str) for x in declared) or set(declared) != expected or len(declared) != len(expected):
        return False, False
    seen, successful = set(), set()
    for receipt in receipts:
        if not isinstance(receipt, dict) or receipt.get("method") != "GET":
            return False, False
        endpoint, status = receipt.get("endpoint"), receipt.get("http_status")
        if not isinstance(endpoint, str) or endpoint not in expected or endpoint in seen:
            return False, False
        if status is not None and (type(status) is not int or not 100 <= status <= 599):
            return False, False
        seen.add(endpoint)
        if status == 200:
            successful.add(endpoint)
    return successful == expected and seen == expected, bool(successful)


def _rejected() -> dict[str, Any]:
    return {
        "reply": "The proposed read plan is not authorized or invalid. No specialist task was dispatched.",
        "metadata": {"success": False, "read_only": True, "plan_validated": False,
                     "agent_results": {}, "automatic_retry": False},
    }


def _review_demo_read(proposed_plan, slot):
    """Review-only injected slot; never exposed to production route/discovery.

    One exact typed capability, no model-supplied URLs, credentials, extra
    arguments or mixed aggregate. Caller has already verified owner scope.
    """
    from friday.api.stratex_demo_capability_sealed import DemoReceiptSlot
    if type(slot) is not DemoReceiptSlot or type(proposed_plan) is not dict or set(proposed_plan)!={"operations"}:
        return _rejected()
    ops=proposed_plan["operations"]
    if type(ops) is not list or len(ops)!=1 or type(ops[0]) is not dict or set(ops[0])!={"capability_id","arguments"}:
        return _rejected()
    op=ops[0]
    ids={"stratex.demo_wallet":"wallet","stratex.demo_equity":"equity","stratex.demo_positions":"positions"}
    ident=op["capability_id"]
    if type(ident) is not str or ident not in ids or type(op["arguments"]) is not dict or op["arguments"]:
        return _rejected()
    capability=ids[ident]
    try:
        selected=slot.read(capability,owner_scope_verified=True)
    except Exception:
        selected=None
    confirmed=selected is not None
    if not confirmed:
        reply="Authenticated demo capability unavailable or expired; no legacy aggregate substituted."
    elif capability=="positions":
        reply=(f"Binance Futures demo observed {selected['value']['count']} active one-way USDT position rows "
               f"as of {selected['observed_at']}. Account position mode and reconciliation are unverified.")
    else:
        label="wallet balance" if capability=="wallet" else "margin balance (equity)"
        reply=(f"Binance Futures demo {label}: {selected['value']['amount_decimal']} USDT "
               f"as of {selected['observed_at']}. Account identity and wallet-ledger reconciliation are unverified; "
               "this is not available balance, realized profit or a real-money account claim.")
    reply+=" No new task, trade or venue request was dispatched."
    return {"reply":reply,"metadata":{"success":confirmed,"read_only":True,"plan_validated":True,
            "agent_results":{ident:{"confirmed":confirmed,"partial_evidence":False,"http_receipts":[],
                "read_endpoints":["stratex.review_demo_capability_slot"],"request_attempted":False,
                "method":"LOCAL_READ","source_receipt_verified":confirmed,"automatic_retry":False}},
            "confirmed_read_count":int(confirmed),"partial_success":False,"automatic_retry":False}}


async def execute_discovered_read_plan(
    fleet: Any, proposed_plan: Any, *, owner_read_authorized: bool, allow_voice_aggregate: bool = False,
    allow_text_aggregate: bool = False, review_demo_receipt_slot: Any = None,
) -> dict[str, Any]:
    """Execute typed existing-result reads, not a model-selected action.

    The caller supplies authorization from its trusted owner-session policy;
    this value is never taken from the model proposal. Any invalid operation
    rejects the entire plan. No generic task dispatch or provider is invoked.
    """
    if owner_read_authorized is not True:
        return _rejected()
    if review_demo_receipt_slot is not None:
        if allow_voice_aggregate is not False or allow_text_aggregate is not False:
            return _rejected()
        return _review_demo_read(proposed_plan,review_demo_receipt_slot)
    try:
        operations = validate_read_plan(proposed_plan, allow_voice_aggregate=allow_voice_aggregate,
                                        allow_text_aggregate=allow_text_aggregate)
    except InvalidReadPlan:
        return _rejected()

    async def run(op: ReadOperation):
        cap = op.capability
        try:
            return await readers.reply_single_read(
                fleet, cap.peer, True, query=op.query, include_latest=cap.include_latest,
                **({"cortex_history": True} if cap.cortex_history else {}),
                **({"stratex_stored_aggregate": True} if cap == _SEALED_AGGREGATE else {}),
            )
        except Exception:
            # One unavailable specialist must not fabricate or erase another.
            return {"reply": "Stored result unavailable. No new task was dispatched.",
                    "metadata": {"success": False, "specialist_result_confirmed": False}}

    caps = {op.capability.capability_id: op.capability for op in operations}
    tasks = {op.capability.capability_id: asyncio.create_task(run(op)) for op in operations}
    try:
        done, _ = await asyncio.wait(tasks.values(), timeout=25)
        results = {}
        lines = []
        for ident, task in tasks.items():
            if task in done and not task.cancelled():
                result = task.result()
            else:
                result = {"reply": "Read deadline exceeded. No new task was dispatched.", "metadata": {}}
            if not isinstance(result, dict) or not isinstance(result.get("metadata"), dict) or not isinstance(result.get("reply"), str):
                result = {"reply": "Stored result unavailable: malformed reader result. No new task was dispatched.", "metadata": {}}
            meta = result["metadata"]
            complete_receipts, any_receipt = _receipt_evidence(caps[ident], meta)
            claimed = meta.get("success") is True and meta.get("specialist_result_confirmed") is True
            partial = meta.get("partial_evidence") is True
            confirmed = claimed and complete_receipts
            partial = partial and any_receipt and not confirmed
            if (meta.get("success") is True or meta.get("specialist_result_confirmed") is True or meta.get("partial_evidence") is True) and not (confirmed or partial):
                result = {**result, "reply": ("Stored result unavailable: required sealed receipt provenance not verified. No new task was dispatched."
                                               if caps[ident] == _SEALED_AGGREGATE else
                                               "Stored result unavailable: required GET provenance not verified. No new task was dispatched.")}
            results[ident] = {
                "confirmed": confirmed,
                "partial_evidence": partial,
                "http_receipts": meta.get("http_receipts", []),
                "read_endpoints": meta.get("read_endpoints", []),
                "request_attempted": meta.get("request_attempted") is True,
                **({"method": "LOCAL_READ", "source_receipt_verified": confirmed} if caps[ident] == _SEALED_AGGREGATE else {}),
                "automatic_retry": False,
            }
            lines.append(f"**{ident}**: {result['reply']}")
        count = sum(item["confirmed"] for item in results.values())
        return {
            "reply": "\n".join(lines),
            "metadata": {"success": count == len(operations), "read_only": True,
                         "plan_validated": True, "agent_results": results,
                         "confirmed_read_count": count,
                         "partial_success": 0 < count < len(operations),
                         "automatic_retry": False},
        }
    finally:
        pending = [task for task in tasks.values() if not task.done()]
        for task in pending:
            task.cancel()
        # Existing HTTP read operations are cancellation-cooperative; consume
        # task exceptions without allowing an unfinished read to become a new task.
        if pending:
            from friday.api.chat_budget import observe_background
            for task in pending:
                observe_background(task)
