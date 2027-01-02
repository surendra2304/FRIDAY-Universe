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


def test_m16_apostrophe_in_comment_repairable():
    corrupted = "# don't break\\nx = 1\\ny = 2\n"
    result = repair_source_newlines(corrupted)
    assert result.status == "repaired"
    namespace = {}
    exec(result.source, namespace)
    assert namespace["x"] == 1 and namespace["y"] == 2


def test_m16_literal_newline_in_comment_not_promoted_to_code():
    corrupted = "# note \\n x = 99\ny = 1\\nz = 2\n"
    result = repair_source_newlines(corrupted)
    assert result.status == "repaired"
    namespace = {}
    exec(result.source, namespace)
    assert "x" not in namespace
    assert namespace["y"] == 1 and namespace["z"] == 2


def test_m16_whole_file_comment_assignments_recovered():
    corrupted = "# header\\nx = 1\\ny = 2\n"
    result = repair_source_newlines(corrupted)
    assert result.status == "repaired"
    namespace = {}
    exec(result.source, namespace)
    assert namespace["x"] == 1 and namespace["y"] == 2


def test_m16_lone_surrogate_typed_failure():
    result = repair_source_newlines("x = '\ud800'\\ny = 2\n")
    assert result.status == "failed"
    assert result.parsed is False
    assert result.error


def test_m16_comment_swallow_with_other_code_repaired():
    corrupted = "# c\\nx = 1\ny = 2\n"
    result = repair_source_newlines(corrupted)
    assert result.status == "repaired"
    namespace = {}
    exec(result.source, namespace)
    assert namespace["x"] == 1 and namespace["y"] == 2


def test_m16_comment_swallow_invalid_code_fails_not_valid():
    result = repair_source_newlines("# c\\nx = = 1\ny = 2\n")
    assert result.status == "failed"
    assert result.parsed is False


def test_m16_intended_comment_escape_stays_valid():
    source = "# use \\n escape in strings\nx = 1\n"
    result = repair_source_newlines(source)
    assert result.status == "already_valid"
    assert result.source == source


def test_m16_hostile_str_subclass_typed_no_secret():
    class Hostile(str):
        def __contains__(self, item):
            raise ValueError("SECRET-VALUE")
    result = repair_source_newlines(Hostile("x = 1\n"))
    assert result.status == "failed"
    assert "SECRET" not in str(result)


def test_m16_receipt_tests_passed_forge_rejected_and_size_bounded():
    from app.recovery.source_newlines import SourceNewlineRepair
    try:
        SourceNewlineRepair(status="repaired", source="x=1", parsed=True,
                            tests_passed=True)
    except ValueError:
        pass
    else:
        raise AssertionError("forged receipt accepted")
    result = repair_source_newlines("x = 1\n" + "# pad\n" * 300000)
    assert result.status == "failed"
    assert result.error == "source too large"


def test_m16_all_statement_forms_swallowed_not_valid():
    forms = ["x += 1", "x[0] = 1", "a, b = 1, 2", "assert x", "del x",
             "global x", "raise ValueError()", "pass", "yield 1",
             "(x := 1)", "caf\\u00e9 = 1"]
    for form in forms:
        result = repair_source_newlines(f"# c\\n{form}\ny = 2\n")
        assert result.status in ("repaired", "failed"), form
        assert result.status != "already_valid", form


def test_m16_second_literal_segment_inspected():
    result = repair_source_newlines("# note \\n words \\n x = 1\ny = 2\n")
    assert result.status == "repaired"
    namespace = {}
    exec(result.source, namespace)
    assert namespace["x"] == 1 and namespace["y"] == 2


def test_m16_receipt_field_consistency_validated():
    from app.recovery.source_newlines import SourceNewlineRepair
    for kwargs in (
        {"status": "repaired", "source": "not python = =", "parsed": True},
        {"status": "failed", "source": "x = 1", "parsed": True},
        {"status": "bogus", "source": None, "parsed": False},
    ):
        try:
            SourceNewlineRepair(**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError(kwargs)


def test_m16_expr_forms_and_compound_headers_not_valid():
    forms = ["x[0]", "x.y", "x + 1", "-x", "x if y else z", "lambda: 1",
             "[i for i in y]", "{1, 2}", "'docstring'", "x == 1",
             "not x", "x and y", "elif x:", "except ValueError:",
             "match x:", "case 1:"]
    for form in forms:
        result = repair_source_newlines(f"# c\\n{form}\ny = 2\n")
        assert result.status != "already_valid", form


def test_m16_indented_block_swallow_repaired_with_indent():
    source = "def f():\n    # c\\n    x = 1\n    return x\n"
    result = repair_source_newlines(source)
    assert result.status == "repaired", result
    namespace = {}
    exec(result.source, namespace)
    assert namespace["f"]() == 1


def test_m16_receipt_restored_and_error_validated():
    from app.recovery.source_newlines import SourceNewlineRepair
    for kwargs in (
        {"status": "repaired", "source": "x = 1", "parsed": True,
         "structural_newlines_restored": -5},
        {"status": "repaired", "source": "x = 1", "parsed": True,
         "structural_newlines_restored": "SECRET"},
        {"status": "already_valid", "source": "x = 1", "parsed": True,
         "error": "SECRET-ERROR"},
        {"status": "failed", "source": None, "parsed": False,
         "error": 123},
    ):
        try:
            SourceNewlineRepair(**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError(kwargs)


def test_m16_comparison_prose_exemption_and_receipt_forge():
    from app.recovery.source_newlines import SourceNewlineRepair
    for swallowed in ("alpha == beta", "alpha < beta", "foo and bar == baz"):
        result = repair_source_newlines(f"# c\\n {swallowed}\ny = 2\n")
        assert result.status == "repaired", swallowed
        assert swallowed in result.source
    prose = repair_source_newlines("# use \\n escape in strings\ny = 2\n")
    assert prose.status == "already_valid"
    for kwargs in (
        dict(status="repaired", source="x = 1\n", parsed=True,
             structural_newlines_restored=0),
        dict(status="already_valid", source="# c\\n x = 1\ny = 2\n",
             parsed=True),
    ):
        try:
            SourceNewlineRepair(**kwargs)
            raise AssertionError("expected ValueError")
        except ValueError:
            pass


def test_m16_trailing_comment_swallow_in_indented_block_repairs():
    result = repair_source_newlines(
        "def f():\n    y = 2  # c\\n x = 1\n    return y\n")
    assert result.status == "repaired"
    assert "    x = 1" in result.source


def test_m16_membership_expressions_are_code_and_repaired_receipt():
    from app.recovery.source_newlines import SourceNewlineRepair
    for swallowed in ("alpha not in beta", "alpha in beta in gamma",
                      "alpha and beta in gamma"):
        result = repair_source_newlines(f"# c\\n {swallowed}\ny = 2\n")
        assert result.status == "repaired", swallowed
    prose = repair_source_newlines("# use \\n escape in strings\ny = 2\n")
    assert prose.status == "already_valid"
    try:
        SourceNewlineRepair(status="repaired",
                            source="# c\\n x = 1\ny = 2\n", parsed=True,
                            structural_newlines_restored=1)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_m16_invalid_never_passes():
    result = repair_source_newlines("x = = 1\n")
    assert result.status == "failed" and result.tests_passed is False
