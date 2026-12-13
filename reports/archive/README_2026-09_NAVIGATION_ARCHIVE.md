# FX-Majors-trading - navigation index (2026-09-26)

Governing spec: `RESEARCH_RULES.md` (v4.0, 2026-10-07: FX fundamental-to-technical framework, rewritten from scratch). Earlier specs archived verbatim: v3.5 at `reports/archive/RULES_v3_5_MACRO_FIRST_FINAL_BEFORE_V4_REBUILD_ARCHIVE.md`, v1.20 at `reports/archive/RULES_v1_20_QUANT_PRIMARY_ARCHIVE.md`. New-program ledgers: `reports/ledgers/`; owner notes: `reports/RESEARCH_NOTES_FOR_OWNER.md`.

## Start here
1. `reports/macro_fundamental/FX_MACRO_PROGRAM_FINAL_REPORT.md` - the consolidated result of the macro/fundamental program (32 screens) and what would change it.
2. `reports/macro_fundamental/FX_MACRO_MODEL_MAP.md` and `FX_FUNDAMENTAL_STATE_SPEC.md` - theory map (17 models) and the 8 x 14 state design.
3. `reports/RESEARCH_LEDGER.md` - append-only ledger of every hypothesis (FX_H1-H53 quant track, MACRO-1..32 macro track).

## Folders
| Path | Contents |
|---|---|
| `reports/macro_fundamental/` | Macro program results (`MACRO*_*.md`, CSVs), synthesis, final report, model map, state spec |
| `reports/macro_program/` | Older evidence-ledger/daily-workflow scaffolding from the 2026-09 macro information program (v1.x) |
| `reports/historical_reconstruction/` | USD 2015-2024 day-by-day state reconstructions and their tests |
| `reports/phase_a_baseline/` | Quant-track Phase A baselines |
| `reports/*_PREREGISTRATION.md` | Pre-registrations of the FX_H / Phase B / historical-reconstruction tests (scripts write to these paths; not moved) |
| `reports/archive/` | Archived specs (v1.20) |
| `data/macro_fundamental/` | Primary-source data: BIS policy rates and REER, ECB fixings, daily 2y yields, OECD monthly, `wide/` (25-currency universe) |
| `data/econ_calendar/` | US CPI/NFP release dates |
| `downloader/` | Dukascopy 1-minute downloader (EUR/USD, GBP/USD, USD/JPY on disk 2015-2025) |
| `engine/` | `corpus.py` (1-min loader), `features/` (sessions, significance), `carry_portfolio.py` (G10 carry decision engine) |
| `scripts/` | `fx_*` (quant track FX_H screens), `macro_*` (macro program), `phase_b_*`, `historical_reconstruction_*`, `carry_current_signal.py` |
| `tests/` | `test_carry_portfolio.py`; downloader tests via `downloader/conftest.py` shim |

## Common commands
- Refresh data and re-run the frozen macro tests: `python scripts/macro_refresh_and_retest.py`
- Current G10 carry target portfolio: `python scripts/carry_current_signal.py` (after `python scripts/macro_fetch_wide_bis.py`)
- Tests: `python -m pytest -q` (26 passed, 1 skipped)

## Related scripts stored in the sibling MNQ repo (`../MNQ-Futures-trading/scripts/`)
`fx_daily_port_family.py`, `fx_range_exhaustion.py`, `fx_weekly_family.py` (MNQ mechanisms ported to FX, v22.451-452, all null), and `portfolio_five_with_fx_sleeve.py` (cross-asset portfolio check). Left in place because they read caches by relative path.

## Data caveats
FRED timed out throughout the 2026-09 sessions; BIS (stats.bis.org SDMX), ECB, DBnomics (OECD, RBA), BoC, BoE, US Treasury, MoF Japan and SNB were used instead. RBA/RBNZ websites, Yahoo (rate-limited) and Stooq are blocked from this environment. OECD monthly series end 2024-01.
