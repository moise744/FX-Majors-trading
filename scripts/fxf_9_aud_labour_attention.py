"""FXF-9 per reports/PREREG_FXF_9_AUD_LABOUR_ATTENTION.md (discovery 2020-2023)."""
import sys
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
sys.path.insert(0, '.')
from engine.usd_index import Mids
SY, LO = 'Australia/Sydney', 'Europe/London'
def at_tz(d, hm, tz): return pd.Timestamp(f'{d.date()} {hm}').tz_localize(tz).tz_convert('UTC')
E = pd.to_datetime(pd.read_csv('data/events/abs_labour_force_releases.csv').release)
M = Mids('2019-12-20', '2024-01-10', pairs=['AUDUSD'])
g = lambda a, b: (M.at('AUDUSD', b) / M.at('AUDUSD', a) - 1) * 1e4
rows = []
for d in E:
    t = lambda hm: at_tz(d, hm, SY)
    rows.append(dict(day=d, R=g(t('11:29'), t('11:31')), A1=g(t('11:32'), t('16:00')), A2=g(t('11:32'), at_tz(d, '08:30', LO)),
                     Rp=g(t('10:29'), t('10:31')), A1p=g(t('10:32'), t('16:00')),
                     b0=M.at('AUDUSD', t('11:32'), 'bid'), s0=M.at('AUDUSD', t('11:32'), 'sp'), b1=M.at('AUDUSD', t('16:00'), 'bid'), s1=M.at('AUDUSD', t('16:00'), 'sp')))
T = pd.DataFrame(rows).dropna(subset=['R', 'A1', 'A2']).reset_index(drop=True)
print('boundary: first release', T.day.iloc[0].date(), '11:30 Sydney =', at_tz(T.day.iloc[0], '11:30', SY), '| mean |R| bp', round(T.R.abs().mean(), 1), 'vs placebo |Rp|', round(T.Rp.abs().mean(), 1))
T['zR'] = T.R / T.R.shift(1).rolling(12, min_periods=6).std(); T['zRp'] = T.Rp / T.Rp.shift(1).rolling(12, min_periods=6).std(); T = T.dropna(subset=['zR'])
def tr(r):
    if abs(r.zR) <= 1: return np.nan
    dirn = 1 if r.zR > 1 else -1; entry = r.b0 + (r.s0 if dirn > 0 else 0); ex = r.b1 + (r.s1 if dirn < 0 else 0)
    return dirn * (ex - entry) / 1e-4 - max(0.0, 1.3 - (r.s0 + r.s1) / 1e-4) - 1.0
T['trade'] = T.apply(tr, axis=1); T['half'] = np.where(T.day.dt.year <= 2021, 'H1', 'H2')
Pv = {}
for k in ('A1', 'A2'):
    rho, p = stats.spearmanr(T.zR, T[k]); Pv[k] = p / 2 if rho > 0 else 1.0
    print(f"{k}: rho {rho:+.3f} (p {p:.3f}) | halves {T.groupby('half').apply(lambda x: round(stats.spearmanr(x.zR, x[k])[0], 3)).to_dict()}")
x = T.dropna(subset=['trade']); tt = stats.ttest_1samp(x.trade, 0); Pv['A3'] = tt.pvalue / 2 if tt.statistic > 0 else 1.0
print(f"A3 trade n {len(x)} net {x.trade.mean():+.2f} pips (median {x.trade.median():+.2f}) | halves {x.groupby('half').trade.mean().round(1).to_dict()}")
print('Holm', dict(zip(Pv, multipletests(list(Pv.values()), method='holm')[1].round(3))))
y = T.dropna(subset=['zRp', 'A1p']); print(f"placebo 10:29 Sydney: rho {stats.spearmanr(y.zRp, y.A1p)[0]:+.3f}")
