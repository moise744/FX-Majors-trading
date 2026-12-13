"""FXI-11 per reports/PREREG_FXI_11_OTHER_CENTRAL_BANKS.md. Discovery 2015-2020 ONLY (asserted)."""
import io
import json
import os
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests

from engine.corpus import load_range
from engine.info.fedtone import score
from engine.info.rawstore import read
from engine.movements import detector as D

SRC = os.environ.get("FX_PRICE_SOURCE", "dukascopy")
if SRC == "fxcm":
    from engine.second_source import load_fxcm as load_range
END = pd.Timestamp("2021-01-01", tz="UTC")
PAIR_OF = {"EUR": ("EURUSD", 1), "GBP": ("GBPUSD", 1), "AUD": ("AUDUSD", 1), "NZD": ("NZDUSD", 1),
           "JPY": ("USDJPY", -1), "CHF": ("USDCHF", -1), "CAD": ("USDCAD", -1)}
BANKS = {"BoE": ("GBP", "Bank of England"), "BoJ": ("JPY", "Bank of Japan"), "SNB": ("CHF", "Swiss National Bank"),
         "BoC": ("CAD", "Bank of Canada"), "RBA": ("AUD", "Reserve Bank of Australia"), "RBNZ": ("NZD", "Reserve Bank of New Zealand")}


def ccy_index(lm: pd.DataFrame, c: str) -> pd.Series:
    """index_C = v_C - (1/7) * sum over the other 7 currencies of v_X, with v = log value in USD (USD = 0)."""
    v = {k: s * lm[p] for k, (p, s) in PAIR_OF.items()}
    v["USD"] = 0.0 * lm["EURUSD"]
    return v[c] - sum(v[k] for k in v if k != c) / 7.0


# boundary checks: EUR equals FXI-10's euro index; a uniform USD fall of x gives +x/7 for every currency
_lm = pd.DataFrame({p: [0.0] for p, _ in PAIR_OF.values()})
_up = pd.DataFrame({p: [s * 0.01] for p, s in PAIR_OF.values()})
for c in PAIR_OF:
    assert abs((ccy_index(_up, c) - ccy_index(_lm, c)).iloc[0] - 0.01 / 7) < 1e-12
_r = pd.DataFrame({p: [np.random.default_rng(1).normal()] for p, _ in PAIR_OF.values()})
fxi10 = _r["EURUSD"] - (_r.GBPUSD + _r.AUDUSD + _r.NZDUSD - _r.USDJPY - _r.USDCHF - _r.USDCAD) / 7.0
assert abs((ccy_index(_r, "EUR") - fxi10).iloc[0]) < 1e-12

# BIS speeches 2015-2020 (+ the second half of 2014 is not held; warm-up uses 2015's first 10 per bank)
m = [json.loads(l) for l in open(ROOT / "data/archive/manifest.jsonl", encoding="utf-8") if l.strip().endswith("}")]
F = []
for y in range(2015, 2021):
    e = [z for z in m if z["name"] == f"bis_cbspeeches_{y}.zip" and z.get("path")][-1]
    z = zipfile.ZipFile(io.BytesIO(read(e["path"]))); F.append(pd.read_csv(z.open(z.namelist()[0])))
B = pd.concat(F, ignore_index=True)
B = B[B.text.notna()].copy()
B["date"] = pd.to_datetime(B.date).dt.normalize()

# prices -> per-minute log mids of the 7 pairs (all valid)
cols = {}
for c, (pair, _) in PAIR_OF.items():
    bars = load_range(pair, "2015-01-01", "2020-12-31"); bars = bars[~bars.index.duplicated()]
    assert bars.index.max() < END
    v = D.prepare(bars)
    cols[pair] = np.log(v.mid.where(v.valid))
    print(pair, "ready", flush=True)
LM = pd.DataFrame(cols).dropna()
fxd = D.fx_day(LM.index).values

# scheduled loads per FX day
E = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv", usecols=["id", "importance"])
A = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); A["cid"] = A.raw_ref.str.extract(r"id (\d+)")[0].astype(int)
A = A.merge(E, left_on="cid", right_on="id")
cbs = pd.concat([pd.read_parquet(ROOT / f"data/items/{f}.parquet") for f in ("cb_decisions", "cb_decisions_other", "cb_decisions_manual_import", "cb_rate_changes_bis")])
hi = pd.concat([pd.to_datetime(A[A.importance == "high"].first_known, utc=True), pd.to_datetime(cbs[cbs.source == "FOMC decision"].first_known, utc=True)])
count = lambda ts: pd.Series(1, index=D.fx_day(pd.DatetimeIndex(pd.to_datetime(ts, utc=True))).values).groupby(level=0).sum()
nus = count(hi)
home = {"GBP": count(pd.read_parquet(ROOT / "data/items/uk_ons_first_prints.parquet").first_known),
        "CAD": count(pd.read_parquet(ROOT / "data/items/ca_statcan_first_prints.parquet").first_known),
        "JPY": count(pd.read_parquet(ROOT / "data/items/jp_mof_interventions.parquet").first_known)}


def const(X, cov):
    m = sm.OLS(X.dY, sm.add_constant(X[cov])).fit(cov_type="HC1")
    return m.params["const"], stats.norm.sf(m.params["const"] / m.bse["const"]), m


