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

Finish detection: runner enters a **50 m radius** of the finish point **≥ 1 h after gun time**.  
(More stages to be added as start times are confirmed.)
