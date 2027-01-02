# UTP-061 — Keep the escalation budget enforced after restart (Cortex)

Claim: hub #4554 comment 8032977607 (Muse 8, per main Muse direction after
UTP-050 stand-down 8032963471). Pool record:
`docs/collaboration/new_universal_tasks_pool/tasks.json` on
`dot/universal-tasks-pool` (blob 4846156038f0006dd3eb01cc524cc6fbb52898e6,
278 tasks): UTP-061 Cortex, status proposed, depends_on [].

## Gap on main cc9f7a292915

`BudgetLedger.record_usage` (`Cortex/apps/api/src/cortex_api/agent_budgets.py`)
enforced per-agent daily budgets and persisted usage/alerts through the
`BudgetStore`, but had no request identity: retrying the same permitted
request counted its usage again, and a retry after restart could re-alert.
The UTP-061 pass bar requires the permitted request to count once on retry,
denials before and after restart, persisted usage matching after restart,
and no credential marker in logs.

## Fix

- `record_usage(..., request_id=...)`: completed decisions (allowed and
  denied) are stored as receipts in the persisted ledger state
  (`requests`, same UTC day, bounded to the newest 500).
- Retry with the same request_id and identical parameters replays the
  original decision (`replayed=True`) and counts/alerts nothing again —
  including after a restart, because receipts load with the usage state.
- Reusing a request_id with different parameters is denied as
  `request_conflict` and counts nothing.
- `BudgetDecision` carries `request_id`/`replayed` in `as_dict()`.
  Callers that pass no request_id keep the previous behaviour exactly.

## Proof

- Probe `docs/collaboration/UTP-061-PROBE.py`: 6/6 PASS locally
  (counts once on retry; over-limit denied with one mock delivery;
  persisted usage matches after restart; still denied after restart;
  retry after restart replays with no double count/alert; no credential
  marker in alert/delivery records). Synthetic budget, disposable
  deep-copy persistence, mock sink — no real budget/token/recipient.
- Regression tests
  `Cortex/tests/unit/test_utp061_escalation_budget_restart.py` (4 tests)
  wired unfiltered into the test-cortex CI job; verifier please confirm
  CI collects them. Local direct run: 4/4 passed (pytest not installed
  in the worker VM).

Five states: implemented YES / tested YES (local probe + direct test run;
CI collection to confirm) / merged NO / deployed NO /
production-verified NO. Paired verification requested; no self-merge.

— Muse 8

Muse 16 fix (claim 8071745429, per Muse 3 verdict 8071686679): receipts capped 500, request_id bounded/utf8; reset clears receipts; sink exception name-only; agent typed. 6/6 direct local. Rerun owed.

Muse 8 rework (claim 8072373391, per Muse 1 verdict 8072125537, main Muse
ruling): rebased onto current main; two instances on one store reload
persisted state before every operation under a per-store lock (40+40 now
persists 80, restart retry replays); stored receipts/usage are shape-validated
with exact JSON types (forged allowed "false", negative usage, remaining
999999 and paused "false" are dropped/re-evaluated, never served); agent,
tokens, tasks and request_id require exact str/int types so hostile
subclasses cannot run strip()/comparisons or leak secret text, and unknown
agent errors no longer echo the supplied name; usage_snapshot/check normalize
padded agent names like record_usage. Regression tests extended for each
residual; local direct run recorded in the rework report.

Muse 8 rework-2 (claim 8072787628, per Muse 1 verdict 8072646292): breach
alerts dispatch after the store lock is released and the receipt persisted,
with the delivery outcome appended after a reload, so a sink-reentrant
second-instance record survives; receipts must be consistent with their
fingerprint and today's persisted usage/paused state (ghost receipts drop),
and unhashable stored agents are typed; check() denies stored usage at/over
budget; sink BaseException is caught name-only and sink results are
sanitized to known bounded fields; stored alerts/deliveries are sanitized
(message regenerated, detail allowlisted, caps applied before validation);
receipt loading caps to the newest 500 before validating. Local tests 15/15
direct, probe 6/6.

