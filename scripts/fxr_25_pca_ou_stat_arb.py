"""FXR-25 per reports/PREREG_FXR_25_PCA_OU_STAT_ARB.md (Avellaneda-Lee PCA residual stat-arb, 7 FX + gold + silver).
FXR25_CHECK=1 runs the one-shot 2021-2023 check."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
import statsmodels.api as sm

CHECK = os.environ.get("FXR25_CHECK") == "1"
LO, HI = ("2020-01-01", "2023-12-31") if CHECK else ("2015-01-01", "2020-12-31")   # check: 2020 only as warm-up
SER = {"EURUSD": 1, "GBPUSD": 1, "AUDUSD": 1, "NZDUSD": 1, "USDJPY": -1, "USDCHF": -1, "USDCAD": -1, "XAUUSD": 1, "XAGUSD": 1}


def daily(sym):
    from engine.corpus import load_range
    from engine.gold_corpus import load_gold, load_metal
    from engine.movements import detector as D
    b = load_gold(LO, HI) if sym == "XAUUSD" else (load_metal("xagusd", LO, HI) if sym == "XAGUSD" else load_range(sym, LO, HI))
    b = b[~b.index.duplicated()].sort_index()
    v = D.prepare(b); v = v[v.valid]
    ny = v.index.tz_convert("America/New_York"); key = (ny - pd.Timedelta(hours=17)).normalize().tz_localize(None)
    g = pd.DataFrame({"mid": v.mid.values, "sp": v.spread.values}, index=key)
    d = g.groupby(level=0).agg(mid=("mid", "last"), sp=("sp", "median"))
    d = d[~pd.DatetimeIndex(d.index).dayofweek.isin([4, 5])]
    return d


def main():
    P, C = {}, {}
    for s, sgn in SER.items():
        d = daily(s); px = d.mid if sgn > 0 else 1 / d.mid
        P[s] = px
        half_bp = (d.sp / d.mid / 2 * 1e4).median()
        comm = 0.35 if s not in ("XAUUSD", "XAGUSD") else (0.035 if s == "XAUUSD" else 0.0175) / d.mid.median() * 1e4
        C[s] = half_bp + comm
        print(f"{s}: {len(d)} days, cost per side {C[s]:.2f} bp", flush=True)
    px = pd.DataFrame(P).dropna(); R = np.log(px).diff().dropna(); names = list(R.columns); n, N = len(R), len(names)
    cost = np.array([C[s] for s in names]) / 1e4
    res = {}
    for K in (2, 3):
        side = np.zeros((n, N)); W = np.zeros((n, N, N)); hedged = np.full((n + 1, N), np.nan)
        pos = np.zeros(N)
        for t in range(252, n - 1):
            X = R.values[t - 251:t + 1]; sd = X.std(0); Z = (X - X.mean(0)) / sd
            ev, evec = np.linalg.eigh(np.corrcoef(Z.T)); V = evec[:, ::-1][:, :K]
            Q = V / sd[:, None]                                  # N x K eigenportfolio weights
            F = R.values[t - 59:t + 1] @ Q                         # 60 x K
            Fn = R.values[t + 1] @ Q if t + 1 < n else None
            m_ = np.full(N, np.nan); seq = np.full(N, np.nan); betas = np.zeros((N, K))
            for i in range(N):
                y = R.values[t - 59:t + 1, i]; A = np.c_[np.ones(60), F]
                coef, *_ = np.linalg.lstsq(A, y, rcond=None); e = y - A @ coef; betas[i] = coef[1:]
                Xc = np.cumsum(e); x0, x1 = Xc[:-1], Xc[1:]
                bb = np.polyfit(x0, x1, 1); b, a = bb[0], bb[1]
                if not (0 < b < 1) or (-np.log(b) * 252) < 252 / 30: continue
                z = x1 - (a + b * x0)
                m_[i] = a / (1 - b); seq[i] = np.sqrt(z.var() / (1 - b * b))
            ok = np.isfinite(m_); s = np.full(N, np.nan)
            if ok.any(): s[ok] = -(m_[ok] - m_[ok].mean()) / seq[ok]
            for i in range(N):
                if not np.isfinite(s[i]): pos[i] = 0; continue
                if pos[i] == 0:
                    pos[i] = 1 if s[i] < -1.25 else (-1 if s[i] > 1.25 else 0)
                elif pos[i] > 0 and s[i] > -0.5: pos[i] = 0
                elif pos[i] < 0 and s[i] < 0.75: pos[i] = 0
            side[t] = pos
            for i in range(N):
                W[t, i] = np.eye(N)[i] - Q @ betas[i]               # asset-weight vector of residual i
        dates = R.index
        for lag, lab in ((1, "lag1"), (0, "same")):
            daily_pnl = np.zeros(n); daily_cost = np.zeros(n); prevw = np.zeros(N)
            for t in range(252, n - 1 - lag):
                w = (side[t][:, None] * W[t]).sum(0)                # book weights decided at t
                tt = t + 1 + lag
                daily_pnl[tt] = w @ R.values[tt]
                daily_cost[tt] = np.abs(w - prevw) @ cost; prevw = w
            net = pd.Series(daily_pnl - daily_cost, index=dates); gross = pd.Series(daily_pnl, index=dates)
            res[(K, lab)] = (net, gross, side)
    # control: residual momentum = opposite sides -> same gross with opposite sign, same costs
    yrs_lo = 2021 if CHECK else 2016
    for (K, lab), (net, gross, side) in res.items():
        net = net[net.index.year >= yrs_lo]; gross = gross[gross.index.year >= yrs_lo]
        ctrl = -gross - (gross - net)
        nw = sm.OLS(net.values, np.ones(len(net))).fit(cov_type="HAC", cov_kwds={"maxlags": 10})
        sh = net.mean() / net.std() * np.sqrt(252); by = (net.groupby(net.index.year).sum() * 1e4).round(0)
        act = (side[252:] != 0).sum(1).mean()
        ok = nw.tvalues[0] > 2 and sh > 0.5 and (by > 0).sum() >= (len(by) - 1) and net.sum() > ctrl.sum()
        print(f"\nK={K} {lab}: net {net.mean()*1e4*252:+.0f} bp/yr (gross {gross.mean()*1e4*252:+.0f}), NW t {nw.tvalues[0]:+.2f}, Sharpe {sh:+.2f}, "
              f"avg open positions {act:.1f}; control (residual momentum) {ctrl.mean()*1e4*252:+.0f} bp/yr")
        print("   by year bp:", by.to_dict())
        if K == 2 and lab == "lag1": print(f"   PRIMARY -> {'PASS' if ok else 'FAIL'}")
    pd.DataFrame({f"K{K}_{lab}": v[0] for (K, lab), v in res.items()}).to_csv(ROOT / f"reports/phase4/FXR_25_{'check' if CHECK else 'disc'}_daily.csv")


if __name__ == "__main__":
    main()
