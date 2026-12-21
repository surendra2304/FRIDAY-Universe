"""Offline Binance USD-M simulation with 4h candles and fixed 8h settlements."""
import math
import pandas as pd


class UnsupportedFundingInterval(ValueError):
    """Settlements cannot be ordered reliably with four-hour exits."""


def attach_funding(bars, marks, rates):
    """Approximate settlement mark with the 4h mark open. Reject incomplete grids."""
    opens = pd.Index(bars.open_time)
    step = 14_400_000
    if (opens.empty or not opens.equals(pd.Index(marks.open_time))
            or opens[0] % step or any(b-a != step for a, b in zip(opens, opens[1:]))):
        raise ValueError("unaligned 4h futures or mark candles")
    # Binance archive observations can trail the boundary by milliseconds.
    times = rates.calc_time
    expected = opens[opens % (2 * step) == 0]
    if not rates.funding_interval_hours.eq(8).all():
        raise UnsupportedFundingInterval("requires fixed 8h funding settlement")
    if (not (times % (2 * step) < 1000).all()
            or not pd.Index(times // (2 * step) * (2 * step)).equals(expected)):
        raise ValueError("missing, duplicate or off-grid funding settlement")
    if not all(math.isfinite(v) and v > 0 for v in marks.open):
        raise ValueError("invalid mark")
    if not all(math.isfinite(v) for v in rates.last_funding_rate):
        raise ValueError("invalid funding")
    aligned = pd.Series(rates.last_funding_rate.to_numpy(), index=expected)
    return bars.assign(
        timestamp=pd.to_datetime(opens, unit="ms", utc=True),
        funding_per_unit=marks.open.to_numpy() * aligned.reindex(opens, fill_value=0).to_numpy(),
    )


def _price_chunk(path):
    """Some 2022 candle files have no header. Preserve their first bar."""
    data = pd.read_csv(path)
    if data.columns[0].isdigit():
        return pd.read_csv(path, header=None, names=[
            "open_time", "open", "high", "low", "close", "volume", "close_time",
            "quote_volume", "count", "taker_buy_volume", "taker_buy_quote_volume", "ignore",
        ])
    return data


def load_archive(directory, symbol, manifest_path=None):
    """Reproduce FU-X49 from the pinned public archives without network access."""
    import hashlib
    import json
    from pathlib import Path

    manifest = json.loads((manifest_path or Path(__file__).with_suffix(".json")).read_text())[symbol]
    frames = {}
    for kind, entries in manifest.items():
        chunks = []
        for name, digest in entries.items():
            path = Path(directory) / kind / name
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f"archive checksum mismatch: {name}")
            chunks.append(pd.read_csv(path) if kind == "fundingRate" else _price_chunk(path))
        frames[kind] = pd.concat(chunks, ignore_index=True)
    # Both price series can have pinned daily supplements. Reject
    # duplicate or missing times after integrating them in time order.
    bars = frames["klines"].sort_values("open_time")
    marks = frames["markPriceKlines"].sort_values("open_time")
    return attach_funding(bars, marks, frames["fundingRate"])


def replay(directory, symbol):
    from demo_validation import _score, _scenarios

    data = load_archive(directory, symbol)
    return {name: _score(data, 150, "trend_reclaim", .005, costs)
            for name, costs in _scenarios().items()}


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory")
    args = parser.parse_args()
    print(json.dumps({symbol: replay(args.directory, symbol)
                      for symbol in ("BTCUSDT", "ETHUSDT", "SOLUSDT")}, indent=2))
