# Continuous FRIDAY qualification

This service runs reviewed fixture work even when no chat is open. It is not an
open-ended coding agent or a production deployment. The first two jobs run
independently: Forge's disposable SQLite graph recovery and scheduler checks,
and Stratex's archived demo-fill replay. It never connects to a venue, sends
messages, changes repository state, or accepts arbitrary jobs or shell commands.

Each job gets an isolated temporary home, no inherited credentials, a 45-second
limit, and a durable receipt tied to a reviewed Git revision and time slot.
Another process cannot claim the same ledger. A restart can replay an interrupted
fixture once; a completed receipt does not run again for that slot. No missed
periods are backfilled. Retained receipts are not production acceptance.

## Run on a disposable staging host

Use a fresh, read-only checkout of the reviewed revision, Python 3.12, a dedicated
virtualenv with `staging/requirements-qualification.txt`, and a writable state
directory outside the checkout. Do not reuse production credentials, checkouts,
databases, or workers.

```sh
python staging/qualification_worker.py --stage-state /path/to/stage-state --once
python staging/qualification_worker.py --stage-state /path/to/stage-state --status
python staging/qualification_worker.py --stage-state /path/to/stage-state
```

A one-shot run is nonzero if either current-slot check did not pass. A continuous
run keeps reporting each lane independently. Its default cadence is five minutes.
State includes failure diagnostics and keeps a rolling 30-day receipt history.

On a designated always-on **non-production** Linux host, run
`friday-qualification.service` with the exact checkout at
`/opt/friday-qualification/current` and the virtualenv at
`/opt/friday-qualification/venv`, or review the equivalent supervisor before
activation. The unit uses a dedicated unprivileged identity and a private network
namespace. Its restart and on-boot behavior take effect only after an operator
enables it. To qualify the installation, check at least two later slots without
a chat, force one supervised restart on staging, then read the ledger for both
lanes. For rollback, disable and stop only this new unit and retain its ledger.

Process proof (about 10–20 seconds):

```sh
python staging/tests/qualification_process_proof.py "$(command -v python)" staging/qualification_worker.py
```
