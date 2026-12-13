"""Philadelphia Fed manufacturing survey (GACDFSA066MSFRBPHI) first prints from ALFRED: vintage on each scheduled release day
(3rd Thursday, 08:30 ET). The last observation in that vintage is the first print; a month mismatch is flagged (schedule deviation)."""
import io, time, subprocess
import pandas as pd
rows = []
for m in pd.period_range('2013-01', '2018-11', freq='M'):
    d = pd.Timestamp(m.start_time); thu = [x for x in pd.date_range(d, d + pd.offsets.MonthEnd(0)) if x.weekday() == 3][2]
    url = f'https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=GACDFSA066MSFRBPHI&vintage_date={thu.date()}'
    for k in range(4):
        try:
            t = subprocess.run(['curl', '-s', '-m', '40', url], capture_output=True, text=True, timeout=60).stdout       # urllib hung on this host; curl is reliable
            if t.startswith('observation_date') or t.startswith('DATE'): break
        except Exception: time.sleep(5 * (k + 1)); t = ''
    x = pd.read_csv(io.StringIO(t)) if t else pd.DataFrame()
    if len(x):
        x.columns = ['date', 'v']; last = x.iloc[-1]
        rows.append(dict(release=thu.date(), period=last.date, first_print=last.v, month_match=str(last.date)[:7] == str(m)))
    time.sleep(0.5)
P = pd.DataFrame(rows); P = pd.concat([P.assign(release=P.release.astype(str)), pd.read_csv('data/prerelease/philly/philly_first_prints.csv')]).drop_duplicates('release').sort_values('release'); P.to_csv('data/prerelease/philly/philly_first_prints.csv', index=False)
print(len(P), 'releases | month mismatches:', (~P.month_match).sum()); print(P.head(3).to_string(index=False)); print(P[~P.month_match].to_string(index=False))