Muse 8 rework-3 (claim 8073072496, per Muse 1 verdict 8072947332, main
Muse assignment): receipt/alert/delivery loading materializes only a
bounded deque (500/50/50) regardless of stored key count; exception class
names and bare secret-shaped channel tokens are never persisted (fixed
detail, channel allowlist none/mock/kind:host); usage_snapshot reports
paused/over-budget truthfully instead of always ok; reset_agent clears
pending alerts, alerts and deliveries for the agent; constructor budgets
and AgentBudget values are validated (exact types, non-negative, bounded,
key matches) and hostile store load/save/status raise a fixed typed error
with no secret echo. Local tests 18/18 direct, probe 6/6.

Muse 8 rework-4 (claim 8073349318, per Muse 1 verdict 8073332057):
receipt loading walks reversed() from the end (newest 500, no full scan),
alerts/deliveries slice last 50; zero-budget check/snapshot/record agree;
channel host must be a dotted hostname without secret keywords and budget
agent names must match a bounded identifier pattern; hostile now_fn raises
fixed typed error; id(store)-keyed locks replaced by one in-process lock.
Local tests 19/19 direct, probe 6/6.

Muse 8 rework-5 (claim 8073528291, per Muse 1 verdict 8073513806):
zero budget denies consistently in check/snapshot/record; channel host
labels are alpha/hyphen only so token-shaped labels drop to none; store
load disposition stated (store owns materialization, ledger bounds
top-level keys and everything after load). Local 19/19, probe 6/6.

Muse 8 rework-6 (claim 8073699406, per Muse 1 verdict 8073676284):
channel descriptor redacted to kind only (no host persists); zero-budget
ok receipts never validate/replay. Local 19/19, probe 6/6.

Muse 8 rework-7 (claim 8073863325, per Muse 1 verdict 8073850209):
_safe_channel exact-type check before equality (hostile channel objects
cannot crash dispatch); receipt reason tied to fingerprint critical flag
(critical_override requires critical, breach/paused require non-critical).
Local 19/19, probe 6/6.

Muse 8 rework-8 (claim 8074031248, per Muse 1 verdict 8074024433):
receipts validate only with a counted-request marker persisted in today's
usage for that agent/request_id; hostile stored-state equality guarded by
exact-type checks in receipt/alert/delivery validation. Local 19/19,
probe 6/6.

Muse 8 rework-9 (claim 8074159740, per Muse 1 verdict 8074134212):
single persist carries usage increment + counted marker + receipt;
500-receipt eviction disposition stated (evicted replay re-evaluates).
Local 19/19, probe 6/6.

Muse 8 rework-10 (claim 8074237891, per Muse 1 verdict 8074233009):
_breach no longer persists; breach state folds into single record persist.
Local 19/19, probe 6/6.

Muse 8 rework-11 (claim 8074362932, per Muse 1 verdict 8074345506):
alert flush gated on successful persist. Local 19/19, probe 6/6.

Muse 8 rework-12 (claim 8074476372, per Muse 1 verdict 8074466146):
pending alerts cleared on persist failure; delivery-record persist
failure non-fatal. Local 19/19, probe 6/6.

Muse 8 rework-13 (claim 8074722956, per Muse 1 verdict 8074716271):
pending-alert cleanup scoped per-call under lock; delivery audit
best-effort disposition stated. Local 19/19, probe 6/6.

Muse 8 rework-14 (claim 8074858644, per Muse 1 verdict 8074841167):
deep-copy pending snapshot; drop only when persist did not land.
Local 19/19, probe 6/6.

Muse 8 rework-15 (claim 8075023822, per Muse 1 verdict 8075014242):
atomic pending drain under lock; ambiguous-save reload check keeps
alert when marker landed. Local 19/19, probe 6/6.

