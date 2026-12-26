"""Tenant-scoped Cortex CRM follow-up recording through FRIDAY.

The tool records a local CRM follow-up note and reads it back. It never sends a
message; Cortex persists delivery_status=not_sent.
"""
from __future__ import annotations

import asyncio
from typing import Any

from friday.core.types import SafetyLevel, ToolResult
from friday.tools.base import BaseTool


class CortexLeadFollowUpTool(BaseTool):
    name = "cortex_lead_follow_up"
    description = (
        "Record a tenant-scoped CRM follow-up note for one unambiguous Cortex "
        "lead and read it back. This does not email, call, text or contact the lead."
    )
    safety_level = SafetyLevel.SENSITIVE
    timeout = 30.0
    parameters = {
        "type": "object",
        "properties": {
            "lead_name": {"type": "string"},
            "note": {"type": "string"},
            "request_id": {
                "type": "string",
                "description": "Stable idempotency identifier for this follow-up request.",
            },
        },
        "required": ["lead_name", "note", "request_id"],
    }

    def __init__(self, fleet_client: Any | None = None) -> None:
        super().__init__()
        self._fleet_client = fleet_client

    def _client(self) -> Any:
        if self._fleet_client is not None:
            return self._fleet_client
        from friday.ecosystem.fleet_client import get_shared_fleet_client

        return get_shared_fleet_client()

    def execute(
        self,
        lead_name: str = "",
        note: str = "",
        request_id: str = "",
        **kwargs: Any,
    ) -> ToolResult:
        lead_name = " ".join(str(lead_name or "").split())
        note = str(note or "").strip()
        request_id = str(request_id or "").strip()
        if not lead_name or not note or not request_id:
            return ToolResult(
                name=self.name,
                content="lead_name, note and request_id are required; nothing was changed.",
                is_error=True,
                safety_level=self.safety_level,
                metadata={"status": "input_missing", "created": False},
            )
        try:
            result = asyncio.run(
                self._client().request_cortex_lead_follow_up(
                    lead_name, note, request_id
                )
            )
        except Exception as exc:
            return ToolResult(
                name=self.name,
                content=f"Cortex follow-up failed ({type(exc).__name__}: {exc}); no outcome is claimed.",
                is_error=True,
                safety_level=self.safety_level,
                metadata={"status": "failed", "created": False},
            )
        result = result if isinstance(result, dict) else {}
        metadata = dict(result.get("metadata") or {})
        metadata["message_sent"] = False
        success = result.get("success") is True
        return ToolResult(
            name=self.name,
            content=str(result.get("reply") or "Cortex returned no readable follow-up result."),
            is_error=not success,
            safety_level=self.safety_level,
            metadata=metadata,
        )


__all__ = ["CortexLeadFollowUpTool"]
