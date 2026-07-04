import pandas as pd
import folium

INPUT_FILE = 'wedding_hotel_filtered.csv'
OUTPUT_FILE = 'points_before_clustering_map.html'


def main() -> None:
    df = pd.read_csv(INPUT_FILE)
    df.columns = df.columns.str.strip().str.lower()

    required = ['latitude', 'longitude']
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f'Missing required columns: {missing}')

    for col in required:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    df = df.dropna(subset=required).reset_index(drop=True)
    if df.empty:
        raise ValueError('No valid latitude/longitude rows found.')

    center_lat = df['latitude'].mean()
    center_lon = df['longitude'].mean()

    m = folium.Map(location=[center_lat, center_lon], zoom_start=7)

    for _, row in df.iterrows():
        popup_parts = [
            f"<b>Latitude:</b> {row['latitude']}",
            f"<b>Longitude:</b> {row['longitude']}"
        ]
        if 'hotel_name' in df.columns and pd.notna(row.get('hotel_name')):
            popup_parts.insert(0, f"<b>Name:</b> {row['hotel_name']}")
        if 'segment' in df.columns and pd.notna(row.get('segment')):
            popup_parts.append(f"<b>Segment:</b> {row['segment']}")
        if 'estimated_capacity' in df.columns and pd.notna(row.get('estimated_capacity')):
            popup_parts.append(f"<b>Estimated Capacity:</b> {row['estimated_capacity']}")

        folium.CircleMarker(
            location=[row['latitude'], row['longitude']],
            radius=3,
            color='blue',
            fill=True,
            fill_opacity=0.6,
            popup=folium.Popup('<br>'.join(popup_parts), max_width=300)
        ).add_to(m)

    m.save(OUTPUT_FILE)
    print(f'Saved: {OUTPUT_FILE}')
    print(f'Rows plotted: {len(df)}')


if __name__ == '__main__':
    main()
