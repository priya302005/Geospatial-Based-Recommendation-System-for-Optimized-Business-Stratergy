import pandas as pd

def main():
    df = pd.read_csv("zonation_output.csv")
    df = df.sort_values(["zone_score", "cluster"], ascending=[False, True]).head(5).copy()
    df["rank"] = range(1, len(df) + 1)
    # Coordinates identify candidate regions without inventing taluk names.
    df["taluk"] = df.apply(lambda r: f"Cluster {int(r['cluster'])} ({r['avg_latitude']:.4f}, {r['avg_longitude']:.4f})", axis=1)
    df["reason"] = df["zone"].map({
        "High Zone": "Higher relative business potential",
        "Medium Zone": "Moderate relative business potential",
        "Low Zone": "Lower relative business potential"
    })
    df["final_score"] = df["zone_score"]
    df.to_csv("top_5_recommendations.csv", index=False)
    df[["rank", "cluster", "taluk", "zone", "final_score", "venue_count", "avg_estimated_capacity", "reason"]].to_csv("final_recommendation_pretty.csv", index=False)

if __name__ == "__main__":
    main()
