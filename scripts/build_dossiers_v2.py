"""Write BLIND and REVEAL dossier files for the sample (RESEARCH_RULES.md v6 §13; engine/movements/dossier.py).
Movements and their controls are mixed and given shuffled neutral case IDs (seed 20261115), so a blind file does not
show whether it is a movement or a control. Only items of the pair's two currencies are included.
research/movements/dossiers/blind/CASE-xxxx.md (+ blind_index.csv: case, pair, scale)
research/movements/dossiers/reveal/CASE-xxxx.md (+ reveal_index.csv: case -> movement or control id, times, size)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

from engine.info.items import load
from engine.movements import dossier as DS

R = Path("research/movements"); B = R / "dossiers" / "blind"; V = R / "dossiers" / "reveal"
B.mkdir(parents=True, exist_ok=True); V.mkdir(parents=True, exist_ok=True)
items = load()
texts = pd.read_parquet("data/text/index.parquet")
texts["first_known"] = pd.to_datetime(texts.first_known, utc=True)
BANK_CCY = {"Fed": "USD", "ECB": "EUR", "BoJ": "JPY"}
S = pd.read_parquet(R / "sample_movements.parquet"); C = pd.read_parquet(R / "sample_controls.parquet")
cases = [dict(kind="movement", ref=r.mv_id, mv_id=r.mv_id, pair=r.pair, scale=r.scale, t0=r.start, t1=r.end,
              sign=r.sign, size_theta=abs(r.move_log) / r.theta_log, confirm=r.confirm) for r in S.itertuples()]
cases += [dict(kind="control", ref=r.ctrl_id, mv_id=r.mv_id, pair=r.pair, scale=r.scale, t0=r.start, t1=r.end,
               sign=np.nan, size_theta=np.nan, confirm=pd.NaT) for r in C.itertuples()]
order = np.random.default_rng(20261115).permutation(len(cases))
bi, ri = [], []
for n, j in enumerate(order, 1):
    c = cases[j]; cid = f"CASE-{n:04d}"
    ccys = {c["pair"][:3], c["pair"][3:]}
    it = items[items.currency.isin(ccys)]
    known, later = DS.window_items(it, c["t0"], c["t1"])
    tx = texts[texts.bank.map(BANK_CCY).isin(ccys) & (texts.first_known >= c["t0"] - pd.Timedelta(days=7)) & (texts.first_known <= c["t1"])]
    (B / f"{cid}.md").write_text(DS.blind_text(cid, c["pair"], c["scale"], c["t0"], c["t1"], known, tx), encoding="utf-8")
    rev = [f"# {cid} (REVEAL)", "", f"Type: **{c['kind']}** ({c['ref']}; movement {c['mv_id']})",
           f"Pair {c['pair']} | scale {c['scale']} | window {c['t0']} -> {c['t1']} (UTC)"]
    if c["kind"] == "movement":
        rev.append(f"Direction {'UP' if c['sign'] > 0 else 'DOWN'} (pair price) | size {c['size_theta']:.2f} x theta | confirmed at {c['confirm']}")
    rev += ["", f"Known-at-the-time items: {len(known)}; texts: {len(tx)}", "", "Learned later (published after the window, about the window):"]
    rev += [f"- {r.source}: {r.period} value {r.value:g} {r.unit} (first known {r.first_known})" for r in later.itertuples()] or ["- none"]
    (V / f"{cid}.md").write_text("\n".join(rev) + "\n", encoding="utf-8")
    bi.append(dict(case=cid, pair=c["pair"], scale=c["scale"], n_items=len(known), n_texts=len(tx)))
    ri.append(dict(case=cid, kind=c["kind"], ref=c["ref"], mv_id=c["mv_id"], pair=c["pair"], scale=c["scale"], t0=c["t0"], t1=c["t1"],
                   sign=c["sign"], size_theta=c["size_theta"], n_learned_later=len(later)))
pd.DataFrame(bi).to_csv(B / "blind_index.csv", index=False); pd.DataFrame(ri).to_csv(V / "reveal_index.csv", index=False)
X = pd.DataFrame(ri).merge(pd.DataFrame(bi)[["case", "n_items", "n_texts"]], on="case")
print("cases", len(X), X.kind.value_counts().to_dict())
print("items per case: median", X.n_items.median(), "| cases with 0 items:", int((X.n_items == 0).sum()))
print(X.groupby(["kind", "scale"]).n_items.median().to_string())
