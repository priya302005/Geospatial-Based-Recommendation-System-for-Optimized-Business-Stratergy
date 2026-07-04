import pandas as pd

INPUT_FILE = "matched_with_latlon.csv"
OUTPUT_FILE = "wedding_hotel_filtered.csv"

df = pd.read_csv(INPUT_FILE)
df.columns = df.columns.str.strip().str.lower()

print("Total rows before filtering:", len(df))

keywords = ["wedding", "marriage", "banquet", "hall", "hotel"]

def check_match(text):
    text = str(text).lower()
    return any(word in text for word in keywords)

filtered_df = df[
    df["segment"].apply(check_match) |
    df["main segment"].apply(check_match)
].copy()

print("Rows after filtering:", len(filtered_df))

filtered_df.to_csv(OUTPUT_FILE, index=False)

print("Filtered file saved as:", OUTPUT_FILE)