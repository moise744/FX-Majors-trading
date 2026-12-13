"""Backfill central-bank decision dates 2015-2025 from official press-release URLs (RESEARCH_RULES.md v6 phase 3).
BoC: fixed-announcement-date press releases at /YYYY/MM/fad-press-release-YYYY-MM-DD/ (probe every Wednesday).
BoE: Monetary Policy Summary pages at /monetary-policy-summary-and-minutes/YYYY/<month>-YYYY (probe every month).
A page that exists (HTTP 200) is kept in the raw store as evidence; the list goes to data/events/. Polite: 1 request/s."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd, requests
from engine.info.rawstore import store
UA = {"User-Agent": "fx-research-collector/1.0"}
def get(url):
    for k in range(3):
        try: return requests.get(url, headers=UA, timeout=40)
        except Exception: time.sleep(5)
    return None
out = []
for d in pd.date_range('2015-01-01', '2025-12-31', freq='W-WED'):
    url = f'https://www.bankofcanada.ca/{d:%Y}/{d:%m}/fad-press-release-{d:%Y-%m-%d}/'
    r = get(url)
    if r is not None and r.status_code == 200 and 'fad-press-release' in r.url:
        store('SRC-53', f'boc_fad_{d:%Y-%m-%d}.html', r.content, url, 200); out.append(dict(bank='BoC', date=d.date(), url=url))
    time.sleep(1)
for m in pd.period_range('2015-01', '2025-12', freq='M'):
    url = f'https://www.bankofengland.co.uk/monetary-policy-summary-and-minutes/{m.year}/{m.strftime("%B").lower()}-{m.year}'
    r = get(url)
    if r is not None and r.status_code == 200:
        store('SRC-41', f'boe_mps_{m}.html', r.content, url, 200); out.append(dict(bank='BoE', date=str(m), url=url))
    time.sleep(1)
D = pd.DataFrame(out); D.to_csv('data/events/boc_boe_decisions_probe.csv', index=False)
print(D.groupby(['bank', D.date.astype(str).str[:4]]).size().unstack(0).to_string())
