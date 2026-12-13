"""FXD-1 per reports/PREREG_FXD_1_SPEED_OF_PRICING.md (descriptive). 2015-2020 ONLY (asserted)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.gold_corpus import load_gold
from engine.info.fedtone import score
from engine.info.surprise import surprises
from engine.movements import detector as D
from engine.movements.ccy_index import PAIR_OF, ccy_index

END = pd.Timestamp("2021-01-01", tz="UTC")
START = pd.Timestamp("2015-01-01", tz="UTC")
KS = [1, 2, 5, 15, 30, 60]
MIN = pd.Timedelta(minutes=1)
NY = "America/New_York"

# ---------- prices ----------
cols = {}
for c, (pair, _) in PAIR_OF.items():
    b = load_range(pair, "2015-01-01", "2020-12-31"); b = b[~b.index.duplicated()]
    assert b.index.max() < END
    v = D.prepare(b); cols[pair] = np.log(v.mid.where(v.valid))
LM = pd.DataFrame(cols).dropna()
full = pd.date_range(LM.index.min(), LM.index.max(), freq="1min")
USD = pd.concat([s * LM[p] for p, s in [("EURUSD", -1), ("GBPUSD", -1), ("AUDUSD", -1), ("NZDUSD", -1), ("USDJPY", 1), ("USDCHF", 1), ("USDCAD", 1)]], axis=1).mean(axis=1).reindex(full).ffill(limit=4)
NZD = ccy_index(LM, "NZD").reindex(full).ffill(limit=4)
g = load_gold("2015-01-01", "2020-12-31"); assert g.index.max() < END
vg = D.prepare(g)
GOLD = np.log(vg.mid.where(vg.valid)).reindex(full).ffill(limit=4)
SER = {"USD index": USD, "gold": GOLD, "NZD index": NZD}
print("prices ready", flush=True)

# ---------- events ----------
a = pd.read_parquet(ROOT / "data/items/us_calendar_actual.parquet"); f = pd.read_parquet(ROOT / "data/items/us_calendar_consensus.parquet")
x = surprises(a, f); x["t"] = pd.to_datetime(x.first_known, utc=True)
us = x.groupby("t").usd_z.mean()
us = us[(us.index >= START) & (us.index < END)]

I = pd.read_parquet(ROOT / "data/text/fed_speeches/index.parquet"); I = I[I.ok].copy()
I["t"] = pd.to_datetime(I.first_known, utc=True)
I["P"] = [score(open(ROOT / p, encoding="utf-8").read())["P"] for p in I.path]
T = pd.read_parquet(ROOT / "data/text/fed_testimony/index_2015_2020.parquet"); T = T[T.ok].copy()
T["t"] = pd.to_datetime(T.first_known, utc=True); T["P"] = [score(open(ROOT / p, encoding="utf-8").read())["P"] for p in T.path]
E = pd.read_csv(ROOT.parent / "MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv", usecols=["id", "importance"])
A = a.assign(cid=a.raw_ref.str.extract(r"id (\d+)")[0].astype(int)).merge(E, left_on="cid", right_on="id")
cb = pd.read_parquet(ROOT / "data/items/cb_decisions.parquet")
fomc = pd.to_datetime(cb[cb.source == "FOMC decision"].first_known, utc=True)
fomc = fomc[(fomc >= START) & (fomc < END)]
H = np.sort(pd.DatetimeIndex(pd.concat([pd.to_datetime(A[A.importance == "high"].first_known, utc=True), fomc])).asi8)
NS = 60 * 10**9


def near(arr, t, b, af):
    p = np.searchsorted(arr, t.value - b * NS)
    return p < len(arr) and arr[p] <= t.value + af * NS


pol = I[(I.P >= 10)]
gov = pol[~pol["rank"].isin(["Chair", "Chairman"])]
gov = gov[[not near(H, t, 120, 60) for t in gov.t]]
chair = pd.concat([pol[pol["rank"].isin(["Chair", "Chairman"])][["t"]], T[T["rank"].isin(["Chair", "Chairman"]) & (T.P >= 10)][["t"]]])
chair = chair[[not near(H, t, 120, 60) for t in chair.t]]
G = pd.read_csv(ROOT / "data/events/gdt_events.csv").merge(pd.read_csv(ROOT / "data/events/gdt_event_summaries.csv")[["EventGUID", "EventDuration"]], on="EventGUID")
G["day"] = pd.to_datetime(G.EventDate).dt.normalize()
G = G[(G.day >= "2015-05-19") & (G.day < "2021-01-01")]
G["t"] = (G.day + pd.Timedelta(hours=12) + pd.to_timedelta(G.EventDuration.str.strip() + ":00")).dt.ceil("min").dt.tz_localize("UTC")

EVENTS = {
    "US data releases": (pd.DatetimeIndex(us.index), us.values, ["USD index", "gold"]),
    "Fed Governor/VC policy speeches": (pd.DatetimeIndex(gov.t), None, ["USD index", "gold"]),
    "Fed Chair policy speech/testimony": (pd.DatetimeIndex(chair.t), None, ["USD index", "gold"]),
    "FOMC decision": (pd.DatetimeIndex(fomc), None, ["USD index", "gold"]),
    "GDT dairy results": (pd.DatetimeIndex(G.t), G.PriceIndexPercentageChange.astype(float).values, ["NZD index"]),
}
allev = np.sort(np.concatenate([pd.DatetimeIndex(v[0]).asi8 for v in EVENTS.values()]))


def path(s, t):
    t0 = t.floor("min"); base = s.get(t0 - MIN, np.nan)
    return np.array([s.get(t0 + k * MIN, np.nan) - base for k in KS])


rng = np.random.default_rng(20261133)
out = []
for ename, (times, sig, insts) in EVENTS.items():
    for inst in insts:
        s = SER[inst]
        R, Sg, Cm = [], [], []
        for i, t in enumerate(times):
            if t < START or t + 61 * MIN >= END:
                continue
            r = path(s, t)
            if not np.isfinite(r).all():
                continue
            cands = [(t.tz_convert(NY) + pd.Timedelta(weeks=k)).tz_convert("UTC") for k in range(-8, 9) if k != 0]
            rng.shuffle(cands)
            cs = []
            for c in cands:
                if len(cs) == 6:
                    break
                if c < START or c + 61 * MIN >= END or near(allev, c, 120, 120):
                    continue
                rc = path(s, c)
                if np.isfinite(rc).all():
                    cs.append(rc ** 2)
            if not cs:
                continue
            R.append(r); Cm.append(np.mean(cs, axis=0)); Sg.append(sig[i] if sig is not None else np.nan)
        R, Cm, Sg = np.array(R), np.array(Cm), np.array(Sg)

        def act_share(idx):
            ex = (R[idx] ** 2).mean(0) - Cm[idx].mean(0)
            return ex / ex[-1]

        def dir_share(idx):
            z = (Sg[idx] - Sg[idx].mean()) / Sg[idx].std()
            b = np.array([np.polyfit(z, R[idx, j], 1)[0] for j in range(len(KS))])
            return b / b[-1]

        n = len(R); full_idx = np.arange(n)
        A0 = act_share(full_idx)
        Ab = np.array([act_share(rng.integers(0, n, n)) for _ in range(1000)])
        row = dict(event=ename, instrument=inst, n=n, extra_var_ratio_60=float((R[:, -1] ** 2).mean() / Cm[:, -1].mean()),
                   **{f"A{k}": A0[j] for j, k in enumerate(KS)}, A5_lo=np.percentile(Ab[:, 2], 5), A5_hi=np.percentile(Ab[:, 2], 95))
        if sig is not None:
            D0 = dir_share(full_idx)
            Db = np.array([dir_share(rng.integers(0, n, n)) for _ in range(1000)])
            row.update({f"D{k}": D0[j] for j, k in enumerate(KS)}, D5_lo=np.percentile(Db[:, 2], 5), D5_hi=np.percentile(Db[:, 2], 95),
                       D15_lo=np.percentile(Db[:, 3], 5), D15_hi=np.percentile(Db[:, 3], 95),
                       b60_bp=np.polyfit((Sg - Sg.mean()) / Sg.std(), R[:, -1], 1)[0] * 1e4)
        out.append(row)
        print(ename, inst, "done", flush=True)

O = pd.DataFrame(out)
O.to_csv(ROOT / "reports/phase4/FXD_1_speed_of_pricing.csv", index=False)
pd.set_option("display.width", 250)
print("\nACTIVITY: share of the hour's EXTRA movement already done by minute k (1.0 = all of it); extra_var_ratio_60 = event vs normal hour")
print(O[["event", "instrument", "n", "extra_var_ratio_60", *[f"A{k}" for k in KS], "A5_lo", "A5_hi"]].round(2).to_string(index=False))
d = O.dropna(subset=["D60"]) if "D60" in O else O.iloc[0:0]
if len(d):
    print("\nDIRECTION: share of the hour's directional move (per 1 sd of the signal) already done by minute k")
    print(d[["event", "instrument", "n", "b60_bp", *[f"D{k}" for k in KS], "D5_lo", "D5_hi", "D15_lo", "D15_hi"]].round(2).to_string(index=False))
