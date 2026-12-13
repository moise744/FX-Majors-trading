"""Build point-in-time vintages of the Indeed Job Postings Index from the git history of hiring-lab/job_postings_tracker.
Each first-parent commit on the default branch = what was public at its committer time. Keeps the last 500 days of each vintage."""
import io, subprocess, sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]; REPO = ROOT / "data/indeed/repo"
git = lambda *a: subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, encoding="utf-8").stdout
log = [l.split(" ", 1) for l in git("log", "--first-parent", "--reverse", "--format=%H %cI").splitlines()]
CC = ["US", "CA", "AU", "GB", "DE", "EA"]; out, miss = [], {c: 0 for c in CC}
for h, ts in log:
    for c in CC:
        txt = ""
        for p in (f"{c}/aggregate_job_postings_{c}.csv", f"aggregate_job_postings_{c}.csv"):
            txt = git("show", f"{h}:{p}")
            if txt: break
        if not txt: miss[c] += 1; continue
        d = pd.read_csv(io.StringIO(txt))
        if "variable" in d.columns: d = d[d.variable.str.lower().str.startswith("total")]
        # all three column generations are seasonally adjusted % change since 2020-02-01 (README at each stage); level = 100 + pct
        if "indeed_job_postings_index_SA" in d.columns: col, add = "indeed_job_postings_index_SA", 0
        elif "seasonally_adjusted_pct_chng_feb_1" in d.columns: col, add = "seasonally_adjusted_pct_chng_feb_1", 100
        elif "pct_chng_feb_1" in d.columns: col, add = "pct_chng_feb_1", 100
        else: miss[c] += 1; continue
        d = d[["date", col]].rename(columns={col: "v"}); d["v"] = pd.to_numeric(d.v, errors="coerce") + add; d["date"] = pd.to_datetime(d.date); d["col"] = col
        d = d[d.date >= d.date.max() - pd.Timedelta(days=500)]
        d["cc"], d["commit"], d["known"] = c, h[:10], pd.Timestamp(ts).tz_convert("UTC"); out.append(d)
V = pd.concat(out); V.to_parquet(ROOT / "data/indeed/vintages.parquet")
print("first-parent commits", len(log), "| vintage rows", len(V), "| commits without a file per country", miss)
s = V.groupby(["cc", "commit"]).agg(known=("known", "first"), last=("date", "max")).reset_index()
s["lag_days"] = (s.known.dt.tz_localize(None) - s["last"]).dt.days
print(s.groupby("cc").agg(vintages=("commit", "size"), first=("known", "min"), last=("known", "max"), lag_median=("lag_days", "median"), lag_max=("lag_days", "max")).to_string())