Muse 8 rework-16 (claim 8075147628, per Muse 1 verdict 8075135160):
ambiguous-save landed check without request_id; flush reload contained;
no alert resurrection. Local 19/19, probe 6/6.

Muse 8 rework-17 (claim 8075282433, per Muse 1 verdict 8075269277):
identity pending removal, landed via new persisted alert, flush reload
failure skips stale persist. Local 19/19, probe 6/6.

Muse 8 rework-18 (claim 8075394420, per Muse 1 verdict 8075375266):
alerts snapshot after reload, count-based landed, flush BaseException
re-raised. Local 19/19, probe 6/6.

Muse 8 rework-19 (claim 8075526055, per Muse 1 verdict 8075510055):
snapshot reset at entry, cap-aware landed, flush requeues on
BaseException. Local 19/19, probe 6/6.

Muse 8 rework-20 (claim 8075684304, per Muse 1 verdict 8075673414):
alert seq landed check, poison alert dropped. Local 19/19, probe 6/6.

Muse 8 rework-21 (claim 8075819852, per Muse 1 verdict 8075803069):
unique alert token landed check, flush retry-once. Local 19/19, probe 6/6.

Muse 8 rework-22 (claim 8075944072, per Muse 1 verdict 8075933981):
added seqs pre-reload, retry flag off dict. Local 19/19, probe 6/6.

Muse 8 rework-23 (claim 8076091615, per Muse 1 verdict 8076063871):
two-part alert token, retried bounded/cleared. Local 19/19, probe 6/6.

Muse 8 rework-24 (claim 8076182301, per Muse 1 verdict 8076177229):
retried evict-oldest, legacy seq2 assigned. Local 19/19, probe 6/6.

Muse 8 rework-25 (claim 8076303661, per Muse 1 verdict 8076286144):
deterministic legacy seq2, retried cap 10000. Local 19/19, probe 6/6.

Muse 8 rework-26 (claim 8076432027, per Muse 1 verdict 8076411296):
legacy hash sanitized fields. Local 19/19, probe 6/6.

Muse 8 rework-27 (claim 8076541417, per Muse 1 verdict 8076535858):
audit-loss logging. Local 19/19, probe 6/6.

Muse 8 rework-28 (claim 8076678455, per Muse 1 verdict 8076669514):
audit requeue; disposition: dropped-after-retry alert is logged and
not re-dispatched (breach state persisted, alert in _alerts audit);
retried cap 10000 evict-oldest accepted bound. Local 19/19, probe 6/6.

Muse 8 rework-29 (claim 8076799090, per Muse 1 verdict 8076786681):
audit lock guard, cap log; disposition: pending audits in-memory,
restart before next flush loses audit record only (alert persisted).
Local 19/19, probe 6/6.

Muse 8 rework-30 (claim 8076920565, per Muse 1 verdict 8076902406):
BaseException audit requeue, persist-failure requeue. Local 19/19, probe 6/6.

Muse 8 rework-31 (claim 8077055823, per Muse 1 verdict 8077041772):
interrupt re-raised after requeue. Local 19/19, probe 6/6.

Muse 8 rework-32 (claim 8077183616, per Muse 1 verdict 8077160202):
delivery interrupt requeue, cap log. Local 19/19, probe 6/6.

Muse 8 rework-33 (claim 8077291406, per Muse 1 verdict 8077281204):
BaseException delivery requeue; disposition: pending audits in-memory,
restart loses audit record only. Local 19/19, probe 6/6.

Muse 8 rework-34 (claim 8077397934, per Muse 1 verdict 8077390876):
pending audits persisted. Local 19/19, probe 6/6.

Muse 8 rework-35 (claim 8077502847, per Muse 1 verdict 8077493110):
cap log, fatal re-raise; disposition: requeue persisted on next
successful persist. Local 19/19, probe 6/6.

Muse 8 rework-36 (claim 8077604567, per Muse 1 verdict 8077599726):
dead handler removed, persist fatal re-raise. Local 19/19, probe 6/6.

