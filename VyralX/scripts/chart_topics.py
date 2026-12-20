"""Run from VyralX with python -m scripts.chart_topics IN US for private topic review."""
import argparse
import json
import os

from app.services.youtube_api_discovery import regional_chart_topics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("regions", nargs="+")
    parser.add_argument("--exclude", action="append", default=[])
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
        topics = regional_chart_topics(service, regions, set(args.exclude))
    except Exception as exc:
        parser.error(f"Chart lookup failed ({type(exc).__name__})")
    print(json.dumps(topics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
