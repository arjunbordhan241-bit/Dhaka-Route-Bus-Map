#!/usr/bin/env python3
"""Validate data/stops.json and data/routes.json integrity."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STOPS_PATH = ROOT / "data" / "stops.json"
ROUTES_PATH = ROOT / "data" / "routes.json"

def main() -> int:
    stops = json.loads(STOPS_PATH.read_text(encoding="utf-8"))
    routes = json.loads(ROUTES_PATH.read_text(encoding="utf-8"))

    errors = []
    stop_ids = set()
    for i, s in enumerate(stops):
        for key in ("id", "name", "bnName", "lat", "lng", "zone"):
            if key not in s:
                errors.append(f"stops[{i}] missing '{key}'")
        sid = s.get("id")
        if sid in stop_ids:
            errors.append(f"duplicate stop id: {sid}")
        stop_ids.add(sid)
        if not (23.6 <= s.get("lat", 0) <= 24.0 and 90.2 <= s.get("lng", 0) <= 90.6):
            errors.append(f"stop '{sid}' coordinates out of Dhaka bounds")

    route_ids = set()
    for i, r in enumerate(routes):
        for key in ("id", "name", "bnName", "serviceType", "color", "stops"):
            if key not in r:
                errors.append(f"routes[{i}] missing '{key}'")
        rid = r.get("id")
        if rid in route_ids:
            errors.append(f"duplicate route id: {rid}")
        route_ids.add(rid)
        if len(r.get("stops", [])) < 2:
            errors.append(f"route '{rid}' has fewer than 2 stops")
        for sid in r.get("stops", []):
            if sid not in stop_ids:
                errors.append(f"route '{rid}' references unknown stop '{sid}'")

    if errors:
        print("Validation FAILED:")
        for e in errors:
            print("  -", e)
        return 1

    print(f"Validation OK: {len(stops)} stops, {len(routes)} routes verified.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
