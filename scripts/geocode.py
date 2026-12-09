#!/usr/bin/env python3
"""Fill in (or, with --all, replace) lat/lng in data/clubs.json using OpenStreetMap's Nominatim.

Run from the repo root on your own computer (needs internet access):
    python3 scripts/geocode.py            # geocode clubs with no coordinates
    python3 scripts/geocode.py --all      # replace every club's coordinates
    python3 scripts/geocode.py --limit 20 # try a few first
    python3 scripts/build.py              # then rebuild the API

Nominatim allows at most one request per second, so all clubs take about 25 minutes.
Progress is saved after every club. Without --all it is safe to stop and run again;
with --all, clubs that already have OpenStreetMap coordinates are skipped on a rerun.
Coordinates from Nominatim are © OpenStreetMap contributors (ODbL).
"""
import argparse
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLUBS = ROOT / "data" / "clubs.json"
USER_AGENT = "curling-clubs-directory/1.0 (https://github.com/skynrlabs/curling-clubs)"


def search(query: str, country: str):
    params = urllib.parse.urlencode({"q": query, "format": "jsonv2", "limit": 1, "countrycodes": country.lower()})
    req = urllib.request.Request(f"https://nominatim.openstreetmap.org/search?{params}", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as res:
        results = json.load(res)
    time.sleep(1.1)
    if results:
        return round(float(results[0]["lat"]), 6), round(float(results[0]["lon"]), 6)
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--all", action="store_true", help="replace existing coordinates too")
    args = ap.parse_args()

    clubs = json.loads(CLUBS.read_text("utf-8"))
    todo = [c for c in clubs if c.get("lat") is None or (args.all and c.get("coords_source") != "osm")]
    if args.limit:
        todo = todo[: args.limit]
    found = 0
    for i, c in enumerate(todo, 1):
        place = ", ".join(p for p in (c["city"], c["province"]) if p)
        queries = [", ".join(p for p in (c["address"], place) if p), f"{c['name']}, {place}", place]
        hit = None
        for q in dict.fromkeys(q for q in queries if q):
            try:
                hit = search(q, c["country"])
            except Exception as exc:  # network hiccup: skip this query
                print(f"  ! {q}: {exc}")
            if hit:
                break
        if hit:
            c["lat"], c["lng"] = hit
            c["coords_source"] = "osm"
            found += 1
        elif args.all:
            c["lat"], c["lng"] = None, None  # drop the old coordinate rather than keep it
        print(f"[{i}/{len(todo)}] {c['slug']}: {hit or 'not found'}")
        CLUBS.write_text(json.dumps(clubs, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Done: {found} of {len(todo)} clubs geocoded.")


if __name__ == "__main__":
    main()
