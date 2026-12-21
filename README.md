# Solar Farm Site Suitability Analysis — Victoria, Australia

**Hugues Decure | Portfolio Project #1 | April 2026 (README updated December 2026)**

![Solar Farm Suitability Map](outputs/vic_solar_farm_suitability.png)

---

## Overview

This project simulates Stage 1 desktop feasibility screening for large-scale solar development in Victoria, Australia. It is the first step in a developer's site selection process, prior to environmental assessment and planning permit applications.

A Multi-Criteria Decision Analysis (MCDA) was applied using five weighted spatial criteria and three independent hard-exclusion masks to identify land cells with the highest potential for utility-scale solar farm development.
- The output is a continuous weighted-sum raster with 69 distinct values (zero, plus 68 values on a 0.05 step between 1.15 and 5.00).
- 37.4% of Victoria scores 0; 62.6% scores above 0, and 10% scores 4.5 or more.
- The ≥4.0 class covers 59% of non-excluded land.
- 12 of 21 operational solar farms (57%) fall in the ≥4.5 class, which covers 16% of non-excluded land (approximate locations; see Validation).

**CRS:** GDA2020 zone 55 (EPSG:7855)
**Resolution:** 250 m
**Tools:** QGIS 3.40 LTS, GDAL

---

## Python pipeline (in progress)

The python pipeline is consisting to remake a similar layer to V1 to allow reproducibility of the feasibility screening stage. 

|Stage | Layer | Script | Status|
|------|-------|---------|------|
| P1 | L6      |l6_vic_mask.py | runs  |
| P2 | L1, L6  |          |      |
| P3 | L2      |          |      |
| P4 | P3      |          |      |
| P6 | P4      |          |      |
| P7 | L5      |          |      |
| P8 | L3      |          |      |
| P9 | L7      |          |      |



## Methodology

### Weighted Overlay

Each criterion was reclassified to a 1–5 suitability score, rasterised to 250 m resolution, and combined via the QGIS Raster Calculator using the weighted overlay formula below. Three independent binary exclusion masks were then applied, forcing any cell flagged by any mask to score 0 in the final output.

```
Suitability = (GHI × 0.35) + (Slope × 0.25) + (Grid distance × 0.20)
            + (Zoning × 0.10) + (Road distance × 0.10)

Final = Suitability × CAPAD_mask × Urban_mask × Conservation_mask
```

### Criteria, Weights and Scoring

| Criterion | Weight | Best score (5) | Low score (0 or 1) | Rationale |
|-----------|--------|----------------|--------------------|-----------|
| Solar irradiance (GHI) | 35% | >5.0 kWh/m²/day | <3.5 kWh/m²/day | Primary revenue driver |
| Slope (from DEM) | 25% | 0–3° | >10° | Earthworks are a major construction cost |
| Distance to transmission | 20% | <5 km | >30 km | Grid connection can add cost to a project |
| Land zoning | 10% | Farming Zone (FZ) | Residential, urban, parks | Planning compatibility (zone scores below) |
| Distance to roads | 10% | <2 km to sealed road | >20 km | Construction logistics |
| **Hard exclusion masks** | — | — | — | — |
| CAPAD protected areas | binary | — | All | CAPAD is a database of several kinds of protected area |
| Urban planning zones | binary | — | All listed below | Solar incompatible with residential/commercial |
| Conservation zones | binary | — | RCZ, PCRZ, PPRZ, GWAZ | Zones reserved for conservation or public land |

### Reclassification Tables

**Slope (degrees)**

| Range | Score |
|---|---|
| 0–3° | 5 |
| 3–5° | 4 |
| 5–7° | 3 |
| 7–10° | 2 |
| 10–90° | 1 |

**Solar Irradiance — GHI (kWh/m²/day)**

| Range | Score |
|---|---|
| 0–3.5 | 1 |
| 3.5–4.0 | 2 |
| 4.0–4.5 | 3 |
| 4.5–5.0 | 4 |
| 5.0–6.0 | 5 |

**Distance to Transmission Lines (metres)**

| Range | Score |
|---|---|
| 0–5,000 | 5 |
| 5,000–10,000 | 4 |
| 10,000–20,000 | 3 |
| 20,000–30,000 | 2 |
| >30,000 | 1 |

**Distance to Roads — major sealed (metres)**

