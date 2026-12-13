"""Gotobi days (Japanese settlement days): the 5th, 10th, 15th, 20th, 25th and the last day of each month. If the date is a
Saturday, Sunday or Japanese public holiday, settlement moves to the PREVIOUS Tokyo business day. Japanese holidays from the
`holidays` package (validated 2026-11-21 on 8 known cases incl. the 2019 enthronement days and the 2020/2021 Olympic shifts)."""
import holidays
import pandas as pd


def tokyo_business(d, jp):
    return d.dayofweek < 5 and d.date() not in jp


def gotobi_days(start, end):
    jp = holidays.Japan(years=range(pd.Timestamp(start).year - 1, pd.Timestamp(end).year + 2))
    out = set()
    for m in pd.period_range(start, end, freq="M"):
        last = m.to_timestamp(how="end").normalize()
        for day in [5, 10, 15, 20, 25, last.day]:
            d = pd.Timestamp(m.year, m.month, day)
            while not tokyo_business(d, jp):
                d -= pd.Timedelta(days=1)
            out.add(d)
    s, e = pd.Timestamp(start), pd.Timestamp(end)
    return sorted(x for x in out if s <= x <= e), jp
