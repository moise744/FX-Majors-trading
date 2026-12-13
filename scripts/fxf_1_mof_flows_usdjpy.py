"""FXF-1 per reports/PREREG_FXF_1_MOF_FLOWS_USDJPY.md (discovery 2020-2023 only)."""
import csv, io, unicodedata, re, sys
import numpy as np, pandas as pd, holidays
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests
sys.path.insert(0, '.')
from engine.corpus import load_range
from engine.pit import release_first_known
PIP = 0.01
# ---- flows ----
raw = open('data/flows/mof_weekly_securities.csv', 'rb').read().decode('shift_jis', errors='replace')
num = lambda x: float(x.replace(',', '').strip()) if x.strip() not in ('', '-') else np.nan
rows = []
for r in csv.reader(io.StringIO(raw)):
    if not r or not r[0][:2] == '20' or len(r) < 23: continue
    lab = unicodedata.normalize('NFKC', r[0]).replace(' ', '')
    m = re.match(r'(\d{4})\.(\d+)\.(\d+)\D+(?:(\d{4})\.)?(\d+)\.(\d+)', lab)   # separator is a Japanese wave dash; end year optional
    if not m: continue
    y, m1, d1, y2, m2, d2 = m.groups(); y, m1, m2, d2 = int(y), int(m1), int(m2), int(d2)
    end = pd.Timestamp(year=int(y2) if y2 else y + (1 if m2 < m1 else 0), month=m2, day=d2)
    v = [num(c) for c in r[1:23]]
    rows.append(dict(week_end=end, assets_net=v[10], liab_net=v[21], foreign_equity_net=v[14]))
F = pd.DataFrame(rows).sort_values('week_end').reset_index(drop=True)
assert (F.week_end.dt.weekday == 5).mean() > 0.95, 'week end should be Saturday'
jp = holidays.Japan(years=range(2004, 2027))
def pub_day(we):
    d = we + pd.Timedelta(days=5)                       # Thursday
    while d.weekday() >= 5 or d in jp: d += pd.Timedelta(days=1)
    return d
F['pub_date'] = F.week_end.map(pub_day)
F['pub'] = pd.DatetimeIndex(release_first_known(F.pub_date, '08:50', 'JPY'))      # keep tz (UTC)
F['Y'] = F.liab_net - F.assets_net
F['z'] = F.Y / F.Y.shift(1).rolling(52, min_periods=40).std()
print('boundary: week', F.week_end.iloc[800].date(), 'published', F.pub.iloc[800], '| Y', F.Y.iloc[800])
# ---- prices ----
P = load_range('USDJPY', '2019-12-20', '2024-01-10')
P['spread'] = P.spread.fillna(P.spread.median())          # ~4 days in 2020 lack the ask side (DATA_QUALITY_REPORT); median spread used
P['mid'] = P.close + P.spread / 2
mid = P.mid; idx = P.index
def at(ts):
    i = idx.searchsorted(ts, side='right') - 1
    return (mid.iloc[i], P.close.iloc[i], P.spread.iloc[i], idx[i]) if i >= 0 else (np.nan,) * 4
