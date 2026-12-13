"""Build the first item-store files (RESEARCH_RULES.md v6 §9.2) from owned, point-in-time-clean sources.
US first prints and nowcasts, the investing.com US calendar (consensus proxy + actual), and central-bank decision times.
Parser version 1. Each output is validated by engine.info.items.validate."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

from engine.info.items import save
from engine.pit import release_first_known

PV = "1"
MNQ = Path("../MNQ-Futures-trading")


def frame(**k):
    d = pd.DataFrame(k)
    d["parser_version"] = PV
    for c in ("scheduled_time", "collection_time"):
        if c not in d:
            d[c] = pd.NaT
    if "vintage" not in d:
        d["vintage"] = 0
    return d


def ny(dates, hm):
    return release_first_known(dates, hm, tz="America/New_York").values


out = {}

# 1. Payrolls: ALFRED first-print change (authoritative; the BLS-archive file had 2 date-mapping errors, Artifact Ledger)
a = pd.read_csv("reports/phase3_payroll_first_print_check.csv", parse_dates=["release"])
fk = ny(a.release, "08:30")
out["us_payrolls"] = frame(
    item_id="US.PAYEMS.chg." + a.ref.str[:7], src_id="SRC-1", source="US payrolls change", kind="first_print",
    region="US", currency="USD", period=a.ref.str[:7], value=a.alfred_change.astype(float), unit="thousands",
    first_known=fk, publication_time_quality="scheduled", scheduled_time=fk, raw_ref="ALFRED PAYEMS vintage on release day")

# 2. Jobless claims first prints (ALFRED)
c = pd.read_csv("data/prerelease/claims/claims_first_prints.csv", parse_dates=["vintage_date"])
c = c[c.vintage_date >= "2014-01-01"]
fk = ny(c.vintage_date, "08:30")
out["us_claims"] = frame(
    item_id="US.ICSA." + c.week_ending, src_id="SRC-2", source="US initial claims", kind="first_print",
    region="US", currency="USD", period=c.week_ending, value=c.first_print.astype(float), unit="persons",
    first_known=fk, publication_time_quality="scheduled", scheduled_time=fk, raw_ref="ALFRED ICSA first vintage")

# 3. Philadelphia Fed survey (only rows whose vintage matched the expected month; mismatches = schedule deviations)
p = pd.read_csv("data/prerelease/philly/philly_first_prints.csv", parse_dates=["release"])
p = p[p.month_match]
fk = ny(p.release, "08:30")
out["us_philly"] = frame(
    item_id="US.PHILLY." + p.period.str[:7], src_id="SRC-7", source="US Philly Fed diffusion", kind="first_print",
    region="US", currency="USD", period=p.period.str[:7], value=p.first_print.astype(float), unit="index",
    first_known=fk, publication_time_quality="scheduled", scheduled_time=fk, raw_ref="ALFRED GACDFSA066MSFRBPHI vintage")

# 4. GDPNow (archive dates; used from 16:15 ET of that date) and the BEA advance estimate at its release
g = pd.read_csv("data/prerelease/gdpnow/gdpnow_items.csv").reset_index(drop=True)
g["fk"] = pd.to_datetime(g.first_known, utc=True)
is_now = g.status == "nowcast"
out["us_gdpnow"] = frame(
    item_id="US.GDPNOW." + g.period + "." + g.status + "." + g.index.astype(str), src_id="SRC-5",
    source=np.where(is_now, "US GDPNow", "US GDP advance"), kind=np.where(is_now, "nowcast", "first_print"),
    region="US", currency="USD", period=g.period, value=g.value.astype(float), unit="% saar", first_known=g.fk,
    publication_time_quality=np.where(is_now, "date-only", "scheduled"), raw_ref="Atlanta Fed GDPNow archive")

# 5. Cleveland Fed CPI nowcasts (daily vintages; date-only, used from 16:15 ET of the stated day)
J = json.load(open(MNQ / "data/prerelease/cleveland_nowcast/nowcast_month_2026-10-02.json"))
rows = []
for ch in J:
    ty, tm = map(int, ch["chart"]["subcaption"].split("-"))
    cats = [x for x in ch["categories"][0]["category"] if not x.get("vline")]
    for s in ch["dataset"]:
        if s["seriesname"] not in ("CPI Inflation", "Core CPI Inflation"):
            continue
        for x, e in zip(cats, s["data"]):
            if e.get("value") in (None, ""):
                continue
            m, dd = map(int, x["label"].split("/"))
            y = ty + (1 if m < tm else 0)
            rows.append(dict(day=pd.Timestamp(y, m, dd), target=f"{ty}-{tm:02d}", series=s["seriesname"], value=float(e["value"])))
C = pd.DataFrame(rows).drop_duplicates(["day", "target", "series"]).reset_index(drop=True)
fk = ny(C.day, "16:15")
nm = pd.Series(np.where(C.series == "CPI Inflation", "US CPI m/m nowcast", "US core CPI m/m nowcast"))
out["us_cleveland_nowcast"] = frame(
    item_id="US.CLENOW." + nm.str.replace(" ", "_") + "." + C.target + "." + C.day.dt.strftime("%Y%m%d"),
    src_id="SRC-4", source=nm, kind="nowcast", region="US", currency="USD", period=C.target, value=C.value, unit="% m/m",
    first_known=fk, publication_time_quality="date-only", raw_ref="Cleveland Fed nowcast_month.json (2026-10-02 snapshot)")

# 6. investing.com US calendar. Times are a FIXED UTC+1 clock (verified 2026-11-14: claims show 14:30 in winter,
#    13:30 in US summer, 13:30 in the US-only DST weeks). 'actual' = first print as scraped (verified vs ALFRED:
#    claims 520/520, payrolls exact except the two BLS-file errors). 'forecast' = consensus as scraped; its formation
#    time is unknown, so first_known is set one minute before the release (quality 'consensus-as-scraped').
E = pd.read_csv(MNQ / "data/econ_calendar/Economic_calendar_US.csv")
E = E[E.importance.isin(["high", "medium"]) & E.time.str.match(r"^\d\d:\d\d$", na=False)].copy().reset_index(drop=True)
E["t"] = pd.to_datetime(E.date + " " + E.time, format="%d/%m/%Y %H:%M").dt.tz_localize("Etc/GMT-1").dt.tz_convert("UTC")


def num(s):
    if pd.isna(s):
        return np.nan
    s = str(s).replace(",", "").strip()
    mult = {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12, "%": 1}.get(s[-1:], 1)
    s = s[:-1] if s[-1:] in ("K", "M", "B", "T", "%") else s
    try:
        return float(s) * mult
    except ValueError:
        return np.nan


ev = E.event.str.replace(r"\s+\(\w{3}\)\s*$", "", regex=True).str.strip()
day = pd.to_datetime(E.date, format="%d/%m/%Y").dt.strftime("%Y-%m-%d")
base = dict(src_id="SRC-60", region="US", currency="USD", unit="as published", scheduled_time=E.t)
ref = "investing.com calendar id " + E.id.astype(str)
A1 = frame(item_id="US.CAL.act." + E.id.astype(str), source="CAL " + ev, kind="first_print", period=day,
           value=E.actual.map(num), first_known=E.t, publication_time_quality="exact", raw_ref=ref, **base)
F1 = frame(item_id="US.CAL.fcst." + E.id.astype(str), source="CAL " + ev, kind="consensus", period=day,
           value=E.forecast.map(num), first_known=E.t - pd.Timedelta(minutes=1), publication_time_quality="consensus-as-scraped",
           raw_ref=ref, **base)
# data-quality filters (audit 2026-11-18): drop unofficial investing.com indices, releases stamped at night in New York
# (a wrong timestamp, e.g. Personal Spending 2015-12-23 shown at 21:25 ET the evening before), and series-days with
# conflicting duplicates (e.g. two core PCE releases on 2019-04-29 after the shutdown: consensus-to-actual pairing ambiguous)
def clean(X):
    ny = X.scheduled_time.dt.tz_convert("America/New_York")
    keep = ~X.source.str.contains("Investing.com", regex=False) & ~((ny.dt.hour < 6) | (ny.dt.hour >= 21))
    dup = X.duplicated(["source", "period"], keep=False)
    print(f"  calendar clean-up: unofficial/night {int((~keep).sum())}, ambiguous duplicate days {int((dup & keep).sum())}")
    return X[keep & ~dup]
A1, F1 = clean(A1), clean(F1)
out["us_calendar_actual"] = A1[A1.value.notna()]
out["us_calendar_consensus"] = F1[F1.value.notna()]

# 7. Central-bank decision times (event items; value = 1)
f = pd.read_csv("data/events/fomc_meeting_dates.csv")
e = pd.read_csv("data/events/ecb_monetary_policy_decisions.csv")
d = pd.to_datetime(e.ecb_decision_date)
efk = pd.Series(np.where(d >= "2022-07-01", release_first_known(d, "14:15", tz="Europe/Berlin").values,
                         release_first_known(d, "13:45", tz="Europe/Berlin").values))
b = pd.read_csv("data/events/boj_policy_decisions.csv")
fk_f = ny(f.fomc_statement_date, "14:00")
out["cb_decisions"] = pd.concat([
    frame(item_id="CB.FOMC." + f.fomc_statement_date, src_id="SRC-10", source="FOMC decision", kind="decision", region="US",
          currency="USD", period=f.fomc_statement_date, value=1.0, unit="event", first_known=fk_f,
          publication_time_quality="scheduled", scheduled_time=fk_f, raw_ref="fomc_meeting_dates.csv"),
    frame(item_id="CB.ECB." + e.ecb_decision_date, src_id="SRC-26", source="ECB decision", kind="decision", region="EA",
          currency="EUR", period=e.ecb_decision_date, value=1.0, unit="event", first_known=efk,
          publication_time_quality="scheduled", raw_ref="ecb_monetary_policy_decisions.csv"),
    frame(item_id="CB.BOJ." + b.decision_date + "." + b.index.astype(str), src_id="SRC-34", source="BoJ decision", kind="decision",
          region="JP", currency="JPY", period=b.decision_date, value=1.0, unit="event",
          first_known=release_first_known(b.decision_date, "14:00", tz="Asia/Tokyo").values,
          publication_time_quality="conservative", raw_ref="boj_policy_decisions.csv (no fixed time; 14:00 JST conservative)"),
], ignore_index=True)

for k, v in out.items():
    v = v.drop_duplicates("item_id").copy()
    for col in ("first_known", "scheduled_time", "collection_time"):
        v[col] = pd.to_datetime(v[col], utc=True)
    save(v, k)
    print(f"{k:24s} {len(v):6d} items  {v.first_known.min():%Y-%m-%d} -> {v.first_known.max():%Y-%m-%d}")
