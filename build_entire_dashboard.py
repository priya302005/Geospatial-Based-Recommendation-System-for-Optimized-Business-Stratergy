
from pathlib import Path
import base64, json, pandas as pd

base = Path(__file__).resolve().parent

def img_to_data_uri(path):
    p = base / path
    if not p.exists():
        return None
    mime = 'image/png' if p.suffix.lower()=='.png' else 'image/jpeg'
    data = base64.b64encode(p.read_bytes()).decode('ascii')
    return f"data:{mime};base64,{data}"

# Put your CSV file in the same folder as this script
rec_file = base / "final_recommendation_pretty.csv"
records = []
if rec_file.exists():
    df = pd.read_csv(rec_file).fillna("")
    for i, r in enumerate(df.to_dict(orient="records"), start=1):
        rr = {str(k).strip().lower().replace(" ","_"): v for k,v in r.items()}
        rr.setdefault("rank", i)
        rr.setdefault("taluk", rr.get("location","Unknown"))
        rr.setdefault("zone", rr.get("zone_category","Unknown"))
        rr.setdefault("final_score", rr.get("score", rr.get("zone_score","")))
        rr.setdefault("venue_count", rr.get("venues",""))
        rr.setdefault("avg_estimated_capacity", rr.get("avg_capacity",""))
        rr.setdefault("reason", "Recommended based on zone strength, venue density, and estimated capacity")
        records.append(rr)
if not records:
    records = [
        {"rank":1,"taluk":"Trichy","zone":"High Zone","final_score":92.4,"venue_count":25,"avg_estimated_capacity":910,"reason":"High venue density and strong average capacity"},
        {"rank":2,"taluk":"Madurai","zone":"High Zone","final_score":88.7,"venue_count":22,"avg_estimated_capacity":860,"reason":"Large event venues with strong demand concentration"},
        {"rank":3,"taluk":"Salem","zone":"Medium Zone","final_score":72.1,"venue_count":15,"avg_estimated_capacity":640,"reason":"Moderate demand with expansion opportunity"},
    ]

# Reuse the provided HTML file if available
source_html = base / "proper_entire_dashboard.html"
if source_html.exists():
    print("Dashboard already exists:", source_html.name)
else:
    print("Place proper_entire_dashboard.html next to this script.")
