# Curling Clubs Directory

The club directory gathered for TheCurling.Club: **1,440 curling clubs in 14 countries**, saved when the site closed in December 2026.

| Country | Clubs | | Country | Clubs |
|---|---|---|---|---|
| Canada (CA) | 935 | | Norway (NO) | 23 |
| United States (US) | 230 | | Switzerland (CH) | 16 |
| United Kingdom (GB) | 144 | | Germany (DE) | 15 |
| New Zealand (NZ) | 35 | | Sweden (SE) | 13 |
| Denmark (DK) | 10 | | Finland (FI) | 9 |
| Netherlands (NL) | 7 | | Australia, Belgium, France | 1 each |

Of the 1,440 clubs, 1,364 have map coordinates, 916 have a phone number, 913 have a website, 255 have an email address and 52 have a written description.

## What's in here

```
data/
  clubs.json        every club, all fields (the source of truth)
  clubs.csv         the same clubs as a spreadsheet
api/v1/
  meta.json                     counts by country and region
  clubs.json                    short summary of every club
  clubs/{slug}.json             one club, all fields
  countries/{CC}.json           summaries for one country, e.g. CA.json
  countries/{CC}/{REGION}.json  summaries for one province or state, e.g. CA/ON.json
scripts/
  build.py          rebuilds api/ and clubs.csv from data/
  geocode.py        fills in missing map coordinates from OpenStreetMap
```

## Using it as an API

The `api/v1` folder is a read-only JSON API made of plain files, so anything that can serve static files can host it. That includes GitHub Pages, Cloudflare Pages and raw.githubusercontent.com (when the repo is public).

```
GET /api/v1/clubs.json
GET /api/v1/clubs/abbotsford-curling-club.json
GET /api/v1/countries/CA/ON.json
GET /api/v1/meta.json
```

To change the data, edit `data/clubs.json`, then run:

```
python3 scripts/build.py
```

## Club fields

| Field | Notes |
|---|---|
| `slug` | Unique ID, also the file name in `api/v1/clubs/` |
| `name`, `city`, `province`, `country` | `province` is a province, state or region code; `country` is ISO 3166-1 alpha-2 |
| `location_name`, `address`, `address2`, `postal_code` | Street address, where known |
| `lat`, `lng` | Map coordinates from OpenStreetMap (null for 76 clubs; `scripts/geocode.py` fills in missing ones) |
| `website`, `website_platform` | Club website and the platform it appears to run on |
| `email`, `phone` | The club's public contact details |
| `club_types` | Any of `recreational`, `competitive`, `learn-to-curl`, `mens`, `womens`, `mixed`, `seniors`, `youth`, `wheelchair` |
| `socials` | Facebook, Instagram, X/Twitter, YouTube, TikTok and LinkedIn links, where known |
| `description`, `ice_times`, `membership_info`, `history` | May contain simple HTML; filled in for only a few clubs |
| `facilities` | Comma-separated list |
| `updated` | Date the listing was last changed |

## Not included

To protect people's privacy, this repo contains no user accounts, member or follower lists, club manager names, board member names, claims, chat messages or uploaded photos, and none of the content club managers wrote for their pages.

## Licence

The data in `data/` and `api/` is available under the [Open Database License (ODbL) v1.0](https://opendatacommons.org/licenses/odbl/1-0/). You can use, share and build on it, as long as you credit this directory and share any improved version of the database under the same licence.

Contains information from OpenStreetMap, © OpenStreetMap contributors.

The scripts in `scripts/` are under the MIT License. See [LICENSE](LICENSE) for details.
