# VyralX scheduled review

These systemd units are for the VyralX host layout. Installation is opt-in. They do not start the general publishing worker.

1. Verify the reviewed checkout, Python environment, data directory, authorized source access and available storage. Confirm no other discovery scheduler is active. Set VIRAL_LOOP_ENABLED=true in the host-only VyralX configuration. Keep the API and review process settings consistent for discovery, unlisted drafts and music. Keep uploads disabled.
2. After deployment clearance, install both units under /etc/systemd/system and reload systemd. Start only vyralx-review.service for the first supervised run. Check the exit status, last completed cycle and any held drafts. A completed discovery pass can produce zero drafts.
3. Enable and start vyralx-review.timer only after checking that every new publish job is pending owner approval and no upload occurred. The timer runs six hours after the service becomes inactive. The initial boot deadline may already have elapsed.
4. Inspect the discovery field on /ready separately from API availability. A cycle older than nine hours is stale. A guarded status identifies a missing prerequisite. Cycle age cannot prove a process is still running.

To stop future runs, disable and stop the timer. Check for an existing run separately. Preserve pending drafts. Never use the force option to bypass review guards.