| Range | Score |
|---|---|
| 0–2,000 | 5 |
| 2,000–5,000 | 4 |
| 5,000–10,000 | 3 |
| 10,000–20,000 | 2 |
| >20,000 | 1 |

OSM road data was filtered to motorway, trunk, primary, secondary, and tertiary classes — the network usable by heavy construction vehicles.

**Land Zoning (CASE expression on zone code prefix)**

| Zone | Score | Notes |
|---|---|---|
| FZ — Farming Zone | 5 | Large rural parcels, compatible with utility-scale solar |
| RAZ — Rural Activity Zone | 4 | Mixed agricultural use |
| GWZ — Green Wedge Zone | 3 | Peri-urban rural |
| GWAZ — Green Wedge A Zone | 0 | Conservation zone (also masked) |
| RCZ, RLZ, PCRZ, PPRZ | 0 | Conservation, rural living, public parks |
| GRZ, NRZ, RGZ, LDRZ, MUZ | 0 | All residential zones |
| C1Z, C2Z, IN1Z, IN2Z, IN3Z | 0 | Commercial and industrial |
| ACZ, CCZ, UGZ, PUZ, RDZ | 0 | Activity centres, capital city, urban growth, public use, road |
| TZ, PZ, DZ, SUZ | 0 | Township, port, docklands, special use |

### Hard Exclusion Masks

Three independent binary exclusion masks were built and multiplied against the weighted suitability raster:

1. **CAPAD mask** — Collaborative Australian Protected Areas Database (DCCEEW). National parks, nature reserves, conservation parks and Aboriginal and private protected areas.
2. **Urban zoning mask** — All residential, commercial, industrial, public-use, and urban-growth planning zones from data.vic.gov.au, derived from the Victorian Planning Provisions under the *Planning and Environment Act 1987*.
3. **Conservation zoning mask** — Rural Conservation Zone, Public Conservation and Resource Zone, Public Park and Recreation Zone, Green Wedge A Zone. These planning zones are reserved for conservation or public land use and are typically incompatible with utility-scale solar approval.

Using three separate masks rather than a single combined exclusion shows what each one removes.

### Processing Steps

Reconstructed from the QGIS Processing history log.

1. Reprojected all vector layers to GDA2020 / MGA Zone 55 (EPSG:7855); CAPAD was transformed from GDA94 with a Helmert transformation. Invalid geometries in the Victoria boundary and CAPAD layers were fixed.
2. **GHI:** reprojected with GDAL Warp (nearest neighbour), clipped to the Victoria boundary and reclassified to 1–5.
3. **Slope:** the 10 m DEM was reprojected and resampled to 250 m (nearest neighbour), slope was computed in degrees with GDAL Slope (Horn method), then reclassified to 1–5.
4. **Distances:** OSM roads were filtered to motorway–tertiary; roads and transmission lines were rasterised at 250 m, converted to Euclidean distance with GDAL Proximity, and reclassified to 1–5.
5. **Zoning:** each zone code was given a 0–5 score (CASE expression), then the score field was rasterised at 250 m.
6. **Masks:** CAPAD, urban zones and conservation zones were rasterised as binary masks (0 = excluded, 1 = allowed).
7. **Combination:** the five reclassified criteria were combined in the Raster Calculator with the weighted-sum formula above, then multiplied by the three exclusion masks (final output: V6).
8. **Validation:** the final raster was sampled at the farm points (Sample Raster Values).

### Validation

I compared the ≥4.5 suitability class with the locations of the 21 operational solar farms above 10 MW listed in the Clean Energy Regulator's accredited power stations data. The registry gives only postcodes, so locations were approximated from postcode centres and public project records.
Twelve of the 21 farms (57%) fall in this class, which covers only 16% of non-excluded land: a random map would capture about 3.4 farms, so the observed count is roughly 3.6 times higher than chance (binomial test, p ≈ 0.00002).
This is an indicative check rather than a validation: farm locations are approximate, and developers chose these sites using similar criteria (sunlight, flat land, grid access), so the agreement is partly circular. A stronger test would need surveyed farm coordinates and grid-capacity data.

---

## Data Sources

