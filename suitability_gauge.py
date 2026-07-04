import pandas as pd
import plotly.graph_objects as go

INPUT_FILE = 'final_recommendation_pretty.csv'
OUTPUT_FILE = 'suitability_gauge.html'


def normalize_to_100(value: float, min_v: float, max_v: float) -> float:
    if max_v == min_v:
        return 100.0
    return ((value - min_v) / (max_v - min_v)) * 100


def main() -> None:
    df = pd.read_csv(INPUT_FILE)
    df.columns = df.columns.str.strip().str.lower()

    score_col = None
    for candidate in ['final_score', 'zone_score', 'score']:
        if candidate in df.columns:
            score_col = candidate
            break

    if score_col is None:
        raise ValueError('final_recommendation_pretty.csv must contain one of: final_score, zone_score, score')

    df[score_col] = pd.to_numeric(df[score_col], errors='coerce')
    df = df.dropna(subset=[score_col]).sort_values(score_col, ascending=False).reset_index(drop=True)

    if df.empty:
        raise ValueError('No valid rows found for gauge chart.')

    top = df.iloc[0]
    gauge_value = normalize_to_100(top[score_col], df[score_col].min(), df[score_col].max())

    title_name = top.get('taluk', top.get('cluster', 'Top Area'))

    fig = go.Figure(go.Indicator(
        mode='gauge+number',
        value=round(gauge_value, 2),
        title={'text': f'Suitability Score - {title_name}'},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': 'darkgreen'},
            'steps': [
                {'range': [0, 40], 'color': '#fca5a5'},
                {'range': [40, 70], 'color': '#fdba74'},
                {'range': [70, 100], 'color': '#86efac'},
            ],
        }
    ))

    fig.update_layout(height=450)
    fig.write_html(OUTPUT_FILE)
    print(f'Saved: {OUTPUT_FILE}')


if __name__ == '__main__':
    main()
