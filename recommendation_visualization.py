import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------
# INPUT FILES
# ---------------------------------
TOP5_FILE = "top_5_recommendations.csv"
ZONE_FILE = "revenue_zonation_output.csv"

# ---------------------------------
# LOAD DATA
# ---------------------------------
top5_df = pd.read_csv(TOP5_FILE)
zone_df = pd.read_csv(ZONE_FILE)

top5_df.columns = top5_df.columns.str.strip().str.lower()
zone_df.columns = zone_df.columns.str.strip().str.lower()

# ---------------------------------
# CHART 1: TOP 5 RECOMMENDATIONS
# ---------------------------------
plt.figure(figsize=(10, 6))
plt.bar(top5_df["cluster"].astype(str), top5_df["final_score"])
plt.xlabel("Cluster ID")
plt.ylabel("Final Score")
plt.title("Top 5 Recommended Business Zones")
plt.tight_layout()
plt.savefig("top_5_recommendations_chart.png")
plt.close()

# ---------------------------------
# CHART 2: ZONE DISTRIBUTION
# ---------------------------------
zone_counts = zone_df["zone"].value_counts()

plt.figure(figsize=(8, 6))
plt.bar(zone_counts.index, zone_counts.values)
plt.xlabel("Zone Category")
plt.ylabel("Number of Clusters")
plt.title("Revenue Zone Distribution")
plt.tight_layout()
plt.savefig("revenue_zone_distribution.png")
plt.close()

print("Saved: top_5_recommendations_chart.png")
print("Saved: revenue_zone_distribution.png")