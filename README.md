# Project Lawrence

Analysis toolkit for Marathon des Sables 2025 GPS telemetry. The repository keeps:

- `.data/` — raw JSON snapshots fetched from the owaka.live API.
- `docs/` — project documentation, logs, and data source manifests.
- `notebooks/` — Jupyter/Colab notebooks used for exploratory analysis.
- `scripts/` — helper utilities (e.g., `fetch_latest_locations.py`).

Initial goal: transform GPS traces into analyzable pace + stage metrics for all runners, and study characteristics of winners, elites, mid-pack, and DNFs.

## Stage reference

| Stage | Date(s) | Gun time (UTC) | Distance | Finish point |
|-------|---------|----------------|----------|--------------|
| S1 | 2025-04-06 | 08:31:11 | ~32 km | 30° 38.9547′ N, 4° 40.2766′ W |
| S2 | 2025-04-07 | TBD | ~40 km | 30° 43.4658′ N, 4° 19.2426′ W |
| S3 | 2025-04-08 | TBD | ~37 km | 30° 43.5001′ N, 4° 19.2361′ W (loop) |
| S4 (long) | 2025-04-09 – 10 | two-wave | ~82 km | 30° 58.3062′ N, 3° 54.5616′ W |
| S5 | 2025-04-11 | two-wave | ~42 km | 30° 58.4274′ N, 3° 54.6078′ W (loop) |
| S6 (charity) | 2025-04-12 | TBD | ~21 km | 31° 5.3358′ N, 4° 0.1914′ W |

Finish detection: runner enters a **50 m radius** of the finish point, **≥ 1 h after distance-counter reset**.  
Start time per runner is derived from the GPS distance-counter reset (~06:32 UTC for S1).  
S4 uses 250 m radius; S5 and S6 use 150 m radius (GPS route-matching offset).  
S6 is not mandatory — many runners skip it (injured / exhausted).

**Non-runners excluded:** bibs ≥ 1000 (medical patrol) and SP* (spare trackers).  
**Per-stage blacklist:** each stage has a `Sn_BLACKLIST` set in the notebook for manually
excluding transported / medevac runners who appear as outlier finishers.
