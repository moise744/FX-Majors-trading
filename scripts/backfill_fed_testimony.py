"""Fed Chair (and all Board) testimony texts for FXI-8. Same method as backfill_fed_speeches.py (raw store, hash, text from
the page's article body). Usage: python scripts/backfill_fed_testimony.py 2015 2020."""
import html, json, re, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from engine.info.rawstore import last_entry, read, store
from engine.info.safeio import atomic_write_bytes
UA = {"User-Agent": "fx-research-collector/1.0"}; BASE = "https://www.federalreserve.gov"
OUT = Path("data/text/fed_testimony"); OUT.mkdir(parents=True, exist_ok=True)
Y0, Y1 = sys.argv[1], sys.argv[2]
def get(url):
    for k in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60); return r.status, r.read()
        except Exception as e:
            err = str(e); time.sleep(5 * (k + 1))
    return None, err.encode()
st, raw = get(BASE + "/json/ne-testimony.json"); assert st == 200
store("SRC-10", "fed_testimony_index.json", raw, BASE + "/json/ne-testimony.json", 200)
T = pd.DataFrame([x for x in json.loads(raw.decode("utf-8-sig")) if "d" in x]); T["t_local"] = pd.to_datetime(T.d, format="mixed")
T = T[(T.t_local >= f"{Y0}-01-01") & (T.t_local < f"{int(Y1) + 1}-01-01")]
T["rank"] = T.s.str.extract(r"^(Chair|Chairman|Vice Chair for Supervision|Vice Chairman for Supervision|Vice Chair|Vice Chairman|Governor)")[0]
T = T[T["rank"].notna()]
rows = []
for x in T.itertuples():
    name = "fed_testimony_" + x.l.rsplit("/", 1)[-1]
    e = last_entry("SRC-10", name)
    if e is None or not e.get("path"):
        st, body = get(BASE + x.l); e = store("SRC-10", name, body if st == 200 else None, BASE + x.l, st); time.sleep(2)
    if not e.get("path"):
        rows.append(dict(url=BASE + x.l, ok=False)); continue
    page = read(e["path"]).decode("utf-8", "replace")
    m = re.search(r'<div[^>]*id="article"[^>]*>(.*?)<div[^>]*id="lastUpdate"', page, flags=re.S) or re.search(r'<div[^>]*id="article"[^>]*>(.*)', page, flags=re.S)
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", m.group(1) if m else page, flags=re.S)
    txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body))).strip()
    p = OUT / (name.replace(".htm", "") + ".txt"); atomic_write_bytes(p, txt.encode("utf-8"))
    rows.append(dict(url=BASE + x.l, ok=True, speaker=x.s, rank=x.rank, title=html.unescape(x.t),
                     first_known=pd.Timestamp(x.t_local).tz_localize("America/New_York").tz_convert("UTC"), path=str(p).replace("\\", "/"), n_chars=len(txt)))
I = pd.DataFrame(rows); I.to_parquet(OUT / f"index_{Y0}_{Y1}.parquet", index=False)
print(f"testimony {len(I)} ok {int(I.ok.sum())} chars median {int(I[I.ok].n_chars.median())}"); print(I[I.ok].groupby("rank").size().to_dict())
