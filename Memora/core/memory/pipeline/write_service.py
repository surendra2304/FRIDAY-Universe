"""
Memory Write Service for Memora
Executes the deterministic 10-Step Memory Write Pipeline before persisting memory records.
"""
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone
import hashlib
import time
import logging

from storage.relational.models import (
    AccessGrant,
    MemoryRecord,
    MemoryType,
    LifecycleState,
    NamespaceType,
    MemoryScopeType,
    normalize_agent_name,
    scope_for_namespace_type,
)
from storage.relational.access_scope import (
    SERVICE_AGENT,
    grant_shared_access,
    may_mutate_record,
    share_record_with_all,
)
from storage.relational.session import storage_receipt
from storage.vector.qdrant_adapter import vector_adapter
from storage.vector.embedding import EmbeddingGenerator
from core.identity.service import IdentityService
from core.policy.engine import PolicyEngine, PolicyDecision
from core.metrics.collector import metrics_collector
from core.events.emitter import event_emitter
from core.memory.pipeline.secret_scanner import SecretScanner
from core.memory.pipeline.entity_extractor import EntityExtractor
from core.memory.pipeline.deduplication import (
    DeduplicationEngine,
    compute_dedupe_key,
    extract_subject,
    find_exact_duplicate,
)
from core.memory.pipeline.contradiction_detector import ContradictionDetector
from core.memory.service import PermissionDeniedError
from core.security.provenance import compute_memory_signature

logger = logging.getLogger(__name__)

class MemoryPipelineError(Exception):
    pass

class MemoryWriteResult:
    def __init__(
        self,
        record: MemoryRecord,
        step_outputs: Dict[str, Any],
        is_duplicate: bool = False,
        duplicate_of_id: Optional[str] = None
    ):
        self.record = record
        self.step_outputs = step_outputs
        self.is_duplicate = is_duplicate
        self.duplicate_of_id = duplicate_of_id

    def to_dict(self) -> Dict[str, Any]:
        storage = storage_receipt()
        scope = getattr(self.record, "scope", None)
        scope_value = scope.value if hasattr(scope, "value") else scope
        return {
            "id": self.record.id,
            "tenant_id": getattr(self.record, "tenant_id", "default"),
            "user_id": getattr(self.record, "user_id", "default_user"),
            "agent_id": getattr(self.record, "agent_id", "friday"),
            "workspace_id": getattr(self.record, "workspace_id", "default_workspace"),
            "device_id": getattr(self.record, "device_id", "default_device"),
            "task_id": getattr(self.record, "task_id", None),
            "idempotency_key": getattr(self.record, "idempotency_key", None),
            "namespace_id": self.record.namespace_id,
            "owner_id": self.record.owner_id,
            "owner_agent": getattr(self.record, "owner_agent", None),
            "scope": scope_value,
            "memory_type": self.record.memory_type.value,
            "content_text": self.record.content_text,
            "source": self.record.source,
            "provenance": self.record.provenance or {},
            "confidence": self.record.confidence,
            "importance": self.record.importance,
            "lifecycle_state": self.record.lifecycle_state.value,
            "created_at": self.record.created_at.isoformat() if self.record.created_at else None,
            "is_duplicate": self.is_duplicate,
            "duplicate_of_id": self.duplicate_of_id,
            "storage_backend": storage["backend"],
            "storage_durable": storage["durable"],
            "storage_durability": storage["durability"],
            "step_trace": self.step_outputs
        }

