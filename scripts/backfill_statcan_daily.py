"""Canada first prints from Statistics Canada's *The Daily* archive (SRC-52; RESEARCH_RULES.md v6 phase 3).

The Daily pages live at /n1/daily-quotidien/YYMMDD/dqYYMMDD<letter>-eng.htm. Probed days only:
  Labour Force Survey: every Friday (LFS is released on a Friday, 08:30 ET);
  CPI: Tuesday-Friday between the 14th and 24th of each month (08:30 ET; Fridays in the early years).
For each probed day, letters a-e are tried until a page whose title matches is found. The page is kept in the raw store.
Parsed headline (first sentence wording, checked by hand on known releases before use):
  LFS: employment change ("Employment rose/fell/was little changed ... (+N)" and the unemployment rate);
  CPI: year-over-year all-items rate ("The Consumer Price Index (CPI) rose X% year over year in <Month>").
Polite: about 1 request per second. 2015-2025 only."""
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import requests

from engine.info.rawstore import store

UA = {"User-Agent": "fx-research-collector/1.0"}
OUT = Path("data/events/statcan_daily_hits.csv")


def page(d, letter):
    u = f"https://www150.statcan.gc.ca/n1/daily-quotidien/{d:%y%m%d}/dq{d:%y%m%d}{letter}-eng.htm"
    for k in range(3):
        try:
            r = requests.get(u, headers=UA, timeout=40)
            return u, r
        except Exception:
            time.sleep(5)
    return u, None


def title(t):
    m = re.search(r"<title>(.*?)</title>", t, flags=re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


days = []
START, END, KINDS = (sys.argv[1], sys.argv[2], sys.argv[3].split(",")) if len(sys.argv) > 3 else ("2015-01-01", "2025-12-31", ["LFS", "CPI"])
for d in pd.date_range(START, END):
    if d.weekday() == 4:
        days.append((d, "LFS", r"Labour Force Survey")) if "LFS" in KINDS else None
    if d.weekday() in (1, 2, 3, 4) and 14 <= d.day <= 24:   # CPI was released on Fridays in the early years
        days.append((d, "CPI", r"Consumer Price Index")) if "CPI" in KINDS else None
done = set()
if OUT.exists():
    prev = pd.read_csv(OUT)
    done = set(zip(prev.date, prev.kind))
rows = []
for d, kind, pat in days:
    if (str(d.date()), kind) in done:
        continue
    found = None
    for letter in "abcde":
        u, r = page(d, letter)
        time.sleep(0.8)
        if r is None or r.status_code != 200:
            break                        # no more items that day
        if re.search(pat, title(r.text)):
            found = (u, r)
            break
    if found:
        u, r = found
        store("SRC-52", f"statcan_{kind.lower()}_{d:%Y-%m-%d}.html", r.content, u, 200)
        rows.append(dict(date=str(d.date()), kind=kind, url=u, title=title(r.text)))
        pd.DataFrame(rows).to_csv(OUT, mode="a", header=not OUT.exists() or OUT.stat().st_size == 0, index=False)
        rows = []
D = pd.read_csv(OUT)
print(D.groupby([D.date.str[:4], "kind"]).size().unstack().to_string())
