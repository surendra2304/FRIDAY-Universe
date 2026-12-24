from __future__ import annotations

import copy
import logging
import ipaddress
import re
from urllib.parse import urlsplit
from dataclasses import dataclass, field
from datetime import datetime, timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
from typing import Any

logger = logging.getLogger("cortex-web-property")

_HOST_LABEL_RE = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
_IPV6_AUTHORITY_RE = re.compile(r"\[[0-9a-fA-F:.]+\](?::[0-9]+)?")
_HOST_AUTHORITY_RE = re.compile(r"[a-zA-Z0-9.-]+(?::[0-9]+)?")
_DEFAULT_PORTS = {"http": 80, "https": 443}


def _canonical_authority(value: Any, *, configured: bool = False) -> tuple[str, int | None, str | None] | None:
    """Parse only unambiguous HTTP(S) URLs or bare host[:port] values.

    No DNS lookup is performed: registry membership is not connectivity,
    ownership, or an authorization to follow redirects.
    """
    if not isinstance(value, str) or not value or any(
        c.isspace() or ord(c) < 32 or ord(c) == 127 or c == "\\" for c in value
    ):
        return None
    explicit_url = "://" in value
    try:
        parsed = urlsplit(value if explicit_url else "//" + value)
        scheme = parsed.scheme if explicit_url else None
        if explicit_url and scheme not in _DEFAULT_PORTS:
            return None
        authority = parsed.netloc
        if not (_HOST_AUTHORITY_RE.fullmatch(authority) or _IPV6_AUTHORITY_RE.fullmatch(authority)):
            return None
        if configured or not explicit_url:
            if parsed.path not in ("", "/") or parsed.query or parsed.fragment:
                return None
        host = parsed.hostname
        port = parsed.port
    except ValueError:
        return None
    if not host or (port is not None and port <= 0):
        return None
    if host.endswith("."):
        host = host[:-1]
    try:
        host = ipaddress.ip_address(host).compressed
    except ValueError:
        labels = host.split(".")
        if (len(host) > 253 or not all(_HOST_LABEL_RE.fullmatch(label) for label in labels)
                or all(label.isdigit() for label in labels)):
            return None
    if port is None and scheme is not None:
        port = _DEFAULT_PORTS[scheme]
    return host, port, scheme



class PropertyGovernanceError(Exception):
    """Base exception for web property governance violations."""

    pass


class UnauthorizedPropertyError(PropertyGovernanceError):
    """Raised when an operation targets an unregistered website or web application."""

    pass


class OperationNotAllowedError(PropertyGovernanceError):
    """Raised when a requested operation is not in the property's allowed operations list."""

    pass


class EnvironmentMismatchError(PropertyGovernanceError):
    """Raised when the target environment does not match the property's registered environment."""

    pass


@dataclass
class WebProperty:
    """
    Explicitly registered website or web application governed by Cortex.
    Cortex operates strictly within registered properties.
    """

    property_id: str
    name: str
    allowed_domains: list[str]
    allowed_operations: list[str]
    target_environment: str = "production"  # production, staging, development
    approval_policy: dict[str, Any] = field(
        default_factory=lambda: {
            "high_impact_requires_approval": True,
            "auto_approved_operations": ["analytics_query", "session_inspect", "cache_flush"],
            "max_risk_score_auto_approve": 0.3,
        }
    )
    rollback_policy: dict[str, Any] = field(
        default_factory=lambda: {
            "enabled": True,
            "snapshot_strategy": "state_snapshot",
            "auto_rollback_on_error": True,
            "max_rollback_window_seconds": 3600,
        }
    )
    state_snapshot: dict[str, Any] = field(default_factory=dict)
    registered_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    metadata: dict[str, Any] = field(default_factory=dict)

    def is_operation_allowed(self, operation: str) -> bool:
        """Checks if operation is explicitly permitted on this property."""
        op_norm = operation.lower().strip()
        return op_norm in [o.lower().strip() for o in self.allowed_operations]

    def is_domain_allowed(self, domain_or_url: str) -> bool:
        """Match only the explicitly allowed canonical host and port."""
        target = _canonical_authority(domain_or_url)
        if target is None:
            return False
        target_host, target_port, target_scheme = target
        for allowed in self.allowed_domains:
            entry = _canonical_authority(allowed, configured=True)
            if entry is None:
                continue
            allowed_host, allowed_port, allowed_scheme = entry
            if target_host != allowed_host:
                continue
            if target_scheme and allowed_scheme and target_scheme != allowed_scheme:
                continue
            if target_port is None:
                # A host-only query can match a default web authority, never
                # an explicitly configured non-default service port.
                if allowed_port in (None, 80, 443):
                    return True
            elif allowed_port is None:
                if target_port in (80, 443):
                    return True
            elif target_port == allowed_port:
                return True
        return False


