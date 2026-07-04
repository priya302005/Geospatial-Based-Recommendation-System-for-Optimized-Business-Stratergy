import os
import pandas as pd
import geopandas as gpd

try:
    from shapely import from_wkt
    USE_FAST_WKT = True
except ImportError:
    from shapely import wkt
    USE_FAST_WKT = False

POINT_FILE = "cleaned_full_dataset.csv"
BUILDING_FILE = "3b1_filtered.csv"
OUTPUT_FILE = "matched_output_3b1.csv"
BUFFER_DISTANCE = 50

points_df = pd.read_csv(POINT_FILE)
points_df.columns = points_df.columns.str.strip().str.lower()
points_df = points_df.loc[:, ~points_df.columns.str.contains("^unnamed")]

points_df["latitude"] = pd.to_numeric(points_df["latitude"], errors="coerce")
points_df["longitude"] = pd.to_numeric(points_df["longitude"], errors="coerce")
points_df = points_df.dropna(subset=["latitude", "longitude"]).reset_index(drop=True)
points_df["point_id"] = points_df.index

print("Point rows:", len(points_df))

points_gdf = gpd.GeoDataFrame(
    points_df.copy(),
    geometry=gpd.points_from_xy(points_df["longitude"], points_df["latitude"]),
    crs="EPSG:4326"
)

points_gdf = points_gdf.to_crs(epsg=3857)
points_gdf["original_point_geometry"] = points_gdf.geometry
points_gdf["buffer_geometry"] = points_gdf.geometry.buffer(BUFFER_DISTANCE)
points_buffer_gdf = points_gdf.set_geometry("buffer_geometry")

if not os.path.exists(BUILDING_FILE):
    raise FileNotFoundError(f"Filtered building file not found: {BUILDING_FILE}")

build_df = pd.read_csv(BUILDING_FILE)
build_df.columns = build_df.columns.str.strip().str.lower()

required_cols = ["latitude", "longitude", "area_in_meters", "confidence", "geometry"]
missing = [c for c in required_cols if c not in build_df.columns]
if missing:
    raise ValueError(f"Missing columns in {BUILDING_FILE}: {missing}")

build_df["latitude"] = pd.to_numeric(build_df["latitude"], errors="coerce")
build_df["longitude"] = pd.to_numeric(build_df["longitude"], errors="coerce")
build_df["area_in_meters"] = pd.to_numeric(build_df["area_in_meters"], errors="coerce")
build_df["confidence"] = pd.to_numeric(build_df["confidence"], errors="coerce")
build_df = build_df.dropna(subset=required_cols).reset_index(drop=True)

print("Filtered building rows:", len(build_df))

if USE_FAST_WKT:
    build_df["geometry"] = from_wkt(build_df["geometry"])
else:
    build_df["geometry"] = build_df["geometry"].apply(wkt.loads)

build_gdf = gpd.GeoDataFrame(build_df, geometry="geometry", crs="EPSG:4326")
build_gdf = build_gdf.to_crs(epsg=3857)

joined = gpd.sjoin(points_buffer_gdf, build_gdf, how="left", predicate="intersects")

joined = joined.sort_values(by="area_in_meters", ascending=False)
joined = joined.drop_duplicates(subset=["point_id"])

joined = joined.set_geometry("original_point_geometry")
joined = joined.drop(columns=["buffer_geometry", "original_point_geometry", "geometry"], errors="ignore")

original_cols = [col for col in points_df.columns if col != "point_id"]
extra_cols = ["area_in_meters", "confidence"]
final_cols = [col for col in original_cols + extra_cols if col in joined.columns]

final_df = joined[final_cols].copy()
final_df["source_building_file"] = "3b1_filtered.csv"

final_df.to_csv(OUTPUT_FILE, index=False)

print("Done")
print("Saved:", OUTPUT_FILE)
print("Rows:", len(final_df))