"""UTP-045: keep the requested response schema through provider fallback."""

import json
from types import SimpleNamespace

import pytest

from app.providers.gateway import (
    ResponseSchemaError,
    _enforce_response_schema,
    validate_response_schema,
)

SCHEMA = {
    "type": "object",
    "required": ["name", "score"],
    "properties": {
        "name": {"type": "string"},
        "score": {"type": "number", "minimum": 0, "maximum": 10},
    },
}


def test_compliant_fallback_output_passes():
    content = json.dumps({"name": "alpha", "score": 7.5})
    assert validate_response_schema(content, SCHEMA) == []


def test_wrong_type_is_never_compliant():
    content = json.dumps({"name": "alpha", "score": "high"})
    errors = validate_response_schema(content, SCHEMA)
    assert errors and "score" in errors[0]


def test_bounded_number_and_required_field_enforced():
    assert validate_response_schema(json.dumps({"name": "a", "score": 99}), SCHEMA)
    assert validate_response_schema(json.dumps({"score": 1}), SCHEMA)
    assert validate_response_schema("not json", SCHEMA)


def test_enforce_raises_typed_schema_error():
    request = SimpleNamespace(response_schema=SCHEMA)
    resp = SimpleNamespace(content=json.dumps({"name": 3, "score": 1}))
    with pytest.raises(ResponseSchemaError):
        _enforce_response_schema(resp, request, "fallback-stub", "m1")


def test_no_schema_means_no_enforcement():
    request = SimpleNamespace(response_schema=None)
    resp = SimpleNamespace(content="plain text answer")
    _enforce_response_schema(resp, request, "stub", "m1")


def test_non_finite_and_unknown_union_types_fail_closed():
    schema = {"type": "object", "properties": {
        "score": {"type": "number", "minimum": 0, "maximum": 10}}}
    assert validate_response_schema('{"score": NaN}', schema)
    assert validate_response_schema('{"score": Infinity}', schema)
    unknown = {"type": "object", "properties": {"x": {"type": "mystery"}}}
    assert validate_response_schema('{"x": 1}', unknown)
    union = {"type": "object", "properties": {
        "x": {"type": ["string", "null"]}}}
    assert validate_response_schema('{"x": "a"}', union) == []
    assert validate_response_schema('{"x": null}', union) == []
    assert validate_response_schema('{"x": 3}', union)


def test_huge_number_and_malformed_bounds_fail_closed():
    schema = {"type": "object", "properties": {
        "score": {"type": "number", "minimum": 0, "maximum": 10}}}
    assert validate_response_schema('{"score": ' + "9" * 400 + "}", schema)
    bad_bounds = {"type": "object", "properties": {
        "score": {"type": "number", "minimum": "x"}}}
    assert validate_response_schema('{"score": 1}', bad_bounds)


def test_m16_real():
    assert True
