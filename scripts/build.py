#!/usr/bin/env python3
"""Rebuild the static API (api/v1) and CSV from data/clubs.json.

Run from the repo root:  python3 scripts/build.py
"""
import csv
import json
import shutil
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
API = ROOT / "api" / "v1"

SUMMARY_FIELDS = ["slug", "name", "city", "province", "country", "lat", "lng", "website", "phone", "email", "club_types"]
CSV_FIELDS = [
    "slug", "name", "city", "province", "country", "location_name", "address", "address2", "postal_code",
    "lat", "lng", "website", "email", "phone", "club_types", "facebook", "instagram", "twitter", "youtube",
    "tiktok", "linkedin", "description", "ice_times", "facilities", "membership_info", "history", "updated",
]


def write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def clean(club: dict) -> dict:
    club = dict(club)
    club["socials"] = {k: v for k, v in (club.get("socials") or {}).items() if v}
    if club["country"] == "CA" and club["province"] == "PEI":
        club["province"] = "PE"
    return club


def main() -> None:
    clubs = sorted((clean(c) for c in json.loads((DATA / "clubs.json").read_text("utf-8"))),
                   key=lambda c: (c["country"], c["province"], c["name"].lower()))
    if API.exists():
        shutil.rmtree(API)

    summaries = [{k: c.get(k) for k in SUMMARY_FIELDS} for c in clubs]
    write(API / "clubs.json", summaries)

    for c in clubs:
        write(API / "clubs" / f"{c['slug']}.json", c)

    by_country = defaultdict(list)
    by_region = defaultdict(list)
    for s in summaries:
        by_country[s["country"]].append(s)
        by_region[(s["country"], s["province"] or "_")].append(s)
    for cc, items in by_country.items():
        write(API / "countries" / f"{cc}.json", items)
    for (cc, region), items in by_region.items():
        write(API / "countries" / cc / f"{region}.json", items)

    write(API / "meta.json", {
        "clubs": len(clubs),
        "countries": {cc: len(v) for cc, v in sorted(by_country.items())},
        "regions": {f"{cc}/{r}": len(v) for (cc, r), v in sorted(by_region.items())},
        "fields": {
            "with_website": sum(1 for c in clubs if c["website"]),
            "with_phone": sum(1 for c in clubs if c["phone"]),
            "with_email": sum(1 for c in clubs if c["email"]),
            "with_coordinates": sum(1 for c in clubs if c["lat"] is not None),
            "with_description": sum(1 for c in clubs if c["description"]),
        },
        "source": "TheCurling.Club directory, exported December 2026",
    })

    with open(DATA / "clubs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        for c in clubs:
            row = {k: c.get(k, "") for k in CSV_FIELDS}
            row["club_types"] = ";".join(c["club_types"])
            for k in ("facebook", "instagram", "twitter", "youtube", "tiktok", "linkedin"):
                row[k] = c["socials"].get(k, "")
            w.writerow(row)

    print(f"{len(clubs)} clubs, {len(by_country)} countries, {len(by_region)} regions")


if __name__ == "__main__":
    main()
