from __future__ import annotations

import pytest

from app.services.test_generation_engine import TestGenerationEngine as GenerationEngine


def test_discovered_function_is_an_explicit_unmeasured_scaffold() -> None:
    session = GenerationEngine().generate_tests("def convert(value):\n    return value")

    assert session.status == "completed"
    assert len(session.tests) == 1
    generated = session.tests[0]
    assert generated.target_function == "convert"
    assert generated.coverage == 0.0
    assert "assert True" not in generated.test_code
    namespace: dict[str, object] = {}
    exec(generated.test_code, namespace)
    with pytest.raises(NotImplementedError, match="add behavioral assertions"):
        namespace[generated.test_name]()
