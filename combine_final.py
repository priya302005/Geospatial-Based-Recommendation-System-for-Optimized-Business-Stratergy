import pandas as pd

files = [
    "matched_output_3a5.csv",
    "matched_output_3b1.csv",
    "matched_output_3bb.csv"
]

dfs = [pd.read_csv(f) for f in files]
combined_df = pd.concat(dfs, ignore_index=True)

combined_df.columns = combined_df.columns.str.strip().str.lower()
combined_df["area_in_meters"] = pd.to_numeric(combined_df["area_in_meters"], errors="coerce")
combined_df["confidence"] = pd.to_numeric(combined_df["confidence"], errors="coerce")

combined_df = combined_df.sort_values(by="area_in_meters", ascending=False)
final_df = combined_df.drop_duplicates(subset=["href"]).reset_index(drop=True)

final_df.to_csv("matched_output_tn_final.csv", index=False)

print("Final file saved: matched_output_tn_final.csv")
print("Final rows:", len(final_df))