# ECO346 Assignment 3 - Solar power across the world
# Registration number: FA24-BED-091
# All data are read directly from the course repository (nothing is saved locally).

import io
import urllib.request
import warnings
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.cm import ScalarMappable
from matplotlib.colors import BoundaryNorm
from matplotlib.patches import Circle, Patch

# ---------------------------------------------------------------- Settings
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIGURES = Path(__file__).resolve().parent.parent / "figures"
FIGURES.mkdir(exist_ok=True)

REG_NUMBER = 91
BINS = [0, 1, 3, 6, 10, 15, 20, 50]   # colour classes (percent or points)
GREY = "#bdbdbd"
FALL_COLOUR = "#d7191c"               # red: used only for a decrease
EQUAL_EARTH = "EPSG:8857"
WEB_MERCATOR = "EPSG:3857"
SOURCE = "Source: Our World in Data"

# ---------------------------------------------------------------- Load data
# The map is downloaded into memory and read from there.
map_bytes = urllib.request.urlopen(BASE + "geo/world_ne110.gpkg").read()
warnings.filterwarnings("ignore", message=".*non conformant file extension.*")
world = gpd.read_file(io.BytesIO(map_bytes))
solar = pd.read_csv(BASE + "external/owid_energy_solar.csv")
countries = pd.read_csv(BASE + "countries.csv")
wdi = pd.read_csv(BASE + "wdi_multi.csv")

# ================================================================ QUESTION 1
# 1.1 Keep real countries with a solar value
has_code = solar["iso_code"].notna() & ~solar["iso_code"].str.startswith("OWID_", na=False)
clean = solar[has_code & solar["solar_share_elec"].notna()]
data2023 = clean[clean["year"] == 2023][["iso_code", "country", "solar_share_elec"]]
print("Q1.1 Countries remaining:", len(data2023))

# 1.2 Join three times, once on each key
print("\nQ1.2 Map units with a value (out of", len(world), ")")
for key in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]:
    joined = world.merge(data2023, left_on=key, right_on="iso_code", how="left")
    print(f"  {key}: {joined['solar_share_elec'].notna().sum()}")

# 1.3 Best key and the two anti-joins
BEST = "ISO_A3_EH"
world = world.merge(data2023, left_on=BEST, right_on="iso_code", how="left")

# anti-join 1: map units with no data value
no_value = world[world["solar_share_elec"].isna() & (world["ADMIN"] != "Antarctica")]
# anti-join 2: data rows with no map unit
no_unit = data2023[~data2023["iso_code"].isin(world[BEST])]

print("\nQ1.3 Map units without a value:", len(no_value))
print(no_value["ADMIN"].to_string(index=False))
print("\nData rows without a map unit:", len(no_unit))
print(no_unit[["country", "iso_code", "solar_share_elec"]].to_string(index=False))
print("\nCodes stored for France and Norway:")
print(world[world["ADMIN"].isin(["France", "Norway"])][["ADMIN", "ISO_A3", "ISO_A3_EH"]])

# 1.4 Focus country
k = (REG_NUMBER - 1) % 217 + 1
focus = countries.iloc[k - 1]            # Python counts from 0, so row k is k-1
focus_code = focus["iso3"]
focus_row = data2023[data2023["iso_code"] == focus_code]
focus_value = focus_row["solar_share_elec"].iloc[0] if len(focus_row) else None
print(f"\nQ1.4 k = {k}, focus country = {focus['country']} ({focus_code})")
print("  2023 solar share:", focus_value if focus_value is not None else "no value")
print("  Has a map unit:", focus_code in set(world[BEST]))


# ---------------------------------------------------------------- Map helpers
def draw_map(ax, data, column, cmap_name, crs):
    """Draw one choropleth. Units without a value are grey."""
    projected = data[data["ADMIN"] != "Antarctica"].to_crs(crs)
    cmap = plt.get_cmap(cmap_name)
    norm = BoundaryNorm(BINS, cmap.N)
    missing = projected[projected[column].isna()]
    present = projected[projected[column] >= 0]
    falls = projected[projected[column] < 0]      # not part of the colour scale
    missing.plot(ax=ax, color=GREY, edgecolor="white", linewidth=0.3)
    present.plot(ax=ax, column=column, cmap=cmap, norm=norm,
                 edgecolor="#555555", linewidth=0.3)
    if not falls.empty:
        falls.plot(ax=ax, color=FALL_COLOUR, edgecolor="black", linewidth=0.5)
    ax.set_axis_off()
    return ScalarMappable(norm=norm, cmap=cmap)


