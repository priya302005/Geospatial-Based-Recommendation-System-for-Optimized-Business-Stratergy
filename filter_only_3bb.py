import os
import gc
import time
import pandas as pd

INPUT_FILE = "3bb_buildings.csv"
OUTPUT_FILE = "3bb_filtered.csv"

CHUNK_SIZE = 100000
CONFIDENCE_THRESHOLD = 0.70

MIN_LAT = 8.0580914
MAX_LAT = 13.3476937
MIN_LON = 76.0150898
MAX_LON = 80.0199835

FINAL_COLS = ["latitude", "longitude", "area_in_meters", "confidence", "geometry"]

COLUMN_ALIASES = {
    "latitude": ["latitude", "lat", "y"],
    "longitude": ["longitude", "lon", "lng", "x"],
    "area_in_meters": ["area_in_meters", "area", "area(m2)", "area_m2"],
    "confidence": ["confidence", "confidence_score", "score"],
    "geometry": ["geometry", "polygon", "wkt", "geom"]
}

def normalize_columns(cols):
    return [str(c).strip().lower() for c in cols]

def build_rename_map(actual_columns):
    rename_map = {}
    actual_set = set(actual_columns)

    for standard_col, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in actual_set:
                rename_map[alias] = standard_col
                break
    return rename_map

def main():
    start_time = time.time()

    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

    if os.path.exists(OUTPUT_FILE):
        os.remove(OUTPUT_FILE)

    chunk_no = 0
    total_rows_read = 0
    total_rows_kept = 0
    header_written = False

    print(f"Starting only 3rd file filtering: {INPUT_FILE}")

    for chunk in pd.read_csv(INPUT_FILE, chunksize=CHUNK_SIZE, low_memory=True):
        chunk_no += 1
        print("\n" + "-" * 50)
        print(f"Processing chunk {chunk_no}")

        chunk.columns = normalize_columns(chunk.columns)
        rename_map = build_rename_map(chunk.columns)
        chunk = chunk.rename(columns=rename_map)

        missing_cols = [col for col in FINAL_COLS if col not in chunk.columns]
        if missing_cols:
            print(f"Chunk skipped - missing columns: {missing_cols}")
            continue

        chunk = chunk[FINAL_COLS].copy()

        total_rows_read += len(chunk)

        chunk["latitude"] = pd.to_numeric(chunk["latitude"], errors="coerce")
        chunk["longitude"] = pd.to_numeric(chunk["longitude"], errors="coerce")
        chunk["area_in_meters"] = pd.to_numeric(chunk["area_in_meters"], errors="coerce")
        chunk["confidence"] = pd.to_numeric(chunk["confidence"], errors="coerce")

        chunk = chunk.dropna(subset=FINAL_COLS)

        chunk = chunk[
            (chunk["latitude"] >= MIN_LAT) & (chunk["latitude"] <= MAX_LAT) &
            (chunk["longitude"] >= MIN_LON) & (chunk["longitude"] <= MAX_LON) &
            (chunk["confidence"] >= CONFIDENCE_THRESHOLD)
        ].reset_index(drop=True)

        rows_kept = len(chunk)
        total_rows_kept += rows_kept
        print("Rows kept:", rows_kept)

        if rows_kept > 0:
            chunk.to_csv(
                OUTPUT_FILE,
                mode="a",
                header=not header_written,
                index=False
            )
            header_written = True

        del chunk
        gc.collect()

    print("\nFiltering completed")
    print("Saved:", OUTPUT_FILE)
    print("Total rows read:", total_rows_read)
    print("Total rows kept:", total_rows_kept)
    print("Total time:", round(time.time() - start_time, 2), "sec")

if __name__ == "__main__":
    main()