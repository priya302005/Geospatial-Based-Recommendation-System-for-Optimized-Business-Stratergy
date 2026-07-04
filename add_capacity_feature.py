import pandas as pd

INPUT_FILE = "matched_output_tn_final.csv"
OUTPUT_FILE = "matched_output_with_capacity.csv"

df = pd.read_csv(INPUT_FILE)
df.columns = df.columns.str.strip().str.lower()

# Convert area
df["area_in_meters"] = pd.to_numeric(df["area_in_meters"], errors="coerce")

# Add capacity
df["estimated_capacity"] = (df["area_in_meters"] * 0.7).round()

df.to_csv(OUTPUT_FILE, index=False)

print("Saved:", OUTPUT_FILE)
print("Rows:", len(df))