"""UTP-093 probe: dated baseline comparison. Run from Futuris/."""
import sys
from datetime import date, timedelta

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from futuris.services.baseline_comparison import compare
except ImportError:
    compare = None

check("baseline comparison API exists", compare is not None)
if compare:
    start = date(2026, 12, 1)

    def dated(values, offset=0):
        return [(start + timedelta(days=offset + i), value)
                for i, value in enumerate(values)]

    result = compare(training=dated([10, 12, 11, 13]),
                     holdout=dated([12, 12, 13], 4))
    worse = compare(training=dated([0, 0, 30]), holdout=dated([30, 30], 3))
    short = compare(training=dated([10]), holdout=dated([11], 1))
    bare = compare(training=[13, 11, 12, 10], holdout=[12, 12, 12])
    reversed_days = compare(training=list(reversed(dated([10, 12, 11, 13]))),
                            holdout=dated([12, 12, 13], 4))
    secret = "sk-" + "A" * 32
    secret_units = compare(training=dated([1, 2, 3]), holdout=dated([2], 3),
                           units=secret)
    long_units = compare(training=dated([1, 2, 3]), holdout=dated([2], 3),
                         units="x" * 1_000_000)

    class EvilList(list):
        def __iter__(self):
            raise RuntimeError(secret)

    hostile = compare(training=EvilList(dated([1, 2, 3])),
                      holdout=dated([2], 3))
    print(result)
    check("count/coverage/units/errors reported",
          result["sample_count"] == 3 and "3/3" in result["coverage"]
          and result["units"] == "follow-ups/day"
          and result["holdout_days"] == ["2026-12-05", "2026-12-06",
                                          "2026-12-07"])
    check("same held-out days both methods",
          result["model"]["mae"] >= 0 and result["baseline"]["mae"] >= 0)
    check("insufficient series abstains", short["abstained"] is True)
    check("worse result no skill claimed",
          worse["skill_claimed"] is False and worse["beats_baseline"] is False)
    check("bare values without day identities refused",
          bare["status"] == "invalid_request"
          and bare["reason"] == "day_identities_required")
    check("reversed days refused",
          reversed_days["status"] == "invalid_request")
    check("secret units refused without echo",
          secret_units["status"] == "invalid_request"
          and secret_units["units"] is None
          and secret not in repr(secret_units))
    check("unbounded units refused",
          long_units["status"] == "invalid_request"
          and long_units["units"] is None)
    check("hostile container typed-refused without echo",
          hostile["status"] == "invalid_request"
          and secret not in repr(hostile))
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
