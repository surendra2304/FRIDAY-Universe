"""UTP-235: declared ingress vs local manifest, distinct labels."""

from app.ingress_manifest import compare_ingress

AUTH = ["route:private-a", "route:private-b"]


def test_matching_not_called_external_test_or_secure():
    r = compare_ingress(authorized_routes=AUTH, declared=[
        {"route": "route:private-a", "exposure": "private"},
        {"route": "route:private-b", "exposure": "private"},
    ])
    assert r["status"] == "matching"
    assert r["external_test"] is False and r["secure"] is False
    assert r["changes_applied"] == 0


def test_unexpected_public_obsolete_missing_distinct():
    r = compare_ingress(
        authorized_routes=AUTH,
        retired_routes=["route:old"],
        declared=[
            {"route": "route:private-a", "exposure": "private"},
            {"route": "route:public-x", "exposure": "public"},
            {"route": "route:old", "exposure": "private"},
            {"route": "route:no-exposure"},
        ])
    assert r["unexpected_public"] == ["route:public-x"]
    assert r["obsolete_entries"] == ["route:old"]
    assert "route:no-exposure" in r["missing_facts"]
    assert "route:private-b" in r["missing_facts"]
    assert r["status"] == "deviations_found"


def test_missing_manifest_never_secure():
    r = compare_ingress(authorized_routes=AUTH, declared=None,
                        manifest_present=False)
    assert r["status"] == "missing_evidence"
    assert r["secure"] is False
    assert r["missing_facts"] == ["configuration_manifest"]

def test_bare_string_authorized_and_malformed_entry():
    out = compare_ingress(authorized_routes="ab", declared=[{"route": "a", "exposure": "private"}])
    assert out["status"] == "missing_evidence"
    out2 = compare_ingress(authorized_routes=["a"], declared=["route"])
    assert "malformed_entry" in out2["missing_facts"]


def test_manifest_present_string_and_surrogate():
    out = compare_ingress(authorized_routes=["a"], declared=[{"route": "a", "exposure": "private"}], manifest_present="false")
    assert out["status"] == "missing_evidence"
    out2 = compare_ingress(authorized_routes=["bad\ud800"], declared=[])
    assert out2["status"] == "missing_evidence"


def test_surrogate_declared_route_not_echoed():
    out = compare_ingress(authorized_routes=["a"], declared=[
        {"route": "bad\ud800", "exposure": "private"},
        {"route": "a", "exposure": "private"},
    ])
    assert out["matching"] == ["a"]
    assert "unnamed_route" in out["missing_facts"]
    for values in (out["missing_facts"], out["matching"],
                   out["unexpected_public"], out["obsolete_entries"]):
        for value in values:
            value.encode("utf-8")  # must not crash downstream


def test_invalid_retired_routes_named_correctly():
    out = compare_ingress(authorized_routes=["a"],
                          retired_routes=["bad\ud800"], declared=[])
    assert out["status"] == "missing_evidence"
    assert out["missing_facts"] == ["retired_routes"]


def test_empty_against_empty_not_vacuously_matching():
    out = compare_ingress(authorized_routes=[], declared=[])
    assert out["status"] == "missing_evidence"
    assert out["matching"] == []


def test_hostile_mapping_and_iterable_do_not_raise():
    class HostileMap(dict):
        def get(self, key, default=None):
            raise RuntimeError("boom")

    def hostile():
        yield "a"
        raise RuntimeError("boom")

    out = compare_ingress(authorized_routes=["a"], declared=[
        HostileMap(route="a", exposure="private")])
    assert "malformed_entry" in out["missing_facts"]
    assert compare_ingress(authorized_routes=hostile(),
                           declared=[])["status"] == "missing_evidence"
    assert compare_ingress(authorized_routes=["a"],
                           declared=hostile())["status"] == "missing_evidence"


def test_oversize_route_and_dict_authorized_rejected():
    out = compare_ingress(authorized_routes=["a"], declared=[
        {"route": "x" * 1_000_000, "exposure": "private"},
        {"route": "a", "exposure": "private"},
    ])
    assert out["matching"] == ["a"]
    assert all(len(v) <= 256 for v in out["unexpected_public"])
    assert "unnamed_route" in out["missing_facts"]
    out2 = compare_ingress(authorized_routes={"a": 1}, declared=[
        {"route": "a", "exposure": "private"}])
    assert out2["status"] == "missing_evidence"
    assert out2["missing_facts"] == ["authorized_routes"]


