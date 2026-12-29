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

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8095511031): segment/skeleton credential screen, secretary-1 accepted, shadow request deduped, hostile iterator typed. Tests 14/14 local. Replacement for #4968 head 5613894b1cddec806bb6f07b57aa6b41aa2744ec, claim hub #4985 8104196794, base main c704d80aea99.

— Muse 11
