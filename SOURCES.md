# Data sources

Every number in this project comes from the files below. None of them are stored in this repository: download them into `data/raw/` with the commands in the [README](README.md#️-how-to-run).

Each file's SHA-256 fingerprint is saved in [`checksums.sha256`](checksums.sha256) by `record_sources.py`. A fingerprint changes if even one byte of the file changes, so it shows whether you have exactly the same edition. `check_data.py` stops if the KVB PDF does not match.

## 1. KVB Versorgungsatlas Hausärzte (main data)

| | |
|---|---|
| Publisher | Kassenärztliche Vereinigung Bayerns (KVB) |
| URL | https://www.kvb.de/fileadmin/kvb/Ueber-uns/Versorgungssituation/Versorgungsatlas/KVB-Versorgungsatlas-Hausaerzte.pdf |
| Edition used | August 2026, 442 pages, 48.4 MB (PDF metadata: created 27 Jul 2026, last modified 25 Aug 2026) |
| Downloaded on | _add date_ |
| Data as of | Doctor register 7 Aug 2026; inhabitants 31 Dec 2025 (Bayerisches Landesamt für Statistik), as printed on each page |
| Verified | 7 Dec 2026: rebuilding `data/processed/bavaria_areas.csv` from this file gives a byte-identical table, and `tests/test_extraction.py` confirms all 2,244 numbers with a second PDF reader |
| Saved as | `data/raw/kvb_hausaerzte_2026.pdf` |
| Used by | `build_table.py` → `data/processed/bavaria_areas.csv` |
| Licence | No open licence is stated. The content belongs to the KVB. The PDF is not redistributed here. |

**Important:** the KVB replaces this PDF at the same URL when a new edition comes out. Downloading it again later may give different numbers, and `check_data.py` will then stop with a fingerprint error.

## 2. GeoNames: towns in Germany (map positions)

| | |
|---|---|
| Publisher | GeoNames |
| URL | https://download.geonames.org/export/dump/DE.zip |
| Edition used | Daily export; the file has no edition number |
| Downloaded on | 6 Dec 2026 |
| Saved as | `data/raw/DE.txt` (unzipped from `DE.zip`) |
| Used by | `locate_areas.py` → `data/processed/area_locations.csv` |
| Licence | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

## 3. deutschlandGeoJSON: state and district borders (map background)

| | |
|---|---|
| Publisher | isellsoap/deutschlandGeoJSON on GitHub |
| URLs | https://raw.githubusercontent.com/isellsoap/deutschlandGeoJSON/main/2_bundeslaender/3_mittel.geo.json<br>https://raw.githubusercontent.com/isellsoap/deutschlandGeoJSON/main/4_kreise/3_mittel.geo.json |
| Edition used | `main` branch; no version number |
| Downloaded on | 6 Dec 2026 |
| Saved as | `data/raw/bundeslaender.geojson`, `data/raw/kreise.geojson` |
| Used by | `make_map.py` → `figures/risk_map.png` |
| Licence | Not stated: the repository has no licence file (checked 7 Dec 2026). Its README names [DIVA-GIS](http://www.diva-gis.org/gdata) as the original source. Only used for the background drawing, never for numbers. |

## 4. Official decisions of the regional committee (official status)

| | |
|---|---|
| Publisher | Kassenärztliche Vereinigung Bayerns (KVB), on behalf of the Landesausschuss der Ärzte und Krankenkassen in Bayern |
| Collected in | `data/manual/official_decisions.csv` (one row per decision, with the URL of its source document) and `data/manual/kvb_funded_areas.csv` |
| Sources | 9 KVB announcements of funding programmes (May 2022 to June 2026), 3 programme documents, 2 committee decisions on admission restrictions (2 Feb and 7 Aug 2026), 2 KVB press releases (June 2024, June 2026) and the KVB page listing funded areas |
| Collected on | 7 Dec 2026 |
| Used by | `official_status.py` → `data/processed/official_status.csv` |
| Licence | Official announcements; quoted as facts with their source |

How it was collected: the committee publishes no single list of under-supplied areas. Each finding appears in the KVB announcement of the funding programme that follows it, so every announcement from 2022 to 2026 was read, plus the programme document of every currently funded area. Press releases were used only for findings that were lifted. Findings from before 2022 come from the programme documents that still cite them.

Limits: decisions before 2022 are only included where a current programme cites them. Six areas had a finding but no current programme and no published lifting; they are marked "current status not confirmed".

## Official numbers vs. this project's own calculations

| Column in the results | Comes from |
|---|---|
| `inhabitants`, `doctors`, `doctors_fte`, `supply_level_pct`, `doctors_60_plus`, `average_age` | Copied from the KVB PDF |
| `age_under_45_pct`, `age_45_49_pct`, `age_50_54_pct`, `age_55_59_pct`, `age_60_plus_pct` | Copied from the age chart in the KVB PDF (planning area bars, not all of Bavaria). 28 values are 0% because no bar is printed; this is only done when the printed bands add up to 100% |
| `share_60_plus`, `supply_after_retirement_pct`, `under_supplied_today`, `under_supplied_after` | Calculated by this project (`risk_score.py`); not official KVB figures |
| `official_status`, `decision_date` | Official decisions of the regional committee, collected by hand from KVB documents (see section 4) |
| `lat`, `lon`, `matched_town` | Matched by this project from GeoNames town names (`locate_areas.py`) |

`under_supplied_today` only means "below 75%". It is not the official under-supply decision, which a regional committee makes (see the README's limitations).
