"""BoJ statements missing from the text store (2015-2019): the statement file mpr_YYYY/kYYMMDDa.pdf exists for later years
but is not linked on the year index, so it is requested directly for each listed decision day. Kept only if the text
starts with the statement heading."""
import io, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd, pypdf, requests
from engine.info.items import load
from engine.info.rawstore import store
UA = {"User-Agent": "fx-research-collector/1.0"}
dec = load(["cb_decisions"]); boj = dec[(dec.source == "BoJ decision") & (dec.period >= "2015") & (dec.period < "2020")].set_index("period").first_known
I = pd.read_parquet("data/text/index.parquet"); have = set(I[I.bank == "BoJ"].date); new = []
for day, fk in boj.items():
    if day in have:
        continue
    d = pd.Timestamp(day); u = f"https://www.boj.or.jp/en/mopo/mpmdeci/mpr_{d:%Y}/k{d:%y%m%d}a.pdf"
    p = requests.get(u, headers=UA, timeout=60); time.sleep(1)
    if p.status_code != 200:
        print("missing", day); continue
    text = re.sub(r"\s+", " ", " ".join((pg.extract_text() or "") for pg in pypdf.PdfReader(io.BytesIO(p.content)).pages)).strip()
    if "Statement on Monetary Policy" not in text[:300]:
        print("not a statement", day, text[:80]); continue
    store("SRC-34", f"boj_statement_{day}.pdf", p.content, u, 200)
    path = Path(f"data/text/BoJ/{day}_statement.txt"); path.write_text(text, encoding="utf-8")
    new.append(dict(bank="BoJ", date=day, kind="statement", url=u, path=str(path).replace("\\", "/"), first_known=fk, n_chars=len(text)))
I = pd.concat([I, pd.DataFrame(new)], ignore_index=True); I.to_parquet("data/text/index.parquet", index=False)
print("added", len(new), "| BoJ texts now", int((I.bank == "BoJ").sum()), "of", len(boj))
