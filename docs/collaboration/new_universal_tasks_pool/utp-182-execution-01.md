# UTP-182 Forge: prevent invalid loop samples from falsifying health evidence

[Review-branch change](https://github.com/surendra2304/FRIDAY-Universe/commit/cbe73bc22e097c4cb11e6fa27233dbed07060162)

Two cases failed against the pinned sampler: non-finite inputs could populate an empty sampler with apparent measurements, and invalid values could displace a real stall and make the status snapshot invalid JSON. The fix ignores invalid measurements without counting them, while preserving real finite lag and the existing bounded window.

Three offline cases pass after the patch: invalid-only samples stay unknown, invalid values do not evict a measured stall, and the actual async sampler observes a deterministic 400 ms fixture stall then stops. Run the tests from Forge with `python -m unittest discover -s tests/unit -p test_lag_sampler_finite.py`.

This is a **component repair**, not proof of the deployed status route, a real load test, or a deployment. UTP-201 captures the remaining route-level check separately.
