from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class ArtifactManifest:
    name: str
    path: str
    size_bytes: int
    sha256: str
    content_type: str


class ArtifactManager:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def store(
        self, name: str, data: bytes, content_type: str = "application/octet-stream"
    ) -> ArtifactManifest:
        path = (self.root / name).resolve()
        path.relative_to(self.root)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        return ArtifactManifest(name, str(path), len(data), digest, content_type)

    def manifest_json(self, artifacts: list[ArtifactManifest]) -> str:
        # A stored name alone is not proof that the delivered bytes are
        # still present. Verify each receipt before serializing the manifest.
        for artifact in artifacts:
            path = Path(artifact.path).resolve()
            path.relative_to(self.root)
            digest = hashlib.sha256()
            size = 0
            try:
                with path.open("rb") as data:
                    for chunk in iter(lambda: data.read(1024 * 1024), b""):
                        digest.update(chunk)
                        size += len(chunk)
            except OSError as exc:
                raise ValueError("Artifact unavailable for manifest") from exc
            if size != artifact.size_bytes or digest.hexdigest() != artifact.sha256:
                raise ValueError("Artifact no longer matches its stored receipt")
        return json.dumps([asdict(a) for a in artifacts], indent=2, sort_keys=True)