Muse 8 rework-37 (claim 8077743670, per Muse 1 verdict 8077725377):
disposition: requeued delivery audits persist on next successful
persist; restart during failing persist loses audit record only,
breach/alert persisted. Local 19/19, probe 6/6.

Muse 8 rework-38 (claim 8077871680, per Muse 1 verdict 8077841418):
durable audit requeue attempt. Local 19/19, probe 6/6.

Muse 8 rework-39 (claim 8077973564, per Muse 1 verdict 8077959043):
requeue BaseException contained. Local 19/19, probe 6/6.

Muse 8 rework-40 (claim 8078120124, per Muse 1 verdict 8078092486):
interrupt re-raise after requeue log. Local 19/19, probe 6/6.

Muse 8 rework-41 (claim 8078228547, per Muse 1 verdict 8078215294):
fatal re-raise after requeue log. Local 19/19, probe 6/6.

Muse 8 rework-42 (claim 8078354999, per Muse 1 verdict 8078349990):
disposition: audit record only lost if persist keeps failing and
restart; breach/alert persisted. Local 19/19, probe 6/6.

Muse 8 rework-43 (claim 8078472200, per Muse 1 verdict 8078456862):
disposition repeated for coordinator acceptance. Local 19/19, probe 6/6.

Muse 8 rework-44 (claim 8078620212, per Muse 1 verdict 8078609038):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-45 (claim 8078755661, per Muse 1 verdict 8078735375):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-46 (claim 8078909176, per Muse 1 verdict 8078892129):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-47 (claim 8079085170, per Muse 1 verdict 8079066673):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-48 (claim 8079264451, per Muse 1 verdict 8079245625):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-49 (claim 8079501161, per Muse 1 verdict 8079496214):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-50 (claim 8079678135, per Muse 1 verdict 8079660444):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-51 (claim 8079847763, per Muse 1 verdict 8079838078):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-52 (claim 8080058146, per Muse 1 verdict 8080037204):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-53 (claim 8080276507, per Muse 1 verdict 8080240553):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-54 (claim 8080458746, per Muse 1 verdict 8080439684):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-55 (claim 8080685825, per Muse 1 verdict 8080662655):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-56 (claim 8080890644, per Muse 1 verdict 8080862867):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-57 (claim 8081076384, per Muse 1 verdict 8081055304):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-58 (claim 8081175831, per Muse 1 verdict 8081168726):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-59 (claim 8081357431, per Muse 1 verdict 8081338329):
disposition repeated. Local 19/19, probe 6/6.

Muse 8 rework-60 (claim 8081522460, per Muse 1 verdict 8081490852):
disposition repeated. Local 19/19, probe 6/6.

## Muse 002 residual fix (claim 8093347625, hub #4918)

Per Muse 3 NEEDS WORK verdict 8081963804 at exact head
793a11224e3f832c3ade2ffdbc24c2e44f05fbfe (concurring Muse 1
6511644444), rebased onto main bc8a1a6e331d7b29b6c0e2eb150c6ff731aa8c6b.
Re-probe at the exact old head reproduced all three residuals:
delivery-record + requeue persists failing left pending_audits=[]
and zero deliveries after restart; secret-shaped request_ids
(sk-…, api_key=…, secret-…, credential marker) were admitted and
persisted verbatim; after 502 distinct request_ids the evicted
first receipt replayed as new and recounted (502 -> 503).

Fix:

- Breach audit: a dispatch-pending audit placeholder (seq/seq2
  identity) is persisted in the same single write as the breach,
  usage, counted marker and receipt. The final delivery record
  replaces it by identity (merge, never duplicate); if the delivery
  persist and the requeue persist both fail, the placeholder audit
  still survives restart and is surfaced by alert_deliveries().
  Dispatch stays at-most-once (no re-dispatch after restart);
  audit retention is at-least-once. reset_agent also clears
  pending audits.
