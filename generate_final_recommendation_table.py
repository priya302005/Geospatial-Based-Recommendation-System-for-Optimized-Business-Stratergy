import pandas as pd

INPUT_FILE = 'top_5_recommendations_with_taluk.csv'
OUTPUT_FILE = 'final_recommendation_pretty.csv'


def main() -> None:
    df = pd.read_csv(INPUT_FILE)
    df.columns = df.columns.str.strip().str.lower()

    if 'cluster' not in df.columns:
        raise ValueError("Missing 'cluster' column.")

    if 'taluk' not in df.columns:
        df['taluk'] = 'unknown'

    if 'zone' not in df.columns:
        df['zone'] = 'not_available'

    score_col = None
    for candidate in ['final_score', 'zone_score', 'revenue_score']:
        if candidate in df.columns:
            score_col = candidate
            break

    if score_col is None:
        df['score'] = None
        score_col = 'score'

    df = df.copy()
    df['rank'] = range(1, len(df) + 1)

    def reason_builder(row: pd.Series) -> str:
        zone = str(row.get('zone', '')).lower()
        if 'high' in zone:
            return 'High demand and strong business potential'
        if 'medium' in zone:
            return 'Moderate demand and good expansion scope'
        if 'low' in zone:
            return 'Lower demand but possible future opportunity'
        return 'Recommended based on cluster analysis'

    df['reason'] = df.apply(reason_builder, axis=1)

    output = pd.DataFrame({
        'Rank': df['rank'],
        'Cluster': df['cluster'],
        'Taluk': df['taluk'],
        'Zone': df['zone'],
        'Score': df[score_col],
        'Reason': df['reason']
    })

    output.to_csv(OUTPUT_FILE, index=False)
    print(f'Saved: {OUTPUT_FILE}')
    print(output.to_string(index=False))


if __name__ == '__main__':
    main()
