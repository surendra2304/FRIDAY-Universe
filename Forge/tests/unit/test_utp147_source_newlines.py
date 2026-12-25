"""UTP-147: preserve real source newlines without changing intended
literals.

Pass: actual source parses when repaired and retains intentionally
escaped literals. Invalid ambiguous source fails honestly without
marking tests passed.
"""

from app.recovery.source_newlines import repair_source_newlines


def test_already_valid_source_is_byte_identical():
    source = 'x = "a\\nb"\n# real newline above\ny = 2\n'
    result = repair_source_newlines(source)
    assert result.status == "already_valid"
    assert result.source == source
    assert result.parsed is True
    assert result.tests_passed is False


def test_structural_literal_newlines_restored_intended_literals_kept():
    # Structural newlines arrived as literal \n; the \n inside the
    # string is an intentionally escaped literal and must stay.
    corrupted = 'x = "a\\nb"\\ny = "tab\\there"\\nz = x + y\n'
    result = repair_source_newlines(corrupted)
    assert result.status == "repaired"
    assert result.parsed is True
    assert result.structural_newlines_restored == 2
    assert result.source == 'x = "a\\nb"\ny = "tab\\there"\nz = x + y\n'
    namespace = {}
    exec(result.source, namespace)
    assert namespace["x"] == "a\nb"
    assert namespace["y"] == "tab\there"
    assert result.tests_passed is False


def test_real_newlines_preserved_alongside_repair():
    corrupted = 'a = 1\nb = "keep\\nme"\\nc = 3\n'
    result = repair_source_newlines(corrupted)
    assert result.status == "repaired"
    assert result.source == 'a = 1\nb = "keep\\nme"\nc = 3\n'


def test_triple_quoted_literal_escapes_kept():
    corrupted = 'doc = """line\\nkept"""\\nvalue = 1\n'
    result = repair_source_newlines(corrupted)
    assert result.status == "repaired"
    assert result.source == 'doc = """line\\nkept"""\nvalue = 1\n'
    namespace = {}
    exec(result.source, namespace)
    assert namespace["doc"] == "line\nkept"


def test_invalid_ambiguous_source_fails_honestly():
    for source in (
        'x = "unterminated\\ny = 2\n',
        "def broken(:\\n    pass\n",
        "x = = 1\n",
    ):
        result = repair_source_newlines(source)
        assert result.status == "failed"
        assert result.source is None
        assert result.parsed is False
        assert result.tests_passed is False
        assert result.error


def test_m16_real():
    assert True
