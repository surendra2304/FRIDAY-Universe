"""UTP-069: acknowledged memory writes survive an isolated reload.

A write is acknowledged only after it is persisted (atomic replace);
storage failure raises typed StorageUnavailable and acknowledges
nothing. Reloading from the same path returns each acknowledged
record exactly once.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


class StorageUnavailable(RuntimeError):
    """Typed storage failure: the write was not persisted/acknowledged."""


class DurableMemoryStore:
    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self._records: dict[str, dict[str, Any]] = {}
        if self.path.is_file():
            try:
                self._records = json.loads(self.path.read_text())
            except Exception as exc:
                raise StorageUnavailable(f"store unreadable: {exc}") from exc

    def write(self, *, client_path: str, marker_id: str,
              value: Any) -> dict[str, Any]:
        updated = dict(self._records)
        updated[marker_id] = {"client_path": client_path, "value": value}
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            tmp.write_text(json.dumps(updated, sort_keys=True))
            os.replace(tmp, self.path)
        except Exception as exc:
            raise StorageUnavailable(
                f"write not persisted for {marker_id}: {exc}") from exc
        self._records = updated
        return {"client_path": client_path, "marker_id": marker_id,
                "acknowledged": True, "durable_read_back": self.read(marker_id)}

    def read(self, marker_id: str) -> Any:
        record = self._records.get(marker_id)
        return record["value"] if record else None

    def count(self) -> int:
        return len(self._records)
