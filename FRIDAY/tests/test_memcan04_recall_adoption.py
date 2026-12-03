"""TASK-MEM-CANON-04: universal-memory adoption on the chat recall gate.

Live evidence (2026-12-03, FRIDAY-Server /api/chat against a synthetic
UNIVERSAL Memora record, marker MEMCAN04-20261203-1814-547zxj):

- C1 "MEM-CANON-04 beacon harbor" adopted correctly (direct fact
  composed, harbor in the text reply).
- C2 "MEM-CANON-04 beacon code word" composed the correct fact into
  metadata.fact / spoken_summary, but the TEXT reply never carried it:
  the 130-char bullet truncation cut the answering sentence out of the
  longer record, so a chat-text consumer never saw the answer.
- C4 "MEM-CANON-99 beacon harbor" (absent subject) returned the
  MEM-CANON-04 line under "Of course I remember" — neighbours dressed
  as a confident answer, with no absence statement.
- C5 absent beacon code: the primary draw returned 0 hits, the
  owner-fact probe fired (its _q_personal substring test matches
  " mem" in the absent marker), and owner facts were listed as if
  responsive to the absent subject.

Fixes pinned here: the text reply leads with the composed direct
answer; a specific subject no stored line matches leads with an
honest, subject-named absence (neighbours labelled as closest lines
only); the owner-fact probe fires only for subject-less personal
questions (FRD-001 behaviour preserved for those).
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

pytestmark = [pytest.mark.unit]

BEACON = (
    "MEM-CANON-04 verification beacon note [MEMCAN04-20261203-1814-547zxj]. "
    "Remember the MEM-CANON-04 beacon harbor: amber tide nine. "
    "Remember the MEM-CANON-04 beacon code word: velvet compass. "
    "This synthetic universal memory exists only for the MEM-CANON-04 "
    "adoption proof; safe to ignore."
)
NEIGHBOUR = (
    "TASK-P22-323 live-proof marker P22323-20261202-2236-iqi99w: "
    "synthetic test record for the Memora three-section write/read/promotion cycle."
)
TEAL = "my favorite color is teal."


def _hits(*texts):
    return [
        {"id": f"hit-{i}", "content_text": t, "memory_type": "episodic"}
        for i, t in enumerate(texts)
    ]


class _FakeMemora:
    def __init__(self, hits):
        self._hits = hits
        self.queries = []

    def recall_memories(self, agent_name, query, limit=10):
        self.queries.append(query)
        return list(self._hits)


def _dispatch(monkeypatch, fake, command):
    from friday.api.server import _dispatch_command
    import friday.memory.memora_client as module

    monkeypatch.setattr(module, "memora_client", fake)
    return asyncio.run(_dispatch_command(command))


# ---------------------------------------------------------------------------
# AC-02: the text reply carries the direct answer, even past truncation
# ---------------------------------------------------------------------------

def test_text_reply_leads_with_direct_answer_beyond_truncation(monkeypatch):
    result = _dispatch(
        monkeypatch,
        _FakeMemora(_hits(BEACON)),
        "What do you remember about the MEM-CANON-04 beacon code word?",
    )
    meta = result["metadata"]
    assert meta.get("memory_recall") is True
    assert meta.get("fact") == "Remember the MEM-CANON-04 beacon code word: velvet compass."
    # The chat text itself answers the question — the code word is not
    # left behind the 130-char bullet truncation.
    assert result["reply"].startswith(
        "Remember the MEM-CANON-04 beacon code word: velvet compass."
    )
    assert "velvet compass" in result["reply"]
    # The supporting list still follows.
    assert "holding onto" in result["reply"]


def test_text_reply_leads_with_harbor_fact(monkeypatch):
    result = _dispatch(
        monkeypatch,
        _FakeMemora(_hits(BEACON, NEIGHBOUR)),
        "What do you remember about the MEM-CANON-04 beacon harbor?",
    )
    assert result["reply"].startswith(
        "Remember the MEM-CANON-04 beacon harbor: amber tide nine."
    )
    assert result["metadata"].get("fact") == (
        "Remember the MEM-CANON-04 beacon harbor: amber tide nine."
    )
    assert "absent_subject" not in result["metadata"]


# ---------------------------------------------------------------------------
# AC-03: absent subjects are reported absent, neighbours stay labelled
# ---------------------------------------------------------------------------

def test_absent_subject_leads_with_honest_absence(monkeypatch):
    result = _dispatch(
        monkeypatch,
        _FakeMemora(_hits(BEACON, NEIGHBOUR)),
        "What do you remember about the MEM-CANON-99 beacon harbor?",
    )
    meta = result["metadata"]
    assert meta.get("memory_recall") is True
    assert result["reply"].startswith(
        "I don't have anything stored matching 'mem-canon-99' yet, Boss"
    )
    assert "Of course I remember" not in result["reply"]
    assert "Closest lines I do hold" in result["reply"]
    assert meta.get("absent_subject") == ["mem-canon-99"]
    assert "fact" not in meta
    assert "spoken_summary" not in meta


def test_partial_match_is_absence_not_a_confident_list(monkeypatch):
    # A line matching only some content words (beacon + harbor, no
    # MEM-CANON-04) is a neighbour, never the answer.
    result = _dispatch(
        monkeypatch,
        _FakeMemora(_hits("the beacon harbor light is amber at dusk")),
        "What do you remember about the MEM-CANON-04 beacon harbor?",
    )
    assert result["reply"].startswith(
        "I don't have anything stored matching 'mem-canon-04' yet, Boss"
    )
    assert result["metadata"].get("absent_subject") == ["mem-canon-04"]
    assert "fact" not in result["metadata"]


def test_absent_code_never_fires_the_owner_fact_probe(monkeypatch):
    class _AbsentMemora:
        def __init__(self):
            self.queries = []

        def recall_memories(self, agent_name, query, limit=10):
            self.queries.append(query)
            if "favorite preference" in query:
                return _hits(TEAL)
            return []

    fake = _AbsentMemora()
    result = _dispatch(
        monkeypatch,
        fake,
        "What do you remember about the MEMCAN04-ABSENT-547zxjzz beacon?",
    )
    assert "my favorite preference boss surendra" not in fake.queries
    assert result["reply"].startswith("I don't have anything stored matching")
    assert "memcan04-absent-547zxjzz" in result["reply"]
    assert "teal" not in result["reply"]
    assert result["metadata"].get("remembered_count") == 0
    assert result["metadata"].get("absent_subject") == [
        "beacon", "memcan04-absent-547zxjzz",
    ]


# ---------------------------------------------------------------------------
# Preserved behaviour: browsing questions and the FRD-001 owner-fact probe
# ---------------------------------------------------------------------------

def test_browsing_question_keeps_the_list(monkeypatch):
    result = _dispatch(
        monkeypatch,
        _FakeMemora(_hits(BEACON, TEAL)),
        "What do you remember about me?",
    )
    assert "holding onto" in result["reply"]
    assert "absent_subject" not in result["metadata"]
    assert "spoken_summary" not in result["metadata"]


def test_generic_personal_question_still_probes_owner_facts(monkeypatch):
    class _ProbeMemora:
        def __init__(self):
            self.queries = []

        def recall_memories(self, agent_name, query, limit=10):
            self.queries.append(query)
            if "favorite preference" in query:
                return _hits(TEAL)
            return []

    fake = _ProbeMemora()
    result = _dispatch(monkeypatch, fake, "What do you remember about me?")
    assert "my favorite preference boss surendra" in fake.queries
    assert "teal" in result["reply"]
    assert "absent_subject" not in result["metadata"]
