"""Currency index: a currency's mean log value against the other 7 majors (FXI-10/11/12).
index_C = v_C - (1/7) * sum over the other 7 currencies of v_X, v = log value in USD (USD = 0)."""
import pandas as pd

PAIR_OF = {"EUR": ("EURUSD", 1), "GBP": ("GBPUSD", 1), "AUD": ("AUDUSD", 1), "NZD": ("NZDUSD", 1),
           "JPY": ("USDJPY", -1), "CHF": ("USDCHF", -1), "CAD": ("USDCAD", -1)}


def ccy_index(lm: pd.DataFrame, c: str) -> pd.Series:
    v = {k: s * lm[p] for k, (p, s) in PAIR_OF.items()}
    v["USD"] = 0.0 * lm["EURUSD"]
    return v[c] - sum(v[k] for k in v if k != c) / 7.0
