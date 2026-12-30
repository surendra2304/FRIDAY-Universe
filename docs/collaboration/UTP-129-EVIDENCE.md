# UTP-129 evidence — route outcomes by request class

Claim: hub #4554 comment 8035947872, branch
`muse5/utp-129-route-classes` off main `cc9f7a2929`.

Baseline: routing receipts existed, but no per-class outcome/deadline
report in Inference.

Fix: new Inference/app/providers/route_class_report.py. Distinct
receipts only (replay deduped), per-class denominator/selected/served/
fallback/timeout counts and rates, hop contributions traced to
request ids, missing class/hop = incomplete not zero. Tests wired
into explicit test-inference CI list.

Five states: implemented YES / tested PARTIAL (11 tests at head e9cf9c3; rebased onto main 45aa89e14 by Muse X3 claim 8091227736, fresh CI on replacement PR) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.

Muse 16 fix (claim 8067590633, per Muse 3 verdict 8067539338): hop names through _clean (surrogate/oversize/control rejected, not echoed), hostile hop/receipt Mapping typed incomplete without secret, contradictory timeout/fallback/deadline_met/hop-sum receipts incomplete.

Muse X12 author-fix (claim 8099490236, per Muse X12 NEEDS verdict
8098369880 on PR #5020 head c3215f54, main Muse assignment): receipts
and mandatory_hops are consumed with bounded islice (10001 / 1001
items pulled at most), so infinite/oversize generators record
receipts_truncated / invalid_mandatory_hops instead of hanging or
OOMing on list() materialization; hop normalization bounded to 1001.
Generator regression tests added. Five states: implemented YES /
tested PARTIAL (local tests; fresh CI on replacement PR) / merged NO /
deployed NO / production-verified NO. Author does not self-verify or
self-merge; paired verdict requested.
