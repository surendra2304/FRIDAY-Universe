# Autonomous workflow qualification: IntelX and Futuris/VyralX

**Owner-path tasks verified complete in this run: 0.** These results exercise isolated paths and identify a live contract gap, not owner acceptance.

## IntelX watch: UTP-040 supporting evidence

[Tested review revision](https://github.com/surendra2304/FRIDAY-Universe/commit/f74340f016251a4c75cba601dd3e55c42148df10). The real standing watch runner scheduled its own polls against an owned loopback HTTP feed with the actual urllib connector. No manual poll was called. A real HTTP 503 was followed by a healthy empty feed, then a dated story. The first two outcomes had previously looked identical in the runner's poll log. The repaired log identifies the unavailable source as a warning, while the healthy empty poll reports no source errors.

The runner fired once on the story. After stopping it, a newly constructed runner reopened the same state, fetched the same story without a manual prompt, and did not produce another alert. The local shipper copied one envelope and produced no second delivery on replay. Independently read back exactly one sink record with the expected source feed and story URL. Four fixture GETs, no notifications or production endpoints. The new regression failed before the log repair; 24 watch/shipper tests passed afterward. An in-process runner reopen and a local file sink do not prove a deployed process restart, Oracle, or the owner's notification path.

## Futuris / VyralX: UTP-027 supporting evidence and live blocker

[Tested review revision](https://github.com/surendra2304/FRIDAY-Universe/commit/efde31630411d500316bdbcce2fe53383c08a7e7). The cascade connector returned invented numeric defaults both on upstream 503 and with an open circuit. It now returns a scoped unavailable reason and no metrics. The open circuit made zero peer requests; the 503 made one fixture request. Successful fixture responses still preserve provided figures. Two new regression cases failed before the change; nine connector/adapter tests passed with external sockets denied. This does not yet test the whole forecast workflow with real observations.

A read-only request to the live VyralX OpenAPI returned HTTP 200; none of its advertised paths expose the two trend routes Futuris expects. This is a live contract blocker, not proof that no undocumented route exists. Do not switch Futuris to VyralX telemetry until a measured source and route are verified. Next: qualify an available authorized measured source and prove a full isolated scheduled forecast, including empty-window versus outage behavior. No production configuration or deployment was changed.
