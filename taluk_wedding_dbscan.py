import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
import matplotlib.pyplot as plt
#taluk_wedding_dbscan.py
# -------------------------------
# File path
# -------------------------------
file_path = r"C:\Users\Priya Dharshini\OneDrive\Desktop\GEOSPATIAL RECOMMENDATION SYSTEM\MCPDATA_89_PROCESSED_20260304_165713.csv"

# -------------------------------
# Step 1: Load CSV
# -------------------------------
df = pd.read_csv(file_path, encoding='cp1252')
print(f"Total rows in CSV: {len(df)}")

# -------------------------------
# Step 2: Filter for Wedding hotels
# -------------------------------
wedding_hotels = df[df['segment'].str.strip().str.lower().str.contains('wedding', na=False)].copy()
wedding_hotels['rating'] = pd.to_numeric(wedding_hotels['rating'], errors='coerce')
wedding_hotels = wedding_hotels[wedding_hotels['rating'] >= 3]

print(f"Hotels after wedding + rating filter: {len(wedding_hotels)}")

# -------------------------------
# Step 3: Aggregate by location
# -------------------------------
if 'revenue' not in wedding_hotels.columns:
    wedding_hotels['revenue'] = wedding_hotels['rating'] * 1000  # proxy

aggregated = wedding_hotels.groupby(['latitude','longitude'], as_index=False).agg({
    'revenue':'mean',
    'hotel_name':'count'
}).rename(columns={'hotel_name':'hotel_count'})

print(f"Aggregated locations: {len(aggregated)}")
print(aggregated.head())

# -------------------------------
# Step 4: DBSCAN clustering
# -------------------------------
X = aggregated[['latitude','longitude','revenue']]

if len(X) == 0:
    print("No data available for clustering. Exiting.")
    exit()

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

dbscan = DBSCAN(eps=0.5, min_samples=2)
aggregated['cluster'] = dbscan.fit_predict(X_scaled)

print("Clusters after DBSCAN:")
print(aggregated)

# -------------------------------
# Step 5: Plot clusters
# -------------------------------
plt.figure(figsize=(10,6))
plt.scatter(
    aggregated['longitude'],
    aggregated['latitude'],
    c=aggregated['cluster'],
    cmap='tab10',
    s=aggregated['hotel_count']*20  # size proportional to hotel count
)
plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.title("DBSCAN Clustering of Wedding Hotels by Location & Revenue")
plt.colorbar(label='Cluster')
plt.show()
