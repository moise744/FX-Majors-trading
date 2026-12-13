"""Download Fed speech index + texts for 2015-2020 (FXI-7, reports/PREREG_FXI_7_FED_SPEECHES.md). Resumable: pages already
in the raw store are skipped. Writes data/text/fed_speeches/index.parquet (time, speaker, title, url, path, n_chars).
Generic client name; at least 2 s between requests."""
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

from engine.info.rawstore import last_entry, read, store
from engine.info.safeio import atomic_write_bytes

UA = {"User-Agent": "fx-research-collector/1.0"}
BASE = "https://www.federalreserve.gov"
OUT = Path("data/text/fed_speeches"); OUT.mkdir(parents=True, exist_ok=True)


def get(url):
    for k in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60)
            return r.status, r.read()
        except Exception as e:
            err = str(e); time.sleep(5 * (k + 1))
    return None, err.encode()


st, raw = get(BASE + "/json/ne-speeches.json")
assert st == 200, raw
store("SRC-10", "fed_speech_index.json", raw, BASE + "/json/ne-speeches.json", 200)
J = [x for x in json.loads(raw.decode("utf-8-sig")) if "d" in x]
S = pd.DataFrame(J)
S["t_local"] = pd.to_datetime(S.d, format="mixed")
Y0, Y1 = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ("2015", "2020")   # e.g. 2021 2023 for V1
S = S[(S.t_local >= f"{Y0}-01-01") & (S.t_local < f"{int(Y1) + 1}-01-01")]
S["title_rank"] = S.s.str.extract(r"^(Chair|Chairman|Vice Chair for Supervision|Vice Chairman for Supervision|Vice Chair|Vice Chairman|Governor)")[0]
S = S[S.title_rank.notna()].copy()
rows = []
for x in S.itertuples():
    name = "fed_speech_" + x.l.rsplit("/", 1)[-1]
    e = last_entry("SRC-10", name)
    if e is None or not e.get("path"):
        st, body = get(BASE + x.l)
        e = store("SRC-10", name, body if st == 200 else None, BASE + x.l, st, error=None if st == 200 else body.decode(errors="replace")[:200])
        time.sleep(2)
    if not e.get("path"):
        rows.append(dict(url=BASE + x.l, ok=False)); continue
    page = read(e["path"]).decode("utf-8", "replace")
    m = re.search(r'<div[^>]*id="article"[^>]*>(.*?)<div[^>]*id="lastUpdate"', page, flags=re.S) or re.search(r'<div[^>]*id="article"[^>]*>(.*)', page, flags=re.S)
    body = m.group(1) if m else page
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", body, flags=re.S)
    txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body))).strip()
    p = OUT / (name.replace(".htm", "") + ".txt")
    atomic_write_bytes(p, txt.encode("utf-8"))
    t = pd.Timestamp(x.t_local).tz_localize("America/New_York").tz_convert("UTC")
    rows.append(dict(url=BASE + x.l, ok=True, speaker=x.s, rank=x.title_rank, title=html.unescape(x.t), first_known=t,
                     path=str(p).replace("\\", "/"), n_chars=len(txt), raw_sha256=e["sha256"]))
I = pd.DataFrame(rows)
I.to_parquet(OUT / ("index.parquet" if (Y0, Y1) == ("2015", "2020") else f"index_{Y0}_{Y1}.parquet"), index=False)
print(f"speeches {len(I)} ok {int(I.ok.sum())} | chars median {int(I.n_chars.median())} min {int(I.n_chars.min())}")
print(I[I.ok].groupby("rank").size().to_dict())
