"""FXF-17 per reports/PREREG_FXF_17_HOME_HOURS_WEAKNESS.md."""
import sys
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
sys.path.insert(0, '.')
from engine.corpus import load_range
NY = 'America/New_York'
WIN = {'A': ('19:00', '02:00', 1), 'E': ('03:00', '08:00', 0), 'U': ('12:00', '16:30', 0)}       # (start, end, starts the evening before?)
PRED = {'A': {'USDJPY': 1, 'AUDUSD': -1, 'NZDUSD': -1},
        'E': {'EURUSD': -1, 'GBPUSD': -1, 'USDCHF': 1},
        'U': {'EURUSD': 1, 'GBPUSD': 1, 'AUDUSD': 1, 'NZDUSD': 1, 'USDJPY': -1, 'USDCHF': -1}}
WRONG = {'A': {'EURUSD': -1, 'GBPUSD': -1, 'USDCHF': 1}, 'E': {'USDJPY': 1, 'AUDUSD': -1, 'NZDUSD': -1}}   # falsification
STRESS = {'EURUSD': 1.0, 'USDJPY': 1.2, 'GBPUSD': 1.5, 'AUDUSD': 1.3, 'USDCHF': 1.6, 'NZDUSD': 1.8}
PAIRS = sorted({p for d in PRED.values() for p in d})


def windows(sym):
    X = load_range(sym, '2015-01-01', '2023-12-31'); pip = 0.01 if 'JPY' in sym else 0.0001
    idx = X.index; o, h, l, c, sp = (X[k].values for k in ('open', 'high', 'low', 'close', 'spread'))
    rows = []
    for w, (s, e, prev) in WIN.items():
        for d in pd.bdate_range('2015-01-01', '2023-12-29'):
            sd = d - pd.Timedelta(days=1) if prev else d                         # A window starts the evening before day d
            if prev and sd.dayofweek == 6: pass                                  # Monday's window starts Sunday 19:00 (d-1 = Sunday)
            t0 = pd.Timestamp(f'{sd.date()} {s}', tz=NY).tz_convert('UTC')
            t1 = pd.Timestamp(f'{d.date()} {e}', tz=NY).tz_convert('UTC') - pd.Timedelta(minutes=1)
            i0 = idx.searchsorted(t0); i1 = idx.searchsorted(t1, side='right') - 1
            if i0 >= len(idx) or idx[i0] != t0 or i1 <= i0 + 30 or idx[i1] != t1: continue
            if h[i0:i1 + 1].max() == l[i0:i1 + 1].min(): continue
            mid0 = o[i0] + sp[i0] / 2; cbp = 0.2 * pip / mid0 * 1e4
            lg = (c[i1] - (o[i0] + sp[i0])) / mid0 * 1e4 - cbp                   # long: buy ask, sell bid
            sh = (o[i0] - (c[i1] + sp[i1])) / mid0 * 1e4 - cbp                   # short: sell bid, buy ask
            rows.append(dict(win=w, day=d, pair=sym, gross=(c[i1] - o[i0]) / mid0 * 1e4, long_net=lg, short_net=sh, pip_bp=pip / mid0 * 1e4))
    return rows


def signed(G, pred):
    G = G[G.pair.isin(pred)].copy(); s = G.pair.map(pred)
    G['sg'] = s * G.gross; G['net'] = np.where(s > 0, G.long_net, G.short_net)
    G['stress'] = G.sg - G.pair.map(STRESS) * G.pip_bp
    return G


R = pd.DataFrame([r for p in PAIRS for r in windows(p)])
R['sub'] = pd.cut(R.day.dt.year, bins=[2014, 2017, 2019, 2021, 2023], labels=['15-17', '18-19', '20-21', '22-23'])
print('boundary: pair-days per window', R.groupby('win').size().to_dict(), '| first A window day', R[R.win == 'A'].day.min().date())
rng = np.random.default_rng(17); res = {}
for w in WIN:
    G = signed(R[R.win == w], PRED[w]); D = G.groupby('day').net.mean()
    t_ = stats.ttest_1samp(D, 0); p1 = t_.pvalue / 2 if t_.statistic > 0 else 1 - t_.pvalue / 2
    sims = [np.where(rng.choice([-1, 1], len(G)) > 0, G.long_net, G.short_net).mean() for _ in range(1000)]
    sub = G.groupby('sub', observed=True).net.mean()
    res[w] = dict(p1=p1, mean=D.mean(), sub=sub, plac=np.percentile(sims, 95), G=G)
    print(f"\nWINDOW {w} {WIN[w][0]}-{WIN[w][1]} NY | pair-days {len(G)}, days {len(D)}")
    print(f"  gross signed {G.sg.mean():+.2f} bp | net {G.net.mean():+.2f} bp (day-level mean {D.mean():+.2f}, one-sided p {p1:.4f}) | stress net {G.stress.mean():+.2f} | placebo95 {res[w]['plac']:+.2f}")
    print('  net by sub-period:', sub.round(2).to_dict(), '| gross by sub-period:', G.groupby('sub', observed=True).sg.mean().round(2).to_dict())
    print('  gross by pair:', G.groupby('pair').sg.mean().round(2).to_dict(), '| net by pair:', G.groupby('pair').net.mean().round(2).to_dict())
    print('  gross by year:', G.groupby(G.day.dt.year).sg.mean().round(2).to_dict())
holm = multipletests([res[w]['p1'] for w in WIN], method='holm')[1]
for (w, r), ph in zip(res.items(), holm):
    ok = r['mean'] > 0 and ph < .05 and (r['sub'] > 0).all() and r['G'].net.mean() > r['plac']
    print(f"{w}: Holm p {ph:.4f} -> PASS {bool(ok)}")
for w, pred in WRONG.items():
    G = signed(R[R.win == w], pred); print(f"falsification (wrong home) window {w}: gross signed {G.sg.mean():+.2f} bp, by sub-period {G.groupby('sub', observed=True).sg.mean().round(2).to_dict()}")
R.to_csv('reports/fxf_17_windows.csv', index=False)
