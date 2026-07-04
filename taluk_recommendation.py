import pandas as pd

# ---------------------------------
# INPUT / OUTPUT
# ---------------------------------
TOP5_FILE = "top_5_recommendations.csv"
TALUK_FILE = "cluster_with_taluk.csv"
OUTPUT_FILE = "top_5_recommendations_with_taluk.csv"

# ---------------------------------
# LOAD DATA
# ---------------------------------
top5_df = pd.read_csv(TOP5_FILE)
taluk_df = pd.read_csv(TALUK_FILE)

top5_df.columns = top5_df.columns.str.strip().str.lower()
taluk_df.columns = taluk_df.columns.str.strip().str.lower()

# ---------------------------------
# CHECK REQUIRED COLUMNS
# ---------------------------------
if "cluster" not in top5_df.columns:
    raise ValueError("Missing 'cluster' column in top_5_recommendations.csv")

if "cluster" not in taluk_df.columns:
    raise ValueError("Missing 'cluster' column in cluster_with_taluk.csv")

if "taluk" not in taluk_df.columns:
    raise ValueError("Missing 'taluk' column in cluster_with_taluk.csv")

# ---------------------------------
# GET MOST COMMON TALUK PER CLUSTER
# ---------------------------------
taluk_summary = (
    taluk_df.groupby("cluster")["taluk"]
    .agg(lambda x: x.mode().iloc[0] if not x.mode().empty else "unknown")
    .reset_index()
)

# ---------------------------------
# MERGE
# ---------------------------------
final_df = pd.merge(top5_df, taluk_summary, on="cluster", how="left")

# fill missing
final_df["taluk"] = final_df["taluk"].fillna("unknown")

# ---------------------------------
# SAVE
# ---------------------------------
final_df.to_csv(OUTPUT_FILE, index=False)

print("Saved:", OUTPUT_FILE)
print("\nTop 5 Recommendations with Taluk:\n")
print(final_df.to_string(index=False))