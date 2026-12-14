from pathlib import Path
import json
import re
import pandas as pd

base = Path(__file__).resolve().parent
rec_file = base / "final_recommendation_pretty.csv"
source_html = base / "proper_entire_dashboard.html"
df = pd.read_csv(rec_file)
records = json.loads(df.to_json(orient="records"))
payload = json.dumps(records, allow_nan=False).replace("<", "\\u003c")
html = source_html.read_text(encoding="utf-8")
html, count = re.subn(r"const recommendationData = .*?;\s*\n", lambda _: "const recommendationData = " + payload + ";\n", html, count=1)
if count != 1:
    raise ValueError("Dashboard recommendation data declaration not found")
source_html.write_text(html, encoding="utf-8")
print("Dashboard updated from actual recommendation CSV.")