| Layer | Source | URL | Format | Accessed | Licence |
|-------|--------|-----|--------|----------|---------|
| Solar irradiance (GHI) | Global Solar Atlas | globalsolaratlas.info/download | GeoTIFF | 12 Apr 2026 | CC BY 4.0 |
| DEM / elevation 10 m|Vicmap Elevation 10 M |Via DataShare|12 Apr 2016|CC BY 4.0|
| Transmission lines | AREMI | aremi.v2.terria.io | GeoJSON / SHP | 12 Apr 2026 | to verify |
| Protected areas | CAPAD / DCCEEW | dcceew.gov.au/parks-heritage/parks/capad | Shapefile | 12 Apr 2026 | CC BY |
| Roads | Geofabrik / OSM | download.geofabrik.de/australia-oceania | Shapefile | 12 Apr 2026 | ODbL 1.0 |
| Victoria boundary | ABS ASGS Edition 3 | abs.gov.au | Shapefile | 12 Apr 2026 | CC BY 4.0 |
| REZ boundaries | VicGrid | energy.vic.gov.au/renewable-energy/renewable-energy-zones | Shapefile / WMS | 12 Apr 2026 | to verify |
| Land zoning | data.vic.gov.au | data.vic.gov.au — Vicmap Planning | Shapefile | 13 Apr 2026 | CC BY |
| Solar projects (accredited, committed, probable) | Clean Energy Regulator (LRET data) | cer.gov.au/markets/reports-and-data/large-scale-renewable-energy-data | CSV | 13 Apr 2026 | CC BY 4.0 |
| Hydrography (not used in this version) | data.vic.gov.au | Vicmap Hydro — water polygons | Shapefile | 25 Apr 2026 | CC BY |

Project locations are approximate, geocoded from CER postcode data and public project records.

Road data © OpenStreetMap contributors, licensed under ODbL 1.0 (attribution and share-alike on derivative databases). CER data: based on Clean Energy Regulator material licensed under a Creative Commons Attribution 4.0 licence.

---

## Key Findings

- **North-West Victoria (Mildura → Kerang)** and the Murray River corridor consistently score 4–5 (High to Very High), driven by GHI >5.0 kWh/m²/day, flat terrain, large Farming Zone parcels, and proximity to existing transmission infrastructure.
- Beyond the 21 operational farms, **5 committed and 11 probable pipeline projects** from the CER data cluster in high-suitability zones, including Corop (440 MW), Nowingi (300 MW), and West Mokoan (300 MW). Shown as context only (see Validation for why this agreement is partly circular).
- **The Central North REZ** (Bendigo to Shepparton) scores highly in this model, but VicGrid dropped it in September 2026 because of limited grid capacity, biodiversity and flooding concerns — factors this model does not capture (see Limitations).
- **Gippsland and the Central Highlands** score moderate (2–3), reflecting steeper terrain and lower GHI despite reasonable grid access.
- **Melbourne metropolitan area, Geelong, Ballarat, Bendigo, Shepparton** are uniformly excluded by the urban zoning mask, as are Alpine National Park, Wilsons Promontory, the Grampians, and other CAPAD-listed protected areas.

---

## Limitations

This is a Stage 1 desktop feasibility screen. It identifies where solar development is *physically viable* at a broad scale — it does not replace the detailed assessments required before any project proceeds to planning approval or financing.

**projection in EPSG: 7855** All the layers are reprojected in the GDA2020 zone 55 (EPSG:7855). This projection can have up to 0.3% distortion. 51.6% of the state is outside zone 55. The CRS has been chosen at the beginning, and kept for continuity. A projection covering all the wide of the state like EPSG:7899 would reduce the distortion over Victoria [Surveyor-General of Victoria].

**Weights not derived.** The weights (35/25/20/10/10) reflect my own judgement; they were not derived with a structured method such as the Analytic Hierarchy Process (AHP), and no sensitivity analysis was run. Changing the weights could therefore change the ranking of cells, including which areas fall in the ≥4.5 class.

**DEM resolution** The slope made with DEM has been resampled with a pixel size of 250m and computed to create the slope. This process made in this order reduces the slope degrees, it is why the slope max is about 38.7° and the mean around 2.9°degrees. Computing slope and aggregate at 250m will keep the steepness of the landscape.

**Grid capacity not modelled.** Distance to transmission is used as a proxy for connection cost, but does not account for available network capacity. Transmission lines in high-suitability zones may already be at capacity, which can block new projects.

