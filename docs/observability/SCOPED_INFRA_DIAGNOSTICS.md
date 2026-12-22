# Scoped infrastructure diagnostics: provider boundary

Review-only implementation; no live OCI, AWS, DuckDNS, LiveKit, GitHub grant,
credential, deployment or configuration was created by this change.

## OCI (implemented as a read-only adapter)

- The gateway's authenticated `oci_check_auth`, `oci_list_instances`, and
  `oci_get_instance_details` now call the official OCI Python SDK using an
  instance principal. The only provider operation is `ComputeClient.get_instance`.
  An IMDS response alone is not proof that a principal can read a provider resource.
- Provision **on the gateway host**, through an authorized operator, the OCI SDK
  and an instance principal in a narrowly scoped dynamic group with permission
  to read instances in the explicitly approved compartment(s). The actual OCI
  policy must independently enforce the approved provider resources; application
  filtering alone is not an IAM boundary.
- Set non-secret operator configuration `OCI_MCP_REGION` and
  `OCI_MCP_ALLOWED_INSTANCE_IDS` (comma-separated exact approved instance OCIDs,
  at most ten). Blank/invalid configuration fails closed. No callers can
  supply a region or extend the list. Do not put private keys, user configs,
  or credential material into the repository or model context.
- After provisioning, verify one approved ID via authenticated gateway call,
  reject a non-approved ID without an SDK request, and independently compare
  observed state to OCI. Partial/denied/unavailable results never imply fleet
  health. This implementation does not enumerate a tenancy, check allocation,
  infer boot volume capacity, allocate instances, restart machines, or mutate IAM.
- OCI references: [instance principals](https://docs.oracle.com/en-us/iaas/Content/Identity/Tasks/callingservicesfrominstances.htm),
  [ComputeClient](https://docs.oracle.com/en-us/iaas/tools/python/latest/api/core/client/oci.core.ComputeClient.html).

## Other provider grants still needed (not implemented)

| Provider | Read-only provider path / scope | Separate repair action boundary |
|---|---|---|
| AWS | A short-lived role in approved account/region; identify with STS GetCallerIdentity, inspect approved IDs using EC2 DescribeInstances and DescribeInstanceStatus; read approved CloudWatch metrics with GetMetricData. IAM read permissions must be separately scoped to the deployment, including allowed region/account; explicit ID filtering at the adapter. | No start, stop, terminate, create, IAM, or billing privileges by default. |
| DuckDNS | Resolve only the approved domain via public DNS A/AAAA/TXT; no provider token for this diagnostic. Compare to independently approved ingress expectations. | DNS changes require a separately authorized exact-domain request; keep provider token server-side, don't expose in model output or logs. |
| LiveKit | Server-side LiveKit SDK, approved project/endpoint; ListRooms needs the appropriate room-list grant; ListParticipants requires scoped room administration. Avoid exposing broader room/admin tokens to the assistant. No media or participant data beyond necessary health. | No create/delete rooms, remove participants, token minting, or changes without a separate scoped workflow. |
| GitHub | Dedicated short-lived GitHub App installation token limited to the approved repository, read-only Metadata, Contents, Actions and Checks access as needed. | Changes via a separately authorized branch/PR workflow; no direct default-branch writes, workflow dispatch or deployments by default. |
| Agent fleet | Explicit named agent/host endpoint allowlist, authenticated health/readiness and independent observation timestamp; no arbitrary URL, command or filesystem path. | Exact action/host/service, precondition checks, bounded execution, rollback and post-change live verification; privileged changes require separately scoped approval. |

References: [AWS EC2 health](https://docs.aws.amazon.com/boto3/latest/reference/services/ec2/client/describe_instance_status.html),
[AWS identity](https://docs.aws.amazon.com/boto3/latest/reference/services/sts/client/get_caller_identity.html),
[AWS CloudWatch](https://docs.aws.amazon.com/boto3/latest/reference/services/cloudwatch/client/get_metric_data.html),
[DuckDNS API](https://www.duckdns.org/spec.jsp),
[LiveKit RoomService](https://docs.livekit.io/reference/python/livekit/api/room_service.html),
[GitHub App permissions](https://docs.github.com/en/apps/creating-github-apps/setting-up-a-github-app/choosing-permissions-for-a-github-app).

## Verification and deployment gates

Tests use the real MCP HTTP handler in memory and a synthetic OCI SDK. They do
not establish real credentials or provider reachability. The gateway's public
health endpoint is process liveness only. Any production change requires a
separate authorized deployment, live scoped read test, and evidence of actual
provider access. No automatic repair is authorized by this diagnostic branch.
