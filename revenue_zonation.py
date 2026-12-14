import pandas as pd

# ---------------------------------
# INPUT / OUTPUT
# ---------------------------------
INPUT_FILE = "revenue_cluster_summary.csv"
OUTPUT_FILE = "revenue_zonation_output.csv"

# ---------------------------------
# LOAD
# ---------------------------------
df = pd.read_csv(INPUT_FILE)
df.columns = df.columns.str.strip().str.lower()

# ---------------------------------
# HANDLE MISSING
# ---------------------------------
df["avg_capacity"] = df["avg_capacity"].fillna(0)

# ---------------------------------
# CREATE SCORE (REVENUE BASED)
# ---------------------------------
def normalize(column):
    values = pd.to_numeric(column, errors="raise")
    if values.isna().any() or (values < 0).any():
        raise ValueError("Invalid scoring feature")
    span = values.max() - values.min()
    return (values - values.min()) / span if span > 0 else values * 0

if df.empty:
    raise ValueError("No clusters available for scoring")

df["revenue_score"] = (
    normalize(df["venue_count"]) * 0.3 + 
    normalize(df["avg_capacity"]) * 0.7
) * 100

# ---------------------------------
# CREATE ZONES
# ---------------------------------
q1 = df["revenue_score"].quantile(0.33)
q2 = df["revenue_score"].quantile(0.66)

def classify(score):
    if score >= q2:
        return "High Revenue Zone"
    elif score >= q1:
        return "Medium Revenue Zone"
    else:
        return "Low Revenue Zone"

df["zone"] = df["revenue_score"].apply(classify)

# ---------------------------------
# SAVE
# ---------------------------------
df.to_csv(OUTPUT_FILE, index=False)

print("Revenue zonation saved:", OUTPUT_FILE)