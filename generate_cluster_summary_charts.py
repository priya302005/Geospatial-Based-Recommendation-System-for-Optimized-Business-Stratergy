import pandas as pd
import matplotlib.pyplot as plt

INPUT_FILE = 'wedding_hotel_cluster_summary.csv'

VENUE_CHART = 'cluster_venue_count.png'
CAPACITY_CHART = 'cluster_avg_capacity.png'
SCATTER_CHART = 'cluster_capacity_vs_venues.png'


def load_data() -> pd.DataFrame:
    df = pd.read_csv(INPUT_FILE)
    df.columns = df.columns.str.strip().str.lower()

    if 'cluster' not in df.columns or 'venue_count' not in df.columns:
        raise ValueError('Required columns missing in wedding_hotel_cluster_summary.csv')

    if 'avg_estimated_capacity' not in df.columns:
        raise ValueError("Column 'avg_estimated_capacity' not found.")

    df['cluster'] = pd.to_numeric(df['cluster'], errors='coerce')
    df['venue_count'] = pd.to_numeric(df['venue_count'], errors='coerce')
    df['avg_estimated_capacity'] = pd.to_numeric(df['avg_estimated_capacity'], errors='coerce')

    df = df.dropna(subset=['cluster', 'venue_count', 'avg_estimated_capacity']).reset_index(drop=True)
    return df


def save_venue_count_chart(df: pd.DataFrame) -> None:
    plt.figure(figsize=(10, 6))
    plt.bar(df['cluster'].astype(int).astype(str), df['venue_count'])
    plt.xlabel('Cluster ID')
    plt.ylabel('Venue Count')
    plt.title('Venue Count per Cluster')
    plt.tight_layout()
    plt.savefig(VENUE_CHART)
    plt.close()


def save_capacity_chart(df: pd.DataFrame) -> None:
    plt.figure(figsize=(10, 6))
    plt.bar(df['cluster'].astype(int).astype(str), df['avg_estimated_capacity'])
    plt.xlabel('Cluster ID')
    plt.ylabel('Average Estimated Capacity')
    plt.title('Average Estimated Capacity per Cluster')
    plt.tight_layout()
    plt.savefig(CAPACITY_CHART)
    plt.close()


def save_scatter_chart(df: pd.DataFrame) -> None:
    plt.figure(figsize=(10, 6))
    plt.scatter(df['venue_count'], df['avg_estimated_capacity'])
    for _, row in df.iterrows():
        plt.annotate(str(int(row['cluster'])), (row['venue_count'], row['avg_estimated_capacity']))
    plt.xlabel('Venue Count')
    plt.ylabel('Average Estimated Capacity')
    plt.title('Cluster Capacity vs Venue Count')
    plt.tight_layout()
    plt.savefig(SCATTER_CHART)
    plt.close()


def main() -> None:
    df = load_data()
    if df.empty:
        raise ValueError('No valid cluster summary rows found.')

    save_venue_count_chart(df)
    save_capacity_chart(df)
    save_scatter_chart(df)

    print(f'Saved: {VENUE_CHART}')
    print(f'Saved: {CAPACITY_CHART}')
    print(f'Saved: {SCATTER_CHART}')


if __name__ == '__main__':
    main()
