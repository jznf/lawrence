import json
from pathlib import Path
from datetime import datetime, timezone
import math

def load_json(path):
    return json.loads(Path(path).read_text())

def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def iso_to_dt(ts):
    return datetime.fromisoformat(ts.replace('Z', '+00:00'))

def fmt_timedelta(td):
    total_seconds = int(td.total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

def fmt_pace(sec_per_km):
    minutes = int(sec_per_km // 60)
    seconds = int(round(sec_per_km % 60))
    if seconds == 60:
        minutes += 1
        seconds = 0
    return f"{minutes:02d}:{seconds:02d} /km"

def compute_metrics(points, stage_start_dt, finish_lat, finish_lon):
    filtered = [p for p in points if iso_to_dt(p['locatedAt']) >= stage_start_dt]
    if len(filtered) < 2:
        return None

    processed = []
    cum_dist = 0.0
    prev_lat, prev_lon = filtered[0]['matchedLocation']['location'][:2]
    for point in filtered:
        lat, lon = point['matchedLocation']['location'][:2]
        if processed:
            cum_dist += max(0.0, haversine(prev_lat, prev_lon, lat, lon))
        processed.append({
            'point': point,
            'dt': iso_to_dt(point['locatedAt']),
            'lat': lat,
            'lon': lon,
            'cum_dist': cum_dist,
        })
        prev_lat, prev_lon = lat, lon

    total_cum = processed[-1]['cum_dist']
    distance_threshold = max(500.0, total_cum * 0.02)
    finish_proc = None
    for proc in processed:
        dist_to_finish = haversine(proc['lat'], proc['lon'], finish_lat, finish_lon)
        if dist_to_finish <= 100 and proc['cum_dist'] >= total_cum - distance_threshold:
            finish_proc = proc
            break
    if finish_proc is None:
        finish_proc = processed[-1]

    start_proc = processed[0]
    elapsed = finish_proc['dt'] - start_proc['dt']
    distance_m = max(0.0, finish_proc['cum_dist'] - start_proc['cum_dist'])
    distance_km = distance_m / 1000
    pace = fmt_pace(elapsed.total_seconds() / distance_km) if distance_km > 0 else None

    return {
        'start_time_utc': start_proc['dt'].isoformat(),
        'finish_time_utc': finish_proc['dt'].isoformat(),
        'elapsed_hms': fmt_timedelta(elapsed),
        'distance_km': round(distance_km, 3),
        'distance_m': round(distance_m, 1),
        'avg_pace': pace,
        'points_used': len(processed),
    }

def main():
    target_vehicle = "c69639df-5bc6-4ef8-9c55-7727d1cc8401"
    user_stage_start = datetime(2025, 4, 6, 8, 30, tzinfo=timezone.utc)
    data = load_json('.data/rachid_stage1_locations.json')['data']
    rachid_points = [p for p in data if p['liveVehicleId'] == target_vehicle]
    if not rachid_points:
        raise SystemExit('No points found for target vehicle')
    rachid_points.sort(key=lambda p: p['locatedAt'])

    finish_lat = 30 + 38.9547/60
    finish_lon = -(4 + 40.2766/60)

    data_start_dt = iso_to_dt(rachid_points[0]['locatedAt'])

    user_metrics = compute_metrics(rachid_points, user_stage_start, finish_lat, finish_lon)
    data_metrics = compute_metrics(rachid_points, data_start_dt, finish_lat, finish_lon)

    summary = {
        'user_trim_start': user_stage_start.isoformat(),
        'data_inferred_start': data_start_dt.isoformat(),
        'metrics_user_trim': user_metrics,
        'metrics_full_stage': data_metrics
    }
    print(json.dumps(summary, indent=2))

if __name__ == '__main__':
    main()
