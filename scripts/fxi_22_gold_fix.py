"""FXI-22 per reports/PREREG_FXI_22_GOLD_FIX.md. Discovery 2015-2020 ONLY by default (FX_YEARS for later one-shots)."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import holidays
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.gold_corpus import load_gold
from engine.movements import detector as D

Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
LDN = "Europe/London"
uk = holidays.UK(subdiv="ENG", years=range(int(Y0), int(Y1) + 1))
g = load_gold(f"{Y0}-01-01", f"{Y1}-12-31"); assert g.index.max() < END
v = D.prepare(g)
full = pd.date_range(v.index.min(), v.index.max(), freq="1min")
lm = np.log(v.mid.where(v.valid)).reindex(full).ffill(limit=4)
bid = v.close.where(v.valid).reindex(full).ffill(limit=4)
ask = (v.close + v.spread).where(v.valid).reindex(full).ffill(limit=4)
M = pd.Timedelta(minutes=1)
rows = []
for d in pd.bdate_range(f"{Y0}-01-01", f"{Y1}-12-31"):
    if d.date() in uk:
        continue
    for lab, hm in (("AM", "10:30"), ("PM", "15:00"), ("placebo", "13:00")):
        T = pd.Timestamp(f"{d:%Y-%m-%d} {hm}").tz_localize(LDN).tz_convert("UTC")
        pre = lm.get(T, np.nan) - lm.get(T - 30 * M, np.nan)
        post = lm.get(T + 31 * M, np.nan) - lm.get(T + M, np.nan)
        act = abs(lm.get(T + 30 * M, np.nan) - lm.get(T - 30 * M, np.nan))
        base = abs(lm.get(T - 90 * M, np.nan) - lm.get(T - 150 * M, np.nan))
        if np.isfinite(pre) and pre != 0:
            if pre < 0:
                usd = bid.get(T + 31 * M, np.nan) - ask.get(T + M, np.nan); px = ask.get(T + M, np.nan)
            else:
                usd = bid.get(T + M, np.nan) - ask.get(T + 31 * M, np.nan); px = bid.get(T + M, np.nan)
        else:
            usd, px = np.nan, np.nan
        rows.append(dict(d=d, year=d.year, fix=lab, pre=pre, post=post, act=act, base=base, usd=usd, bp=usd / px * 1e4 if px else np.nan))
X = pd.DataFrame(rows).dropna(subset=["pre", "post"])
P = X[X.fix == "placebo"].set_index("d")
rng = np.random.default_rng(20261134)
out, ps = [], []
for lab in ("PM", "AM"):
    F = X[X.fix == lab].set_index("d")
    J = F.join(P, rsuffix="_p", how="inner")
    rf = stats.spearmanr(J.pre, J.post).statistic; rp = stats.spearmanr(J.pre_p, J.post_p).statistic
    boot = []
    idx = np.arange(len(J))
    for _ in range(2000):
        s = J.iloc[rng.integers(0, len(J), len(J))]
        boot.append(stats.spearmanr(s.pre, s.post).statistic - stats.spearmanr(s.pre_p, s.post_p).statistic)
    p_diff = float(np.mean(np.array(boot) >= 0))
    pf = stats.spearmanr(F.pre, F.post); p_f = pf.pvalue / 2 if pf.statistic < 0 else 1 - pf.pvalue / 2
    p = max(p_f, p_diff)
    yr = {y: stats.spearmanr(gg.pre, gg.post).statistic for y, gg in F.groupby("year")}
    out.append((lab, rf, rp, p_f, p_diff, p, yr, F, J)); ps.append(p)
h = multipletests(ps, method="holm")[1]
for (lab, rf, rp, p_f, p_diff, p, yr, F, J), hh in zip(out, h):
    neg = sum(v_ < 0 for v_ in yr.values()); gate = sum(yr.get(y, 0) for y in sorted(yr)[-2:])
    ok = hh < .05 and neg >= 4 and gate < 0
    print(f"{lab} fix: rho(pre, post) {rf:+.3f} vs placebo 13:00 {rp:+.3f} | p(fix) {p_f:.4f} p(fix<placebo) {p_diff:.4f} Holm {hh:.4f} | "
          f"negative years {neg}/{len(yr)} {({k: round(float(v_), 3) for k, v_ in yr.items()})} | last two {gate:+.3f} -> {'PASS' if ok else 'FAIL'}")
    print(f"     activity ratio (|T-30..T+30| / |T-150..T-90|): fix {np.nanmedian(F.act / F.base):.2f} vs placebo {np.nanmedian(P.act / P.base):.2f}")
    print(f"     fade trade (T+1 -> T+31, real spread): fix {F.usd.mean():+.3f} USD/oz ({F.bp.mean():+.2f} bp, win {(F.usd > 0).mean():.0%}) "
          f"| placebo {P.usd.mean():+.3f} USD/oz | fix by year (bp) {F.groupby('year').bp.mean().round(2).to_dict()}")
X.to_csv(ROOT / f"reports/phase4/FXI_22_cases_{Y0}_{Y1}.csv", index=False)
