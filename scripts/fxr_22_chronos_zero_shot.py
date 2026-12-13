"""FXR-22 per reports/PREREG_FXR_22_CHRONOS_ZERO_SHOT.md. Zero-shot Chronos-Bolt daily direction forecasts.
FXR22_CHECK=1 runs the one-shot 2015-2025 check on 9 instruments."""
import os, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd, torch
import statsmodels.api as sm
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests
from chronos import BaseChronosPipeline
from engine.corpus import load_range
from engine.gold_corpus import load_gold, load_metal
from engine.movements import detector as D

CHECK = os.environ.get("FXR22_CHECK") == "1"
LO, HI = ("2015-01-01", "2025-12-31") if CHECK else ("2006-01-01", "2014-12-31")
INST = ["XAUUSD", "EURUSD", "USDJPY", "XAGUSD"] + (["GBPUSD", "AUDUSD", "USDCAD", "USDCHF", "NZDUSD"] if CHECK else [])
COST = {"XAUUSD": 4e-4, "XAGUSD": 4e-4}; CTX = 256


def daily(inst):
    warm = str(pd.Timestamp(LO) - pd.Timedelta(days=420))[:10]      # 256-day context lead-in; FX data starts 2006 (EURUSD/USDJPY) or 2015 (others)
    lo = warm if inst in ("XAUUSD", "XAGUSD") else max(warm, "2006-01-01" if inst in ("EURUSD", "USDJPY") else "2015-01-01")
    b = load_gold(lo, HI) if inst == "XAUUSD" else (load_metal("XAGUSD", lo, HI) if inst == "XAGUSD" else load_range(inst, lo, HI))
    b = b[~b.index.duplicated()].sort_index(); assert b.index.max() < pd.Timestamp(HI, tz="UTC") + pd.Timedelta(days=1)
    v = D.prepare(b); v = v[v.valid]; mid = v.close + v.spread.fillna(0) / 2
    ny = v.index.tz_convert("America/New_York"); key = (ny - pd.Timedelta(hours=17)).normalize().tz_localize(None)
    s = mid.groupby(key).last(); s = s[~pd.DatetimeIndex(s.index).dayofweek.isin([4, 5])]
    return s.astype(float)


def nw_p(x, lags=5):
    m = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags}); t = m.params[0] / m.bse[0]; return float(norm.sf(t)), float(t)


rows, rng = [], np.random.default_rng(2026121022)
models = {"small": BaseChronosPipeline.from_pretrained("amazon/chronos-bolt-small", device_map="cpu", torch_dtype=torch.float32)}
if not CHECK and os.environ.get("FXR22_SKIP_BASE") != "1": models["base"] =BaseChronosPipeline.from_pretrained("amazon/chronos-bolt-base", device_map="cpu", torch_dtype=torch.float32)
for inst in INST:
    s = daily(inst); px = s.values; idx = s.index; t0 = time.time()
    days = [t for t in range(CTX, len(px) - 1) if idx[t] >= pd.Timestamp(LO)]
    for mname, pipe in models.items():
        f1, f5 = np.full(len(px), np.nan), np.full(len(px), np.nan)
        for k in range(0, len(days), 256):
            batch = days[k:k + 256]
            q, _ = pipe.predict_quantiles([torch.tensor(px[t - CTX + 1:t + 1], dtype=torch.float32) for t in batch], prediction_length=5, quantile_levels=[0.5])
            for j, t in enumerate(batch): f1[t] = float(q[j, 0, 0]); f5[t] = float(q[j, 4, 0])
        r1 = np.r_[np.log(px[1:] / px[:-1]), np.nan]                  # close t -> t+1
        sig1 = np.sign(f1 - px); mom = np.sign(px - np.r_[np.full(20, np.nan), px[:-20]])
        c = COST.get(inst, 1.5e-4)
        for t in days:
            if not np.isfinite(r1[t]): continue
            rows.append(dict(inst=inst, model=mname, d=idx[t], sig=sig1[t], mom=mom[t], r=r1[t], f5=np.sign(f5[t] - px[t]),
                             r5=np.log(px[min(t + 5, len(px) - 1)] / px[t]), cost=c))
    print(inst, "forecasts done", len(days), "days", round(time.time() - t0), "s", flush=True)
X = pd.DataFrame(rows)


def strat(df, col):
    df = df.sort_values("d"); chg = df[col].ne(df[col].shift()).astype(float); chg.iloc[0] = 1.0
    return df[col] * df.r - chg * df.cost


lab = "CHECK 2015-25" if CHECK else "DISCOVERY 2006-14"; res = {}
for mname in models:
    M = X[X.model == mname]
    per = {i: strat(g, "sig") for i, g in M.groupby("inst")}
    pooled = pd.concat({i: pd.Series(v.values, index=M[M.inst == i].sort_values("d").d.values) for i, v in per.items()}, axis=1).mean(axis=1).dropna()
    p, t = nw_p(pooled)
    momp = pd.concat({i: pd.Series(strat(g, "mom").values, index=g.sort_values("d").d.values) for i, g in M.groupby("inst")}, axis=1).mean(axis=1).dropna()
    hit = (np.sign(M.sig) == np.sign(M.r)).mean()
    rnd = []
    for _ in range(1000):
        Mr = M.assign(rs=rng.choice([-1.0, 1.0], len(M)))
        rnd.append(pd.concat({i: pd.Series(strat(g, "rs").values, index=g.sort_values("d").d.values) for i, g in Mr.groupby("inst")}, axis=1).mean(axis=1).mean())
    # H5 non-overlapping
    h5 = []
    for i, g in M.groupby("inst"):
        g = g.sort_values("d").iloc[::5]; h5.append(pd.Series((g.f5 * g.r5 - g.cost).values, index=g.d.values))
    h5p = pd.concat(h5, axis=1).mean(axis=1).dropna(); p5, t5 = nw_p(h5p, 2)
    res[mname] = (p, p5)
    print(f"\n{lab} model {mname}: H1 pooled {pooled.mean()*1e4*252:+.1f} bp/yr (t {t:+.2f}, p {p:.4f}), hit rate {hit:.1%}; momentum {momp.mean()*1e4*252:+.1f} bp/yr; random 95th {np.percentile(rnd,95)*1e4*252:+.1f} bp/yr")
    print("   per instrument H1 bp/yr:", {i: round(v.mean() * 1e4 * 252, 1) for i, v in per.items()}, "| hit:", M.assign(h=np.sign(M.sig) == np.sign(M.r)).groupby("inst").h.mean().round(3).to_dict())
    print(f"   H5 non-overlapping: {h5p.mean()*1e4*252/5:+.1f} bp/yr-equivalent (t {t5:+.2f}, p {p5:.4f})")
    yr = pooled.groupby(pd.DatetimeIndex(pooled.index).year).sum() * 1e4; print("   H1 by year (bp):", yr.round(0).to_dict())
    if mname == "small":
        ok = pooled.mean() > 0 and multipletests([p, p5], method="holm")[1][0] < .05 and pooled.mean() > np.percentile(rnd, 95) and pooled.mean() > momp.mean() \
             and sum(v.mean() > 0 for v in per.values()) >= (6 if CHECK else 3)
        print(f"   PRIMARY (small, H1): {'PASS' if ok else 'FAIL'}")
X.to_csv(ROOT / f"reports/phase4/FXR_22_{'check' if CHECK else 'disc'}_rows.csv", index=False)
