"""CRM demand forecast vs simple time-ordered baseline (UTP-093).

Gap this closes: a forecast could be reported as skill with no
like-for-like baseline, holdout leakage, or an insufficient series
silently scored.

Observations are bound to explicit calendar-day identities.  Each
observation is either a ``(day, value)`` pair, where ``day`` is an
exact ``datetime.date`` or a canonical ``YYYY-MM-DD`` string, or a bare
value accompanied by the matching ``training_days`` / ``holdout_days``
sequence.  Bare values without day identities are refused: ordering,
duplicate days, train/holdout overlap and coverage are checked from the
identities themselves, never trusted from list position alone.

The model (training mean) and last-observation baseline are fit only on
training days strictly before every holdout day and scored over the same
dated holdout days.  Insufficient history abstains; a worse result is
reported as worse, never as skill.  Synthetic consent-free counts only;
no CRM action.
"""

from __future__ import annotations

import math
import re
import unicodedata
from datetime import date

MIN_TRAINING = 3
MAX_TRAINING = 3660
MAX_HOLDOUT = 366
MAX_VALUE = 1e15
MAX_UNITS_LENGTH = 48

_DAY_RE = re.compile(r"\d{4}-\d{2}-\d{2}\Z")
# Bounded unit grammar: a short lowercase noun phrase per day, e.g.
# "follow-ups/day".  Anything outside the grammar -- including
# credential-shaped text -- is refused whole and never echoed.
_UNITS_RE = re.compile(r"[a-z][a-z0-9]*(?:[-_][a-z0-9]+)*/day\Z")
_CREDENTIAL_SEGMENTS = frozenset(
    {"secret", "token", "password", "passwd", "credential", "credentials",
     "apikey", "auth", "bearer", "private", "key"}
)


def _clean_units(units):
    """Return the canonical unit label, or None if not allowlisted."""
    if type(units) is not str or not 1 <= len(units) <= MAX_UNITS_LENGTH:
        return None
    try:
        folded = unicodedata.normalize("NFKC", units).strip().casefold()
    except (ValueError, UnicodeError):
        return None
    folded = re.sub(r"\s+", " ", folded)
    folded = folded.replace(" per ", "/").replace(" / ", "/")
    if len(folded) > MAX_UNITS_LENGTH or not _UNITS_RE.fullmatch(folded):
        return None
    numerator = folded[: -len("/day")]
    segments = re.split(r"[-_]", numerator)
    if any(segment in _CREDENTIAL_SEGMENTS for segment in segments):
        return None
    # Compact / digit-suffixed / split-letter credential shapes must not
    # slip past the segment-exact screen: privatekey, secret1, apikey1
    # and s-e-c-r-e-t are refused, while benign secretary, follow-ups
    # and leads keep passing.
    compact = re.sub(r"[^a-z]", "", numerator)
    if compact in {
            "privatekey", "apikey", "accesstoken", "authtoken",
            "clientsecret", "signingkey", "sessiontoken",
            "refreshtoken", "bearertoken", "secretkey"}:
        return None
    if any(re.fullmatch(
            r"(?:secret|token|password|passwd|credential|credentials|"
            r"apikey|auth|bearer|private|key)[0-9]+", segment)
            for segment in segments):
        return None
    singles = "".join(segment for segment in segments if len(segment) == 1)
    if singles in _CREDENTIAL_SEGMENTS or singles in {
            "privatekey", "apikey", "accesstoken", "authtoken"}:
        return None
    return folded


def _parse_day(day):
    """Return an exact calendar date, or None for anything else."""
    if type(day) is date:
        return day
    if type(day) is not str or len(day) != 10 or not _DAY_RE.fullmatch(day):
        return None
    try:
        parsed = date.fromisoformat(day)
    except ValueError:
        return None
    return parsed if parsed.isoformat() == day else None


def _valid_value(value):
    if type(value) is int:
        return 0 <= value <= MAX_VALUE
    if type(value) is float:
        return math.isfinite(value) and 0.0 <= value <= MAX_VALUE
    return False


