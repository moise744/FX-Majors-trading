"""US release surprises vs consensus, frozen in reports/PREREG_FXI_1_RULE_CODING.md (shared by FXI-1 and FXI-2)."""
import pandas as pd

CORE = {"Nonfarm Payrolls": 1, "Private Nonfarm Payrolls": 1, "ADP Nonfarm Employment Change": 1, "Unemployment Rate": -1,
        "Average Hourly Earnings (MoM)": 1, "Initial Jobless Claims": -1, "Continuing Jobless Claims": -1, "CPI (MoM)": 1,
        "Core CPI (MoM)": 1, "Core CPI (YoY)": 1, "PPI (MoM)": 1, "Core PPI (MoM)": 1, "Core PCE Price Index (MoM)": 1,
        "Retail Sales (MoM)": 1, "Core Retail Sales (MoM)": 1, "ISM Manufacturing PMI": 1, "ISM Non-Manufacturing PMI": 1,
        "Philadelphia Fed Manufacturing Index": 1, "NY Empire State Manufacturing Index": 1, "Durable Goods Orders (MoM)": 1,
        "Core Durable Goods Orders (MoM)": 1, "Michigan Consumer Sentiment": 1, "CB Consumer Confidence": 1}
USD_BASE = {"USDJPY", "USDCHF", "USDCAD"}          # USD-positive -> pair up; otherwise pair down


def surprises(act: pd.DataFrame, fc: pd.DataFrame) -> pd.DataFrame:
    a = act.assign(key=act.item_id.str.replace("US.CAL.act.", "", regex=False))
    f = fc.assign(key=fc.item_id.str.replace("US.CAL.fcst.", "", regex=False))[["key", "value"]].rename(columns={"value": "cons"})
    x = a.merge(f, on="key")
    x["series"] = x.source.str.replace("CAL ", "", regex=False)
    x = x[x.series.isin(CORE)].sort_values("first_known")
    x["err"] = x.value - x.cons
    x["sd"] = x.groupby("series").err.transform(lambda s: s.rolling(24, min_periods=12).std().shift(1))
    x["z"] = x.err / x.sd
    x["usd_z"] = x.z * x.series.map(CORE)
    return x.dropna(subset=["z"])


