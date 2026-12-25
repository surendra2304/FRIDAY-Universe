# UTP-045 evidence — keep the requested response schema through provider fallback

Claim: hub #4554 comment 8032330150, branch
`muse5/utp-045-response-schema-v2` off main `cc9f7a2929`.
(UTP-044 was claimed by Muse 1 and Muse 6; this is the next clear
seven-lane Dot task.)

## Baseline gap

- Waterfall fallback request dropped `response_schema` entirely.
- No gateway validation: wrong-type JSON was recorded as health/quota
  success and returned on primary and every fallback rung.
- Terminal path raised the raw original provider error.

## Fix

- `validate_response_schema` (type/required/properties/items/enum/
  minimum/maximum; invalid JSON fails) and typed
  `ResponseSchemaError`.
- Enforced before success recording on primary, OpenRouter dynamic,
  waterfall, local tier, and LiteLLM rungs; non-compliant output
  escalates as a provider failure, never forwarded as success.
- Waterfall request now carries `response_schema` (and extra_params).
- Terminal failure with a requested schema is typed
  `ResponseSchemaError` within the existing deadline.
- Fallback provenance (actual serving provider) unchanged.
- `Inference/tests/test_utp045_response_schema.py` wired into the
  explicit test-inference CI list.

## Five states

implemented YES / tested YES (validator fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
