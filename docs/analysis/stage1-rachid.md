# Stage 1 Pace – Rachid EL MORABITY (Bib 001)

**Data sources**

- Vehicle roster: `https://api.owaka.live/lives/a09610b3-1f95-4351-bb84-4a280096edc9/vehicles`
- Trackpoints (2025‑04‑06): `https://api.owaka.live/vehicles/c69639df-5bc6-4ef8-9c55-7727d1cc8401/locations?startedAt=2025-04-06T00:00:00.000Z&endedAt=2025-04-06T23:59:59.000Z`
- Raw files stored under `.data/vehicles.json` and `.data/rachid_stage1_locations.json`

**Script**

`scripts/compute_stage1_rachid.py`:

- Sorts Rachid’s day‑1 trackpoints by `locatedAt`
- Recomputes cumulative distance by summing segment-to-segment great circle distances (using matched map points)
- Detects the finish when the runner re‑enters a 100 m radius around the official finish (30° 38.9547′ N, 4° 40.2766′ W) *and* has already covered ≥98 % of the day’s total distance
- Returns two scenarios:
  1. **“User trim”** – forcibly discard anything before 08:30 (per the prompt)
  2. **“Full stage”** – keep the entire track (start inferred from the first fix at 05:18 UTC)

**Results**

| Scenario | Time window (UTC) | Elapsed | Distance | Pace |
| --- | --- | --- | --- | --- |
| User trim @ 08:30 | 08:33 → 09:08 | 00:34:52 | 4.07 km | 8:34 / km |
| Full stage (data-driven) | 05:18 → 09:08 | 03:49:54 | 31.45 km | 7:19 / km |

Notes:

- Trimming everything before 08:30 leaves only the final 4 km because Rachid’s tracker shows ~27 km of progress before 08:30. The “user trim” figures therefore represent only the last section back into bivouac.
- The full-stage view aligns with the tracker’s cumulative distance (~31.5 km) and more closely matches his actual Stage 1 effort.
- If you prefer a different cutoff (e.g., sunrise, gun time, or “first time the cumulative distance starts to increase”), adjust `user_stage_start` in the script.
