import pandas as pd
import folium

INPUT_FILE = "zonation_output.csv"
OUTPUT_FILE = "zonation_map.html"

df = pd.read_csv(INPUT_FILE)
df.columns = df.columns.str.strip().str.lower()

# center map
center_lat = df["avg_latitude"].mean()
center_lon = df["avg_longitude"].mean()

m = folium.Map(location=[center_lat, center_lon], zoom_start=7)

# color mapping
def get_color(zone):
    if zone == "High Zone":
        return "red"
    elif zone == "Medium Zone":
        return "orange"
    else:
        return "blue"

# add markers
for _, row in df.iterrows():
    folium.CircleMarker(
        location=[row["avg_latitude"], row["avg_longitude"]],
        radius=8,
        color=get_color(row["zone"]),
        fill=True,
        fill_opacity=0.7,
        popup=(
            f"Cluster: {row['cluster']}<br>"
            f"Zone: {row['zone']}<br>"
            f"Venues: {row['venue_count']}<br>"
            f"Capacity: {int(row['avg_estimated_capacity'])}"
        )
    ).add_to(m)

m.save(OUTPUT_FILE)

print("Zonation map saved as:", OUTPUT_FILE)