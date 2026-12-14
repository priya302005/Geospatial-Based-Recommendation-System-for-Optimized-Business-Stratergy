import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler

# ---------------------------------
# INPUT / OUTPUT
# ---------------------------------
INPUT_FILE = "wedding_hotel_filtered.csv"


OUTPUT_FILE = "wedding_hotel_clustered.csv"
SUMMARY_FILE = "wedding_hotel_cluster_summary.csv"

# ---------------------------------
# LOAD DATA
# ---------------------------------
df = pd.read_csv(INPUT_FILE)
df.columns = df.columns.str.strip().str.lower()

# ---------------------------------
# CHECK REQUIRED COLUMNS
# ---------------------------------
required_cols = ["latitude", "longitude", "area_in_meters", "estimated_capacity"]
missing_cols = [col for col in required_cols if col not in df.columns]

if missing_cols:
    raise ValueError(f"Missing required columns: {missing_cols}")

# ---------------------------------
# CLEAN LAT / LON
# ---------------------------------
df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

for col in ["area_in_meters", "estimated_capacity"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
df = df.dropna(subset=required_cols).reset_index(drop=True)

print("Rows used for clustering:", len(df))

# ---------------------------------
# PREPARE FEATURES
# ---------------------------------
X = df[["latitude", "longitude"]].copy()

# scale data
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ---------------------------------
# DBSCAN
# ---------------------------------
# You can tune these later
dbscan = DBSCAN(eps=0.08, min_samples=5)

df["cluster"] = dbscan.fit_predict(X_scaled)

# ---------------------------------
# SAVE CLUSTERED DATA
# ---------------------------------
df.to_csv(OUTPUT_FILE, index=False)

print("Clustered file saved as:", OUTPUT_FILE)

# ---------------------------------
# SUMMARY
# ---------------------------------
cluster_summary = (
    df[df["cluster"] != -1]
    .groupby("cluster")
    .agg(
        venue_count=("cluster", "size"),
        avg_latitude=("latitude", "mean"),
        avg_longitude=("longitude", "mean"),
        avg_area_in_meters=("area_in_meters", "mean"),
        avg_estimated_capacity=("estimated_capacity", "mean")
    )
    .reset_index()
)

cluster_summary.to_csv(SUMMARY_FILE, index=False)

print("Cluster summary file saved as:", SUMMARY_FILE)

# ---------------------------------
# PRINT BASIC RESULT
# ---------------------------------
num_clusters = len(set(df["cluster"])) - (1 if -1 in df["cluster"].values else 0)
num_noise = (df["cluster"] == -1).sum()

print("Number of clusters found:", num_clusters)
print("Number of noise points:", num_noise)

print("\nCluster counts:")
print(df["cluster"].value_counts().sort_index())