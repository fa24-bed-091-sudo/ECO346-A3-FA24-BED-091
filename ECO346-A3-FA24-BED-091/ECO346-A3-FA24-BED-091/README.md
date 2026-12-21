# ECO346 Assignment 3: Solar power across the world

**Registration number:** FA24-BED-091  
**Focus country:** Ireland (IRL)  
**Language:** Python

## How to run

```
pip install -r requirements.txt
python code/assignment3.py
```

The script reads every dataset from the course repository and saves the maps in `figures/`.

## Question 1: Joining data to a world map

### 1.1 Countries remaining

**210** countries have a 2023 solar share after removing aggregates.

### 1.2 Join keys

| Key | Map units with a value (of 177) |
|---|---|
| ISO_A3 | 167 |
| ISO_A3_EH | **169** |
| ADM0_A3 | 167 |

The best key is `ISO_A3_EH`.

### 1.3 Anti-joins

**Map units with no value, excluding Antarctica (7):** Western Sahara; French Southern and Antarctic Lands; Lesotho; Ukraine; Northern Cyprus; Somaliland; Kosovo.

**Data rows with no map unit: 41.** American Samoa (ASM); Antigua and Barbuda (ATG); Aruba (ABW); Bahrain (BHR); Barbados (BRB); Bermuda (BMU); British Virgin Islands (VGB); Cape Verde (CPV); Cayman Islands (CYM); Comoros (COM); Cook Islands (COK); Dominica (DMA); Faroe Islands (FRO); French Guiana (GUF); French Polynesia (PYF); Gibraltar (GIB); Grenada (GRD); Guadeloupe (GLP); Guam (GUM); Hong Kong (HKG); Kiribati (KIR); Macao (MAC); Maldives (MDV); Malta (MLT); Martinique (MTQ); Mauritius (MUS); Montserrat (MSR); Nauru (NRU); Reunion (REU); Saint Helena (SHN); Saint Kitts and Nevis (KNA); Saint Lucia (LCA); Saint Pierre and Miquelon (SPM); Saint Vincent and the Grenadines (VCT); Samoa (WSM); Sao Tome and Principe (STP); Seychelles (SYC); Singapore (SGP); Tonga (TON); Turks and Caicos Islands (TCA); United States Virgin Islands (VIR).

ISO_A3 stores the placeholder -99 for France and Norway in this map file, so their data codes cannot match. ISO_A3_EH fills in FRA and NOR. Most unmatched data rows are small islands or city-states, such as Malta and Singapore, because the 1:110 million world map is highly simplified and has no separate shape for very small places. Their data exist, but there is nothing to colour.

### 1.4 Focus country

k = ((91 − 1) mod 217) + 1 = **91**, which is **Ireland**. Its 2023 solar share is **2.06%**, and it **has a map unit** after the join.

### 1.5 Map

![Solar share 2023, Equal Earth](figures/q1_solar_share_2023_equal_earth.svg)

## Question 2: Projections change what a map says

### 2.1 Share of total area (Antarctica excluded)

| Continent | Web Mercator, EPSG:3857 (%) | Equal Earth, EPSG:8857 (%) |
|---|---|---|
| Africa | 10.2 | 22.2 |
| Asia | 14.4 | 23.1 |
| Europe | 31.1 | 17.1 |
| North America | 34.6 | 18.1 |
| Oceania | 3.3 | 6.3 |
| Seven seas (open ocean) | 0.0 | 0.0 |
| South America | 6.4 | 13.2 |

Continents follow the map's `CONTINENT` column, so all of Russia counts as Europe.

### 2.2 Comparison

![Web Mercator and Equal Earth](figures/q2_mercator_vs_equal_earth.svg)

### 2.3 Which projection?

A choropleth should use an equal-area projection such as Equal Earth, because readers judge a colour's importance by the area it covers. In Web Mercator, Europe takes 31.1% of the mapped area and Africa only 10.2%, so Europe looks about three times as large. In Equal Earth, Africa has 22.2% and Europe 17.1%, so Africa is actually larger. Mercator stretches high latitudes, giving Europe's colours too much visual weight and Africa's too little.

## Question 3: Mapping change, 2013 to 2023

### 3.1 Results

| Item | Result |
|---|---|
| Countries on the map with a change | 169 |
| Countries showing a fall | 1 (Slovakia, −0.004 points) |
| Largest increase | Palestine, +40.0 points |
| Ireland | +2.06 points |

These counts cover countries on the map. Across all 210 countries in the data, the largest increase is Cook Islands (+50.0 points), which has no map unit.

### 3.2 Map

![Change in solar share](figures/q3_solar_change_2013_2023.svg)

### 3.3 Palette choice

I chose a sequential palette for increases because change is overwhelmingly one-sided: of 169 mapped countries, 148 rose, 20 did not change and only 1 fell. Slovakia’s tiny fall (0.004 points) has a separate red colour and zoomed inset, so it is not mistaken for zero. A diverging palette would have spent half its colours on decreases that barely exist, leaving fewer shades to distinguish increases.

## Bonus: Dorling cartogram

![Dorling cartogram](figures/bonus_dorling_cartogram_2023.svg)

The cartogram shows people rather than land. China (6.2%), India (6.0%) and Pakistan (6.6%) become very large circles with mid-range solar shares. Nigeria (0.3%) and Indonesia (0.2%) stand out as large pale circles, showing that hundreds of millions live where solar supplies very little electricity. Australia, large and dark on the Question 1 map, shrinks to a small circle.

*Method:* each circle starts at its country's position and overlapping circles are pushed apart; circle area is proportional to 2023 population. Units with no 2023 population in `wdi_multi.csv` are left out: Western Sahara, Falkland Islands, French Southern and Antarctic Lands, Taiwan, Northern Cyprus, Somaliland and Kosovo.
