# AWS scoped EC2 read diagnostics

Review-only provider adapter, separate from Sentinel's synthetic CSPM inventory.
It calls the official Boto3 SDK at runtime; the included regression cases use
synthetic clients and cannot establish live AWS access.

## Operator provisioning (not performed here)

Install a compatible current Boto3 SDK (e.g. `boto3>=1.40,<2`) into the
authorized diagnostic service environment. Use an approved short-lived
role/session through the SDK's normal credential-provider chain, with **no**
access-key or token values in the request, code, logs or model context.

Set these non-secret settings on that service:

- `AWS_DIAGNOSTICS_EXPECTED_ACCOUNT`: exact 12-digit owner account ID.
- `AWS_DIAGNOSTICS_REGION`: one explicitly approved AWS region.
- `AWS_DIAGNOSTICS_ALLOWED_INSTANCE_IDS`: comma-separated exact EC2 IDs, 1–20.

Missing, empty, malformed or duplicate scope fails closed. An authorized
operator must separately grant only the required EC2 read operations in the
approved region/account. The adapter cannot grant or verify IAM policies.
AWS EC2 Describe actions do **not** support resource-level IAM permissions;
for these calls the exact-ID application allowlist is an additional boundary,
not a substitute for a dedicated, region-restricted read-only role or carefully
controlled service mediation. Do not grant any write action to this role.

## Integration contract

Call `sentinel.modules.cloud.aws_read_diagnostics.read_aws_diagnostics()`
from an independently authenticated owner-only orchestration path, or provide
an optional list containing only exact approved instance IDs. Do not expose
operator account, region or allowlist overrides to a request. The adapter
identifies the caller using STS, verifies account/ARN consistency, then calls
`DescribeInstances` for the exact IDs and `DescribeInstanceStatus` only for
the returned approved IDs. No inventory-wide query, pagination expansion,
start/stop/reboot/terminate, IAM or billing operation exists.

The result reports provider receipt IDs, exact resource lifecycle and EC2
system/instance checks, checked time, and evidence classification. `ok` means
a complete scoped read, **not** that every machine or hosted application is
healthy. `provider_verified` is false for partial, denied, unavailable,
unconfigured and synthetic fixture responses; never turn these into a claim
of live access. If the EC2 health call fails, lifecycle evidence remains
labelled separately. Provider errors do not expose raw exception text.

This adapter intentionally is not mounted as a public route and is not yet
deployed or connected to FRIDAY. Before declaring live access, independently
provision the role and allowlist, then check one real approved instance and
verify an out-of-scope ID produces no provider call. Repairs and CloudWatch
monitoring are separate explicitly scoped capabilities, not covered here.

References: [STS GetCallerIdentity](https://docs.aws.amazon.com/boto3/latest/reference/services/sts/client/get_caller_identity.html),
[EC2 DescribeInstances](https://docs.aws.amazon.com/boto3/latest/reference/services/ec2/client/describe_instances.html),
[EC2 DescribeInstanceStatus](https://docs.aws.amazon.com/boto3/latest/reference/services/ec2/client/describe_instance_status.html),
[EC2 IAM resource permissions](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-policies-for-amazon-ec2.html),
[Botocore Config](https://docs.aws.amazon.com/botocore/latest/reference/config.html).
