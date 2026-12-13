"""FXI-25 per reports/PREREG_FXI_25_GOLD_VOL_PREMIUM.md. Discovery 2015-2020 ONLY by default."""
import io
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.gold_corpus import load_gold
from engine.info.rawstore import read
from engine.movements import detector as D

Y0, Y1 = os.environ.get("FX_YEARS", "2015-2020").split("-")
END = pd.Timestamp(f"{int(Y1) + 1}-01-01", tz="UTC")
m = [json.loads(l) for l in open(ROOT / "data/archive/manifest.jsonl", encoding="utf-8") if l.strip().endswith("}")]
e = [z for z in m if z["name"] == "cboe_GVZ_History.csv" and z.get("path")][-1]
GV = pd.read_csv(io.BytesIO(read(e["path"]))); GV["DATE"] = pd.to_datetime(GV.DATE); GV = GV.set_index("DATE").GVZ

g = load_gold(f"{int(Y0) - 1}-11-01", f"{Y1}-12-31"); assert g.index.max() < END
v = D.prepare(g); v = v[v.valid]
last = v.groupby("fxday").tail(1).set_index("fxday")
px = last.mid; ask = last.close + last.spread; bid = last.close
lr = np.log(px).diff()
rv = lr.rolling(20, min_periods=18).std() * np.sqrt(252) * 100
D_ = pd.DataFrame({"gvz": GV.reindex(px.index, method="ffill", limit=3), "rv": rv, "lp": np.log(px)})
D_["vrp"] = D_.gvz - D_.rv
D_["jump"] = np.log(D_.gvz).diff(5)
D_["R5"] = D_.lp.shift(-5) - D_.lp
D_["trade_bp"] = (bid.shift(-5) - ask) / ask * 1e4
D_["q_hi"] = D_.vrp.rolling(252, min_periods=150).quantile(2 / 3).shift(1)
D_["q_lo"] = D_.vrp.rolling(252, min_periods=150).quantile(1 / 3).shift(1)
D_ = D_[(D_.index >= f"{Y0}-01-01") & (D_.index <= f"{Y1}-12-31")].dropna(subset=["vrp", "jump", "R5"])
D_["year"] = D_.index.year
S = D_.iloc[::5]
r1 = stats.spearmanr(S.vrp, S.R5); p1 = r1.pvalue / 2 if r1.statistic > 0 else 1 - r1.pvalue / 2
r2 = stats.spearmanr(S.jump, S.R5); p2 = r2.pvalue
h = multipletests([p1, p2], method="holm")[1]
y1 = {y: stats.spearmanr(gg.vrp, gg.R5).statistic for y, gg in S.groupby("year")}
y2 = {y: stats.spearmanr(gg.jump, gg.R5).statistic for y, gg in S.groupby("year")}
pos1 = sum(x > 0 for x in y1.values()); g1 = sum(y1.get(y, 0) for y in sorted(y1)[-2:])
s2 = np.sign(r2.statistic); pos2 = sum(np.sign(x) == s2 for x in y2.values()); g2 = sum(y2.get(y, 0) for y in sorted(y2)[-2:])
hac = sm.OLS(D_.R5.values, sm.add_constant(D_.vrp.values)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
print(f"years {Y0}-{Y1}: non-overlapping weeks {len(S)}, all days {len(D_)}")
print(f"T1 VRP vs next 5-day gold return: rho {r1.statistic:+.3f} p {p1:.4f} Holm {h[0]:.4f} | years + {pos1}/{len(y1)} {({k: round(float(x), 2) for k, x in y1.items()})} | last two {g1:+.2f} | all-days HAC slope t {hac.tvalues[1]:+.2f} -> "
      f"{'PASS' if h[0] < .05 and pos1 >= 4 and g1 > 0 else 'FAIL'}")
print(f"T2 GVZ 5-day jump vs next 5-day return: rho {r2.statistic:+.3f} p {p2:.4f} Holm {h[1]:.4f} | same-sign years {pos2}/{len(y2)} {({k: round(float(x), 2) for k, x in y2.items()})} | last two {g2:+.2f} -> "
      f"{'PASS' if h[1] < .05 and pos2 >= 4 and np.sign(g2) == s2 else 'FAIL'}")
t = D_.dropna(subset=["q_hi", "q_lo"])
for lab, sub in (("low VRP", t[t.vrp <= t.q_lo]), ("mid", t[(t.vrp > t.q_lo) & (t.vrp < t.q_hi)]), ("high VRP", t[t.vrp >= t.q_hi])):
    print(f"   {lab:9s}: mean R5 {sub.R5.mean()*1e4:+.1f} bp (n {len(sub)})")
hi = t[t.vrp >= t.q_hi].iloc[::5] if len(t) else t
print(f"reported trade long gold 5 days when VRP in top tercile (non-overlapping, real spread): {hi.trade_bp.mean():+.1f} bp/trade, win {(hi.trade_bp > 0).mean():.0%}, n {len(hi)}, by year {hi.groupby('year').trade_bp.mean().round(1).to_dict()}")
print(f"   all days long 5 days (baseline drift): {D_.iloc[::5].trade_bp.mean():+.1f} bp/trade")
