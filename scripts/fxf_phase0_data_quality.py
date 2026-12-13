"""FXF Phase 0 (RESEARCH_RULES.md v4 §18, §21): data-quality and spread inventory for the owned Dukascopy 1-minute majors 2015-2025.
Outputs reports/phase0/fx_data_quality_by_pair_year.csv and fx_spread_by_hour.csv. Descriptive only (no returns, no outcomes)."""
import glob, os
import numpy as np, pandas as pd
os.makedirs('reports/phase0', exist_ok=True)
PIP = {'usdjpy': 0.01}
rows, hours = [], []
for f in sorted(glob.glob('downloader/data/processed/*_m1_*.csv')):
    pair, year = os.path.basename(f).split('_m1_')[0], int(f[-8:-4])
    d = pd.read_csv(f, usecols=['timestamp', 'open', 'high', 'low', 'close', 'spread'])
    ts = pd.to_datetime(d.timestamp, utc=True); pip = PIP.get(pair, 0.0001)
    ny = ts.dt.tz_convert('America/New_York')
    # trading week: Sunday 17:00 NY -> Friday 17:00 NY
    wd, hr = ny.dt.weekday, ny.dt.hour
    in_week = ~((wd == 5) | ((wd == 4) & (hr >= 17)) | ((wd == 6) & (hr < 17)))
    flat = (d.high == d.low) & (d.open == d.close)
    sp = d.spread / pip
    t = ts[in_week]; gaps = t.diff().dt.total_seconds().div(60)
    rows.append(dict(pair=pair.upper(), year=year, bars=len(d), in_week_bars=int(in_week.sum()), duplicates=int(ts.duplicated().sum()),
                     flat_share_in_week=round(flat[in_week].mean(), 4), gaps_over_5min=int((gaps > 5).sum()), max_gap_min=float(gaps.max()),
                     spread_median_pips=round(sp[in_week].median(), 2), spread_p90_pips=round(sp[in_week].quantile(.9), 2),
                     neg_or_zero_spread_share=round((d.spread[in_week] <= 0).mean(), 4), first=str(ts.min()), last=str(ts.max())))
    if year in (2020, 2023, 2025):
        h = pd.DataFrame({'hour_ny': hr[in_week], 'sp': sp[in_week]}).groupby('hour_ny').sp.median().round(2)
        for k, v in h.items(): hours.append(dict(pair=pair.upper(), year=year, hour_ny=k, spread_median_pips=v))
    print(pair, year, 'done', flush=True)
Q = pd.DataFrame(rows); Q.to_csv('reports/phase0/fx_data_quality_by_pair_year.csv', index=False)
pd.DataFrame(hours).to_csv('reports/phase0/fx_spread_by_hour.csv', index=False)
pd.set_option('display.width', 250); print(Q.drop(columns=['first', 'last']).to_string(index=False))
