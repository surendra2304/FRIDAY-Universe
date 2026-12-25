"""UTP-176: corrected fact removed from stale search-result cache."""

from memora_upgrade.stale_search_cache import StaleSearchCacheFixture


def _fixture():
    fx = StaleSearchCacheFixture()
    assert fx.add(record_id="target",
                  text="project codename alpha launch friday")["accepted"]
    assert fx.add(record_id="near-1",
                  text="project codename alpha launch monday")["accepted"]
    assert fx.add(record_id="near-2",
                  text="project codename alpha review friday")["accepted"]
    return fx


def test_correction_purges_stale_cached_version():
    fx = _fixture()
    warm = fx.search("alpha launch friday")
    assert warm["cache"] == "miss"
    assert any(r["record_id"] == "target" and r["revision"] == 1
               for r in warm["results"])
    receipt = fx.correct(
        record_id="target",
        new_text="project codename beta launch friday")
    assert receipt["accepted"] and receipt["revision"] == 2
    assert receipt["purged_cache_entries"] >= 1
    old = fx.search("alpha launch friday")
    assert all(not (r["record_id"] == "target" and r["revision"] == 1)
               for r in old["results"])
    assert all("alpha" not in r["text"] for r in old["results"]
               if r["record_id"] == "target")


def test_corrected_record_and_near_matches_discoverable_after_reopen():
    fx = _fixture()
    fx.search("alpha launch")
    fx.correct(record_id="target",
               new_text="project codename beta launch friday")
    reopened = fx.reopen()
    new = reopened.search("beta launch friday")
    assert new["results"][0]["record_id"] == "target"
    assert new["results"][0]["revision"] == 2
    assert new["results"][0]["scope"] == "fixture"
    near = reopened.search("alpha project codename")
    ids = {r["record_id"] for r in near["results"]}
    assert {"near-1", "near-2"} <= ids


def test_scope_isolation_and_invalid_inputs_never_crash():
    fx = _fixture()
    fx.add(record_id="other-scope", text="beta launch friday",
           scope="other")
    result = fx.search("beta launch friday")
    assert all(r["scope"] == "fixture" for r in result["results"])
    assert fx.search("")["status"] == "invalid_query"
    assert fx.search(None)["status"] == "invalid_query"
    assert fx.search(["alpha"])["status"] == "invalid_query"
    assert fx.correct(record_id="target", new_text="")["accepted"] is False
    assert fx.correct(record_id="missing",
                      new_text="beta")["accepted"] is False
    assert fx.add(record_id="bad", text=123)["accepted"] is False


def test_empty_result_cache_never_hides_later_add():
    fx = StaleSearchCacheFixture()
    empty = fx.search("alpha launch")
    assert empty["results"] == []
    assert fx.add(record_id="late", text="alpha launch friday")["accepted"]
    found = fx.search("alpha launch")
    assert [r["record_id"] for r in found["results"]] == ["late"]
    # And a partial cached result must not hide a later near-match add.
    assert fx.add(record_id="later", text="alpha launch monday")["accepted"]
    ids = {r["record_id"] for r in fx.search("alpha launch")["results"]}
    assert ids == {"late", "later"}


def test_correction_recomputes_complete_result_not_partial_hit():
    # Muse 3 sequence: corrected record still matches the warmed
    # query; a partial-cache hit must not hide it.
    fx = _fixture()
    warm = fx.search("alpha launch friday")
    assert warm["cache"] == "miss"
    receipt = fx.correct(
        record_id="target",
        new_text="project codename beta launch friday")
    assert receipt["accepted"] and receipt["revision"] == 2
    again = fx.search("alpha launch friday")
    assert again["cache"] == "miss"
    by_id = {r["record_id"]: r for r in again["results"]}
    assert by_id["target"]["revision"] == 2
    assert "beta" in by_id["target"]["text"]
    assert {"near-1", "near-2"} <= set(by_id)


def test_padded_ids_and_huge_revision_rejected_or_normalized():
    fx = _fixture()
    assert fx.add(record_id=" target ",
                  text="alpha launch")["accepted"] is False
    assert fx.correct(record_id=" target ",
                      new_text="beta launch friday")["accepted"]
    assert fx.add(record_id="huge", text="alpha",
                  revision=10 ** 400)["accepted"] is False
