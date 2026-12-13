"""FXE-9 per reports/PREREG_FXE_9_LAGGARD_CATCHUP.md. Discovery 2020-2023 only."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from scipy import stats
from engine.corpus import load_range

PAIRS = ['EURUSD', 'GBPUSD', 'AUDUSD', 'NZDUSD', 'USDJPY', 'USDCHF', 'USDCAD']
SIGN = {p: (-1 if p.endswith('USD') else 1) for p in PAIRS}           # USD-signed: positive = dollar stronger
PIP = {'EURUSD': 1e-4, 'USDJPY': 1e-2}; MRT = {'EURUSD': 1.0, 'USDJPY': 1.2}; HOLD = 15
rng = np.random.default_rng(0)


def usd_returns(close):
    r = np.log(close).diff()
    return {p: SIGN[p] * r[p] for p in close.columns}


def events_for(target, F, U, thr_by_min, valid):
    a = (F.abs() > thr_by_min) & valid
    lag = a & (U.abs() <= 0.25 * F.abs()); moved = a & (U.abs() >= F.abs())
    return lag, moved


# ---- boundary: 7 synthetic pairs, the other six jump (dollar up), EURUSD flat -> one 'lag' event, direction = sell EURUSD
idx = pd.date_range('2021-03-02 10:00', periods=40, freq='1min', tz='UTC')
cl = pd.DataFrame({p: 1.0 for p in PAIRS}, index=idx)
for p in PAIRS:
    if p != 'EURUSD': cl.loc[idx[20]:, p] = 1.0 * np.exp(0.002 * SIGN[p])
R = usd_returns(cl); F = sum(R[p] for p in PAIRS if p != 'EURUSD').rolling(5).sum() / 6; U = R['EURUSD'].rolling(5).sum()
lag, moved = events_for('EURUSD', F, U, pd.Series(0.001, index=idx), pd.Series(True, index=idx))
assert lag.sum() == 5 and lag[idx[20]] and np.sign(F[idx[20]]) > 0 and not moved.any()
print('boundary OK: dollar jump in six pairs with EURUSD flat -> lag events start at the jump minute; direction = dollar up (sell EURUSD)')

# ---- data
bars = {}
for p in PAIRS:
    b = load_range(p, '2020-01-01', '2023-12-31'); b = b[~b.index.duplicated()]
    b['spread'] = b.spread.fillna(b.spread.median()); bars[p] = b
grid = bars['EURUSD'].index.union(bars['USDJPY'].index)
close = pd.DataFrame({p: bars[p].close.reindex(grid).ffill(limit=3) for p in PAIRS})
R = usd_returns(close); R5 = {p: R[p].rolling(5).sum() for p in PAIRS}
ny = grid.tz_convert('America/New_York'); valid = pd.Series((~((ny.hour >= 16) & (ny.hour < 18))) & (ny.dayofweek < 5), index=grid)
valid &= close.notna().all(axis=1) & close.shift(5).notna().all(axis=1)
day = pd.Series(ny.normalize(), index=grid)

rows = []
for T in ('EURUSD', 'USDJPY'):
    F = sum(R5[p] for p in PAIRS if p != T) / 6; U = R5[T]
    q = F.abs()[valid].groupby(day[valid]).quantile(0.99); thr = q.shift(1).rolling(20).median()
    thr_m = day.map(thr)
    lag, moved = events_for(T, F, U, thr_m, valid & thr_m.notna())
    b = bars[T]; bi = b.index; c = b.close.values; sp = b.spread.values; n = len(c)
    j = np.arange(n) + HOLD; okx = j < n
    jj = np.minimum(j, n - 1)
    okx &= (bi[jj] - bi) <= pd.Timedelta(minutes=HOLD + 5)
    cost_fill = lambda s0, s1: np.maximum(0.0, MRT[T] - (s0 + s1) / PIP[T])
    long_net = (c[jj] - c - sp) / PIP[T] - cost_fill(sp, sp[jj])               # buy at the ask, sell at the bid later
    short_net = (c - c[jj] - sp[jj]) / PIP[T] - cost_fill(sp, sp[jj])          # sell at the bid, buy back at the ask
    mid = (c[jj] - c) / PIP[T]
    pos = pd.Series(np.arange(n), index=bi)
    dmap = -1 if T == 'EURUSD' else 1                                           # dollar up -> sell EURUSD / buy USDJPY
    for kind, mask in (('lag', lag), ('moved', moved)):
        busy = None
        for t in mask[mask].index:
            if busy is not None and t < busy: continue
            i = pos.get(t)
            if i is None or not okx[i]: continue
            d = np.sign(F[t]) * dmap
            rows.append(dict(pair=T, kind=kind, t=t, net=long_net[i] if d > 0 else short_net[i], gross=d * mid[i])); busy = t + pd.Timedelta(minutes=HOLD)
    pool_t = grid[(valid & thr_m.notna()).values]; pidx = pos.reindex(pool_t).dropna().astype(int).values; pidx = pidx[okx[pidx]]
    nlag = sum(1 for r_ in rows if r_['pair'] == T and r_['kind'] == 'lag')
    if nlag:
        sims = []
        for _ in range(1000):
            pick = rng.choice(pidx, nlag, replace=False); dr = rng.choice([-1, 1], nlag)
            sims.append(np.where(dr > 0, long_net[pick], short_net[pick]).mean())
        rows.append(dict(pair=T, kind='placebo95', t=None, net=float(np.percentile(sims, 95)), gross=np.nan))
X = pd.DataFrame(rows)
for T in ('EURUSD', 'USDJPY'):
    L = X[(X.pair == T) & (X.kind == 'lag')]; M = X[(X.pair == T) & (X.kind == 'moved')]; P = X[(X.pair == T) & (X.kind == 'placebo95')].net
    if L.empty: print(T, 'no lag events'); continue
    L = L.assign(day=L.t.dt.tz_convert('America/New_York').dt.normalize(), half=np.where(L.t.dt.year <= 2021, '2020-21', '2022-23'))
    ds = L.groupby('day').net.sum(); tt = stats.ttest_1samp(ds, 0); p = tt.pvalue / 2 if tt.statistic > 0 else 1 - tt.pvalue / 2
    print(f"\n{T}: lag events {len(L)} ({len(L) / L.day.nunique():.1f} per active day) | net {L.net.mean():+.2f} pips (gross mid {L.gross.mean():+.2f}) | win {(L.net > 0).mean():.0%} | "
          f"one-sided p {p:.3f} | halves {L.groupby('half').net.mean().round(2).to_dict()} | by year {L.groupby(L.t.dt.year).net.mean().round(2).to_dict()}")
    print(f"   already-moved events {len(M)}: net {M.net.mean():+.2f} (gross {M.gross.mean():+.2f}) | placebo 95th {P.iloc[0] if len(P) else float('nan'):+.2f}")
