# PRE-REGISTRATION FXF-4: accumulated US early-information state -> USD over the next 1-5 days (Phase 2/3, discovery)

Written 2026-10-07 BEFORE joining the state to FX prices. Framework: RESEARCH_RULES.md v4.2 (§9 currency state, §12 baselines).
- **Motivation:** FXF-3 showed single releases are priced within about a minute. This test asks whether the **accumulated** picture across many early releases leads the dollar over the following days (slow absorption), as the framework hypothesises.
- **Prior (disclosed):** the earlier USD reconstruction was MARGINAL (2023-24-concentrated), and the monthly macro states were null, so the prior is low.

## State construction (fixed now, no fitting)
Four PIT components, each turned into a standardised surprise **at its first-known time**, signed so that **+ = stronger US economy**:

| Component | Source (PIT) | First-known | Surprise | Sign |
|---|---|---|---|---|
| Initial jobless claims | ALFRED first prints | Release date 08:30 ET | z of ln(print / mean of prior 4 prints), sd over prior 52 | - (more claims = weaker) |
| Nonfarm payrolls | BLS archive first prints | Release date 08:30 ET | (print - mean of prior 3 prints) / sd of that over prior 24 | + |
| Philadelphia Fed survey | ALFRED vintage on the release day (3rd Thursday) | 08:30 ET | (print - prior print) / sd over prior 24 | + |
| Atlanta Fed GDPNow | Archive updates | Date 16:15 ET (conservative) | Revision vs the previous update for the same quarter / sd over prior 52 updates | + |

- **State S(t)** at 17:15 ET on each business day t: for each component, the sum of its surprises first-known in the prior 20 business days (up to t). S = the mean of the four component sums, then z-scored against S over the prior 250 days (causal).
- **No weights are estimated.** The Cleveland Fed inflation nowcast is excluded from this first build (its file format is not yet parsed; disclosed).

## Outcomes (USD index = mean signed return of the 7 USD pairs)
- **U1:** 17:15 ET day t -> 16:00 ET day t+1. This crosses no rollover (entry after the 17:00 window).
- **U5:** 17:15 ET day t -> 16:00 ET day t+5 business days (descriptive; crosses weekends and rollovers).

## Tests (family of 3; Holm)
- **F4a:** OLS of U1 on S, Newey-West (5 lags); coefficient > 0.
- **F4b:** OLS of U5 on S, Newey-West (10 lags); coefficient > 0.
- **Baseline control (required):** both regressions are repeated **with the prior 20-day USD index return** (momentum). The S coefficient must keep its sign and significance.
- **F4c trade:**
  - S > +1: sell EURUSD (USD up); S < -1: buy;
  - enter 17:15 ET, exit 16:00 ET the next day, at bid/ask;
  - cost: measured spread with a 1.0-pip floor; no swap (no rollover crossed);
  - skip Friday entries (default flat over the weekend);
  - pass condition: net pips > 0.

## Pass bar
- The predicted (positive) sign in both halves (2020-21, 2022-23).
- Holm p < .05 for F4a or F4b, surviving the momentum control.
- F4c net > 0 in both halves.
- Otherwise NULL, or MARGINAL if same-signed and not significant.

**Discovery period:** 2020-01 to 2023-12 only.
