"""Per-event GDT summary (duration, rounds, quantity, change in index) for every event in data/events/gdt_events.csv.
Results become public when the event closes: results_time = 12:00 UTC start (official calendar 2016, 2018, 2020, 2026)
+ EventDuration. Restart-safe via the raw store; generic client name; 1.5 s pacing."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd, requests
from engine.info.rawstore import last_entry, read, store
UA = {"User-Agent": "fx-research-collector/1.0"}
B = "https://s3.amazonaws.com/www-production.globaldairytrade.info/results"
G = pd.read_csv("data/events/gdt_events.csv")
out = []
for g in G.EventGUID:
    name = f"gdt_event_summary_{g}.json"; e = last_entry("SRC-58", name)
    if not (e and e.get("path")):
        try:
            r = requests.get(f"{B}/{g}/event_summary.json", headers=UA, timeout=60)
        except Exception as ex:
            print("network stop, resume later:", ex); break
        e = store("SRC-58", name, r.content if r.status_code == 200 else None, f"{B}/{g}/event_summary.json", r.status_code); time.sleep(1.5)
    if e.get("path"):
        out.append(json.loads(read(e["path"]))["EventSummary"])
S = pd.DataFrame(out)
S.to_csv("data/events/gdt_event_summaries.csv", index=False)
print(len(S), "summaries; duration values:", S.EventDuration.value_counts().head(6).to_dict() if len(S) else {})
