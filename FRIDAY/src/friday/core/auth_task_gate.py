"""Gate a local task on explicit synthetic authentication state.

This helper never reads or writes credentials. The caller supplies the state and
an action callback; the callback runs only for the explicit authorized state.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, MutableMapping


@dataclass(frozen=True)
class AuthTaskResult:
    status: str
    result: Any = None
    credentials_requested: bool = False
    action_ran: bool = False


def run_gated_task(
    auth_state: str,
    *,
    action_id: str,
    action: Callable[[], Any],
    completed: MutableMapping[str, Any],
) -> AuthTaskResult:
    """Run and memoize a local task only when auth is explicitly authorized.

    completed is a caller-owned disposable receipt map. Non-authorized,
    unknown, and failed states do not invoke the action or create a receipt.
    A completed action ID replays its original result without running again.
    """
    if not isinstance(action_id, str) or not action_id.strip():
        raise ValueError("action_id must be a non-empty string")
    if not callable(action):
        raise TypeError("action must be callable")
    if not isinstance(completed, MutableMapping):
        raise TypeError("completed must be a mutable mapping")

    if auth_state == "signed_out":
        return AuthTaskResult("sign_in_required", credentials_requested=False)
    if auth_state == "unavailable":
        return AuthTaskResult("service_unavailable", credentials_requested=False)
    if auth_state != "authorized":
        return AuthTaskResult("auth_state_unknown", credentials_requested=False)

    key = action_id.strip()
    if key in completed:
        return AuthTaskResult("already_completed", completed[key], action_ran=False)

    try:
        value = action()
    except Exception:
        return AuthTaskResult("task_failed", action_ran=True)
    completed[key] = value
    return AuthTaskResult("completed", value, action_ran=True)
