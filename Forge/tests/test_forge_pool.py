import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DATABASE_URL", "oracle+oracledb://u:p@host:1521/svc")

from app.memory.db import forge_pool_kwargs


def test_default_pool_is_bounded():
    kwargs = forge_pool_kwargs()
    assert kwargs == {
        "pool_pre_ping": True,
        "pool_size": 5,
        "max_overflow": 5,
        "pool_recycle": 300,
        "pool_timeout": 2,
    }
