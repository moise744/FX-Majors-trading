"""Cross-check of the owned BLS payroll first prints against ALFRED PAYEMS vintages (data-quality, no prices).
For each release date d: vintage of PAYEMS as of d; first-print change = last level - previous level (thousands).
Raw ALFRED responses are kept in the raw store under SRC-1 (historical backfill, collection time = now)."""
import io, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd, requests
from engine.info.rawstore import store
UA = {"User-Agent": "fx-research-collector/1.0"}
b = pd.read_csv('data/prerelease/bls_empsit/first_prints.csv', parse_dates=['release'])
rows = []
for d in b.release:
    url = f'https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=PAYEMS&vintage_date={d.date()}'
    for k in range(4):
        try:
            r = requests.get(url, headers=UA, timeout=60)
            if r.status_code == 200 and r.text[:4] in ('obse', 'DATE'): break
        except Exception: pass
        time.sleep(5 * (k + 1))
    store('SRC-1', f'alfred_payems_vintage_{d.date()}.csv', r.content, url, r.status_code)
    x = pd.read_csv(io.StringIO(r.text)); x.columns = ['date', 'v']; x = x.dropna()
    rows.append(dict(release=d, ref=x.date.iloc[-1], alfred_change=round(x.v.iloc[-1] - x.v.iloc[-2], 1)))
    time.sleep(0.5)
A = pd.DataFrame(rows).merge(b[['release', 'value_k']], on='release')
A['diff'] = A.alfred_change - A.value_k
A.to_csv('reports/phase3_payroll_first_print_check.csv', index=False)
print('releases', len(A), '| |diff|<=1k:', (A['diff'].abs() <= 1).sum(), '| larger:'); print(A[A['diff'].abs() > 1].to_string(index=False))
