"""Closed-bar research signals for the isolated paper lab."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Signal:
    side: str
    stop: float
    tp: float


def add_features(frame):
    close = frame.close
    travel = close.diff().abs().rolling(12).sum()
    efficiency = close.diff(12) / travel.where(travel > 0)
    span = frame.high - frame.low
    fast = close.ewm(span=20, adjust=False, min_periods=20).mean()
    slow = close.ewm(span=100, adjust=False, min_periods=100).mean()
    return frame.assign(
        fast=fast, slow=slow, slow_lag=slow.shift(12),
        prior_gap=(close - fast).shift(),
        efficiency=efficiency,
        prior_efficiency=efficiency.shift(),
        typical_range=span.rolling(14).mean().shift(),
        short_range=span.rolling(6).mean().shift(),
        prior_high=frame.high.rolling(20).max().shift(),
        prior_low=frame.low.rolling(20).min().shift(),
        typical_volume=frame.volume.rolling(20).median().shift(),
    )


def _bracket(row, direction):
    distance = 1.5 * row.typical_range
    if not distance > 0:
        return None
    stop = row.close - direction * distance
    target = row.close + direction * 2 * distance
    if min(stop, target) > 0:
        return Signal("BUY" if direction > 0 else "SELL", stop, target)


def efficiency_trend(history):
    """Enter as signed displacement crosses half of total path length."""
    row = history.iloc[-1]
    if row.prior_efficiency <= .5 < row.efficiency:
        return _bracket(row, 1)
    if row.prior_efficiency >= -.5 > row.efficiency:
        return _bracket(row, -1)


def volume_rejection(history):
    """Fade a long wick on unusually high volume and above-average range."""
    row = history.iloc[-1]
    span = row.high - row.low
    if not (span > row.typical_range and row.volume > 1.5 * row.typical_volume > 0):
        return None
    if min(row.open, row.close) - row.low > span / 2:
        return _bracket(row, 1)
    if row.high - max(row.open, row.close) > span / 2:
        return _bracket(row, -1)


def trend_reclaim(history):
    """Trade a 20 EMA recross in the direction of a sloping 100 EMA."""
    row = history.iloc[-1]
    if row.close > row.fast > row.slow > row.slow_lag and row.prior_gap <= 0:
        return _bracket(row, 1)
    if row.close < row.fast < row.slow < row.slow_lag and row.prior_gap >= 0:
        return _bracket(row, -1)


def compression_break(history):
    """Require a high-volume close beyond 20 prior bars after six quiet bars."""
    row = history.iloc[-1]
    if not (row.short_range < .75 * row.typical_range
            and row.typical_volume > 0 and row.volume >= 1.5 * row.typical_volume):
        return None
    if row.close > row.prior_high:
        return _bracket(row, 1)
    if row.close < row.prior_low:
        return _bracket(row, -1)
