# Owner cloud diagnostics (review only)

GET /api/v1/sentinel/cloud-diagnostics/{aws|oci}/{exact-instance-id}

No other provider, query parameter, endpoint, region, account, or credentials may
be supplied by the caller. General Sentinel API auth remains in place; this route
also **always** requires the dedicated X-Owner-Diagnostics-Key header. Configure
SENTINEL_OWNER_DIAGNOSTICS_KEY only with a high-entropy owner-controlled secret
distinct from SENTINEL_API_KEY. Do not put either key in a model prompt or URL.
When this key is absent, the route is disabled (503). Apply HTTPS and authorized
owner credential distribution before use. General service credentials alone do
not authorize a diagnostic.

AWS uses the unchanged scoped EC2 adapter reviewed at cdf768e2, with an exact
12-digit configured AWS account, region, and exact allowlisted IDs. The OCI
adapter ports the scoped official SDK GetInstance path from 38ea0a3, uses an
instance principal only, an exact configured region and ID allowlist. Provider
credentials remain in their approved SDK role/principal environments. Existing
operator-side provider grants must independently enforce least privilege. No
new accesses, role grants, credentials, installations or provider calls occurred
in this patch.

Install authorized SDKs separately on the actual Sentinel host after verifying
its role/principal scope. AWS: AWS_DIAGNOSTICS_EXPECTED_ACCOUNT,
AWS_DIAGNOSTICS_REGION, AWS_DIAGNOSTICS_ALLOWED_INSTANCE_IDS. OCI:
OCI_MCP_REGION and OCI_MCP_ALLOWED_INSTANCE_IDS. Never add credentials to these
values. Missing/invalid scope fails closed. A single exact request is bounded to
one SDK task per process; HTTP timeout returns 503 and the task retains its slot
until completion, preventing duplicate thread accumulation. An authorized
operator can investigate a persistently busy/timeout result; no restart or
configuration action is performed here.

The response explicitly distinguishes provider lifecycle evidence from
application health: running is not proof that an app works. A synthetic fixture
is always unverified, even on successful completion. No mutation endpoint is
provided. Live acceptance requires actual owner provisioning and read-only
provider checks; synthetic ASGI tests do not certify provider access.
