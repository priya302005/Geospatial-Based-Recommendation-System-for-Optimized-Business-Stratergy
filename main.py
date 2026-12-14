import subprocess
import sys
from pathlib import Path

base = Path(__file__).resolve().parent
if not (base / "wedding_hotel_filtered.csv").is_file():
    raise SystemExit("Missing wedding_hotel_filtered.csv; run preprocessing first.")

scripts = [
    "wedding_hotel_dbscan.py", "zonation.py", "map_visualization.py",
    "generate_heatmap.py", "zonation_map.py", "bubble_demand_map.py",
    "generate_cluster_summary_charts.py", "scatter_intelligence_plot.py",
    "revenue_based_dbscan.py", "revenue_zonation.py", "generate_revenue_map.py",
    "generate_final_recommendation_table.py", "build_entire_dashboard.py",
]
for script in scripts:
    print(f"Running {script}...", flush=True)
    subprocess.run([sys.executable, str(base / script)], cwd=base, check=True)
print("Project execution completed.")
