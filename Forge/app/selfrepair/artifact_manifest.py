"""UTP-278: artifact manifest readback refuses missing/changed files.

Disposable local fixture store. Metadata is slots-backed and
serializes explicitly (slots objects have no ``__dict__`` to dump).
Readback verifies the stored digest against the current bytes: a
missing file or a same-length byte change returns no valid
manifest. Paths are confined to the artifact root -- an invalid
(out-of-root) path is refused and creates nothing outside the root.
No external delivery and no arbitrary generated code is executed by
this module; the owned arithmetic script is data here.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional


@dataclass(slots=True)
class ArtifactMetadata:
    name: str
    digest: str
    size: int

    def serialize(self) -> dict[str, Any]:
        return {"name": self.name, "digest": self.digest,
                "size": self.size}


class ArtifactStore:
    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self._metadata: dict[str, ArtifactMetadata] = {}

    def _confined(self, name: str) -> Optional[Path]:
        if not isinstance(name, str) or not name.strip() \
                or name.strip() in (".", "./"):
            return None
        root = self.root.resolve()
        candidate = (self.root / name).resolve()
        if candidate == root or root not in candidate.parents:
            return None
        return candidate

    def store(self, name: str, content: bytes) -> dict[str, Any]:
        if not isinstance(content, (bytes, bytearray)):
            return {"stored": False, "reason": "invalid_content"}
        path = self._confined(name)
        if path is None:
            return {"stored": False, "reason": "out_of_root"}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        meta = ArtifactMetadata(
            name=name,
            digest=hashlib.sha256(content).hexdigest(),
            size=len(content))
        self._metadata[name] = meta
        return {"stored": True, "manifest": meta.serialize()}

    def read_manifest(self, name: str) -> dict[str, Any]:
        meta = self._metadata.get(name)
        path = self._confined(name)
        if meta is None or path is None or not path.exists():
            return {"valid": False, "manifest": None,
                    "reason": "missing_file"}
        current = path.read_bytes()
        if hashlib.sha256(current).hexdigest() != meta.digest:
            return {"valid": False, "manifest": None,
                    "reason": "changed_bytes"}
        manifest = meta.serialize()
        json.dumps(manifest)  # must serialize
        return {"valid": True, "manifest": manifest,
                "reason": "digest_verified"}
