"""UTP-183: validate delivered program actual local response contract.

Pass: compatible artifact typed output valid nested genuine empty;
malformed explicit; incompatible decoder fails real fixture despite
mocked green.
"""

from app.delivery.response_contract import validate_response_contract

SCHEMA = {
    "title": "str",
    "count": "int",
    "ratio": "float",
    "ok": "bool",
    "items": [{"name": "str", "tags": ["str"]}],
    "meta": {"note": "str", "empty": "dict"},
}


def _artifact(output, **overrides):
    artifact = {
        "contract_version": "v2",
        "decoder": "local-json-v2",
        "evidence_source": "actual_local",
        "output": output,
    }
    artifact.update(overrides)
    return artifact


def _validate(artifact):
    return validate_response_contract(
        artifact,
        expected_contract_version="v2",
        expected_decoder="local-json-v2",
        schema=SCHEMA,
    )


def test_compatible_typed_nested_and_genuine_empty_valid():
    result = _validate(
        _artifact(
            {
                "title": "",
                "count": 0,
                "ratio": 0,
                "ok": False,
                "items": [],
                "meta": {"note": "", "empty": {}},
            }
        )
    )
    assert result.valid is True
    assert result.decoder_compatible is True
    assert result.reasons == ()

    result = _validate(
        _artifact(
            {
                "title": "done",
                "count": 2,
                "ratio": 0.5,
                "ok": True,
                "items": [{"name": "a", "tags": []}],
                "meta": {"note": "n", "empty": {}},
            }
        )
    )
    assert result.valid is True


def test_malformed_output_fails_explicitly_per_path():
    result = _validate(
        _artifact(
            {
                "title": 3,
                "count": True,
                "ratio": "half",
                "ok": 1,
                "items": [{"tags": "not-a-list"}],
                # meta missing entirely
            }
        )
    )
    assert result.valid is False
    joined = "\n".join(result.reasons)
    for fragment in (
        "output.title: expected str",
        "output.count: expected int, got bool",
        "output.ratio: expected float",
        "output.ok: expected bool",
        "output.items[0].name: missing",
        "output.items[0].tags: expected list",
        "output.meta: missing",
    ):
        assert fragment in joined


def test_incompatible_decoder_fails_real_fixture_despite_mocked_green():
    good_output = {
        "title": "done",
        "count": 1,
        "ratio": 1.0,
        "ok": True,
        "items": [],
        "meta": {"note": "", "empty": {}},
    }
    for overrides in (
        {"decoder": "mock-decoder-v9"},
        {"contract_version": "v1"},
        {"evidence_source": "mock"},
        {"evidence_source": None},
    ):
        result = _validate(_artifact(good_output, **overrides))
        assert result.valid is False
        assert result.decoder_compatible is False
        assert result.reasons


def test_float_rejects_bool_and_non_finite():
    import math

    for bad in (True, False, math.nan, math.inf, -math.inf):
        result = _validate(
            _artifact(
                {
                    "title": "done",
                    "count": 1,
                    "ratio": bad,
                    "ok": True,
                    "items": [],
                    "meta": {"note": "", "empty": {}},
                }
            )
        )
        assert result.valid is False, bad
        assert "output.ratio: expected" in "\n".join(result.reasons)
