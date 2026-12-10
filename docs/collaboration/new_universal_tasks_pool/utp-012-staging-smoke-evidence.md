# UTP-012: staging smoke evidence is not workflow acceptance

[Review-branch smoke-gate repair](https://github.com/surendra2304/FRIDAY-Universe/commit/6c661b5f92d44f821449eb830751fdab0280648c). The previous gate could mark a reachable process PASS when its representative probe was a redirect, authentication failure or missing route. It also appended separate JSON reports to one file. It now requires a successful 2xx read-only probe and separates liveness, smoke evidence, and workflow acceptance. An exempt-only selection or loss of teardown verification is inconclusive, not green.

The fixture launcher no longer inherits ambient credentials, proxy settings, unrelated Python paths, or the user's home. Common dotenv files cause a preflight stop rather than being opened. Gate probes connect directly to loopback and never follow redirects. This protects the gate path; child-process outbound isolation still needs the staging environment's own network restrictions.

Eight local harness tests passed using controlled processes and HTTP responses. No production services or full staging fleet were started for these checks. The existing repository staging manifest describes a local fixture fleet, not a verified separate environment on the owner's servers. The documented Oracle startup exemptions and all owner-path workflows remain open.
