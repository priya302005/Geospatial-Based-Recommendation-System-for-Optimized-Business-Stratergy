import pandas as pd

INPUT_FILE = "wedding_hotel_cluster_summary.csv"
OUTPUT_FILE = "zonation_output.csv"

df = pd.read_csv(INPUT_FILE)

# clean
df.columns = df.columns.str.strip().str.lower()

# fill missing
df["avg_estimated_capacity"] = df["avg_estimated_capacity"].fillna(0)

# ---------------------------------
# CREATE SCORE
# ---------------------------------
df["zone_score"] = (
    df["venue_count"] * 0.6 +
    df["avg_estimated_capacity"] * 0.4
)

# ---------------------------------
# CREATE ZONES
# ---------------------------------
def classify_zone(score):
    if score > df["zone_score"].quantile(0.66):
        return "High Zone"
    elif score > df["zone_score"].quantile(0.33):
        return "Medium Zone"
    else:
        return "Low Zone"

df["zone"] = df["zone_score"].apply(classify_zone)

# ---------------------------------
# SAVE
# ---------------------------------
df.to_csv(OUTPUT_FILE, index=False)

print("Zonation file saved:", OUTPUT_FILE)