class PropertyRegistry:
    """
    In-memory registry of websites and web applications under Cortex governance.
    Scopes Cortex strictly to authorized properties.
    """

    def __init__(self) -> None:
        self._properties: dict[str, WebProperty] = {}
        # Server-owned origin metadata, never derived from caller-supplied property metadata.
        self._registry_sources: dict[str, tuple[WebProperty, str]] = {}
        self._seed_default_properties()

    def _seed_default_properties(self) -> None:
        """Seeds standard FRIDAY Universe web properties."""
        self._store_property(
            "placeholder_seed",
            WebProperty(
                property_id="site_storefront",
                name="E-Commerce Storefront",
                allowed_domains=["https://storefront.example.com", "storefront.example.com", "localhost:3000"],
                allowed_operations=[
                    "analytics_query",
                    "session_inspect",
                    "banner_injection",
                    "experiment_mutate",
                    "content_publish",
                    "cache_flush",
                    "config_update",
                    "payment_initiate",
                    "email_dispatch",
                    "account_update",
                    "recommend_intervention",
                ],
                target_environment="production",
                approval_policy={
                    "high_impact_requires_approval": True,
                    "auto_approved_operations": ["analytics_query", "session_inspect", "cache_flush"],
                    "max_risk_score_auto_approve": 0.3,
                },
                rollback_policy={
                    "enabled": True,
                    "snapshot_strategy": "state_snapshot",
                    "auto_rollback_on_error": True,
                },
                state_snapshot={
                    "active_banner": "default_welcome",
                    "theme": "light",
                    "featured_collection": "summer_2026",
                    "rate_limit_rpm": 1200,
                },
            )
        )

        self._store_property(
            "placeholder_seed",
            WebProperty(
                property_id="site_main",
                name="Corporate Marketing Portal",
                allowed_domains=["https://example.com", "example.com", "localhost:8000"],
                allowed_operations=[
                    "analytics_query",
                    "session_inspect",
                    "banner_injection",
                    "experiment_mutate",
                    "content_publish",
                    "deployment_traffic_switch",
                    "config_update",
                    "payment_initiate",
                    "email_dispatch",
                    "account_update",
                    "recommend_intervention",
                ],
                target_environment="production",
                approval_policy={
                    "high_impact_requires_approval": True,
                    "auto_approved_operations": ["analytics_query", "session_inspect"],
                    "max_risk_score_auto_approve": 0.2,
                },
                rollback_policy={
                    "enabled": True,
                    "snapshot_strategy": "state_snapshot",
                    "auto_rollback_on_error": True,
                },
                state_snapshot={
                    "routing_version": "v2.1.0",
                    "traffic_split_pct": 100,
                    "active_experiments": ["hero_headline_a"],
                },
            )
        )

        self._store_property(
            "placeholder_seed",
            WebProperty(
                property_id="app_dashboard",
                name="SaaS Web Application Dashboard",
                allowed_domains=["https://app.example.com", "app.example.com", "localhost:5173"],
                allowed_operations=[
                    "analytics_query",
                    "session_inspect",
                    "account_update",
                    "payment_initiate",
                    "email_dispatch",
                    "sms_dispatch",
                    "billing_update",
                    "recommend_intervention",
                ],
                target_environment="production",
                approval_policy={
                    "high_impact_requires_approval": True,
                    "auto_approved_operations": ["analytics_query", "session_inspect"],
                    "max_risk_score_auto_approve": 0.1,
                },
                rollback_policy={
                    "enabled": True,
                    "snapshot_strategy": "state_snapshot",
                    "auto_rollback_on_error": True,
                },
                state_snapshot={"subscription_tier": "enterprise", "allowed_seats": 50, "billing_currency": "USD"},
            )
        )

        self._store_property(
            "configured_seed",
            WebProperty(
                property_id="site_friday_universe",
                name="FRIDAY Universe Central Portal",
                allowed_domains=[
                    "https://friday-universe.duckdns.org",
                    "friday-universe.duckdns.org",
                    "localhost:8000",
                    "localhost:3000",
                ],
                allowed_operations=[
                    "analytics_query",
                    "session_inspect",
                    "banner_injection",
                    "experiment_mutate",
                    "content_publish",
                    "deployment_traffic_switch",
                    "config_update",
                    "payment_initiate",
                    "email_dispatch",
                    "account_update",
                    "recommend_intervention",
                    "funnel_track",
                    "mab_optimize",
                ],
                target_environment="production",
                approval_policy={
                    "high_impact_requires_approval": True,
                    "auto_approved_operations": ["analytics_query", "session_inspect", "funnel_track", "mab_optimize"],
                    "max_risk_score_auto_approve": 0.25,
                },
                rollback_policy={
                    "enabled": True,
                    "snapshot_strategy": "state_snapshot",
                    "auto_rollback_on_error": True,
                },
                state_snapshot={
                    "active_agents": 10,
                    "portal_version": "v2.2.0",
                    "mesh_network": "friday_mesh",
                },
                metadata={
                    "universe_domain": "https://friday-universe.duckdns.org",
                    "gateway_url": "http://friday:10000",
                    "cortex_ingress": "https://friday-universe.duckdns.org/cortex",
                },
            )
        )

        self._store_property(
            "placeholder_seed",
            WebProperty(
                property_id="site_staging",
                name="Staging Testing Environment",
                allowed_domains=["https://staging.example.com", "staging.example.com"],
                allowed_operations=[
                    "analytics_query",
                    "session_inspect",
                    "banner_injection",
                    "experiment_mutate",
                    "content_publish",
                    "config_update",
                    "recommend_intervention",
                ],
                target_environment="staging",
                approval_policy={
                    "high_impact_requires_approval": False,
                    "auto_approved_operations": [
                        "analytics_query",
                        "session_inspect",
                        "banner_injection",
                        "content_publish",
                    ],
                    "max_risk_score_auto_approve": 0.8,
                },
                rollback_policy={
                    "enabled": True,
                    "snapshot_strategy": "state_snapshot",
                    "auto_rollback_on_error": True,
                },
                state_snapshot={"build_hash": "stg_99a8b7", "test_mode": True},
            )
        )

    def _store_property(self, source: str, prop: WebProperty) -> WebProperty:
        self._properties[prop.property_id] = prop
        self._registry_sources[prop.property_id] = (prop, source)
        logger.info(f"Registered web property: {prop.property_id} ({prop.name}) in {prop.target_environment}")
        return prop

    def register(self, prop: WebProperty) -> WebProperty:
        """Record explicit service registration, not independent ownership evidence."""
        return self._store_property("registered", prop)

    def registry_source(self, prop: WebProperty) -> str:
        """Return server-recorded origin for this exact process-local registry entry."""
        recorded = self._registry_sources.get(prop.property_id)
        return recorded[1] if recorded and recorded[0] is prop else "unverified"

    def get(self, property_id: str) -> WebProperty | None:
        """Fetches property by ID."""
        return self._properties.get(property_id)

    def list_properties(self) -> list[WebProperty]:
        """Lists all registered web properties."""
        return list(self._properties.values())

    def validate_property_access(
        self, property_id: str, operation: str | None = None, environment: str | None = None
    ) -> WebProperty:
        """
        Validates that a property is registered and authorized for the requested operation.
        Raises typed exceptions fail-closed.
        """
        prop = self.get(property_id)
        if not prop:
            raise UnauthorizedPropertyError(
                f"Cortex is strictly scoped to registered websites and web applications. "
                f"Property '{property_id}' is not registered."
            )

        if environment and environment.lower() != prop.target_environment.lower():
            raise EnvironmentMismatchError(
                f"Property '{property_id}' target environment is '{prop.target_environment}', "
                f"requested environment '{environment}' does not match."
            )

        if operation and not prop.is_operation_allowed(operation):
            raise OperationNotAllowedError(
                f"Operation '{operation}' is not permitted on property '{property_id}'. "
                f"Allowed operations: {prop.allowed_operations}"
            )

        return prop

    def capture_snapshot(self, property_id: str) -> dict[str, Any]:
        """Captures a deep copy snapshot of property state."""
        prop = self.validate_property_access(property_id)
        return copy.deepcopy(prop.state_snapshot)

    def restore_snapshot(self, property_id: str, snapshot: dict[str, Any]) -> dict[str, Any]:
        """Restores property state from snapshot."""
        prop = self.validate_property_access(property_id)
        prop.state_snapshot = copy.deepcopy(snapshot)
        logger.info(f"Restored state snapshot for property '{property_id}'.")
        return prop.state_snapshot


# Global default registry instance
global_property_registry = PropertyRegistry()
