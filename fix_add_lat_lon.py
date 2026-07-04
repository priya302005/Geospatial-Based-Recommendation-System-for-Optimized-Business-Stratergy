import pandas as pd

# files
MAIN_FILE = "matched_output_with_capacity.csv"
POINT_FILE = "cleaned_full_dataset.csv"
OUTPUT_FILE = "matched_with_latlon.csv"

# load both
main_df = pd.read_csv(MAIN_FILE)
points_df = pd.read_csv(POINT_FILE)

# clean columns
main_df.columns = main_df.columns.str.strip().str.lower()
points_df.columns = points_df.columns.str.strip().str.lower()

# merge using common column (href OR sno)
if "href" in main_df.columns and "href" in points_df.columns:
    merged = pd.merge(main_df, points_df[["href", "latitude", "longitude"]], on="href", how="left")
else:
    merged = pd.merge(main_df, points_df[["sno", "latitude", "longitude"]], on="sno", how="left")

# save
merged.to_csv(OUTPUT_FILE, index=False)

print("Saved:", OUTPUT_FILE)
print("Rows:", len(merged))