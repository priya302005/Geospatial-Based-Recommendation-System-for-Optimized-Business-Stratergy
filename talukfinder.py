import pandas as pd
from geopy.geocoders import Nominatim
from time import sleep

INPUT_FILE = "wedding_hotel_clustered.csv"
OUTPUT_FILE = "cluster_with_taluk.csv"

df = pd.read_csv(INPUT_FILE)
df.columns = df.columns.str.strip().str.lower()

geolocator = Nominatim(user_agent="geo_project")

taluks = []

print("Fetching taluk info...")

for i, row in df.iterrows():
    try:
        location = geolocator.reverse(
            (row["latitude"], row["longitude"]),
            language='en'
        )
        address = location.raw.get("address", {})
        taluk = address.get("county") or address.get("state_district") or "unknown"
    except:
        taluk = "unknown"

    taluks.append(taluk)

    if i % 50 == 0:
        print(f"Processed {i} rows")

    sleep(1)  # avoid API block

df["taluk"] = taluks
df.to_csv(OUTPUT_FILE, index=False)

print("Saved:", OUTPUT_FILE)