# PRE-REGISTRATION FXI-2: the FXI-1 rule on the full S2 catalogue (2026-11-15)

Written after FXI-1 (NULL / UNDERPOWERED, n = 108) and **before** any FXI-2 number is computed.

**Why:** FXI-1 had low power. FXI-2 applies the **identical frozen rule** to every meaningful S2 swing with at least one matched control in `research/movements/catalogue.parquet` (2015-2020).

**Not a rescue:** nothing in the rule changes. The reused definitions are the series list, the signs, z against the previous 24 releases, \|z\| ≥ 1, the windows, measures A/B/C/S and tests T1-T4 (`engine/info/surprise.py` holds the same code as FXI-1).

**Primary result:** movements **not** in the FXI-1 sample, i.e. not inspected by this rule.

**Secondary:** all movements.

**Counterparty block:** as in FXI-1.

**Pass:** for any of T1-T4, Holm-adjusted p < .05 on the primary set **and** the same sign in at least 4 of 6 years.

**Classification:** a pass is EXPLORATORY discovery evidence, to be tested forward (§18.3). A fail closes the scheduled-US-surprise explanation of big intraday swings for this information layer (NULL), with non-US consensus and unscheduled news as the revival routes.