def test_conflicting_duplicates_never_matching():
    out = compare_ingress(authorized_routes=["a"], declared=[
        {"route": "a", "exposure": "private"},
        {"route": "a", "exposure": "public"},
    ])
    assert out["matching"] == []
    assert out["unexpected_public"] == ["a"]
    assert out["status"] == "deviations_found"


def test_padded_declared_matches_without_missing_fact():
    out = compare_ingress(authorized_routes=["a"], declared=[
        {"route": " a ", "exposure": " private "}])
    assert out["status"] == "matching"
    assert out["missing_facts"] == []


def test_manifest_present_truthy_non_bool_and_bad_authorized():
    for flag in (1, "no", "false"):
        out = compare_ingress(authorized_routes=["a"], declared=[
            {"route": "a", "exposure": "private"}], manifest_present=flag)
        assert out["status"] == "missing_evidence"
    assert compare_ingress(authorized_routes=None,
                           declared=[])["status"] == "missing_evidence"
    assert compare_ingress(authorized_routes=[["a"]],
                           declared=[])["status"] == "missing_evidence"


def test_hostile_str_subclass_route_and_exposure_rejected():
    class HostileStr(str):
        def strip(self, *a):
            raise RuntimeError("secret-text")
        def __eq__(self, other):
            raise RuntimeError("secret-text")
        def __hash__(self):
            raise RuntimeError("secret-text")
    out = compare_ingress(authorized_routes=["a"], declared=[
        {"route": HostileStr("a"), "exposure": "private"},
        {"route": "a", "exposure": HostileStr("private")}])
    assert "unnamed_route" in out["missing_facts"]
    assert "a" in out["missing_facts"]
    assert "secret-text" not in str(out)
    out2 = compare_ingress(authorized_routes=[HostileStr("a")], declared=[])
    assert out2["status"] == "missing_evidence"
    assert out2["missing_facts"] == ["authorized_routes"]


def test_retired_public_keeps_both_labels():
    out = compare_ingress(authorized_routes=["a"], retired_routes=["old"],
                          declared=[{"route": "a", "exposure": "private"},
                                    {"route": "old", "exposure": "public"}])
    assert out["obsolete_entries"] == ["old"]
    assert out["unexpected_public"] == ["old"]
    assert out["status"] == "deviations_found"


def test_secret_shaped_route_never_echoed():
    secret = "sk-live-1234567890abcdef"
    out = compare_ingress(authorized_routes=["a"], declared=[
        {"route": secret, "exposure": "public"},
        {"route": "a", "exposure": "private"}])
    assert secret not in str(out)
    assert "unnamed_route" in out["missing_facts"]
    out2 = compare_ingress(authorized_routes=[secret], declared=[])
    assert out2["status"] == "missing_evidence"
    assert secret not in str(out2)


def test_shadow_routes_do_not_match():
    # Unicode / zero-width spellings are invalid (unnamed, not echoed);
    # a case variant is a distinct route: unexpected + missing, no match.
    out = compare_ingress(authorized_routes=["route:a"], declared=[
        {"route": "route:\u0430", "exposure": "private"},
        {"route": "route:\u200ba", "exposure": "private"},
        {"route": "ROUTE:A", "exposure": "private"}])
    assert out["matching"] == []
    assert "unnamed_route" in out["missing_facts"]
    assert "route:a" in out["missing_facts"]
    assert out["unexpected_public"] == ["ROUTE:A"]


def test_m16_credential_separator_variants_never_match_or_echo():
    import json as _json
    for bad in ("sk_live_x", "sk.live_x", "sk%2Dlive_x", "ghp.x", "api+key=x", "bearer.x", "github-pat-x", "xoxb_x", "eyJabc.def"):
        result = compare_ingress(authorized_routes=[bad], declared=[{"route": bad, "exposure": "private"}])
        assert result["status"] != "matching", bad
        assert bad not in _json.dumps(result), bad
