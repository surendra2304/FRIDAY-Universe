"""UTP-036: retain evidence without creating a synthetic success on failure."""
from types import SimpleNamespace

import pytest

from intelx.api.grounded_live_research import GroundedDraft, GroundedFinding, synthesize_grounded
from intelx.api.live_research_task import collect_live_brief, run_live_research
from intelx.api.live_research_store import fetch_live_research, persist_live_research

SOURCE_URL = "https://example.org/committee/aspartame"
SOURCE_TEXT = (
    "The Joint Expert Committee on Food Additives reaffirmed that aspartame "
    "is safe to consume within a daily limit of 40 mg/kg of body weight. "
    "The committee found no sufficient reason to change its prior assessment."
)
SUPPORTED = (
    "The committee reaffirmed that aspartame is safe to consume within a "
    "daily limit of 40 mg/kg of body weight."
)
UNSUPPORTED = (
    "The committee confirmed that aspartame causes severe neurological "
    "damage in all adults who consume it."
)
QUOTE = "reaffirmed that aspartame is safe to consume within a daily limit of 40 mg/kg"
HTML = f"<html><body><h1>Committee assessment</h1><p>{SOURCE_TEXT}</p></body></html>"


class _MixedDraftGateway:
    async def complete(self, **kwargs):
        return SimpleNamespace(
            provider="fixture",
            parsed=GroundedDraft(
                findings=[
                    GroundedFinding(statement=SUPPORTED, source_id="source-1", quote=QUOTE),
                    GroundedFinding(statement=UNSUPPORTED, source_id="source-1", quote=QUOTE),
                ],
                insufficient_evidence=False,
            ),
        )


class _Search:
    async def fetch(self, query, max_results=5):
        return [SimpleNamespace(url=SOURCE_URL, title="Committee assessment")]


class _Fetch:
    async def fetch(self, url, max_bytes=1_000_000):
        return SimpleNamespace(status_code=200, content_type="text/html", final_url=url, content=HTML.encode())


@pytest.mark.asyncio
async def test_mixed_draft_keeps_supported_source_and_excludes_unsupported_claim():
    result = await synthesize_grounded(
        "What did the committee conclude about aspartame?",
        [{"source_id": "source-1", "title": "Committee assessment", "url": SOURCE_URL, "text": SOURCE_TEXT}],
        gateway=_MixedDraftGateway(),
    )

    assert result["status"] == "SUCCESS"
    assert [finding["statement"] for finding in result["findings"]] == [SUPPORTED]
    assert result["findings"][0]["citations"][0]["source_id"] == "source-1"
    assert result["findings"][0]["quote"] == QUOTE
    assert result["findings"][0]["entailment_verified"] is True
    assert result["excluded_findings"] == [{"source_id": "source-1", "reason": "low_content_coverage:3/9"}]
    assert all(UNSUPPORTED not in str(finding) for finding in result["findings"])


@pytest.mark.asyncio
async def test_synthesis_failure_retains_and_archives_raw_findings_with_negative_receipt():
    async def fail_after_intake(query, documents):
        assert documents and documents[0]["text"]
        raise RuntimeError("fixture provider failure; secret response omitted")

    async def pipeline():
        return await collect_live_brief(
            "committee aspartame safety", _Search(), _Fetch(), synthesize=fail_after_intake
        )

    envelope = await run_live_research("task_utp036", "committee aspartame safety", pipeline)
    assert envelope["status"] == "DEGRADED"
    assert envelope["result"]["synthesis_status"] == "failed"
    assert envelope["result"]["answer_kind"] == "unsynthesised_raw_findings"
    assert envelope["result"]["question_answered"] is False
    assert envelope["receipt"]["failure_reason"] == "synthesis_failed_cited_findings"
    assert envelope["receipt"]["verification_evidence"]["newly_verified_claims"] == 0
    assert envelope["result"]["findings"]
    assert all(finding["status"] == "source_excerpt" for finding in envelope["result"]["findings"])
    source_ids = {source["id"] for source in envelope["result"]["sources"]}
    cited_ids = {citation["source_id"] for finding in envelope["result"]["findings"] for citation in finding["citations"]}
    assert cited_ids == source_ids
    assert all(citation["source_url"] == SOURCE_URL for finding in envelope["result"]["findings"] for citation in finding["citations"])
    assert UNSUPPORTED not in str(envelope["result"]["findings"])

    persisted = await persist_live_research("task_utp036", "committee aspartame safety", envelope)
    assert persisted is not None
    record = await fetch_live_research(persisted[0])
    assert record is not None
    assert record["status"] == "DEGRADED"
    assert record["synthesis_status"] == "failed"
    assert record["result"]["answer_kind"] == "unsynthesised_raw_findings"
    assert record["result"]["findings"] == envelope["result"]["findings"]
    assert record["receipt"]["failure_reason"] == "synthesis_failed_cited_findings"
    assert record["receipt"]["verification_evidence"]["newly_verified_claims"] == 0
    assert record["receipt"]["verification_evidence"]["durable_run"] is True


@pytest.mark.asyncio
@pytest.mark.parametrize("failure_point", ["draft_metadata", "reverification"])
async def test_failure_after_draft_creation_preserves_only_original_excerpts(
    monkeypatch, failure_point
):
    from intelx.api import grounded_live_research

    if failure_point == "reverification":
        def unavailable(*args, **kwargs):
            raise RuntimeError("fixture verification unavailable")

        monkeypatch.setattr(
            grounded_live_research, "reverify_findings_against_texts", unavailable
        )

    async def draft_then_fail(query, documents):
        class LocalGateway:
            async def complete(self, **kwargs):
                source_id = documents[0]["source_id"]
                return SimpleNamespace(
                    provider="fixture",
                    parsed=GroundedDraft(
                        findings=[GroundedFinding(
                            statement=SUPPORTED, source_id=source_id, quote=QUOTE
                        )],
                        insufficient_evidence=False,
                    ),
                )

        draft = await synthesize_grounded(query, documents, gateway=LocalGateway())
        assert draft["status"] == "SUCCESS"
        assert [item["statement"] for item in draft["findings"]] == [SUPPORTED]
        if failure_point == "draft_metadata":
            draft.pop("quotes_verified")
        return draft

    result = await collect_live_brief(
        "committee aspartame safety", _Search(), _Fetch(), synthesize=draft_then_fail
    )
    assert result["status"] == "DEGRADED"
    assert result["answer_kind"] == "unsynthesised_raw_findings"
    expected_reason = "synthesis_KeyError" if failure_point == "draft_metadata" else "synthesis_RuntimeError"
    assert result["synthesis_error"]["reason"] == expected_reason
    assert result["findings"]
    assert all(finding["status"] == "source_excerpt" for finding in result["findings"])
    assert all(finding["statement"] in SOURCE_TEXT for finding in result["findings"])
    assert SUPPORTED not in result["text_response"]
    assert not result.get("quotes_verified")
    assert not result.get("semantic_entailment_verified")
