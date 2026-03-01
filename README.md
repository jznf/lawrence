# Project Lawrence

Analysis toolkit for Marathon des Sables 2025 GPS telemetry. The repository keeps:

- `.data/` — raw JSON snapshots fetched from the owaka.live API.
- `docs/` — project documentation, logs, and data source manifests.
- `notebooks/` — Jupyter/Colab notebooks used for exploratory analysis.
- `scripts/` — helper utilities (e.g., `fetch_latest_locations.py`).

Initial goal: transform GPS traces into analyzable pace + stage metrics for all runners, and study characteristics of winners, elites, mid-pack, and DNFs.
