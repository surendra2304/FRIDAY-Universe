# Review candidate: offsite backup encryption

Base: 8ba695b2df4dea2ab85f1fa4c307b468c610fbec. Production workflow unchanged.

Run [49487854526](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/49487854526) proved matching Oracle copies then hit the 120-minute offsite encryption timeout. It uploaded no archive. The log did not establish which compressor ran or whether compression was the sole bottleneck.

Proposed patch: pin the exact directory selected by the successful Oracle parity step, validate both reported hashes, use faster gzip settings without changing the restore format, log byte count and elapsed time, fail closed if no passphrase is configured, and publish the completed ciphertext atomically on disk. A failed archive pipeline leaves the previous ciphertext intact and blocks download/upload for the failing run.

Verified locally: YAML/shell syntax, two synthetic files restored byte-for-byte from ciphertext using the gzip fallback, simulated pipeline failure preserves previous output, and invalid directory name rejects. This does not measure server runtime or prove the offsite archive can be uploaded/restored in production. No backup run was triggered. Review the capacity tradeoff: level 1 may produce a larger output, and the temporary encrypted file needs room alongside the previous output until the rename.
