"""Root conftest for the FRIDAY Universe monorepo (TASK-REL-161 route (a)).

Follow-up checkpoint 3 (TASK-REL-161 follow-up, remaining 39):
  * FRIDAY / Futuris / Sentinel tests collect whole-repo after the
    agent-root ``__init__.py`` packaging (distinct ``<Agent>.tests.conftest``
    module names) plus the qualification of the few bare imports that
    cannot resolve under the VyralX freeze (Sentinel ``app.services.*`` ->
    ``Sentinel.app.services.*``; FRIDAY / Inference bare ``tests.*`` ->
    ``<Agent>.tests.*`` — the bare name collides with the repo-root
    ``tests/`` namespace package once the agent root is a package).
  * Forge / Inference tests do NOT collect whole-repo and are excluded
    below (``collect_ignore``). Their conftests import bare ``app.core.*``
    and their app trees carry 146 / 140 internal bare-``app`` imports, so
    no qualification can make them collect under the freeze without the
    dual-execution hazard this file documents for VyralX (same module
    executing as both ``app.X`` and ``<Agent>.app.X``). Their collection
    home is tier-1 (agent-dir invocation, bare ``app`` = own tree) — the
    same precedent as ``Inference/app/services/test_generation.py``.
    Verified: ``collect_ignore`` in this file does not affect tier-1 runs
    (the root conftest is not loaded when pytest runs from the agent dir).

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
agent-qualified re-imports (``from Stratex.app.agents import ...``) used by
the non-VyralX REL-161 files resolve. Later ``sys.path`` insertions by
pytest (test basedirs) cannot change an already-imported regular package.

VyralX test files deliberately keep their bare ``app.*`` imports: the
freeze resolves them to VyralX's own tree. Qualifying them (route (a) v1)
made the same module execute twice in one process -- once as ``app.models``
(via the bare imports inside ``VyralX/app/*.py``) and once as
``VyralX.app.models`` -- which breaks SQLAlchemy table registration
(``Table 'sources' is already defined``). The S2 after-retry run proved
it: v1 fixed 92 files but left 30 VyralX files failing on exactly that
duplicate-table error. Only files whose targets do NOT exist under
VyralX's tree carry qualified re-imports (Stratex x3, IntelX x1).
The Stratex/IntelX targets have zero internal bare-``app``
imports, so they execute once. The Inference target
(``app/services/test_generation.py``) stays on BARE imports on purpose:
the REL-026 contracts tests patch
``app.providers.unified_manager.unified_provider_manager.execute``,
so the service must import the same bare-``app`` module identity or
the stub never fires — qualifying it made the service call the real
providers and failed 14 contracts tests (evidence §13). Its bare
imports resolve to Inference's own tree in the tier-1 context because
the agent directory precedes the repo root on ``sys.path`` (PYTHONPATH),
and in whole-repo collection the file cannot collect at all — pytest
derives its module name as ``app.services.test_generation``, which
collides with the VyralX freeze — so its collection home is the
Inference tier-1 invocation
(``.github/workflows/friday-universe-ci.yml``, TASK-REL-161).

Scope: collection-time import resolution only. No service code, no service
config and no runtime behaviour is touched. Test files that import bare
``app.*`` for another agent's modules still fail loudly instead of binding
to VyralX's modules: those need their own agent-qualified re-import (the
Stratex/IntelX files in this leg already carry one).

Follow-up: FRIDAY/src is also on sys.path (below), so the src-layout
`friday` package resolves repo-wide in whole-repo collection
(missing:friday x2). Single identity: the one `src.friday` importer
was re-pointed to `friday.*`, so no module executes twice under two
names.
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

# FRIDAY's own package lives at FRIDAY/src/friday (src layout). The
# FRIDAY/tests conftest inserts FRIDAY/src for its own suite; the
# whole-repo run needs it too, so `friday.*` imports resolve repo-wide
# (TASK-REL-161 follow-up: missing:friday x2).
_FRIDAY_SRC = os.path.join(ROOT, "FRIDAY", "src")
if os.path.isdir(os.path.join(_FRIDAY_SRC, "friday")) and _FRIDAY_SRC not in sys.path:
    sys.path.insert(0, _FRIDAY_SRC)

# Freeze `app` NOW, before any test module can freeze it to another agent.
import app  # noqa: F401  (intentional: pins the bare `app` package)

# TASK-REL-161 follow-up checkpoint 3: Forge/tests and Inference/tests
# cannot collect under the VyralX freeze (see docstring) — their
# collection home is tier-1 (agent-dir invocation, bare `app` = own tree).
collect_ignore = ["Forge/tests", "Inference/tests"]
