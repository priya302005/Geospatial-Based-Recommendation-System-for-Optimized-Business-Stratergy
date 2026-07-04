import pandas as pd

# -------------------------------
# INPUT FILE NAME
# -------------------------------
INPUT_FILE = "MCP.xlsx"

# -------------------------------
# OUTPUT FILE NAME
# -------------------------------
OUTPUT_FILE = "cleaned_full_dataset.csv"

# -------------------------------
# LOAD DATA
# -------------------------------
df = pd.read_excel(INPUT_FILE)

print("Original rows:", len(df))
print("Original columns:", df.columns.tolist())

# -------------------------------
# STANDARDIZE COLUMN NAMES
# -------------------------------
df.columns = df.columns.str.strip().str.lower()

print("Cleaned columns:", df.columns.tolist())

# -------------------------------
# CONVERT LAT/LON TO NUMERIC
# -------------------------------
df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')

# -------------------------------
# REMOVE INVALID LAT/LON ROWS
# -------------------------------
df = df.dropna(subset=['latitude', 'longitude'])

# -------------------------------
# FILTER VALID TAMIL NADU RANGE
# -------------------------------
df = df[
    (df['latitude'] >= 8) & (df['latitude'] <= 14) &
    (df['longitude'] >= 76) & (df['longitude'] <= 80)
]

# -------------------------------
# REMOVE DUPLICATES
# -------------------------------
df = df.drop_duplicates(subset=['latitude', 'longitude', 'hotel name'])

# -------------------------------
# CLEAN TEXT COLUMNS
# -------------------------------
if 'hotel name' in df.columns:
    df['hotel name'] = df['hotel name'].astype(str).str.strip()

if 'segment' in df.columns:
    df['segment'] = df['segment'].astype(str).str.strip()

if 'main segment' in df.columns:
    df['main segment'] = df['main segment'].astype(str).str.strip()

# -------------------------------
# RESET INDEX
# -------------------------------
df = df.reset_index(drop=True)

# -------------------------------
# SAVE CLEAN DATA
# -------------------------------
df.to_csv(OUTPUT_FILE, index=False)

print("Cleaned rows:", len(df))
print("Saved file:", OUTPUT_FILE)