"""Root conftest for the FRIDAY Universe monorepo (TASK-REL-161 route (a)).

Why this file exists
-------------------
Every agent ships its own ``app/`` package (``VyralX/app``, ``Forge/app``,
...), and five of them contain an ``app/__init__.py``. That makes the bare
name ``app`` a *regular* package: whichever agent directory is first on
``sys.path`` when ``app`` is first imported wins the name for the whole
pytest process, and every other agent's ``app.*`` modules become invisible
(``app.config`` resolves to ``Forge/app/config``, a directory, and
``app.database`` does not resolve at all). Test files that import bare
``app.*`` therefore fail at collection depending on collection order, and
per-agent ``conftest.py`` files cannot fix it: they load after the name is
already frozen.

This conftest runs before any test module loads. It pins the bare ``app``
name to VyralX's tree (VyralX owns the only regular ``app/config.py``,
``app/database.py``, ``app/models.py`` and ``app/worker.py`` repo-wide) by
importing ``app`` eagerly, and puts the repo root on ``sys.path`` so the
agent-qualified re-imports (``from VyralX.app.config import ...``) used by
the REL-161 files resolve. Later ``sys.path`` insertions by pytest (test
basedirs) cannot change an already-imported regular package.

Scope: collection-time import resolution only. No service code, no service
config and no runtime behaviour is touched. Test files that import bare
``app.*`` for another agent's modules still fail loudly instead of binding
to VyralX's modules: those need their own agent-qualified re-import (the
Stratex/IntelX files in this leg already carry one).
"""

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# VyralX owns the unique app.config / app.database / app.models /
# app.worker modules. Put it first so the eager import below freezes the
# bare `app` name to VyralX's tree.
_VYRALX = os.path.join(ROOT, "VyralX")
if os.path.isdir(os.path.join(_VYRALX, "app")) and _VYRALX not in sys.path:
    sys.path.insert(0, _VYRALX)

# Freeze `app` NOW, before any test module can freeze it to another agent.
import app  # noqa: F401  (intentional: pins the bare `app` package)
