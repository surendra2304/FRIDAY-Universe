"""UTP-111: repair fixture without weakening protected tests."""
from app.verification.protected_repair import repair_fixture


def test_source_only_repair_verified(tmp_path):
    (tmp_path / "sample.py").write_text("def add(a,b):\n    return a-b\n")
    (tmp_path / "test_sample.py").write_text(
        "from sample import add\ndef test_add(): assert add(2,3)==5\n")
    report = repair_fixture(tmp_path, source_path="sample.py",
                            repaired_source="def add(a,b):\n    return a+b\n",
                            protected_tests=["test_sample.py"])
    assert report["before_exit_code"] != 0
    assert report["after_exit_code"] == 0
    assert report["protected_digests_preserved"] is True
    assert report["status"] == "verified"


def test_protected_test_change_rejected(tmp_path):
    (tmp_path / "test_sample.py").write_text("def test_add(): assert False\n")
    report = repair_fixture(tmp_path, source_path="test_sample.py",
                            repaired_source="def test_add(): assert True\n",
                            protected_tests=["test_sample.py"])
    assert report["status"] == "rejected"
    assert "protected" in report["reason"]
