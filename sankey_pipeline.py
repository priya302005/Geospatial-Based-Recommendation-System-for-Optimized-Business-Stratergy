import os
import pandas as pd
import plotly.graph_objects as go

OUTPUT_FILE = 'sankey_pipeline.html'


STEPS = [
    ('Raw Business Data', 'cleaned_full_dataset.csv'),
    ('Matched + Capacity', 'matched_output_with_capacity.csv'),
    ('Filtered Demand Venues', 'wedding_hotel_filtered.csv'),
    ('DBSCAN Clustered', 'wedding_hotel_clustered.csv'),
    ('Zonation Output', 'zonation_output.csv'),
    ('Final Recommendations', 'final_recommendation_pretty.csv'),
]


def safe_row_count(path: str) -> int:
    if not os.path.exists(path):
        return 0
    try:
        return len(pd.read_csv(path))
    except Exception:
        return 0


def main() -> None:
    labels = [name for name, _ in STEPS]
    values = [safe_row_count(path) for _, path in STEPS]

    # Keep flows visible even if some files are missing
    flow_values = []
    for i in range(len(values) - 1):
        v = min(values[i], values[i + 1])
        flow_values.append(v if v > 0 else 1)

    fig = go.Figure(data=[go.Sankey(
        node=dict(
            pad=20,
            thickness=22,
            line=dict(color='black', width=0.5),
            label=[f'{label}<br>Rows: {val}' for label, val in zip(labels, values)],
        ),
        link=dict(
            source=list(range(len(labels) - 1)),
            target=list(range(1, len(labels))),
            value=flow_values,
        )
    )])

    fig.update_layout(title_text='Project Flow Sankey Diagram', font_size=12)
    fig.write_html(OUTPUT_FILE)
    print(f'Saved: {OUTPUT_FILE}')


if __name__ == '__main__':
    main()
