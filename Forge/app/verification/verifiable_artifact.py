"""UTP-220: requester-verifiable tool artifact before useful.

Builders and consumers record the same exact artifact digest. The
consumer independently reproduces the known output. A wrong
(lookalike) artifact or failed verification yields an honest failure
with no acceptance and no publication. A claimed build with no
artifact is never useful.
"""

from __future__ import annotations

import hashlib
from typing import Any, Callable


def digest_of(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def handoff(*, artifact: bytes | None, builder_digest: str | None,
            consumer_digest: str | None, run: Callable[[], Any],
            expected_output: Any, verification_passed: bool) -> dict[str, Any]:
    if not artifact or not builder_digest:
        return {"useful": False, "accepted": False, "published": False,
                "reason": "no_artifact", "digest": builder_digest}
    actual = digest_of(artifact)
    if actual != builder_digest or consumer_digest != builder_digest:
        return {"useful": False, "accepted": False, "published": False,
                "reason": "wrong_artifact", "digest": actual}
    if not verification_passed:
        return {"useful": False, "accepted": False, "published": False,
                "reason": "verification_failed", "digest": actual}
    output = run()
    if output != expected_output:
        return {"useful": False, "accepted": False, "published": False,
                "reason": "output_mismatch", "digest": actual,
                "output": output}
    return {"useful": True, "accepted": True, "published": False,
            "reason": "verified", "digest": actual, "output": output,
            "builder_digest": builder_digest,
            "consumer_digest": consumer_digest}
