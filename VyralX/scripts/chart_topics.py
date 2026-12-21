"""Run from VyralX with python -m scripts.chart_topics IN US for private topic review."""
import argparse
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from app.services.youtube_api_discovery import regional_chart_topics


def collect(service, regions, exclude, history_dir=None, *, now=None):
    if history_dir is None:
        return regional_chart_topics(service, regions, exclude, now=now)
    history = history_dir / "chart-observations.json"
    state = {}
    if history.exists():
        state = json.loads(history.read_text(encoding="utf-8"))
        if not isinstance(state, dict) or not isinstance(state.get("youtube_observations"), dict):
            raise ValueError("Invalid chart history")
    topics = regional_chart_topics(service, regions, exclude, now=now, state=state)
    history_dir.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", dir=history_dir, delete=False) as temp:
        try:
            json.dump({"youtube_observations": state["youtube_observations"]}, temp, allow_nan=False)
            temp.close()
            os.replace(temp.name, history)
        finally:
            Path(temp.name).unlink(missing_ok=True)
    return topics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("regions", nargs="+")
    parser.add_argument("--exclude", action="append", default=[])
    parser.add_argument("--history-dir", type=Path,
                        help="Reuse a dedicated local directory to compare samples 15 min to 24 h apart")
    args = parser.parse_args()
    regions = {s.upper() for s in args.regions}
    if len(regions) > 10 or any(len(r) != 2 or not r.isascii() or not r.isalpha() for r in regions):
        parser.error("Supply up to ten two-letter regions")
    key = os.environ.get("YOUTUBE_DATA_API_KEY")
    if not key:
        parser.error("YOUTUBE_DATA_API_KEY is required")
    from googleapiclient.discovery import build

    try:
        service = build("youtube", "v3", developerKey=key, cache_discovery=False)
        topics = collect(service, regions, set(args.exclude), args.history_dir)
    except Exception as exc:
        parser.error(f"Chart lookup failed ({type(exc).__name__})")
    print(json.dumps(topics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
