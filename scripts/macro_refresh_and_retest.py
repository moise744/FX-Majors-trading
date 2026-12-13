"""Refresh all macro data sources and re-run the FROZEN tests (append-only out-of-sample monitoring).
Run periodically:  python scripts/macro_refresh_and_retest.py
Only the fresh window (oos = 2025-07 onward) is new information; nothing is re-tuned. Compare the printed oos rows with the
logged results in reports/macro_fundamental/*.md and the ledger. Failures of individual fetches are printed and skipped."""
import subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = ['macro_fetch_bis_direct.py', 'macro_fetch_ecb_fx.py', 'macro_fetch_2y_yields.py',
         'macro_test_policy_state.py', 'macro_test_carry_risk_regime.py', 'macro_test_reer_valuation.py',
         'macro_test_2y_expectation_state.py', 'macro_test_2y_level_dose_response.py', 'macro_test_classic_factors_eras.py']
for s in STEPS:
    print('=' * 20, s, flush=True)
    r = subprocess.run([sys.executable, '-u', os.path.join(HERE, s)], capture_output=True, text=True, timeout=1800)
    out = (r.stdout or '')[-2500:]
    print(out if r.returncode == 0 else 'FAILED (%d): %s' % (r.returncode, (r.stderr or '')[-400:]), flush=True)