def add_legend(fig, axes, mappable, label, grey_label="No data"):
    bar = fig.colorbar(mappable, ax=axes, orientation="horizontal",
                       shrink=0.6, pad=0.04, spacing="uniform")
    bar.set_label(label)
    first_map = np.ravel(axes)[0]
    first_map.legend(handles=[Patch(color=GREY, label=grey_label)], loc="lower left")


def save(fig, name):
    fig.savefig(FIGURES / name, format="svg", bbox_inches="tight")
    plt.close(fig)


# 1.5 Equal Earth map
fig, ax = plt.subplots(figsize=(12, 7))
m = draw_map(ax, world, "solar_share_elec", "YlOrRd", EQUAL_EARTH)
ax.set_title(f"Solar share of electricity, 2023\n{SOURCE} | Projection: Equal Earth (EPSG:8857)")
add_legend(fig, ax, m, "Solar share of electricity (%)")
save(fig, "q1_solar_share_2023_equal_earth.svg")

# ================================================================ QUESTION 2
# 2.1 Each continent's share of total area in both projections
land = world[world["ADMIN"] != "Antarctica"]
table = pd.DataFrame()
for label, crs in [("Web Mercator (%)", WEB_MERCATOR), ("Equal Earth (%)", EQUAL_EARTH)]:
    projected = land.to_crs(crs)
    area = projected.area.groupby(projected["CONTINENT"]).sum()
    table[label] = area / area.sum() * 100
print("\nQ2.1 Share of total area")
print(table.round(1).to_string())

# 2.2 Side-by-side maps
fig, axes = plt.subplots(1, 2, figsize=(16, 7))
draw_map(axes[0], world, "solar_share_elec", "YlOrRd", WEB_MERCATOR)
m = draw_map(axes[1], world, "solar_share_elec", "YlOrRd", EQUAL_EARTH)
axes[0].set_title("Projection: Web Mercator (EPSG:3857)")
axes[1].set_title("Projection: Equal Earth (EPSG:8857)")
fig.suptitle(f"Solar share of electricity, 2023 | {SOURCE}", fontsize=15)
add_legend(fig, axes, m, "Solar share of electricity (%)")
save(fig, "q2_mercator_vs_equal_earth.svg")

# ================================================================ QUESTION 3
# 3.1 Change = 2023 value minus 2013 value (percentage points)
wide = (clean[clean["year"].isin([2013, 2023])]
        .pivot(index="iso_code", columns="year", values="solar_share_elec")
        .dropna())                        # keep countries that have both years
wide["change"] = wide[2023] - wide[2013]
world = world.merge(wide[["change"]], left_on=BEST, right_index=True, how="left")

on_map = world[world["change"].notna()]
largest = on_map.loc[on_map["change"].idxmax()]
print("\nQ3.1 Map units with a change:", len(on_map))
print("  Falls:", (on_map["change"] < 0).sum())
print("  No change:", (on_map["change"] == 0).sum())
print("  Rises:", (on_map["change"] > 0).sum())
print("  Falling:")
print(on_map[on_map["change"] < 0][["ADMIN", "change"]].to_string(index=False))
print(f"  Largest increase: {largest['ADMIN']}, {largest['change']:.3f} points")
if focus_code in wide.index:
    print(f"  {focus['country']}: {wide.loc[focus_code, 'change']:.3f} points")
else:
    print(f"  {focus['country']}: no change can be computed")

# 3.2 Sequential palette for the increases; the rare decrease gets its own colour
fig, ax = plt.subplots(figsize=(12, 7))
m = draw_map(ax, world, "change", "YlGnBu", EQUAL_EARTH)
ax.set_title("Change in solar share of electricity, 2013 to 2023\n"
             f"{SOURCE} | Projection: Equal Earth (EPSG:8857)")
bar = fig.colorbar(m, ax=ax, orientation="horizontal", shrink=0.6, pad=0.04,
                   spacing="uniform")
bar.set_label("No change or increase (percentage points)")

# zoomed inset, because the falling country is very small on a world map
falls = world[world["change"] < 0].to_crs(EQUAL_EARTH)
inset = ax.inset_axes([0.0, 0.16, 0.22, 0.30])
draw_map(inset, world, "change", "YlGnBu", EQUAL_EARTH)
xmin, ymin, xmax, ymax = falls.total_bounds
pad = 600_000                                  # metres around the country
inset.set_xlim(xmin - pad, xmax + pad)
inset.set_ylim(ymin - pad, ymax + pad)
inset.set_axis_on()
inset.set_xticks([])
inset.set_yticks([])
inset.set_xlabel("")
inset.set_ylabel("")
names = ", ".join(f"{r.ADMIN}: {r.change:.3f} points" for r in falls.itertuples())
inset.set_title(f"Zoom: the only decrease\n{names}", fontsize=9)
ax.indicate_inset_zoom(inset, edgecolor="black")