pol = pd.read_csv('data/macro_fundamental/bis_policy_rates_daily.csv', parse_dates=['TIME_PERIOD']).set_index('TIME_PERIOD')[['USD', 'JPY']].ffill()
NY = 'America/New_York'
out = []
for r in F[(F.week_end >= '2020-01-01') & (F.week_end <= '2023-12-31')].itertuples():
    if np.isnan(r.z): continue
    t0 = r.pub + pd.Timedelta(minutes=1)
    fri = (t0.tz_convert(NY) + pd.offsets.Week(weekday=4)).normalize() if t0.tz_convert(NY).weekday() != 4 else t0.tz_convert(NY).normalize()
    t_fri = (fri + pd.Timedelta(hours=16)).tz_convert('UTC')
    if t_fri <= t0: continue
    m0, b0, s0, k0 = at(t0); m1, _, _, _ = at(t0 + pd.Timedelta(hours=24)); m2, b2, s2, _ = at(t_fri)
    if abs((k0 - t0).total_seconds()) > 600: continue
    wk0, _, _, _ = at((r.week_end - pd.Timedelta(days=6)).tz_localize('UTC')); wk1, _, _, _ = at((r.week_end + pd.Timedelta(days=1)).tz_localize('UTC'))
    mon = (pd.Timestamp(r.pub_date) - pd.Timedelta(days=(pd.Timestamp(r.pub_date).weekday()))); pl0, _, _, _ = at(release_first_known([mon], '08:50', 'JPY').iloc[0]); pl1, _, _, _ = at(r.pub - pd.Timedelta(minutes=1))
    d = -1 if r.z > 1 else (1 if r.z < -1 else 0)
    trade = np.nan
    if d:
        entry = b0 + (s0 if d > 0 else 0); exit_ = b2 + (s2 if d < 0 else 0)          # buy at ask, sell at bid
        gross = d * (exit_ - entry) / PIP
        extra = max(0.0, 1.2 - (s0 + s2) / PIP)                                       # base-case floor of 1.2 pips round trip
        diff = pol.USD.asof(pd.Timestamp(r.pub_date)) - pol.JPY.asof(pd.Timestamp(r.pub_date))
        nights = 1
        swap_pips = (d * diff - 1.0) / 100 / 365 * nights * m0 / PIP                    # long USDJPY earns USD-JPY diff, minus 1%/yr markup
        trade = gross - extra + swap_pips
    out.append(dict(week_end=r.week_end, z=r.z, R1=(m1 / m0 - 1) * 1e4, R2=(m2 / m0 - 1) * 1e4, C=(wk1 / wk0 - 1) * 1e4,
                    prev=np.nan, PL=(pl1 / pl0 - 1) * 1e4, trade=trade))
T = pd.DataFrame(out); T['prev'] = T.C.shift(1); T['half'] = np.where(T.week_end.dt.year <= 2021, 'H1', 'H2')
print('weeks', len(T), '| corr z vs foreign equity only', round(F.z.corr(F.foreign_equity_net / F.foreign_equity_net.shift(1).rolling(52).std()), 2))
P_ = {}
for k in ('R1', 'R2'):
    rho, p = stats.spearmanr(T.z, T[k]); P_[k] = p / 2 if rho < 0 else 1.0
    print(f"F {k}: rho {rho:+.3f} p1 {P_[k]:.3f} | halves {T.groupby('half').apply(lambda g: round(stats.spearmanr(g.z, g[k])[0], 3)).to_dict()} | years {T.groupby(T.week_end.dt.year).apply(lambda g: round(stats.spearmanr(g.z, g[k])[0], 2)).to_dict()}")
tr = T.dropna(subset=['trade']); t = stats.ttest_1samp(tr.trade, 0); P_['F3'] = t.pvalue / 2 if t.statistic > 0 else 1.0
print(f"F3 trade n {len(tr)} net {tr.trade.mean():+.2f} pips/trade (median {tr.trade.median():+.2f}) p1 {P_['F3']:.3f} | halves {tr.groupby('half').trade.mean().round(2).to_dict()}")
print('Holm', dict(zip(P_, multipletests(list(P_.values()), method='holm')[1].round(3))))
print(f"positive control rho(z, flow-week move) {stats.spearmanr(T.z, T.C)[0]:+.3f} (p {stats.spearmanr(T.z, T.C)[1]:.3f})")
print(f"placebo rho(z, Monday->pre-publication move) {stats.spearmanr(T.z, T.PL)[0]:+.3f}")
d2 = T.dropna(subset=['prev']); m = sm.OLS(d2.R2, sm.add_constant(d2[['z', 'prev']])).fit(cov_type='HC1'); print(f"baseline control: z coef {m.params.z:+.2f} bp/SD (p {m.pvalues.z:.3f}) with prior-week return")
