# 🩺 Which Bavarian areas will run out of family doctors first?

A Python data project about the family doctor (Hausarzt) shortage in Bavaria, Germany.

![Top 15 planning areas most at risk of a family doctor shortage](figures/top15_risk.png)

## 💡 Why this project

I study Health Informatics at THD in Pfarrkirchen (Rottal-Inn, Lower Bavaria). In rural Bavaria, many family doctor positions are empty and many doctors are close to retirement. I wanted to find out which areas are most at risk in the coming years.

## ❓ Research question

Which of Bavaria's 204 planning areas (Planungsbereiche) have the highest risk of a family doctor shortage, based on:

- the supply level today (Versorgungsgrad)
- the share of family doctors who are 60 or older

## 🔍 Key findings

- **Today, only 3 of 204 areas** are below 75%, the official threshold at which under-supply of family doctors is examined.
- **In a worst case where all doctors aged 60+ retire without replacement, 152 of 204 areas** would fall below 75%.
- **Dinkelsbühl** (Mittelfranken) is most at risk: 13 of its 17 family doctors (76%) are 60+, so supply could drop from 84% to about 20%.
- **Ansbach Nord** is already under-supplied today (73%), and 64% of its doctors are 60+.
- **Rottal-Inn is a hotspot:** Eggenfelden Nord ranks #3 and Eggenfelden Süd #10.

| Rank | Area | Region | Supply today | Doctors 60+ | Worst case |
|---:|---|---|---:|---:|---:|
| 1 | Dinkelsbühl | Mittelfranken | 84% | 76% | 20% |
| 2 | Ansbach Nord | Mittelfranken | 73% | 64% | 27% |
| 3 | Eggenfelden Nord | Niederbayern | 86% | 64% | 31% |
| 4 | Wassertrüdingen | Mittelfranken | 76% | 56% | 34% |
| 5 | Oettingen | Schwaben | 78% | 55% | 36% |

The full ranking of all 204 areas is in [data/processed/risk_ranking.csv](data/processed/risk_ranking.csv).

### 🗺️ Map

![Map of Bavaria with one dot per planning area, coloured by worst-case supply level](figures/risk_map.png)

Two clusters stand out: western Mittelfranken around Ansbach and Dinkelsbühl, and Rottal-Inn around Eggenfelden.

## 🏛️ Official status compared with this ranking

Whether an area is officially under-supplied is decided by the regional committee (*Landesausschuss der Ärzte und Krankenkassen in Bayern*), not by the 75% line alone. There is no single published list, so I collected every decision for family doctors from the KVB's announcements, one row per decision with its source, in [data/manual/official_decisions.csv](data/manual/official_decisions.csv). `official_status.py` takes the latest decision on or before 7 August 2026 (the atlas date) for each area.

On 7 August 2026, **16 areas had an active official finding**: 6 under-supply and 10 threatened under-supply.

| Rank in this project | Area | Official status (decision date) |
|---:|---|---|
| 1 | Dinkelsbühl | threatened under-supply (19.05.2026) |
| 2 | Ansbach Nord | under-supply (13.11.2025) |
| 3 | Eggenfelden Nord | threatened under-supply (13.11.2025) |
| 4 | Wassertrüdingen | under-supply (05.05.2022) |
| 5 | Oettingen | under-supply (19.05.2026) |

- **All 5 of the top 5 and 10 of the top 15** in this ranking have an active official finding. 15 of the 16 officially flagged areas are in the top 37 of 204.
- Four areas in the top 15 have **no published finding**: Eichstätt, Bad Windsheim, Eggenfelden Süd and Bad Kissingen. The scenario suggests they are worth watching.
- This agreement is partly built in: both the committee and this ranking start from the supply level. The ranking adds the age of the doctors, which the official status does not use directly.
- Full table: [data/processed/official_status.csv](data/processed/official_status.csv). Six older findings could not be confirmed as still active, and four areas with old findings now have admission restrictions for oversupply; both are marked as such.

## ⚠️ Limitations

- The worst case is **not a prediction**: not every doctor aged 60+ retires at once, and new doctors open practices. It shows where the risk is highest.
- Supply levels use full-time equivalents from the official needs planning (Bedarfsplanung), while the 60+ share counts people.
- The data is one snapshot (August 2026).
- Below 75%, the official rules (Bedarfsplanungs-Richtlinie) make an area a candidate for under-supply; a regional committee makes the final decision. This project uses 75% as a simple line, not as that decision.
- On the map, each dot marks the main town of a planning area, not its full shape. One area (Spessart) has no single main town and is not on the map.
- Some areas have only a few doctors (for example 11 in Ansbach Nord), so a single retirement changes the percentages a lot.

