"""Canada first prints from the stored *The Daily* pages (SRC-52) -> item store (RESEARCH_RULES.md v6 phase 3).
LFS: unemployment rate (employment change parsed but NOT stored, see below); CPI: all-items year-over-year % change.
Release time 08:30 Toronto. Pages whose headline cannot be parsed are listed, never guessed.
Hand-checked boundary cases (asserted below): Dec 2014 LFS (released 2015-01-09) unemployment 6.6%; Apr 2020 13.0%;
Oct 2023 CPI (released 2023-11-21) +3.1% y/y."""
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

from engine.info.items import save
from engine.info.rawstore import read
from engine.pit import release_first_known

man = [json.loads(l) for l in open("data/archive/manifest.jsonl", encoding="utf-8")]
pages = {e["name"]: e["path"] for e in man if re.match(r"statcan_(lfs|cpi)_\d{4}-", e["name"]) and e.get("path")}
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"


def text(path):
    t = read(path).decode("utf-8", "replace")
    m = re.search(r"<main", t)
    t = t[m.start():] if m else t
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("−", "-").replace("\xa0", " ")
    return re.sub(r"\s+", " ", t)


def num(s):
    return float(re.sub(r"[\s,]", "", s))


def parse_lfs(t):
    month = re.search(rf"Labour Force Survey, ({MONTHS}) (\d{{4}})", t)
    emp = None
    verbs = r"(?:rose|increased|grew|fell|declined|decreased|dropped|edged (?:up|down)|was (?:little|virtually|essentially) (?:changed|unchanged)|held steady)"
    for m in re.finditer(rf"[Ee]mployment (?:in \w+ )?({verbs}[^.]{{0,160}})", t):
        seg = m.group(1)
        paren = re.search(r"\(\s*([+-]\s*\d[\d\s,]*)\s*[;)%]", seg)
        by = re.search(r"by (\d[\d,]*\d)", seg)
        if paren or by:
            v = num((paren or by).group(1))
            if not paren and re.match(r"(fell|declined|decreased|dropped|edged down)", seg):
                v = -v
            if abs(v) >= 100:           # a count of persons, not a percentage
                emp = v
                break
    u = re.search(r"[Uu]nemployment rate — Canada (\d{1,2}\.\d)\s?%", t) or re.search(r"unemployment rate[^%]{0,160}?(\d{1,2}\.\d)\s?%", t)
    return emp, (float(u.group(1)) if u else None), month


def parse_cpi(t):
    mo = re.search(rf"Consumer Price Index,? ({MONTHS}) (\d{{4}})", t)
    w = re.search(rf"Consumer Price Index ({MONTHS}) (\d{{4}}) (-?\d+\.\d)% \(12-month change\)", t)
    if w:
        return float(w.group(3)), w
    m = re.search(r"(rose|increased|was up|fell|declined|decreased|was down)\s+(?:by\s+)?(\d+\.\d)\s?%\s*(?:on a\s+)?year[- ]over[- ]year", t)
    if not m:
        return None, mo
    v = float(m.group(2)) * (-1 if m.group(1) in ("fell", "declined", "decreased", "was down") else 1)
    return v, mo


rows, bad = [], []
for name, path in sorted(pages.items()):
    kind, day = name.split("_")[1], name.split("_")[2][:10]
    t = text(path)
    if kind == "lfs":
        emp, ur, mo = parse_lfs(t)
        if emp is None or ur is None or mo is None:
            bad.append((name, emp, ur)); continue
        per = pd.Timestamp(f"{mo.group(1)} 1 {mo.group(2)}").strftime("%Y-%m")
        rows += [("CA LFS employment change", per, emp, "persons", day, name), ("CA unemployment rate", per, ur, "%", day, name)]
    else:
        v, mo = parse_cpi(t)
        if v is None or mo is None:
            bad.append((name, v, None)); continue
        per = pd.Timestamp(f"{mo.group(1)} 1 {mo.group(2)}").strftime("%Y-%m")
        rows.append(("CA CPI y/y", per, v, "% y/y", day, name))
X = pd.DataFrame(rows, columns=["source", "period", "value", "unit", "day", "raw"]).drop_duplicates(["source", "period"])
fk = release_first_known(X.day, "08:30", tz="America/Toronto")
items = pd.DataFrame(dict(item_id="CA.STATCAN." + X.source.str.replace(" ", "_") + "." + X.period, src_id="SRC-52", source=X.source,
                          kind="first_print", region="CA", currency="CAD", period=X.period, value=X.value, unit=X.unit,
                          first_known=fk.values, publication_time_quality="scheduled", scheduled_time=fk.values, collection_time=pd.NaT,
                          vintage=0, raw_ref=X.raw, parser_version="1"))
for c in ("first_known", "scheduled_time", "collection_time"):
    items[c] = pd.to_datetime(items[c], utc=True)


def val(src, per):
    v = items[(items.source == src) & (items.period == per)].value
    return None if v.empty else float(v.iloc[0])


# Employment CHANGE is NOT stored: spot checks failed (Apr 2020 parsed +1,285,000 vs true -1,993,800; Dec 2023 +25,000 vs
# true +100). The wording varies too much for a reliable regex. Recorded as DATA-LIMITED until a better route exists.
items = items[items.source != "CA LFS employment change"]
assert val("CA unemployment rate", "2014-12") == 6.6
assert val("CA unemployment rate", "2020-04") == 13.0
assert val("CA CPI y/y", "2022-06") == 8.1
assert val("CA CPI y/y", "2023-10") == 3.1, val("CA CPI y/y", "2023-10")
save(items, "ca_statcan_first_prints")
print(items.groupby("source").agg(n=("value", "size"), first=("period", "min"), last=("period", "max")).to_string())
print("unparsed pages:", len(bad), bad[:10])
