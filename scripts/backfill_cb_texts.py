"""Central-bank statement text store, 2015-2019 (RESEARCH_RULES.md v6 §9.2 text store; phase 3).
Fed FOMC statements, ECB monetary-policy press releases and introductory statements, BoJ statements on monetary policy.
Raw files are kept in the raw store; the extracted plain text goes to data/text/<bank>/<date>_<kind>.txt, with an index
(data/text/index.parquet) giving the first-known time (the decision time from the item store). Texts are stored only for
blind classification later (§5 rule 4, §16.2); no interpretation happens here. Polite: about 1 request per second."""
import html
import io
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import pypdf
import requests

from engine.info.items import load
from engine.info.rawstore import store

UA = {"User-Agent": "fx-research-collector/1.0"}
TXT = Path("data/text")
dec = load(["cb_decisions"])
dec = dec[(dec.period >= "2015-01-01") & (dec.period <= "2019-12-31")]


def get(u):
    for k in range(3):
        try:
            r = requests.get(u, headers=UA, timeout=60)
            time.sleep(1)
            return r
        except Exception:
            time.sleep(5)
    return None


def html_text(raw, start_pat):
    t = raw.decode("utf-8", "replace")
    m = re.search(start_pat, t, flags=re.S | re.I)
    body = t[m.start():] if m else t
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", html.unescape(body)).strip()


index = []


def keep(bank, day, kind, url, r, text, fk):
    store({"Fed": "SRC-10", "ECB": "SRC-26", "BoJ": "SRC-34"}[bank], f"{bank.lower()}_{kind}_{day}{Path(url).suffix or '.html'}",
          r.content, url, 200)
    p = TXT / bank / f"{day}_{kind}.txt"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    index.append(dict(bank=bank, date=day, kind=kind, url=url, path=str(p).replace("\\", "/"), first_known=fk, n_chars=len(text)))


for r in dec[dec.source == "FOMC decision"].itertuples():
    d = r.period.replace("-", "")
    u = f"https://www.federalreserve.gov/newsevents/pressreleases/monetary{d}a.htm"
    x = get(u)
    if x is not None and x.status_code == 200:
        keep("Fed", r.period, "statement", u, x, html_text(x.content, r'id="article"'), r.first_known)
for r in dec[dec.source == "ECB decision"].itertuples():
    d = pd.Timestamp(r.period).strftime("%y%m%d")
    for kind, path in (("press_release", f"pr/date/{r.period[:4]}/html/pr{d}.en.html"),
                       ("intro_statement", f"pressconf/{r.period[:4]}/html/is{d}.en.html")):
        for suffix in ("", "_1"):
            u = f"https://www.ecb.europa.eu/press/{path.replace('.en.html', suffix + '.en.html')}"
            x = get(u)
            if x is not None and x.status_code == 200:
                keep("ECB", r.period, kind, u, x, html_text(x.content, r"<main"), r.first_known)
                break
boj = dec[dec.source == "BoJ decision"].set_index("period").first_known
for y in range(2015, 2020):
    x = get(f"https://www.boj.or.jp/en/mopo/mpmdeci/mpr_{y}/index.htm")
    if x is None or x.status_code != 200:
        continue
    for link in sorted(set(re.findall(r'href="(/en/mopo/mpmdeci/mpr_\d{4}/k(\d{6})a\.pdf)"', x.text))):
        day = pd.Timestamp("20" + link[1]).strftime("%Y-%m-%d")
        if day not in boj.index:
            continue                              # only statements on a listed decision day
        u = "https://www.boj.or.jp" + link[0]
        p = get(u)
        if p is None or p.status_code != 200:
            continue
        text = " ".join((pg.extract_text() or "") for pg in pypdf.PdfReader(io.BytesIO(p.content)).pages)
        keep("BoJ", day, "statement", u, p, re.sub(r"\s+", " ", text).strip(), boj.loc[day] if day in boj.index else pd.NaT)
I = pd.DataFrame(index)
I.to_parquet(TXT / "index.parquet", index=False)
print(I.groupby(["bank", "kind"]).agg(n=("date", "size"), first=("date", "min"), last=("date", "max"), median_chars=("n_chars", "median")).to_string())
print("decisions without a text:", {b: int(((dec.source == s)).sum()) - int((I.bank == b).groupby(I.date).any().sum()) for b, s in (("Fed", "FOMC decision"), ("ECB", "ECB decision"), ("BoJ", "BoJ decision"))})