ax.legend(handles=[Patch(color=FALL_COLOUR, label=f"Decrease ({len(falls)} country)"),
                   Patch(color=GREY, label="No data (change cannot be computed)")],
          loc="upper left", bbox_to_anchor=(0.0, 0.12), fontsize=9)
save(fig, "q3_solar_change_2013_2023.svg")

# ================================================================ BONUS: Dorling cartogram
pop2023 = wdi[wdi["year"] == 2023][["iso3", "pop"]]
bubbles = world[world["ADMIN"] != "Antarctica"].merge(
    pop2023, left_on=BEST, right_on="iso3", how="left")
print("\nBonus: units left out (no 2023 population):",
      ", ".join(bubbles[bubbles["pop"].isna()]["ADMIN"]))
bubbles = bubbles[bubbles["pop"].notna()].to_crs(EQUAL_EARTH).reset_index(drop=True)


def main_point(shape):
    """A point inside the largest piece of a country (ignores far-off islands)."""
    pieces = getattr(shape, "geoms", [shape])
    return max(pieces, key=lambda p: p.area).representative_point()


points = [main_point(g) for g in bubbles.geometry]
xy = np.array([[p.x, p.y] for p in points])
start = xy.copy()

# circle AREA is proportional to population, so radius uses the square root
BIGGEST_RADIUS = 2_300_000      # metres on the map
scale = BIGGEST_RADIUS / np.sqrt(bubbles["pop"].max())
radius = scale * np.sqrt(bubbles["pop"].to_numpy())

# Dorling method: pull circles gently home, then push overlapping circles apart
for step in range(1000):
    if step < 700:
        xy += (start - xy) * 0.01
    for i in range(len(xy)):
        for j in range(i + 1, len(xy)):
            dx, dy = xy[j] - xy[i]
            distance = max(np.hypot(dx, dy), 1.0)
            overlap = radius[i] + radius[j] - distance
            if overlap > 0:
                move = np.array([dx, dy]) / distance * overlap / 2
                xy[i] -= move
                xy[j] += move

cmap = plt.get_cmap("YlOrRd")
norm = BoundaryNorm(BINS, cmap.N)
fig, ax = plt.subplots(figsize=(14, 10))
for i, row in bubbles.iterrows():
    value = row["solar_share_elec"]
    colour = GREY if pd.isna(value) else cmap(norm(value))
    ax.add_patch(Circle(xy[i], radius[i], facecolor=colour, edgecolor="#555555", linewidth=0.4))
    if row["pop"] > 60_000_000 or row[BEST] == focus_code:
        ax.text(*xy[i], row[BEST], ha="center", va="center", fontsize=7)
ax.autoscale_view()
ax.set_aspect("equal")
ax.set_axis_off()
ax.set_title("Solar share of electricity, 2023: Dorling cartogram (circle area = population, 2023)\n"
             f"{SOURCE}; population: World Bank WDI | Start positions: Equal Earth (EPSG:8857)")
add_legend(fig, ax, ScalarMappable(norm=norm, cmap=cmap), "Solar share of electricity (%)")
# size legend: draw reference circles to the same scale as the map
x0, y0 = ax.get_xlim()[0], ax.get_ylim()[0]
for n, people in enumerate([50_000_000, 250_000_000, 1_000_000_000]):
    r = scale * np.sqrt(people)
    cx = x0 + [1_000_000, 4_500_000, 9_500_000][n]
    ax.add_patch(Circle((cx, y0 - 2_000_000 + r), r, fill=False, edgecolor="black"))
    ax.text(cx, y0 - 2_500_000, f"{people // 1_000_000:,} million people", ha="center", fontsize=8)
ax.autoscale_view()
ax.legend(handles=[Patch(color=GREY, label="No data")], loc="lower right")
save(fig, "bonus_dorling_cartogram_2023.svg")

# numbers used in the bonus answer
have = bubbles[bubbles["solar_share_elec"].notna()]
print(have[have[BEST].isin(["CHN", "IND", "USA", "IDN", "PAK", "NGA"])]
      [["ADMIN", "pop", "solar_share_elec"]].to_string(index=False))
print("\nFigures saved in", FIGURES)
