#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import requests

API_URL = "https://api.owaka.live/lives/{live_id}/latest_locations"
DEFAULT_LIVE_ID = "a09610b3-1f95-4351-bb2c-32f28d79c8f7"


def fmt(ts: dt.datetime) -> str:
    # API rejects fractional seconds; keep milliseconds .000
    return ts.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def fetch_day(live_id: str, day: dt.date) -> dict:
    start = dt.datetime.combine(day, dt.time.min)
    end = dt.datetime.combine(day, dt.time.max).replace(hour=23, minute=59, second=59)
    params = {
        "startedAt": fmt(start),
        "endedAt": fmt(end),
    }
    resp = requests.get(API_URL.format(live_id=live_id), params=params, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    if "positions" not in data and "data" not in data:
        # Bail early if API returned an error payload
        raise RuntimeError(f"API returned unexpected payload: {json.dumps(data)[:200]}")
    return data


def main():
    parser = argparse.ArgumentParser(description="Fetch Marathon des Sables latest locations")
    parser.add_argument("start", help="start date (YYYY-MM-DD)")
    parser.add_argument("end", help="end date (YYYY-MM-DD)")
    parser.add_argument("--live-id", default=DEFAULT_LIVE_ID)
    parser.add_argument("--out-dir", default=".data")
    args = parser.parse_args()

    start_date = dt.date.fromisoformat(args.start)
    end_date = dt.date.fromisoformat(args.end)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    day = start_date
    while day <= end_date:
        name = f"latest_locations_{day.isoformat()}.json"
        out_path = out_dir / name
        print(f"Fetching {day} -> {out_path}")
        data = fetch_day(args.live_id, day)
        out_path.write_text(json.dumps(data, indent=2))
        day += dt.timedelta(days=1)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"fetch failed: {exc}", file=sys.stderr)
        sys.exit(1)