**Cadastral parcels not modelled.** The analysis operates on planning zones, not land titles. High-suitability cells may be fragmented across multiple landowners, requiring negotiation that spatial data cannot predict. Utility-scale development typically requires 200–500+ contiguous hectares under a workable lease arrangement.

**Zones scored 0 but not masked.** Some zones (e.g. RLZ, TZ, SUZ) score 0 on the zoning criterion but are not in an exclusion mask, so a cell in these zones can still reach a high total score.

**State forests partially captured.** State forests under the *Forests Act 1958* are excluded indirectly via the PCRZ planning zone score but not via a dedicated VicMap public land tenure layer. A production analysis would integrate VicMap public land tenure as a fourth hard-exclusion layer.

**Flood and bushfire risk not modelled.** Parts of the Murray River corridor identified as highly suitable are subject to periodic flooding affecting insurance, financing terms, and long-term panel degradation. Bushfire-prone areas under the Victorian planning scheme are not separately filtered.

**Logistics constraints not modelled.** Laydown areas, heavy-vehicle access over a 12–18 month build, worker accommodation and water availability are not reflected in the road distance criterion.

**Solar project locations.** Project markers shown on the map are approximate, derived from CER postcode data and public project records rather than surveyed coordinates. Shown as context only, not as authoritative siting.

**CAPAD.** The exclusion mask is made up of all CAPAD areas, which fall into different categories (national parks, private and Aboriginal lands). I treated them all as unbuildable, but some categories allow development under certain conditions. A next stage would use CAPAD's IUCN category field to identify which protected areas could be open to discussion for a solar farm. In addition, surveys of the land rated suitable would assess the farm's impact on local biodiversity.

**Currency.** The data date from April 2026, before the REZ declarations, so the REZ layer shows the proposed boundaries.

---

## Next Steps

- Rebuild the pipeline in Python (GeoPandas / Rasterio) for reproducibility, with every raster snapped to one reference grid
- Derive weights with AHP and run a sensitivity analysis on them
- Compute slope at 10 m and aggregate to 250 m instead of nearest-neighbour resampling
- Replace approximate farm locations with official coordinates (e.g. Geoscience Australia power station data) and repeat the validation
- Add a water mask from Vicmap Hydro, plus flood and bushfire risk layers as hard-exclusion criteria
- Extend the analysis to include grid capacity constraints from AEMO's ISP transmission augmentation schedule
- Add a cadastral parcel size filter — utility-scale solar requires minimum ~200 ha contiguous parcels under workable lease arrangements

---

## Domain Context

### Victorian Renewable Energy Zones (REZs)

VicGrid manages six declared REZs in Victoria; the table also lists Central North, which was proposed but removed in September 2026. This analysis overlays REZ boundaries to contextualise high-suitability zones within the state's grid planning framework:

| REZ | Primary resource | Notes |
|-----|------------------|-------|
| South West | Solar + wind | Declared May 2026 |
| North West (Kerang to Swan Hill) | Solar | Highest suitability in this analysis |
| Western (Wimmera Mallee) | Solar + wind | Strong solar, grid constraints |
| Central Highlands | Wind | Lower solar suitability, steeper terrain |
| Gippsland | Wind + solar | Moderate suitability |
| Gippsland Shoreline | Offshore wind | Not applicable to this analysis |
| Central North (Bendigo to Shepparton) | Solar | Not declared (removed Sept 2026) — the area scores highly in this model |

---

## Repository Structure

```
─ outputs/
│   ├── vic_solar_farm_suitability.png # final map (PNG)
│   └── vic_solar_farm_suitability.pdf # final map (A3 PDF)
└── README
```

Raw datasets are not included in the repository — see the Data Sources table above for download links.

---

## Tools

| Tool | Purpose |
|------|---------|
| QGIS 3.40 LTS | Desktop GIS — all analysis, styling, and print layout |
| GDAL | Raster processing, reprojection, clipping, slope (Horn method), proximity |
| Python (QGIS Console) | NoData diagnostics |

**Grid extent:** −58000, 5665250 → 763250, 6223750; 3285 × 2234 cells
**OS:** Windows

---

*Hugues Decure | April 2026 | [github.com/huguesdecure](https://github.com/huguesdecure)*

