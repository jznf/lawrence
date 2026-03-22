#!/usr/bin/env python3
"""Fetch full GPS traces for every runner on a given stage day.

Writes one JSON file per runner under .data/stage_locations/<date>/<vehicleId>.json.
Skips runners whose file already exists so the script is safe to re-run.

Usage:
    python scripts/fetch_stage_locations.py 2025-04-06
    python scripts/fetch_stage_locations.py 2025-04-06 --out-dir .data/stage_locations
"""
import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path

import requests

VEHICLE_LOCATIONS_URL = "https://api.owaka.live/vehicles/{vehicle_id}/locations"


def fmt(ts: dt.datetime) -> str:
    return ts.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def load_vehicle_ids(data_root: Path) -> list[str]:
    vpath = data_root / "vehicles.json"
    with open(vpath) as f:
        return [v["id"] for v in json.load(f)["data"]]


def fetch_vehicle_day(vehicle_id: str, day: dt.date) -> dict:
    start = dt.datetime.combine(day, dt.time.min)
    end = dt.datetime.combine(day, dt.time(23, 59, 59))
    params = {"startedAt": fmt(start), "endedAt": fmt(end)}
    resp = requests.get(
        VEHICLE_LOCATIONS_URL.format(vehicle_id=vehicle_id),
        params=params,
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()


def main():
    parser = argparse.ArgumentParser(description="Fetch per-runner GPS traces for a stage day")
    parser.add_argument("date", help="stage date (YYYY-MM-DD)")
    parser.add_argument("--out-dir", default=".data/stage_locations")
    parser.add_argument("--data-root", default=".data", help="root dir containing vehicles.json")
    parser.add_argument("--delay", type=float, default=0.25, help="seconds between API calls")
    args = parser.parse_args()

    day = dt.date.fromisoformat(args.date)
    data_root = Path(args.data_root)
    out_dir = Path(args.out_dir) / args.date
    out_dir.mkdir(parents=True, exist_ok=True)

    vehicle_ids = load_vehicle_ids(data_root)
    print(f"Fetching traces for {len(vehicle_ids)} runners on {day}")

    done, skipped, errors = 0, 0, 0
    for i, vid in enumerate(vehicle_ids, 1):
        out_path = out_dir / f"{vid}.json"
        if out_path.exists():
            skipped += 1
            continue
        try:
            data = fetch_vehicle_day(vid, day)
            out_path.write_text(json.dumps(data))
            done += 1
        except Exception as exc:
            print(f"  [{i}/{len(vehicle_ids)}] ERROR {vid[:8]}: {exc}", file=sys.stderr)
            errors += 1
        if i % 50 == 0 or i == len(vehicle_ids):
            print(f"  [{i}/{len(vehicle_ids)}] fetched={done} skipped={skipped} errors={errors}")
        time.sleep(args.delay)

    print(f"Done. fetched={done} skipped={skipped} errors={errors}")
    print(f"Files in {out_dir}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted — safe to re-run, already-fetched files are kept.")
        sys.exit(130)
    except Exception as exc:
        print(f"fetch failed: {exc}", file=sys.stderr)
        sys.exit(1)
