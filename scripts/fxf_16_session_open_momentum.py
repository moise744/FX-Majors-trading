"""FXF-16 per reports/PREREG_FXF_16_SESSION_OPEN_MOMENTUM_SMALL_RISK.md. Usage: python scripts/fxf_16_session_open_momentum.py"""
import sys
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
sys.path.insert(0, '.')
from engine.corpus import load_range

PAIRS = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'NZDUSD', 'USDCAD', 'USDCHF']
SESS = {'LON': ('Europe/London', '08:00'), 'NY': ('America/New_York', '09:30')}
rng = np.random.default_rng(16)


def pair_trades(sym):
    X = load_range(sym, '2015-01-01', '2023-12-31')
    pip = 0.01 if 'JPY' in sym else 0.0001
    idx = X.index
    o, h, l, c, sp = (X[k].values for k in ('open', 'high', 'low', 'close', 'spread'))
    dh, dl, dc = X.high.resample('D').max(), X.low.resample('D').min(), X.close.resample('D').last()
    rngbp = ((dh - dl) / dc * 1e4).dropna()
    rngbp = rngbp[rngbp > 0]
    adr = rngbp.shift(1).rolling(20, min_periods=20).median()          # value at date D uses days before D only
    out = []
    for sname, (tz, hhmm) in SESS.items():
        rows = []
        for d in pd.bdate_range('2015-01-05', '2023-12-29'):
            t0 = pd.Timestamp(f'{d.date()} {hhmm}', tz=tz).tz_convert('UTC')
            t1 = pd.Timestamp(f'{d.date()} 15:59', tz=tz).tz_convert('UTC')
            i0 = idx.searchsorted(t0)
            i1 = idx.searchsorted(t1, side='right') - 1
            if i0 >= len(idx) or idx[i0] != t0 or i1 <= i0 + 5 or idx[i1] != t1:
                continue
            if h[i0:i0 + 5].max() == l[i0:i0 + 5].min():
                continue                                                   # flat (holiday) open
            a = adr.asof(pd.Timestamp(d.date(), tz='UTC'))
            if not (a > 0):
                continue
            rows.append((d, (c[i0 + 4] / o[i0] - 1) * 1e4, i0 + 5, i1, a))
        M = np.array([r[1] for r in rows])
        cut = pd.Series(np.abs(M)).shift(1).rolling(250, min_periods=120).quantile(2 / 3).values
        for (d, m, ie, ix, a), q in zip(rows, cut):
            if not (abs(m) > q) or m == 0:
                continue
            dr = np.sign(m)
            ep = o[ie] + (sp[ie] if dr > 0 else 0.0)                      # long buys the ask, short sells the bid
            R = 0.25 * a / 1e4 * ep
            res = {}
            for ex in ('X1', 'X2'):
                stop = ep - dr * R
                best = ep
                act = False
                xp = None
                for i in range(ie, ix + 1):
                    if ex == 'X2':
                        adv = l[i] if dr > 0 else h[i] + sp[i]            # long exits at bid, short exits at ask
                        opn = o[i] if dr > 0 else o[i] + sp[i]
                        if dr * (adv - stop) <= 0:
                            xp = stop if dr * (opn - stop) > 0 else opn
                            break
                        if dr * (c[i] - best) > 0:
                            best = c[i]
                        if dr * (c[i] - ep) >= R:
                            act = True
                        if act and dr * ((best - dr * R) - stop) > 0:
                            stop = best - dr * R
                if xp is None:
                    xp = c[ix] + (sp[ix] if dr < 0 else 0.0)
                res[ex] = (dr * (xp - ep) - 0.2 * pip) / R
            out.append(dict(pair=sym, sess=sname, day=d, dir=dr, X1=res['X1'], X2=res['X2'], R_pips=R / pip))
    return out


def main():
    T = []
    for p in PAIRS:
        tr = pair_trades(p)
        T += tr
        print(p, len(tr), 'trades', flush=True)
    D = pd.DataFrame(T)
    D['era'] = np.where(D.day.dt.year <= 2019, '15-19', '20-23')
    print('\nmedian 1R in pips by pair:', D.groupby('pair').R_pips.median().round(1).to_dict())
    nd = len(pd.bdate_range('2015-01-05', '2023-12-29'))
    P, rows = {}, []
    for s in SESS:
        g = D[D.sess == s]
        sims = [(rng.choice([-1, 1], len(g)) * g['X1']).mean() for _ in range(200)]   # direction placebo on the time-exit path
        for ex in ('X1', 'X2'):
            x = g[ex]
            t_ = stats.ttest_1samp(x, 0)
            P[(s, ex)] = t_.pvalue / 2 if t_.statistic > 0 else 1.0
            em = g.groupby('era')[ex].mean()
            rows.append(dict(test=f'{s} {ex}', n=len(g), mean_R=x.mean(), era15_19=em.get('15-19'), era20_23=em.get('20-23'),
                             win=(x > 0).mean(), rand95=np.percentile(sims, 95), usd_trade=10 * x.mean(), trades_per_day=len(g) / nd,
                             usd_per_day=10 * x.sum() / nd))
    R = pd.DataFrame(rows)
    R['holm'] = multipletests([P[k] for k in P], method='holm')[1]
    R['PASS'] = (R.era15_19 > 0) & (R.era20_23 > 0) & (R.holm < .05) & (R.mean_R > R.rand95)
    pd.set_option('display.width', 220)
    print(R.round(3).to_string(index=False))
    print('\nper pair mean R (descriptive):')
    print(D.groupby(['sess', 'pair', 'era'])[['X1', 'X2']].mean().round(3).unstack('era').to_string())
    D.to_csv('reports/fxf_16_trades.csv', index=False)


if __name__ == '__main__':
    main()
