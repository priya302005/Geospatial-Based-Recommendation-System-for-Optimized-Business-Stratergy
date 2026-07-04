import pandas as pd
import folium

INPUT_FILE = "wedding_hotel_clustered.csv"
OUTPUT_MAP = "cluster_map.html"

df = pd.read_csv(INPUT_FILE)
df.columns = df.columns.str.strip().str.lower()

required_cols = ["latitude", "longitude", "cluster"]
missing = [col for col in required_cols if col not in df.columns]
if missing:
    raise ValueError(f"Missing required columns: {missing}")

for col in required_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

if "estimated_capacity" in df.columns:
    df["estimated_capacity"] = pd.to_numeric(df["estimated_capacity"], errors="coerce")

df = df.dropna(subset=["latitude", "longitude", "cluster"]).reset_index(drop=True)

print("Rows used for map:", len(df))

center_lat = df["latitude"].mean()
center_lon = df["longitude"].mean()

m = folium.Map(location=[center_lat, center_lon], zoom_start=7)

def get_color(cluster):
    cluster = int(cluster)
    if cluster == -1:
        return "gray"

    colors = [
        "red", "blue", "green", "purple", "orange",
        "darkred", "lightred", "beige", "darkblue",
        "darkgreen", "cadetblue", "darkpurple", "white"
    ]
    return colors[cluster % len(colors)]

for _, row in df.iterrows():
    popup_text = f"""
    <b>Cluster:</b> {int(row['cluster'])}<br>
    <b>Latitude:</b> {row['latitude']}<br>
    <b>Longitude:</b> {row['longitude']}<br>
    """

    if "estimated_capacity" in df.columns and pd.notna(row["estimated_capacity"]):
        popup_text += f"<b>Estimated Capacity:</b> {row['estimated_capacity']}<br>"

    if "source_building_file" in df.columns and pd.notna(row["source_building_file"]):
        popup_text += f"<b>Source File:</b> {row['source_building_file']}<br>"

    folium.CircleMarker(
        location=[row["latitude"], row["longitude"]],
        radius=4,
        color=get_color(row["cluster"]),
        fill=True,
        fill_color=get_color(row["cluster"]),
        fill_opacity=0.7,
        popup=folium.Popup(popup_text, max_width=300)
    ).add_to(m)

m.save(OUTPUT_MAP)

print("Map saved as:", OUTPUT_MAP)