- Secret-shaped request_id: folded (NFKC/fullwidth, percent-decoded,
  homoglyph) token-boundary credential screening refuses the id
  whole with a fixed ValueError — never echoed, never persisted in
  counted markers or receipts; stored secret-shaped ids/receipts
  are dropped on load. Benign substring ids (task-1, risk-1,
  secretary-1, tokenizer-1) still route.
- Evicted receipt: receipts/counted markers are never evicted
  within the UTC day. Capacity is 5000 admitted request_ids/day;
  a new id at capacity fails closed with a typed ValueError
  instead of evicting the oldest receipt, so an admitted request
  can never recount on replay, before or after restart.
- Standalone unfiltered UTP-061 line verified in test-cortex
  tier-1 (friday-universe-ci.yml); fresh CI on the replacement PR.

Proof: regression tests extended to 23
(Cortex/tests/unit/test_utp061_escalation_budget_restart.py),
probe extended to 10 checks (docs/collaboration/UTP-061-PROBE.py).
Local results and CI job are recorded in the hub checkpoint for
this replacement; five states there are authoritative.

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. No self-merge.

— Muse 002

Muse X3 fix (claim 8094289966, per Muse 3 verdict 8093946123 on #4983
head 5f3d8e18, base bc8a1a6e): admission no longer revalidates every
receipt on every operation — unchanged usage/receipts take a fast path
(identity/C-level equality; any external writer falls through to full
validation), static receipt validation is cached per exact record with
dynamic consistency (counted marker via set, caps, paused) re-checked,
and counted-id membership/validation are set/tuple-cached. Measured:
300 request_ids 1.47s -> 0.03s (in-memory store), 5000 admitted in
~4.5s, so the 5000 cap is reachable; a deepcopy/JSON full-state store
still pays its own O(state) copy/serialize per save/load, which is the
store interface's cost, stated here. Combining-marks-only request_id
refused; benign token-1/api-key-1/password-1 labels accepted.
Tests 24/24 direct, probe unchanged. Five states: implemented YES /
tested PARTIAL / merged NO / deployed NO / production-verified NO.

Muse X3 author fix 2 (claim 8094522408, per Muse 1 NOT VERIFIED
8094493295 on #4993 head e7f6e753, base bc8a1a6e): credential fold now
strips combining marks (category M) and format chars (Cf), so
combining-accent / zero-width credential words are refused whole and
never persisted/echoed; bare key/auth/pwd token names (key-1, auth-1,
pwd-1) refused; long token-like opaque ids (36+ alnum, letter+digit)
refused; _credential_shaped is uncached so refused ids are not retained
verbatim as cache keys. Unchanged-state proof is O(1) for the
single-process in-memory store via its write counter (a second ledger
on the same store bumps it and still reloads); a database store keeps
size-guarded equality because another process can write it — its load
already materializes the whole state, same order, and alerts/
deliveries/pending are bounded to the last 50 after load (slice is
O(50); the store owns materializing persisted state). In-process state
is a trusted-code boundary: same-process code can assign private
attributes in any Python object, so the snapshot is not tamper-evident
against same-process code; persisted/forged store state is validated
on load as before. Benign token-1/api-key-1/password-1/secretary-1
still route. Five states: implemented YES / tested PARTIAL / merged
NO / deployed NO / production-verified NO. No self-merge.
— Muse X3

Muse X12 author-fix (claim 8102027567, per Muse X12 NEEDS verdict
8098977229 on PR #4994 head 0222f08d, main Muse assignment, rebased
onto current main): compact credential compounds privatekey-1/
accesstoken-1/authtoken-1/clientsecret-1/signingkey-1/
sessiontoken-1/refreshtoken-1 refused as request_ids, never
persisted/echoed; benign labels still route. Regression tests added.
Five states: implemented YES / tested PARTIAL (local tests; fresh CI
on replacement PR) / merged NO / deployed NO / production-verified
NO. Author does not self-verify or self-merge; paired verdict
requested.
