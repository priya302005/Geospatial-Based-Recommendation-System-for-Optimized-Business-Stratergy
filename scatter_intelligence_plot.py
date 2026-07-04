import pandas as pd
import matplotlib.pyplot as plt

INPUT_FILE = 'zonation_output.csv'
OUTPUT_FILE = 'scatter_intelligence_plot.png'


def main() -> None:
    df = pd.read_csv(INPUT_FILE)
    df.columns = df.columns.str.strip().str.lower()

    rename_map = {}
    if 'avg_capacity' in df.columns and 'avg_estimated_capacity' not in df.columns:
        rename_map['avg_capacity'] = 'avg_estimated_capacity'
    df = df.rename(columns=rename_map)

    needed = ['venue_count', 'avg_estimated_capacity']
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise ValueError(f'Missing required columns: {missing}')

    if 'zone_score' not in df.columns:
        df['zone_score'] = 0
    if 'zone' not in df.columns:
        df['zone'] = 'Unknown'
    if 'cluster' not in df.columns:
        df['cluster'] = range(len(df))

    df['venue_count'] = pd.to_numeric(df['venue_count'], errors='coerce')
    df['avg_estimated_capacity'] = pd.to_numeric(df['avg_estimated_capacity'], errors='coerce')
    df['zone_score'] = pd.to_numeric(df['zone_score'], errors='coerce').fillna(0)
    df = df.dropna(subset=['venue_count', 'avg_estimated_capacity']).reset_index(drop=True)

    if df.empty:
        raise ValueError('No valid rows found for scatter plot.')

    color_map = {
        'high zone': 'red',
        'medium zone': 'orange',
        'low zone': 'blue',
        'unknown': 'gray'
    }
    colors = [color_map.get(str(z).lower(), 'gray') for z in df['zone']]
    sizes = df['zone_score'].clip(lower=1) * 2 + 60

    plt.figure(figsize=(10, 6))
    plt.scatter(df['venue_count'], df['avg_estimated_capacity'], s=sizes, c=colors, alpha=0.65, edgecolors='black')

    for _, row in df.iterrows():
        plt.annotate(str(row['cluster']), (row['venue_count'], row['avg_estimated_capacity']), fontsize=8, xytext=(5, 5), textcoords='offset points')

    plt.xlabel('Venue Count')
    plt.ylabel('Average Estimated Capacity')
    plt.title('Scatter Intelligence Plot')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_FILE, dpi=200)
    plt.close()

    print(f'Saved: {OUTPUT_FILE}')


if __name__ == '__main__':
    main()
