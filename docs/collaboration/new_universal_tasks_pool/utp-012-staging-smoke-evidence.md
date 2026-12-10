# UTP-012: staging smoke evidence is not workflow acceptance

[Review-branch smoke-gate repair](https://github.com/surendra2304/FRIDAY-Universe/commit/6c661b5f92d44f821449eb830751fdab0280648c). The previous gate could mark a reachable process PASS when its representative probe was a redirect, authentication failure or missing route. It also appended separate JSON reports to one file. It now requires a successful 2xx read-only probe and separates liveness, smoke evidence, and workflow acceptance. An exempt-only selection or loss of teardown verification is inconclusive, not green.

The fixture launcher no longer inherits ambient credentials, proxy settings, unrelated Python paths, or the user's home. Common dotenv files cause a preflight stop rather than being opened. Gate probes connect directly to loopback and never follow redirects. This protects the gate path; child-process outbound isolation still needs the staging environment's own network restrictions.

Eight local harness tests passed using controlled processes and HTTP responses. No production services or full staging fleet were started for these checks. The existing repository staging manifest describes a local fixture fleet, not a verified separate environment on the owner's servers. The documented Oracle startup exemptions and all owner-path workflows remain open.

## Clean-checkout subprocess check

Re-ran the branch at `6c661b5f92d44f821449eb830751fdab0280648c` from a clean checkout. All eight smoke tests and eight Gemini admission tests passed, along with 19 historical quota assertions in the direct harness. The staging launcher also started and tore down two disposable loopback HTTP fixture processes. With one probe returning 401 while both health checks returned 200, the real gate exited 1; with 2xx probes on both fixtures it exited 0. Both ports closed after each run, and the second JSON report replaced the first. These were fixture processes, not live agents.

The available development computer has no Oracle driver or Redis client installed and did not permit a separate network namespace. The repository's staged recipes are available, but a full owner-server staging run needs a confirmed separate fixture-only target with outbound restrictions. No live hosts, deployment settings, or agent state were changed.