## 📁 Folders

| Folder | What's in it | In Git? |
|---|---|---|
| `data/raw/` | Original downloads, never edited (see [SOURCES.md](SOURCES.md)) | No, download them yourself |
| `data/manual/` | Official committee decisions, collected by hand, each with its source | Yes |
| `data/processed/` | Tables made by the scripts | Yes |
| `figures/` | Charts and maps made by the scripts | Yes |

## 🛠️ How it works

1. `build_table.py` reads all 442 pages of the KVB PDF with pdfplumber and extracts the numbers for every planning area into `data/processed/bavaria_areas.csv`, including the share of doctors in each of five age bands (under 45, 45–49, 50–54, 55–59, 60+). The age bands are read from the bar chart by the position of each number; a band with no doctors has no bar, so it is stored as 0% only when the printed bands add up to 100%.
2. `risk_score.py` calculates the share of doctors aged 60+ and the worst-case supply level, saves `data/processed/risk_ranking.csv` and draws the chart.
3. `check_data.py` first checks that the PDF is the exact edition this project used (its SHA-256 fingerprint, recorded by `record_sources.py`). Then it tests the extracted table: 204 areas, no empty cells, sensible values, age bands that add up to 100% and match the 60+ doctor count, and a spot check against the PDF.

   `tests/test_helpers.py` checks the small shared functions in `helpers.py` (German number format, the worst-case formula, town name matching) with 17 known answers.

   `tests/test_extraction.py` goes further: a second, independent PDF reader (pypdfium2) re-reads all 204 areas and compares all 2,244 numbers with the table (11 per area, including the five age bands). It also checks that the doctor count is the same on both pages of each area.

4. `locate_areas.py` finds a map position for each area by matching its name to a town in GeoNames, preferring towns in the same region. It places 203 of 204 areas.
5. `make_map.py` draws the map of Bavaria with one dot per area.
6. `official_status.py` combines the hand-collected committee decisions in `data/manual/` into one official status per area on 7 August 2026.

`experiments/extract_one_page.py` was my first test: reading a single page of the PDF.

## ▶️ How to run

```bash
pip install -r requirements.txt   # exact versions, tested with Python 3.14.2
mkdir -p data/raw
wget -O data/raw/kvb_hausaerzte_2026.pdf https://www.kvb.de/fileadmin/kvb/Ueber-uns/Versorgungssituation/Versorgungsatlas/KVB-Versorgungsatlas-Hausaerzte.pdf
python record_sources.py   # first time only: saves the files' fingerprints
python build_table.py
python check_data.py
python -m unittest discover -s tests   # 29 tests: helpers, official status, and a second PDF reader re-checks every number
python risk_score.py
python official_status.py

# for the map
wget -O data/raw/DE.zip https://download.geonames.org/export/dump/DE.zip && unzip -o data/raw/DE.zip DE.txt -d data/raw
wget -O data/raw/bundeslaender.geojson https://raw.githubusercontent.com/isellsoap/deutschlandGeoJSON/main/2_bundeslaender/3_mittel.geo.json
wget -O data/raw/kreise.geojson https://raw.githubusercontent.com/isellsoap/deutschlandGeoJSON/main/4_kreise/3_mittel.geo.json
python locate_areas.py
python make_map.py
```

## 📚 Data source

[KVB Versorgungsatlas Hausärzte](https://www.kvb.de/fileadmin/kvb/Ueber-uns/Versorgungssituation/Versorgungsatlas/KVB-Versorgungsatlas-Hausaerzte.pdf), Kassenärztliche Vereinigung Bayerns, August 2026. The PDF itself is not included in this repository. Editions, download dates, licences and file fingerprints for every source are in [SOURCES.md](SOURCES.md).

For the map: town positions from [GeoNames](https://www.geonames.org/) (CC BY 4.0) and borders from [deutschlandGeoJSON](https://github.com/isellsoap/deutschlandGeoJSON). These files are downloaded, not included.

## 📄 License

The **code** is MIT licensed (see [LICENSE](LICENSE)). The **data** in `data/processed/` is derived from the KVB Versorgungsatlas and belongs to the Kassenärztliche Vereinigung Bayerns. It is not covered by the MIT license.

## 📈 Status

✅ Version 2 finished (December 2026): added a map of Bavaria. Ideas for next steps: comparing with older editions of the atlas.
