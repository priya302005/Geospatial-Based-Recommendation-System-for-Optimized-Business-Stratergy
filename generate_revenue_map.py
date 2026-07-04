import json
import pandas as pd

# ---------------------------------
# INPUT / OUTPUT
# ---------------------------------
INPUT_FILE = "revenue_zonation_output.csv"
OUTPUT_FILE = "revenue_zonation_map.html"

# ---------------------------------
# LOAD DATA
# ---------------------------------
df = pd.read_csv(INPUT_FILE)
df.columns = df.columns.str.strip().str.lower()

print("Columns in file:", df.columns.tolist())

# ---------------------------------
# FIX COLUMN NAMES (ALL CASES 🔥)
# ---------------------------------
rename_map = {}

if "avg_latitude" in df.columns:
    rename_map["avg_latitude"] = "lat"
if "avg_longitude" in df.columns:
    rename_map["avg_longitude"] = "lon"

# 🔥 YOUR CASE
if "avg_lat" in df.columns:
    rename_map["avg_lat"] = "lat"
if "avg_lon" in df.columns:
    rename_map["avg_lon"] = "lon"

if "avg_estimated_capacity" in df.columns:
    rename_map["avg_estimated_capacity"] = "avg_capacity"

df = df.rename(columns=rename_map)

# ---------------------------------
# CHECK REQUIRED COLUMNS
# ---------------------------------
required_cols = ["lat", "lon"]
missing = [col for col in required_cols if col not in df.columns]

if missing:
    raise ValueError(f"Missing required columns: {missing}")

# ---------------------------------
# CLEAN LAT/LON (IMPORTANT 🔥)
# ---------------------------------
df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
df["lon"] = pd.to_numeric(df["lon"], errors="coerce")

# remove invalid rows
df = df.dropna(subset=["lat", "lon"])

# remove zero values
df = df[(df["lat"] != 0) & (df["lon"] != 0)]

# fill remaining
df = df.fillna(0)

print("Rows used for map:", len(df))

# ---------------------------------
# CONVERT TO JSON
# ---------------------------------
cluster_data_json = json.dumps(df.to_dict(orient="records"))

# ---------------------------------
# HTML TEMPLATE
# ---------------------------------
html = f"""
<!DOCTYPE html>
<html>
<head>
<title>Revenue Zonation Map</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet/dist/leaflet.css"/>

<style>
body {{
    margin: 0;
    font-family: Arial;
}}

h2 {{
    text-align: center;
    padding: 10px;
}}

#map {{
    height: 90vh;
}}
</style>
</head>

<body>

<h2>Revenue-Based Zonation Map</h2>
<div id="map"></div>

<script src="https://unpkg.com/leaflet/dist/leaflet.js"></script>

<script>

// -----------------------------
// DATA FROM PYTHON
// -----------------------------
const data = {cluster_data_json};

// -----------------------------
// MAP SETUP
// -----------------------------
const map = L.map('map').setView([10.9, 78.7], 7);

L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
    attribution: '&copy; OpenStreetMap contributors'
}}).addTo(map);

// -----------------------------
// COLOR FUNCTION
// -----------------------------
function getColor(zone) {{
    if (zone.includes("High")) return "red";
    if (zone.includes("Medium")) return "orange";
    return "blue";
}}

// -----------------------------
// PLOT DATA
// -----------------------------
data.forEach(row => {{

    if (!row.lat || !row.lon) return;

    L.circleMarker([row.lat, row.lon], {{
        radius: 8,
        color: getColor(row.zone),
        fillColor: getColor(row.zone),
        fillOpacity: 0.7
    }})
    .addTo(map)
    .bindPopup(
        "<b>Cluster:</b> " + row.cluster + "<br>" +
        "<b>Zone:</b> " + row.zone + "<br>" +
        "<b>Venues:</b> " + row.venue_count + "<br>" +
        "<b>Capacity:</b> " + row.avg_capacity + "<br>" +
        "<b>Score:</b> " + row.revenue_score
    );
}});

// -----------------------------
// LEGEND
// -----------------------------
const legend = L.control({{ position: "topright" }});

legend.onAdd = function () {{
    const div = L.DomUtil.create("div");
    div.innerHTML = `
        <div style="background:white;padding:10px;border-radius:8px">
        <b>Legend</b><br>
        🔴 High Revenue<br>
        🟠 Medium Revenue<br>
        🔵 Low Revenue
        </div>
    `;
    return div;
}};

legend.addTo(map);

</script>

</body>
</html>
"""

# ---------------------------------
# SAVE FILE
# ---------------------------------
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(html)

print("✅ Map created successfully:", OUTPUT_FILE)