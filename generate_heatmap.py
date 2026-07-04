import pandas as pd
import folium
from folium.plugins import HeatMap

INPUT_FILE = "wedding_hotel_filtered.csv"
OUTPUT_FILE = "demand_heatmap.html"


def normalize_weights(series: pd.Series) -> pd.Series:
    series = pd.to_numeric(series, errors="coerce").fillna(1)

    # Avoid huge values dominating the map
    min_val = series.min()
    max_val = series.max()

    if min_val == max_val:
        return pd.Series([1.0] * len(series), index=series.index)

    # Scale values between 0.2 and 1.0
    scaled = 0.2 + 0.8 * ((series - min_val) / (max_val - min_val))
    return scaled


def main() -> None:
    df = pd.read_csv(INPUT_FILE)
    df.columns = df.columns.str.strip().str.lower()

    required = ["latitude", "longitude"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    for col in required:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=required).copy()

    # Optional Tamil Nadu bounding box filter
    df = df[
        (df["latitude"] >= 8.0) & (df["latitude"] <= 13.7) &
        (df["longitude"] >= 76.0) & (df["longitude"] <= 80.5)
    ].copy()

    if df.empty:
        raise ValueError("No valid latitude/longitude rows found after filtering.")

    print(f"Total rows used for heatmap: {len(df)}")

    # Debug check for Mayiladuthurai if taluk column exists
    if "taluk" in df.columns:
        mayi = df[df["taluk"].astype(str).str.strip().str.lower() == "mayiladuthurai"]
        print(f"Mayiladuthurai rows found: {len(mayi)}")
        if not mayi.empty:
            print(mayi[["latitude", "longitude"]].head())

    center_lat = df["latitude"].mean()
    center_lon = df["longitude"].mean()

    m = folium.Map(location=[center_lat, center_lon], zoom_start=7, control_scale=True)

    # Use normalized capacity if available
    if "estimated_capacity" in df.columns:
        df["weight"] = normalize_weights(df["estimated_capacity"])
    else:
        df["weight"] = 1.0

    heat_data = df[["latitude", "longitude", "weight"]].values.tolist()

    HeatMap(
        heat_data,
        radius=20,
        blur=18,
        max_zoom=12,
        min_opacity=0.35
    ).add_to(m)

    # Optional: mark Mayiladuthurai points in blue for checking
    if "taluk" in df.columns:
        mayi = df[df["taluk"].astype(str).str.strip().str.lower() == "mayiladuthurai"]
        for _, row in mayi.iterrows():
            folium.CircleMarker(
                location=[row["latitude"], row["longitude"]],
                radius=4,
                color="blue",
                fill=True,
                fill_opacity=0.9,
                popup="Mayiladuthurai"
            ).add_to(m)

    m.save(OUTPUT_FILE)
    print(f"Saved: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()