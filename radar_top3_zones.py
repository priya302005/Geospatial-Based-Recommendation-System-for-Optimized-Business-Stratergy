import math
import pandas as pd
import matplotlib.pyplot as plt

INPUT_FILE = 'zonation_output.csv'
OUTPUT_FILE = 'radar_top3_zones.png'


def normalize_series(series: pd.Series) -> pd.Series:
    min_val = series.min()
    max_val = series.max()
    if max_val == min_val:
        return pd.Series([1.0] * len(series), index=series.index)
    return (series - min_val) / (max_val - min_val)


def main() -> None:
    df = pd.read_csv(INPUT_FILE)
    df.columns = df.columns.str.strip().str.lower()

    rename_map = {}
    if 'avg_capacity' in df.columns and 'avg_estimated_capacity' not in df.columns:
        rename_map['avg_capacity'] = 'avg_estimated_capacity'
    df = df.rename(columns=rename_map)

    for col in ['venue_count', 'avg_estimated_capacity']:
        if col not in df.columns:
            raise ValueError(f'Missing required column: {col}')
        df[col] = pd.to_numeric(df[col], errors='coerce')

    if 'zone_score' not in df.columns:
        df['zone_score'] = df['venue_count'] * 0.6 + df['avg_estimated_capacity'].fillna(0) * 0.4
    else:
        df['zone_score'] = pd.to_numeric(df['zone_score'], errors='coerce')

    if 'cluster' not in df.columns:
        df['cluster'] = range(len(df))

    df = df.dropna(subset=['venue_count', 'avg_estimated_capacity', 'zone_score']).reset_index(drop=True)
    top3 = df.sort_values('zone_score', ascending=False).head(3).copy()

    if top3.empty:
        raise ValueError('No valid rows found for radar chart.')

    metrics = ['venue_count', 'avg_estimated_capacity', 'zone_score']
    norm_df = top3.copy()
    for col in metrics:
        norm_df[col] = normalize_series(top3[col])

    categories = ['Venue Count', 'Avg Capacity', 'Zone Score']
    angles = [n / float(len(categories)) * 2 * math.pi for n in range(len(categories))]
    angles += angles[:1]

    plt.figure(figsize=(8, 8))
    ax = plt.subplot(111, polar=True)
    ax.set_theta_offset(math.pi / 2)
    ax.set_theta_direction(-1)
    plt.xticks(angles[:-1], categories)
    ax.set_rlabel_position(0)
    plt.yticks([0.2, 0.4, 0.6, 0.8, 1.0], ['0.2', '0.4', '0.6', '0.8', '1.0'])
    plt.ylim(0, 1)

    for _, row in norm_df.iterrows():
        values = [row[m] for m in metrics]
        values += values[:1]
        ax.plot(angles, values, linewidth=2, label=f"Cluster {row['cluster']}")
        ax.fill(angles, values, alpha=0.08)

    plt.title('Top 3 Zones Comparison Radar Chart', y=1.08)
    plt.legend(loc='upper right', bbox_to_anchor=(1.25, 1.10))
    plt.tight_layout()
    plt.savefig(OUTPUT_FILE, dpi=200, bbox_inches='tight')
    plt.close()

    print(f'Saved: {OUTPUT_FILE}')


if __name__ == '__main__':
    main()
