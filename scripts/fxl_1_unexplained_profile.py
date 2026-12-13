"""FXL-1 (programme L, descriptive only; no test, no pass/fail): profile of big S2 swings with no scheduled trigger
(FXI-2: A = B = C = 0) versus swings with a trigger. Discovery 2015-2020. Uses catalogue fields only (no new prices)."""
import pandas as pd
M = pd.read_parquet("research/movements/catalogue.parquet"); M = M[M.scale == "S2"].copy()
codes = pd.read_csv("reports/fxi_2_case_codes.csv")
codes = codes[codes.kind == "movement"].rename(columns={"Unnamed: 0": "mv"}).set_index("mv")   # movement ids are in the first column
assert codes.index.str.startswith("MV-").all() and len(codes) == len(M)
M = M.join(codes[["A", "B", "C"]], on="mv_id")
M["group"] = (M[["A", "B", "C"]].sum(axis=1) == 0).map({True: "no scheduled trigger", False: "scheduled trigger"})
ny = M.start.dt.tz_convert("America/New_York"); h = ny.dt.hour
M["session"] = pd.cut(h, [-1, 2, 7, 11, 16, 23], labels=["Asia late (00-02 NY)", "London open/Europe (03-07)", "NY morning (08-11)", "NY afternoon (12-16)", "Asia (17-23 NY)"])
M["dur_h"] = (M.end - M.start).dt.total_seconds() / 3600
M["size_theta"] = M.move_log.abs() / M.theta_log
M["jumpy"] = M.largest_step_share >= 0.25          # one minute made at least a quarter of the move
M["retrace_share"] = M.max_retrace_log / M.move_log.abs()
print("S2 big swings:", M.group.value_counts().to_dict(), "\n")
print("Share of each group by session (NY clock):")
print((pd.crosstab(M.session, M.group, normalize="columns") * 100).round(1).to_string(), "\n")
print("Weekday:"); print((pd.crosstab(ny.dt.day_name(), M.group, normalize="columns") * 100).round(1).to_string(), "\n")
g = M.groupby("group")
print(pd.DataFrame({"median duration h": g.dur_h.median().round(1), "median size (x theta)": g.size_theta.median().round(2),
                    "share jump-like": (g.jumpy.mean() * 100).round(1), "median internal retrace": g.retrace_share.median().round(2)}).to_string())
print("\nBy pair, share with no scheduled trigger:"); print((M.groupby("pair").group.apply(lambda s: (s == "no scheduled trigger").mean()) * 100).round(1).to_string())
print("\nBy year:"); print((M.groupby(M.start.dt.year).group.apply(lambda s: (s == "no scheduled trigger").mean()) * 100).round(1).to_string())
