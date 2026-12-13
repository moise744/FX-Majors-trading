"""Reconstruction of the high-importance US release schedule from official sources, for years where the owned
investing.com calendar is absent (2025). Validated against the owned calendar on 2024 before any use
(reports/PREREG_FXI_7_V2_FED_SPEECHES.md).

Sources:
- ALFRED release dates (official release days) for BLS/BEA/Census/ADP/Philly Fed releases, with the standard New York times;
- jobless claims first prints (owned item store);
- Treasury coupon auctions (owned TreasuryDirect file; 10-year and 30-year, closing time as published);
- FOMC decision dates (owned); FOMC minutes = 3 weeks after the decision day, 14:00;
- Fed Chair speeches and testimony (Fed's official JSON indexes; index time);
- fixed rules: ISM manufacturing first business day 10:00; ISM services third business day 10:00; Chicago PMI last
  business day 9:45; Conference Board confidence last Tuesday 10:00; EIA crude inventories Wednesday 10:30
  (Thursday 11:00 in a week with a Monday holiday).
Not reproducible, disclosed: existing home sales (NAR data not in ALFRED), presidential speeches, elections.
"""
from __future__ import annotations

import io
import json

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

NY = "America/New_York"
ALFRED = {10: ("CPI", "08:30"), 46: ("PPI", "08:30"), 50: ("Employment Situation", "08:30"), 53: ("GDP", "08:30"),
          54: ("Personal Income and Outlays", "08:30"), 9: ("Retail Sales", "08:30"), 95: ("Factory orders M3", "10:00"),
          97: ("New Home Sales", "10:00"), 192: ("JOLTS", "10:00"), 194: ("ADP", "08:15"), 351: ("Philly Fed", "08:30")}


def _good_friday(year):
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return pd.Timestamp(year, month, day) - pd.Timedelta(days=2)


def _bdays(year):
    hol = USFederalHolidayCalendar().holidays(f"{year - 1}-12-01", f"{year + 1}-01-31")
    hol = hol.append(pd.DatetimeIndex([_good_friday(year)]))   # market holiday, not a federal one
    return pd.bdate_range(f"{year}-01-01", f"{year}-12-31", freq="C", holidays=hol), hol


def at(days, hm):
    days = pd.DatetimeIndex(pd.to_datetime(days)).normalize()
    return pd.DatetimeIndex([pd.Timestamp(f"{d:%Y-%m-%d} {hm}").tz_localize(NY) for d in days]).tz_convert("UTC")


def rule_events(year):
    bd, hol = _bdays(year)
    s = pd.Series(bd, index=bd)
    m = s.groupby(s.index.to_period("M"))
    out = {"ISM Manufacturing": at(m.nth(0).values, "10:00"), "ISM Services": at(m.nth(2).values, "10:00"),
           "Chicago PMI": at(m.nth(-1).values, "09:45")}
    tue = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="W-TUE")
    out["CB Consumer Confidence"] = at(pd.Series(tue).groupby(pd.Series(tue).dt.to_period("M")).max().values, "10:00")
    wed = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="W-WED")
    eia = []
    for w in wed:
        mon, tue_, wed_ = w - pd.Timedelta(days=2), w - pd.Timedelta(days=1), w
        if wed_ in hol:
            eia.append(at([w + pd.Timedelta(days=1)], "11:00")[0])
        elif mon in hol or tue_ in hol:
            eia.append(at([w + pd.Timedelta(days=1)], "11:00")[0])
        else:
            eia.append(at([w], "10:30")[0])
    out["Crude Oil Inventories"] = pd.DatetimeIndex(eia)
    return out


def alfred_events(xlsx_bytes: dict, year):
    out = {}
    for rid, (name, hm) in ALFRED.items():
        d = pd.read_excel(io.BytesIO(xlsx_bytes[rid]), sheet_name="Release Dates", header=None)[0]
        d = pd.to_datetime(d, errors="coerce").dropna()
        out[name] = at(d[d.dt.year == year], hm)
    return out


def owned_events(year, claims_fk, auctions, fomc_fk, fed_speech_index, testimony_json):
    out = {"Initial Jobless Claims": pd.DatetimeIndex(claims_fk[claims_fk.dt.tz_convert(NY).dt.year == year])}
    a = auctions.copy()
    a["d"] = pd.to_datetime(a.auctionDate)
    a = a[(a.d.dt.year == year) & a.securityTerm.isin(["10-Year", "9-Year 10-Month", "9-Year 11-Month", "30-Year", "29-Year 10-Month", "29-Year 11-Month"]) & (a.tips == "No")]
    out["10y/30y auctions"] = pd.DatetimeIndex([pd.Timestamp(f"{d:%Y-%m-%d} {t}").tz_localize(NY).tz_convert("UTC") for d, t in zip(a.d, a.closingTimeCompetitive.fillna("01:00 PM"))])
    f = fomc_fk[fomc_fk.dt.tz_convert(NY).dt.year.isin([year, year - 1])]
    out["FOMC decision"] = pd.DatetimeIndex(f[f.dt.tz_convert(NY).dt.year == year])
    out["FOMC press conference"] = out["FOMC decision"] + pd.Timedelta(minutes=30)
    mins = pd.DatetimeIndex(f.dt.tz_convert(NY).dt.normalize() + pd.Timedelta(weeks=3))
    out["FOMC Minutes"] = at([d for d in mins if d.year == year], "14:00")
    S = fed_speech_index
    S = S[S.s.str.match(r"^Chair") & (S.t.dt.year == year)]
    out["Fed Chair speaks"] = pd.DatetimeIndex([t.tz_localize(NY).tz_convert("UTC") for t in S.t])
    T = pd.DataFrame([x for x in testimony_json if "d" in x])
    T["t"] = pd.to_datetime(T.d, format="mixed")
    T = T[T.s.str.match(r"^Chair") & (T.t.dt.year == year)]
    day1 = pd.DatetimeIndex([t.tz_localize(NY) for t in T.t])
    day2 = day1 + pd.offsets.BDay(1)   # the other chamber, next business day (the index lists identical remarks once)
    out["Fed Chair testifies"] = day1.append(day2).tz_convert("UTC")
    return out
