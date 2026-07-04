import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler

# ---------------------------------
# INPUT / OUTPUT
# ---------------------------------
INPUT_FILE = "wedding_hotel_filtered.csv"
OUTPUT_FILE = "revenue_clustered.csv"
SUMMARY_FILE = "revenue_cluster_summary.csv"

# ---------------------------------
# LOAD DATA
# ---------------------------------
df = pd.read_csv(INPUT_FILE)
df.columns = df.columns.str.strip().str.lower()

# ---------------------------------
# REQUIRED COLUMNS
# ---------------------------------
required_cols = ["latitude", "longitude", "estimated_capacity"]
missing = [col for col in required_cols if col not in df.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")

# ---------------------------------
# CLEAN
# ---------------------------------
df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
df["estimated_capacity"] = pd.to_numeric(df["estimated_capacity"], errors="coerce")

df = df.dropna(subset=required_cols).reset_index(drop=True)

print("Rows used:", len(df))

# ---------------------------------
# FEATURES (IMPORTANT CHANGE)
# ---------------------------------
X = df[["latitude", "longitude", "estimated_capacity"]]

# scale
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ---------------------------------
# DBSCAN
# ---------------------------------
dbscan = DBSCAN(eps=0.5, min_samples=5)

df["cluster"] = dbscan.fit_predict(X_scaled)

# ---------------------------------
# SAVE CLUSTERED DATA
# ---------------------------------
df.to_csv(OUTPUT_FILE, index=False)

print("Saved:", OUTPUT_FILE)

# ---------------------------------
# SUMMARY
# ---------------------------------
summary = (
    df[df["cluster"] != -1]
    .groupby("cluster")
    .agg(
        venue_count=("cluster", "size"),
        avg_capacity=("estimated_capacity", "mean"),
        avg_lat=("latitude", "mean"),
        avg_lon=("longitude", "mean")
    )
    .reset_index()
)

summary.to_csv(SUMMARY_FILE, index=False)

print("Summary saved:", SUMMARY_FILE)

# ---------------------------------
# INFO
# ---------------------------------
num_clusters = len(set(df["cluster"])) - (1 if -1 in df["cluster"].values else 0)
noise = (df["cluster"] == -1).sum()

print("Clusters:", num_clusters)
print("Noise:", noise)