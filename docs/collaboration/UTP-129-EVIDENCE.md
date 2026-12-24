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

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