class MemoryWriteService:
    @staticmethod
    def _apply_record_shares(
        db: Session,
        record: MemoryRecord,
        actor,
        tenant_id: str,
        recipient_names: List[str],
        purpose: Optional[str] = None,
    ) -> None:
        """Apply explicit, owner-authorized sharing within the record's tenant."""
        if not recipient_names or record.scope == MemoryScopeType.UNIVERSAL:
            return

        if not may_mutate_record(record, actor.name):
            raise PermissionDeniedError(
                "Only the memory owner may share a record with other agents."
            )

        recipients = []
        for raw_name in recipient_names:
            target_name = normalize_agent_name(raw_name)
            if not target_name:
                raise MemoryPipelineError("shared_with entries must be non-empty agent names.")
            if target_name == "*":
                raise PermissionDeniedError(
                    "Wildcard recipients are not accepted. Use the canonical team-shared namespace or the authorized sharing workflow."
                )
            if target_name == normalize_agent_name(actor.name):
                raise MemoryPipelineError("A memory owner does not need to share a record with itself.")
            recipient = IdentityService.get_agent_by_name(
                db, target_name, tenant_id=tenant_id
            )
            if recipient is None:
                raise PermissionDeniedError(
                    f"Shared recipient '{target_name}' must be registered in tenant '{tenant_id}'."
                )
            recipients.append(recipient)

        decision = PolicyEngine.evaluate_access(
            db,
            actor=actor,
            namespace=record.namespace,
            action="share",
            purpose=purpose,
            memory_id=record.id,
            log_audit=False,
        )
        if not decision.allowed:
            PolicyEngine.log_audit_decision(
                db,
                decision,
                actor_id=actor.id,
                memory_id=record.id,
                tenant_id=tenant_id,
            )
            raise PermissionDeniedError(decision.reason)

        record.scope = MemoryScopeType.SHARED
        for recipient in recipients:
            existing_grant = db.query(AccessGrant).filter(
                AccessGrant.tenant_id == tenant_id,
                AccessGrant.agent_id == recipient.id,
                AccessGrant.namespace_id == record.namespace_id,
            ).first()
            if existing_grant is None:
                IdentityService.grant_access(
                    db,
                    agent_id=recipient.id,
                    namespace_id=record.namespace_id,
                    actions=["read", "query"],
                    purpose=purpose,
                    tenant_id=tenant_id,
                    commit=False,
                )
            else:
                if existing_grant.is_expired():
                    # A new, explicit owner share renews the expired grant but
                    # does not revive its former write capability.
                    existing_grant.actions = ["read", "query"]
                    existing_grant.expires_at = None
                else:
                    actions = list(existing_grant.actions or [])
                    for action in ("read", "query"):
                        if action not in actions:
                            actions.append(action)
                    existing_grant.actions = actions
                if purpose is not None:
                    existing_grant.purpose = purpose
                db.flush()

            grant_shared_access(
                db,
                record,
                recipient.name,
                granted_by=actor.name,
            )

        PolicyEngine.log_audit_decision(
            db,
            decision,
            actor_id=actor.id,
            memory_id=record.id,
            tenant_id=tenant_id,
        )
        event_emitter.publish(
            "memory.shared",
            {
                "memory_id": record.id,
                "shared_by": actor.name,
                "shared_with": [recipient.name for recipient in recipients],
                "namespace_path": record.namespace.path if record.namespace else "",
                "actions": ["read", "query"],
            },
            db=db,
        )

    @classmethod
    def execute_pipeline(
        cls,
        db: Session,
        content_text: str,
        caller_name: Optional[str] = None,
        actor_name: Optional[str] = None,
        tenant_id: Optional[str] = None,
        user_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
        device_id: Optional[str] = None,
        task_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
        target_namespace_path: Optional[str] = None,
        memory_type: Optional[MemoryType] = None,
        source: str = "api",
        source_type: Optional[str] = None,
        trust_level: Optional[str] = None,
        evidence_refs: Optional[List[str]] = None,
        provenance: Optional[Dict[str, Any]] = None,
        confidence: Optional[float] = None,
        importance: Optional[float] = None,
        purpose: Optional[str] = None,
        allow_duplicates: bool = False,
        scope: Optional[MemoryScopeType] = None,
        shared_with: Optional[List[str]] = None,
        valid_from: Optional[datetime] = None,
        valid_until: Optional[datetime] = None,
        expires_at: Optional[datetime] = None
    ) -> MemoryWriteResult:
        start_time = time.time()
        step_trace: Dict[str, Any] = {}
        vector_write_memory_id: Optional[str] = None
        vector_write_attempted = False
        write_transaction_committed = False
        resolved_actor_name = caller_name or actor_name or agent_id or "system"
        resolved_user_id = user_id or "default_user"
        resolved_workspace_id = workspace_id or "default_workspace"
        resolved_device_id = device_id or "default_device"

        try:
            # -------------------------------------------------------------
            # STEP 1: RECEIVE MEMORY EVENT
            # -------------------------------------------------------------
            if not isinstance(content_text, str) or not content_text.strip():
                raise MemoryPipelineError("Content text must be a non-empty string.")
            if len(content_text) > 100_000:
                raise MemoryPipelineError("Content text exceeds the 100000-character limit.")
            if idempotency_key is not None and (
                not isinstance(idempotency_key, str) or len(idempotency_key) > 128
            ):
                raise MemoryPipelineError("Idempotency key must be a string of at most 128 characters.")
            
            step_trace["step_1_receive_event"] = {
                "raw_length": len(content_text),
                "source": source,
                "target_namespace_path": target_namespace_path,
                "requested_type": memory_type.value if memory_type else None,
                "user_id": resolved_user_id,
                "agent_id": resolved_actor_name,
                "workspace_id": resolved_workspace_id,
                "task_id": task_id,
                "idempotency_key": idempotency_key
            }

            # -------------------------------------------------------------
            # STEP 2: AUTHENTICATE CALLER AND RESOLVE NAMESPACE (TENANT ISOLATED)
            # -------------------------------------------------------------
            actor = (
                IdentityService.get_agent_by_name(
                    db, resolved_actor_name, tenant_id=tenant_id
                )
                if tenant_id is not None
                else IdentityService.get_agent_by_name(db, resolved_actor_name)
            )
            resolved_tenant: str = str(tenant_id or (getattr(actor, "tenant_id", "default") if actor else "default"))
            if not actor:
                actor = IdentityService.register_agent(db, name=resolved_actor_name, role="worker", tenant_id=resolved_tenant)

            target_path = IdentityService.validate_namespace_path(
                target_namespace_path or f"memora://{actor.name}/private"
            )

            # ---------------------------------------------------------
            # CLAIM CHECK: never let a caller create a namespace that
            # belongs to somebody else.
            #
            # resolve_namespace creates a missing namespace owned by the
            # CALLER. Naming a foreign path therefore minted the row with the
            # attacker as owner, and the RULE_1 owner check at step 8 then
            # approved the attacker's own write. Verified live: forge stored
            # into memora://friday/private (201) and took ownership of it,
            # after which friday itself got 403 writing to its own private
            # space. Whoever wrote first won, and the real owner lost.
            #
            # The rule must not depend on the victim having registered yet.
            # The live capture shows why: forge wrote memora://friday/private
            # before friday had ever written anything, so the row was minted
            # owned by forge; when friday's agent row was created afterwards,
            # create_namespace adopted the row that already existed and friday
            # inherited a 403 on its own private space. A check based on
            # "is this root a registered agent" would have allowed it.
            #
            # memora://shared/projects/<id> is the documented shared-space idiom
            # (see SentinelAdapter.publish_approved_remediation) and is covered
            # by OPEN_NAMESPACE_ROOTS, so a publisher may still create it and
            # grant peers access.
            #
            # An existing namespace is left alone — step 8 evaluates the caller
            # against it properly, so a granted or shared space still works.
            # Only *creation* is gated here.
            # ---------------------------------------------------------
            if IdentityService.get_namespace_by_path(db, target_path, tenant_id=resolved_tenant) is None:
                owner_name = IdentityService.namespace_root(target_path)
                root_segment = target_path[len("memora://"):].split("/", 1)[0]
                in_own_scope = owner_name == actor.name
                bounded_scope = (actor.bounded_scope or "").rstrip("/")
                in_bounded_scope = bool(
                    bounded_scope
                    and (target_path == bounded_scope or target_path.startswith(f"{bounded_scope}/"))
                )
                # Universe and public namespaces are deployment-owned open
                # roots and may never be claimed by an ordinary writer. Preserve
                # the established first-write flow for the canonical
                # memora://team/shared collaboration namespace, while blocking
                # agents from staking arbitrary paths beneath the open team root.
                protected_open_root = (
                    root_segment in {"universe", "public"}
                    or (
                        root_segment == "team"
                        and target_path != "memora://team/shared"
                    )
                )
                if protected_open_root and actor.name != "memora":
                    raise PermissionDeniedError(
                        f"Only the Memora service identity may create a namespace under the protected open root '{root_segment}'."
                    )
                if owner_name is not None and not (in_own_scope or in_bounded_scope):
                    raise PermissionDeniedError(
                        f"Cannot create namespace '{target_path}': it belongs to "
                        f"agent '{owner_name}', and '{actor.name}' may only create "
                        f"namespaces under its own name. An existing namespace can "
                        f"still be written to if '{owner_name}' grants access."
                    )

            namespace = IdentityService.resolve_namespace(db, target_path, owner_agent_id=actor.id, tenant_id=resolved_tenant)
            step_trace["step_2_authenticate_and_resolve"] = {
                "tenant_id": resolved_tenant,
                "actor_id": actor.id,
                "actor_name": actor.name,
                "namespace_id": namespace.id,
                "namespace_path": namespace.path,
                "namespace_type": namespace.type.value
            }

            # -------------------------------------------------------------
            # STEP 3: CLASSIFY MEMORY TYPE AND SENSITIVITY (SECRET & POISON SCANNING)
            # -------------------------------------------------------------
            # 1. Secret Scanning
            SecretScanner.validate_content_safety(content_text)
            
            # 2. Poison / Prompt Injection Defenses
            from core.memory.pipeline.poison_detector import PoisonDetector
            PoisonDetector.validate_content_safety(content_text)

            resolved_type = memory_type or MemoryType.EPISODIC
            trusted_tier_types = {
                MemoryType.SEMANTIC,
                MemoryType.SYSTEM,
            }
            evidence_required_types = trusted_tier_types | {MemoryType.PROCEDURAL}
            trusted_writer = actor.name == "memora"
            canonical_source_type = source_type or (provenance or {}).get("source_type") or (
                "verified_fact" if trusted_writer and resolved_type in trusted_tier_types else "agent_generated"
            )
            requested_trust_level = trust_level or (provenance or {}).get("trust_level") or "candidate"
            # Trust labels are assertions, not proof. Only the separately keyed
            # service principal can attach a trusted label through this write path.
            canonical_trust_level = (
                str(requested_trust_level).lower()
                if trusted_writer else "candidate"
            )
            canonical_evidence_refs = evidence_refs or (provenance or {}).get("evidence_refs") or []

            # Trusted tiers have a separate authorization boundary. Agents must
            # first store observations as episodic/working/experience memories,
            # then an authorized actor promotes them with evidence. Merely sending
            # trust_level="verified" or a made-up evidence reference is not proof.
            norm_source = str(source).lower()
            norm_source_type = str(canonical_source_type).lower()
            norm_trust = str(canonical_trust_level).lower()

            untrusted_sources = {"ocr", "web_scrape", "web_text", "web", "tool_output", "tool", "model_output", "untrusted"}

            # Prompt Injection Quarantine for untrusted web facts (Safety Invariant 3)
            is_untrusted_web_source = (
                norm_source in untrusted_sources
                or norm_source_type in untrusted_sources
                or bool(caller_name and caller_name.lower() in {"intelx", "cortex"})
                or bool(actor_name and actor_name.lower() in {"intelx", "cortex"})
                or bool(actor and actor.name.lower() in {"intelx", "cortex"})
            )
            if is_untrusted_web_source and resolved_type == MemoryType.SYSTEM:
                raise PermissionDeniedError(
                    "Prompt Injection Quarantine: Untrusted external web facts cannot be stored as SYSTEM directives."
                )

            if resolved_type in evidence_required_types:
                if resolved_type in trusted_tier_types and not trusted_writer:
                    raise PermissionDeniedError(
                        f"Policy Violation: Direct {resolved_type.value.upper()} writes are restricted to the "
                        "authenticated memora service identity. Store observations as EPISODIC, WORKING, or "
                        "EXPERIENCE and use the evidence-checked promotion workflow."
                    )
                # Ordinary agents may submit PROCEDURAL candidates, but may not
                # elevate them to trusted status. The authenticated Memora service
                # may write a verified procedure only with explicit evidence.
                if resolved_type in trusted_tier_types or trusted_writer:
                    is_untrusted = (
                        norm_source in untrusted_sources
                        or norm_source_type in untrusted_sources
                        or norm_trust not in {"verified", "operator_confirmed"}
                        or not isinstance(canonical_evidence_refs, (list, tuple))
                        or not any(str(ref).strip() for ref in canonical_evidence_refs)
                    )
                    if is_untrusted:
                        raise PermissionDeniedError(
                            f"Policy Violation: Direct {resolved_type.value.upper()} writes require verified or "
                            "operator-confirmed trust and at least one evidence reference. Store unverified knowledge "
                            "as EPISODIC, WORKING, or EXPERIENCE, then use the evidence-checked promotion workflow."
                        )

            step_trace["step_3_classify_and_scan"] = {
                "memory_type": resolved_type.value,
                "sensitivity": "CONFIDENTIAL" if namespace.type == NamespaceType.AGENT_PRIVATE else "INTERNAL",
                "secrets_detected": False,
                "poison_detected": False,
                "is_tainted": is_untrusted_web_source
            }

            # -------------------------------------------------------------
            # STEP 4: NORMALIZE CONTENT INTO STRUCTURED FORMAT
            # -------------------------------------------------------------
            normalized_content = " ".join(content_text.strip().split())
            content_hash = hashlib.sha256(normalized_content.encode("utf-8")).hexdigest()
            # Exact-duplicate identity for this write (MEM-004 fix): the
            # hygiene pass's grouping rule — tenant + owner + content +
            # provenance subject. Computed once here; Step 6 looks it up and
            # Step 9 stores it under the uq_memory_dedupe_key unique index.
            dedupe_subject = extract_subject(provenance)
            dedupe_key = compute_dedupe_key(
                resolved_tenant,
                normalize_agent_name(actor.name),
                content_hash,
                dedupe_subject,
            )
            step_trace["step_4_normalize_content"] = {
                "char_count": len(normalized_content),
                "sha256": content_hash
            }

            # -------------------------------------------------------------
            # STEP 5: EXTRACT ENTITIES AND RELATIONSHIPS (DEEP EXTRACTION)
            # -------------------------------------------------------------
            extracted_meta = EntityExtractor.extract_entities_and_relationships(normalized_content)
            extracted_entities = extracted_meta.get("entities", []) if isinstance(extracted_meta, dict) else []
            step_trace["step_5_extract_entities"] = extracted_meta

            # Authorize before either deduplication branch can return an existing
            # row. The old ordering let a caller with write-only access (or an
            # unauthorized target namespace) learn the contents and ID of a
            # record through an early idempotency/duplicate return.
            policy_decision = PolicyEngine.evaluate_access(
                db,
                actor=actor,
                namespace=namespace,
                action="write",
                purpose=purpose,
                log_audit=False,
            )
            if not policy_decision.allowed:
                PolicyEngine.log_audit_decision(
                    db,
                    policy_decision,
                    actor_id=actor.id,
                    tenant_id=resolved_tenant,
                )
                db.commit()
                raise PermissionDeniedError(policy_decision.reason)

            # -------------------------------------------------------------
            # SCOPE TIER (PRIVATE / SHARED / UNIVERSAL)
            # -------------------------------------------------------------
            # The namespace says where the row lives; the scope says who may
            # read it. Default to the namespace's historical semantics, and
            # only let the Memora service identity author UNIVERSAL rows.
            resolved_scope = (
                MemoryScopeType(scope)
                if scope is not None
                else scope_for_namespace_type(namespace.type)
            )
            if resolved_scope == MemoryScopeType.UNIVERSAL and actor.name != SERVICE_AGENT:
                PolicyEngine.log_audit_decision(
                    db,
                    PolicyDecision(
                        allowed=False,
                        reason="UNIVERSAL memories may only be authored by the Memora service identity.",
                        rule_matched="MEMORY_SCOPE_UNIVERSAL_AUTHORING_DENIED",
                        dimensions={"actor": actor.name, "scope": resolved_scope.value},
                    ),
                    actor_id=actor.id,
                    tenant_id=resolved_tenant,
                )
                db.commit()
                raise PermissionDeniedError(
                    "Only the Memora service identity may author UNIVERSAL memories."
                )

            share_targets: List[str] = []
            for raw_name in (shared_with or []):
                target_name = normalize_agent_name(raw_name)
                if not target_name:
                    raise MemoryPipelineError("shared_with entries must be non-empty agent names.")
                if target_name == "*":
                    raise PermissionDeniedError(
                        "Wildcard recipients are not accepted. Use the canonical team-shared namespace or the authorized sharing workflow."
                    )
                if target_name == normalize_agent_name(actor.name):
                    raise MemoryPipelineError("A memory owner does not need to share a record with itself.")
                if target_name not in share_targets:
                    share_targets.append(target_name)
            if share_targets and resolved_scope == MemoryScopeType.UNIVERSAL:
                # Already readable by everyone in the tenant.
                share_targets = []
            elif share_targets and resolved_scope == MemoryScopeType.PRIVATE:
                resolved_scope = MemoryScopeType.SHARED

            def _require_duplicate_read_access(existing_record: MemoryRecord) -> PolicyDecision:
                read_decision = PolicyEngine.evaluate_access(
                    db,
                    actor=actor,
                    namespace=existing_record.namespace,
                    action="read",
                    purpose=purpose,
                    memory_id=existing_record.id,
                    log_audit=False,
                )
                PolicyEngine.log_audit_decision(
                    db,
                    read_decision,
                    actor_id=actor.id,
                    memory_id=existing_record.id,
                    tenant_id=resolved_tenant,
                )
                if not read_decision.allowed:
                    db.commit()
                    raise PermissionDeniedError(read_decision.reason)
                return read_decision

            # -------------------------------------------------------------
            # STEP 6: DETECT DUPLICATES OR CONTRADICTIONS (WITH IDEMPOTENCY)
            # -------------------------------------------------------------
            # Check Idempotency Key first. Scoped to the writing agent: a key is
            # the caller's own retry token, not a fabric-wide identifier. Keying
            # only on tenant let one agent's key swallow another agent's write and
            # return the first agent's record, content included.
            if idempotency_key:
                existing_idemp = db.query(MemoryRecord).filter(
                    MemoryRecord.tenant_id == resolved_tenant,
                    MemoryRecord.agent_id == actor.name,
                    MemoryRecord.idempotency_key == idempotency_key
                ).first()
                if existing_idemp:
                    read_decision = _require_duplicate_read_access(existing_idemp)
                    if share_targets:
                        cls._apply_record_shares(
                            db, existing_idemp, actor, resolved_tenant, share_targets, purpose
                        )
                    PolicyEngine.log_audit_decision(
                        db,
                        policy_decision,
                        actor_id=actor.id,
                        tenant_id=resolved_tenant,
                    )
                    step_trace["step_6_deduplication"] = {
                        "is_duplicate": True,
                        "duplicate_of_id": existing_idemp.id,
                        "idempotent_hit": True
                    }
                    step_trace["step_8_apply_policy"] = policy_decision.to_dict()
                    step_trace["duplicate_read_policy"] = read_decision.to_dict()
                    db.commit()
                    db.refresh(existing_idemp)
                    metrics_collector.record_write(
                        success=True,
                        is_contradiction=False,
                        latency_ms=(time.time() - start_time) * 1000,
                        is_duplicate=True,
                    )
                    return MemoryWriteResult(
                        record=existing_idemp,
                        step_outputs=step_trace,
                        is_duplicate=True,
                        duplicate_of_id=existing_idemp.id
                    )

            dedup_result = DeduplicationEngine.check_duplicates_and_contradictions(
                db,
                namespace_id=namespace.id,
                content_text=normalized_content,
                tenant_id=resolved_tenant,
            )
            step_trace["step_6_deduplication"] = {
                "is_duplicate": dedup_result.is_duplicate,
                "duplicate_of_id": dedup_result.duplicate_of_id,
                "similarity_score": dedup_result.similarity_score,
                "is_contradiction": dedup_result.is_contradiction,
                "contradiction_of_id": dedup_result.contradiction_of_id,
                "contradiction_score": dedup_result.contradiction_score,
                "contradiction_kind": dedup_result.contradiction_kind,
                "contradiction_reason": dedup_result.contradiction_reason,
            }

            # Tenant-scoped EXACT-duplicate check (MEM-004 fix). The engine
            # above only scans the target namespace, so the same fact written
            # to a different namespace — /v1/task's memora://<actor>/general
            # vs /v1/memories' memora://<actor>/private — never met its twin.
            # Production accumulated byte-identical copies that differed only
            # in per-write provenance volatiles (task_id, trace_id, hmac).
            # An exact match on (tenant, owner, content hash, subject) is
            # the same fact wherever it lives: return the canonical record.
            #
            # allow_duplicates remains the caller's explicit OCCURRENCE
            # semantics and exempts this check: the skill learner's outcome
            # records and the user model's corrections are events, where the
            # Nth identical write is new evidence, not a copy. Occurrence
            # writes also stay unkeyed at Step 9, so the unique index never
            # constrains them. What made production duplicate was never the
            # flag's existence — it was /v1/task setting it blanketly for
            # fact stores; that opt-out is removed at the router.
            exact_existing = (
                find_exact_duplicate(
                    db,
                    tenant_id=resolved_tenant,
                    owner_agent=normalize_agent_name(actor.name),
                    content_hash=content_hash,
                    subject=dedupe_subject,
                )
                if not allow_duplicates
                else None
            )
            if exact_existing is not None:
                read_decision = _require_duplicate_read_access(exact_existing)
                if share_targets:
                    cls._apply_record_shares(
                        db, exact_existing, actor, resolved_tenant, share_targets, purpose
                    )
                PolicyEngine.log_audit_decision(
                    db,
                    policy_decision,
                    actor_id=actor.id,
                    tenant_id=resolved_tenant,
                )
                step_trace["step_6_deduplication"] = {
                    **step_trace["step_6_deduplication"],
                    "is_duplicate": True,
                    "duplicate_of_id": exact_existing.id,
                    "exact_content_hit": True,
                }
                step_trace["step_8_apply_policy"] = policy_decision.to_dict()
                step_trace["duplicate_read_policy"] = read_decision.to_dict()
                db.commit()
                db.refresh(exact_existing)
                metrics_collector.record_write(
                    success=True,
                    is_contradiction=False,
                    latency_ms=(time.time() - start_time) * 1000,
                    is_duplicate=True,
                )
                return MemoryWriteResult(
                    record=exact_existing,
                    step_outputs=step_trace,
                    is_duplicate=True,
                    duplicate_of_id=exact_existing.id
                )

            if dedup_result.is_duplicate and not allow_duplicates and dedup_result.duplicate_of_id:
                existing = db.query(MemoryRecord).filter(
                    MemoryRecord.id == dedup_result.duplicate_of_id,
                    MemoryRecord.tenant_id == resolved_tenant,
                ).first()
                if existing:
                    read_decision = _require_duplicate_read_access(existing)
                    if share_targets:
                        cls._apply_record_shares(
                            db, existing, actor, resolved_tenant, share_targets, purpose
                        )
                    PolicyEngine.log_audit_decision(
                        db,
                        policy_decision,
                        actor_id=actor.id,
                        tenant_id=resolved_tenant,
                    )
                    step_trace["step_8_apply_policy"] = policy_decision.to_dict()
                    step_trace["duplicate_read_policy"] = read_decision.to_dict()
                    db.commit()
                    db.refresh(existing)
                    metrics_collector.record_write(
                        success=True,
                        is_contradiction=False,
                        latency_ms=(time.time() - start_time) * 1000,
                        is_duplicate=True,
                    )
                    return MemoryWriteResult(
                        record=existing,
                        step_outputs=step_trace,
                        is_duplicate=True,
                        duplicate_of_id=existing.id
                    )

            # -------------------------------------------------------------
            # STEP 7: ASSIGN CONFIDENCE, IMPORTANCE, AND RETENTION METADATA
            # -------------------------------------------------------------
            computed_confidence = confidence if confidence is not None else 1.0
            computed_importance = importance if importance is not None else (0.8 if extracted_meta.get("triples") else 0.5)
            retention_tier = "HOT" if computed_importance >= 0.75 else "STANDARD"

            step_trace["step_7_assign_metadata"] = {
                "confidence": computed_confidence,
                "importance": computed_importance,
                "retention_tier": retention_tier
            }

            # -------------------------------------------------------------
            # STEP 8: APPLY ACCESS AND SHARING POLICY
            # -------------------------------------------------------------
            # The decision was preflighted before deduplication to prevent early
            # returns from bypassing authorization. Persist the same policy
            # approval here, once all validation and deduplication have passed.
            PolicyEngine.log_audit_decision(
                db,
                policy_decision,
                actor_id=actor.id,
                tenant_id=resolved_tenant,
            )
            step_trace["step_8_apply_policy"] = policy_decision.to_dict()

            # -------------------------------------------------------------
            # STEP 9: PERSIST TO DATABASE, VECTOR INDEX & KNOWLEDGE GRAPH
            # -------------------------------------------------------------
            # Structured 8-field provenance (Requirement 4). Values are
            # canonicalized before deduplication so policy rejects unverified
            # semantic content before any early-return path.

            # Caller-supplied provenance goes in FIRST so the canonical fields
            # below always win. Spreading it last let any caller overwrite
            # trust_level, created_by, source and confidence, so a worker agent
            # could store a memory asserting trust_level="verified" and
            # created_by="<some other agent>" — verified with forge writing
            # trust_level=verified / created_by=friday / source=human_executive.
            # Extra caller keys that do not collide are still preserved.
            combined_provenance = {
                **(provenance or {}),
                "source": source,
                "source_type": canonical_source_type,
                "trust_level": canonical_trust_level,
                "evidence_refs": canonical_evidence_refs,
                "created_by": resolved_actor_name,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "expires_at": expires_at.isoformat() if expires_at else None,
                "confidence": computed_confidence,
                "content_sha256": content_hash,
                "extracted_entities": extracted_meta,
                "retention_tier": retention_tier,
                "pipeline_version": "2.0.0"
            }
            if is_untrusted_web_source:
                combined_provenance["is_tainted"] = True
                combined_provenance["taint"] = "untrusted_web_fact"
                combined_provenance["quarantine"] = True

            # A contradiction is a review signal, not a verdict. Keep both
            # memories intact until an authorized resolution workflow evaluates
            # provenance and evidence; never silently supersede a candidate.
            if dedup_result.is_contradiction:
                combined_provenance["contradiction_candidate"] = {
                    "status": "needs_review",
                    "conflicts_with_memory_id": dedup_result.contradiction_of_id,
                    "score": dedup_result.contradiction_score,
                    "kind": dedup_result.contradiction_kind,
                    "reason": dedup_result.contradiction_reason,
                    "detector_version": ContradictionDetector.VERSION,
                    "review_required": True,
                }

            record = MemoryRecord(
                tenant_id=resolved_tenant,
                user_id=resolved_user_id,
                agent_id=actor.name if actor else resolved_actor_name,
                workspace_id=resolved_workspace_id,
                device_id=resolved_device_id,
                task_id=task_id,
                idempotency_key=idempotency_key,
                namespace_id=namespace.id,
                owner_id=actor.id,
                scope=resolved_scope,
                owner_agent=normalize_agent_name(actor.name),
                memory_type=resolved_type,
                content_text=normalized_content,
                content_hash=content_hash,
                # Occurrence writes (allow_duplicates) carry no key: the
                # unique index must never turn an evidence event into a
                # constraint violation. Fact writes are keyed and arbitrated.
                dedupe_key=None if allow_duplicates else dedupe_key,
                entities=extracted_entities,
                source=source,
                provenance=combined_provenance,
                confidence=computed_confidence,
                importance=computed_importance,
                lifecycle_state=LifecycleState.ACTIVE,
                valid_from=valid_from,
                valid_until=valid_until,
                expires_at=expires_at
            )
            db.add(record)
            try:
                db.flush()
                if resolved_scope == MemoryScopeType.SHARED:
                    if share_targets:
                        cls._apply_record_shares(
                            db, record, actor, resolved_tenant, share_targets, purpose
                        )
                    elif scope_for_namespace_type(namespace.type) == MemoryScopeType.SHARED:
                        # A `team-shared` namespace keeps its historical meaning:
                        # readable by the whole team, still gated by namespace
                        # policy/grants. Encode that as the `*` membership row.
                        share_record_with_all(db, record, granted_by=actor.name)
                # Safety Invariant 2: Cryptographic Provenance (HMAC-SHA256 signature)
                sig = compute_memory_signature(
                    record_or_dict={
                        "id": record.id,
                        "tenant_id": resolved_tenant,
                        "owner_id": actor.id,
                        "content_hash": content_hash,
                        "memory_type": resolved_type.value,
                    }
                )
                record.provenance = {
                    **record.provenance,
                    "hmac_signature": sig,
                    "signature_version": "v1",
                }
            except IntegrityError:
                # The unique indexes are the final arbiters when two identical
                # requests race past the pre-insert lookups: the idempotency
                # index for keyed retries, the dedupe index (MEM-004 fix) for
                # exact-content re-writes. Roll back the failed transaction,
                # then adopt the winner if it is now visible; unrelated
                # integrity errors still propagate.
                db.rollback()
                winner = None
                recovered_via = None
                if idempotency_key:
                    winner = db.query(MemoryRecord).filter(
                        MemoryRecord.tenant_id == resolved_tenant,
                        MemoryRecord.agent_id == actor.name,
                        MemoryRecord.idempotency_key == idempotency_key,
                    ).first()
                    if winner is not None:
                        recovered_via = "idempotency_key"
                if winner is None and not allow_duplicates:
                    # Occurrence writes carry no dedupe key, so a collision
                    # can never be theirs to adopt.
                    winner = find_exact_duplicate(
                        db,
                        tenant_id=resolved_tenant,
                        owner_agent=normalize_agent_name(actor.name),
                        content_hash=content_hash,
                        subject=dedupe_subject,
                    )
                    if winner is not None:
                        recovered_via = "dedupe_key"
                if winner is None:
                    raise
                read_decision = _require_duplicate_read_access(winner)
                if share_targets:
                    cls._apply_record_shares(
                        db, winner, actor, resolved_tenant, share_targets, purpose
                    )
                PolicyEngine.log_audit_decision(
                    db,
                    policy_decision,
                    actor_id=actor.id,
                    tenant_id=resolved_tenant,
                )
                step_trace["step_6_deduplication"] = {
                    "is_duplicate": True,
                    "duplicate_of_id": winner.id,
                    "idempotent_hit": recovered_via == "idempotency_key",
                    "recovered_via": recovered_via,
                    "concurrent_conflict_recovered": True,
                }
                step_trace["step_8_apply_policy"] = policy_decision.to_dict()
                step_trace["duplicate_read_policy"] = read_decision.to_dict()
                db.commit()
                db.refresh(winner)
                metrics_collector.record_write(
                    success=True,
                    is_contradiction=False,
                    latency_ms=(time.time() - start_time) * 1000,
                    is_duplicate=True,
                )
                return MemoryWriteResult(
                    record=winner,
                    step_outputs=step_trace,
                    is_duplicate=True,
                    duplicate_of_id=winner.id,
                )

            # Knowledge Graph Entity Resolution & Auto-Linking
            graph_links = []
            graph_link_error = None
            try:
                from core.memory.graph_service import GraphService
                linked_edges = GraphService.auto_link_entity_memories(db, record, extracted_meta)
                graph_links = [
                    {"target_id": edge.target_memory_id, "type": edge.relationship_type, "weight": edge.weight}
                    for edge in linked_edges if edge
                ]
            except Exception as e:
                # Fail-soft (a graph failure must not fail the write), but
                # never silent: a skipped auto-link leaves the record with no
                # companion edges, which is indistinguishable from "nothing
                # to link" unless the failure is logged at WARNING and
                # recorded in the step trace. TASK-MEM-011: the previous
                # debug-only swallow is what made a healthy write path look
                # broken during the MEM-002 graph-companion investigation.
                graph_link_error = f"{type(e).__name__}: {e}"
                logger.warning(
                    "Graph auto-linking failed for memory %s: %s",
                    record.id, graph_link_error,
                )

            # Graceful Vector Upsert with tenant isolation
            vector_indexed = False
            try:
                dense_embedding = EmbeddingGenerator.generate_embedding(normalized_content)
                vector_write_memory_id = record.id
                vector_write_attempted = True
                from storage.vector.oracle_vector_adapter import oracle_vector_adapter
                vec_payload = {
                    "namespace_path": namespace.path,
                    "memory_type": resolved_type.value,
                    "owner": actor.name,
                    "user_id": resolved_user_id,
                    "agent_id": actor.name if actor else resolved_actor_name,
                    "workspace_id": resolved_workspace_id,
                    "task_id": task_id,
                    "trust_level": canonical_trust_level
                }
                if oracle_vector_adapter.is_oracle_backend():
                    vector_indexed = oracle_vector_adapter.upsert_embedding(
                        memory_id=record.id,
                        vector=dense_embedding,
                        tenant_id=resolved_tenant,
                        payload=vec_payload,
                        db=db,
                    )
                else:
                    vector_indexed = vector_adapter.upsert_embedding(
                        memory_id=record.id,
                        vector=dense_embedding,
                        tenant_id=resolved_tenant,
                        payload=vec_payload,
                    )
            except Exception:
                vector_indexed = False

            storage = storage_receipt()
            step_trace["step_9_persistence"] = {
                "memory_id": record.id,
                "tenant_id": resolved_tenant,
                "db_persisted": True,
                "storage_backend": storage["backend"],
                "storage_durable": storage["durable"],
                "storage_durability": storage["durability"],
                "vector_indexed": vector_indexed,
                "graph_links_created": len(graph_links),
                "graph_links": graph_links,
                "graph_link_error": graph_link_error
            }

            # -------------------------------------------------------------
            # STEP 10: EMIT EVENT AND LOG AUDIT TRAIL (ONE ATOMIC COMMIT)
            # -------------------------------------------------------------
            event_payload = {
                "event": "memory.created",
                "memory_id": record.id,
                "tenant_id": resolved_tenant,
                "owner": actor.name,
                "namespace": namespace.path,
                "type": record.memory_type.value,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }

            event_emitter.publish("memory.created", event_payload, db=db)

            audit_entry = PolicyEngine.log_audit_decision(
                db,
                PolicyDecision(
                    allowed=True,
                    reason="Memory written via 10-step pipeline.",
                    rule_matched="MEMORY_PIPELINE_WRITE",
                    dimensions={"event": event_payload}
                ),
                actor_id=actor.id,
                memory_id=record.id,
                tenant_id=resolved_tenant
            )

            # Atomic commit of record, relationships, and audit trail
            db.commit()
            write_transaction_committed = True
            db.refresh(record)


            step_trace["step_10_emit_event_and_audit"] = {
                "event_emitted": "memory.created",
                "audit_logged": True,
                "audit_id": audit_entry.id
            }
            step_trace["step_10_emit_and_audit"] = step_trace["step_10_emit_event_and_audit"]

            metrics_collector.record_write(
                success=True,
                is_contradiction=dedup_result.is_contradiction,
                latency_ms=(time.time() - start_time) * 1000,
                is_duplicate=dedup_result.is_duplicate,
            )

            return MemoryWriteResult(
                record=record,
                step_outputs=step_trace,
                is_duplicate=False
            )

        except Exception:
            # Do not leave partially flushed records or graph edges in a reused
            # caller session. Deliberately committed policy denials and identity
            # bootstrap work remain durable; this rolls back only the current open
            # transaction after any unexpected pipeline failure.
            try:
                db.rollback()
            except Exception:
                logger.exception("Failed to roll back memory write transaction")
            if (
                vector_write_attempted
                and vector_write_memory_id
                and not write_transaction_committed
            ):
                try:
                    # Compensate against the same store the upsert wrote to
                    # (TASK-REL-013): on the Oracle backend the vector lives
                    # in the native vector table, so a Qdrant delete would
                    # report failure for a row it never held (or, worse,
                    # report success while the real row survives).
                    from storage.vector.oracle_vector_adapter import oracle_vector_adapter
                    if oracle_vector_adapter.is_oracle_backend():
                        deleted = oracle_vector_adapter.delete_embedding(
                            vector_write_memory_id,
                            tenant_id=resolved_tenant,
                        )
                    else:
                        deleted = vector_adapter.delete_embedding(
                            vector_write_memory_id,
                            tenant_id=resolved_tenant,
                        )
                    if not deleted:
                        logger.error(
                            "Could not compensate vector upsert for rolled-back memory '%s' (tenant '%s').",
                            vector_write_memory_id,
                            resolved_tenant,
                        )
                except Exception:
                    logger.exception(
                        "Failed to compensate vector upsert for rolled-back memory '%s'.",
                        vector_write_memory_id,
                    )
            metrics_collector.record_write(success=False, is_contradiction=False, latency_ms=(time.time() - start_time) * 1000)
            raise