def _bind(series, days, limit):
    """Bind a series to day identities.

    Returns ``(observations, error)`` where observations is a list of
    ``(date, float)`` in caller order, or ``(None, reason)``.  Only exact
    built-in containers/values are touched, so hostile subclasses are
    refused by type without invoking any caller code.
    """
    if type(series) not in (list, tuple) or len(series) > limit:
        return None, "series_not_exact_bounded_sequence"
    if days is not None and (type(days) not in (list, tuple)
                             or len(days) != len(series)):
        return None, "day_identities_do_not_match_series"
    observations = []
    for index, entry in enumerate(series):
        if type(entry) in (list, tuple):
            if days is not None or len(entry) != 2:
                return None, "ambiguous_observation"
            day, value = entry[0], entry[1]
        else:
            if days is None:
                return None, "day_identities_required"
            day, value = days[index], entry
        parsed_day = _parse_day(day)
        if parsed_day is None:
            return None, "invalid_day_identity"
        if not _valid_value(value):
            return None, "invalid_value"
        observations.append((parsed_day, float(value)))
    for previous, current in zip(observations, observations[1:]):
        if current[0] <= previous[0]:
            return None, "days_not_strictly_increasing"
    return observations, None


def _receipt(status, *, training_count, holdout_count, units, reason=None):
    receipt = {
        "status": status,
        "abstained": True,
        "training_count": training_count,
        "holdout_count": holdout_count,
        "units": units,
        "skill_claimed": False,
        "beats_baseline": False,
    }
    if reason is not None:
        receipt["reason"] = reason
    return receipt


def _count(series):
    return len(series) if type(series) in (list, tuple) else 0


def compare(*, training, holdout, training_days=None, holdout_days=None,
            units: str = "follow-ups/day") -> dict:
    """Score model vs last-observation baseline on the same dated holdout.

    ``training`` / ``holdout`` hold ``(day, value)`` pairs, or bare values
    with ``training_days`` / ``holdout_days`` supplying the identities.
    Days must be strictly increasing within each series and every
    training day must precede every holdout day.
    """
    units_clean = _clean_units(units)
    if units_clean is None:
        return _receipt("invalid_request", training_count=_count(training),
                        holdout_count=_count(holdout), units=None,
                        reason="units_not_allowlisted")
    training_obs, error = _bind(training, training_days, MAX_TRAINING)
    if error is not None:
        status = "invalid_series" if error == "invalid_value" else "invalid_request"
        return _receipt(status, training_count=_count(training),
                        holdout_count=_count(holdout), units=units_clean,
                        reason=error)
    holdout_obs, error = _bind(holdout, holdout_days, MAX_HOLDOUT)
    if error is not None:
        status = "invalid_series" if error == "invalid_value" else "invalid_request"
        return _receipt(status, training_count=len(training_obs),
                        holdout_count=_count(holdout), units=units_clean,
                        reason=error)
    if len(training_obs) < MIN_TRAINING or not holdout_obs:
        return _receipt("insufficient_history",
                        training_count=len(training_obs),
                        holdout_count=len(holdout_obs), units=units_clean,
                        reason="insufficient_dated_history")
    if training_obs[-1][0] >= holdout_obs[0][0]:
        return _receipt("invalid_request", training_count=len(training_obs),
                        holdout_count=len(holdout_obs), units=units_clean,
                        reason="training_day_not_before_holdout")

    training_values = [value for _, value in training_obs]
    holdout_values = [value for _, value in holdout_obs]
    n = len(holdout_values)
    model_forecast = math.fsum(value / len(training_values)
                               for value in training_values)
    baseline_forecast = training_values[-1]
    model_mae = math.fsum(abs(model_forecast - value) / n
                          for value in holdout_values)
    baseline_mae = math.fsum(abs(baseline_forecast - value) / n
                             for value in holdout_values)
    if not all(math.isfinite(x)
               for x in (model_forecast, model_mae, baseline_mae)):
        return _receipt("invalid_series", training_count=len(training_obs),
                        holdout_count=n, units=units_clean,
                        reason="nonfinite_result")

    holdout_span = (holdout_obs[-1][0] - holdout_obs[0][0]).days + 1
    beats = model_mae < baseline_mae and n >= 3
    return {
        "status": "compared",
        "abstained": False,
        "sample_count": n,
        "training_count": len(training_obs),
        "training_days": [day.isoformat() for day, _ in training_obs],
        "holdout_days": [day.isoformat() for day, _ in holdout_obs],
        "coverage": (f"{n}/{n} supplied holdout days scored for both "
                     f"methods; holdout span {holdout_span} calendar "
                     f"days, {holdout_span - n} without observations"),
        "units": units_clean,
        "model": {"forecast": model_forecast, "mae": model_mae},
        "baseline": {"method": "last_observation",
                     "forecast": baseline_forecast, "mae": baseline_mae},
        "leakage": ("none: last training day "
                    f"{training_obs[-1][0].isoformat()} precedes first "
                    f"holdout day {holdout_obs[0][0].isoformat()}"),
        "beats_baseline": beats,
        "skill_claimed": beats,
        "verdict": ("model beats baseline on this holdout" if beats
                    else "model does not beat baseline; no skill claimed"),
    }
