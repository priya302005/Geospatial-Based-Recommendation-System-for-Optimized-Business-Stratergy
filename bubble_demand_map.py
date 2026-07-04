import pandas as pd
import folium

INPUT_FILE = 'zonation_output.csv'
OUTPUT_FILE = 'bubble_demand_map.html'


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.lower()

    rename_map = {}
    if 'avg_lat' in df.columns:
        rename_map['avg_lat'] = 'avg_latitude'
    if 'avg_lon' in df.columns:
        rename_map['avg_lon'] = 'avg_longitude'
    if 'avg_capacity' in df.columns and 'avg_estimated_capacity' not in df.columns:
        rename_map['avg_capacity'] = 'avg_estimated_capacity'

    df = df.rename(columns=rename_map)

    required = ['avg_latitude', 'avg_longitude']
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f'Missing required columns: {missing}')

    df['avg_latitude'] = pd.to_numeric(df['avg_latitude'], errors='coerce')
    df['avg_longitude'] = pd.to_numeric(df['avg_longitude'], errors='coerce')

    if 'avg_estimated_capacity' not in df.columns:
        df['avg_estimated_capacity'] = 0
    if 'venue_count' not in df.columns:
        df['venue_count'] = 1
    if 'zone_score' not in df.columns:
        df['zone_score'] = 0
    if 'zone' not in df.columns:
        df['zone'] = 'Unknown'

    df['avg_estimated_capacity'] = pd.to_numeric(df['avg_estimated_capacity'], errors='coerce').fillna(0)
    df['venue_count'] = pd.to_numeric(df['venue_count'], errors='coerce').fillna(1)
    df['zone_score'] = pd.to_numeric(df['zone_score'], errors='coerce').fillna(0)

    return df.dropna(subset=['avg_latitude', 'avg_longitude']).reset_index(drop=True)


def get_color(zone: str) -> str:
    z = str(zone).lower()
    if 'high' in z:
        return 'red'
    if 'medium' in z:
        return 'orange'
    if 'low' in z:
        return 'blue'
    return 'gray'


def get_radius(capacity: float) -> float:
    # Balanced radius so bubbles stay readable
    return max(6, min(30, (capacity ** 0.5) / 2.5))


def main() -> None:
    df = load_data(INPUT_FILE)

    if df.empty:
        raise ValueError('No valid rows found in zonation_output.csv')

    m = folium.Map(
        location=[df['avg_latitude'].mean(), df['avg_longitude'].mean()],
        zoom_start=7,
        tiles='OpenStreetMap'
    )

    title_html = '''
    <h3 align="center" style="font-size:18px"><b>Bubble Demand Map</b></h3>
    <p align="center" style="font-size:12px">Bubble size = average estimated capacity | Color = zone level</p>
    '''
    m.get_root().html.add_child(folium.Element(title_html))

    for _, row in df.iterrows():
        popup = folium.Popup(
            f"<b>Cluster:</b> {row.get('cluster', 'N/A')}<br>"
            f"<b>Zone:</b> {row['zone']}<br>"
            f"<b>Venue Count:</b> {int(row['venue_count'])}<br>"
            f"<b>Avg Capacity:</b> {round(row['avg_estimated_capacity'], 2)}<br>"
            f"<b>Zone Score:</b> {round(row['zone_score'], 2)}",
            max_width=300,
        )

        folium.CircleMarker(
            location=[row['avg_latitude'], row['avg_longitude']],
            radius=get_radius(row['avg_estimated_capacity']),
            color=get_color(row['zone']),
            fill=True,
            fill_color=get_color(row['zone']),
            fill_opacity=0.55,
            weight=2,
            popup=popup,
            tooltip=f"Cluster {row.get('cluster', 'N/A')} | {row['zone']}"
        ).add_to(m)

    legend_html = '''
    <div style="position: fixed; bottom: 40px; left: 40px; z-index: 9999; 
         background: white; padding: 12px; border: 2px solid #bbb; border-radius: 8px; font-size: 13px;">
      <b>Legend</b><br>
      🔴 High Zone<br>
      🟠 Medium Zone<br>
      🔵 Low Zone<br>
      ⭕ Bubble size = Capacity
    </div>
    '''
    m.get_root().html.add_child(folium.Element(legend_html))

    m.save(OUTPUT_FILE)
    print(f'Saved: {OUTPUT_FILE}')


if __name__ == '__main__':
    main()
