"""Catalogue + stratified dossier sample (prereg v1 §5 as amended by v2_S2S3): 4 meaningful movements per
pair x scale x year at random (seed 20261115), strata with fewer taken whole; their controls attached.
The draw is from ALL meaningful movements (not only those with controls) so the sample is not biased toward calm
periods; control coverage is reported per stratum."""
import numpy as np, pandas as pd
from pathlib import Path
OUT = Path("research/movements")
M = pd.read_parquet(OUT / "meaningful_v2.parquet"); C = pd.read_parquet(OUT / "controls_v2.parquet")
M["year"] = M.start.dt.year
M["n_controls"] = M.mv_id.map(C.groupby("mv_id").size()).fillna(0).astype(int)
M.to_parquet(OUT / "catalogue.parquet", index=False)
rng = np.random.default_rng(20261115); pick = []
for key, g in M.sort_values("mv_id").groupby(["pair", "scale", "year"]):
    pick.append(g if len(g) <= 4 else g.iloc[np.sort(rng.choice(len(g), 4, replace=False))])
S = pd.concat(pick, ignore_index=True)
S.to_parquet(OUT / "sample_movements.parquet", index=False)
SC = C[C.mv_id.isin(S.mv_id)]; SC.to_parquet(OUT / "sample_controls.parquet", index=False)
print("catalogue", len(M), "| sample movements", len(S), S.groupby("scale").size().to_dict(), "| sample controls", len(SC))
print("sample control coverage (movements with 3 / 1-2 / 0 controls):", S.n_controls.clip(upper=3).map({3: "3", 2: "1-2", 1: "1-2", 0: "0"}).value_counts().to_dict())
print(S.groupby(["scale", "year"]).size().unstack().to_string())