res, cases = [], []
for bank, (ccy, pat) in BANKS.items():
    ix = ccy_index(LM, ccy)
    g = ix.groupby(fxd)
    day = pd.DataFrame({"rng": g.max() - g.min(), "ret": g.last() - g.first(), "n": g.size()})
    day = day[day.n >= 1000]
    day["Y"] = np.log(day.rng / day.rng.rolling(20, min_periods=20).median().shift(1))
    day = day.dropna(subset=["Y"]); day["Yp"] = day.Y.shift(1)
    day["N_US"] = [float(nus.get(d, 0)) for d in day.index]
    day["N_home"] = [float(home[ccy].get(d, 0)) if ccy in home else 0.0 for d in day.index]
    S = B[B.description.str.contains(pat, na=False)].copy()
    sc = pd.DataFrame([score(t) for t in S.text], index=S.index)
    S = pd.concat([S, sc], axis=1).sort_values("date")
    S["policy"] = S.P >= 10
    pol = S[S.policy].copy(); pol["dS"] = pol.S - pol.S.shift(1).rolling(10, min_periods=10).mean()
    sdays = set(pol.date); low_only = set(S[~S.policy].date) - sdays
    dS_day = pol.groupby("date").dS.mean()
    dec = set(pd.to_datetime(cbs[cbs.source.str.startswith(bank + " ")].period).dt.normalize())
    cov = ["dYp", "dN"] + (["dH"] if ccy in home else [])

    def build(evdays, seed):
        rng = np.random.default_rng(seed); rows = []
        for d in sorted(evdays):
            if d not in day.index or d in dec or pd.isna(day.at[d, "Yp"]):
                continue
            cands = [d + pd.Timedelta(weeks=k) for k in range(-8, 9) if k != 0]; rng.shuffle(cands)
            ctl = [c for c in cands if c in day.index and c not in sdays and c not in dec and pd.notna(day.at[c, "Yp"])][:6]
            if not ctl:
                continue
            C = day.loc[ctl, ["Y", "Yp", "N_US", "N_home"]].mean()
            rows.append(dict(bank=bank, day=d, year=d.year, ret=day.at[d, "ret"], dS=dS_day.get(d, np.nan),
                             dY=day.at[d, "Y"] - C.Y, dYp=day.at[d, "Yp"] - C.Yp, dN=day.at[d, "N_US"] - C.N_US, dH=day.at[d, "N_home"] - C.N_home))
        return pd.DataFrame(rows)

    X = build(sdays, 20261128); L = build(low_only, 20261129)
    b, p1, m1 = const(X, cov)
    yr1 = {y: const(gg, cov)[0] for y, gg in X.groupby("year") if len(gg) >= 8}
    dd = X.dropna(subset=["dS", "ret"])
    r2 = stats.spearmanr(dd.dS, dd.ret)
    p2 = r2.pvalue / 2 if r2.statistic > 0 else 1 - r2.pvalue / 2
    yr2 = {y: stats.spearmanr(gg.dS, gg.ret).statistic for y, gg in dd.groupby("year") if len(gg) >= 8}
    f1 = const(L, cov)[0] if len(L) >= 10 else np.nan
    res.append(dict(bank=bank, ccy=ccy, n=len(X), n_low=len(L), T1_pct=np.expm1(b) * 100, p1=p1, yr1=yr1,
                    T2_rho=r2.statistic, n2=len(dd), p2=p2, yr2=yr2, F1_pct=np.expm1(f1) * 100 if pd.notna(f1) else np.nan, f1_trig=bool(f1 >= b)))
    cases.append(X)
    print(bank, "done", flush=True)

R = pd.DataFrame(res)
h = multipletests(list(R.p1) + list(R.p2), method="holm")[1]
R["h1"], R["h2"] = h[:6], h[6:]


def yrule(yr):
    pos = sum(v > 0 for v in yr.values())
    return ((pos >= 4) if len(yr) >= 4 else (pos == len(yr) and len(yr) > 0)), pos, len(yr), len(yr) < 4


out = []
for r in R.itertuples():
    o1, pos1, ev1, u1 = yrule(r.yr1); o2, pos2, ev2, u2 = yrule(r.yr2)
    pass1 = r.h1 < .05 and o1 and not r.f1_trig
    pass2 = r.h2 < .05 and o2 and not r.f1_trig
    out.append(pass1)
    print(f"{r.bank:4s} {r.ccy}: T1 {r.T1_pct:+.1f}% (n {r.n}, p {r.p1:.4f}, Holm {r.h1:.3f}, years + {pos1}/{ev1}) {'PASS' + (' (UNDERPOWERED)' if u1 else '') if pass1 else 'FAIL'}"
          f" | F1 low-content {r.F1_pct:+.1f}% (n {r.n_low})"
          f" | T2 rho {r.T2_rho:+.3f} (n {r.n2}, p {r.p2:.4f}, Holm {r.h2:.3f}, years + {pos2}/{ev2}) {'PASS' if pass2 else 'FAIL'}")
print(f"\nFamily claim (>= 3 of 6 banks pass T1): {sum(out)}/6 -> {'SUPPORTED' if sum(out) >= 3 else 'NOT SUPPORTED'}")
pd.concat(cases).to_csv(ROOT / ("reports/phase4/FXI_11_cases" + ("_FXCM" if SRC == "fxcm" else "") + ".csv"), index=False)
