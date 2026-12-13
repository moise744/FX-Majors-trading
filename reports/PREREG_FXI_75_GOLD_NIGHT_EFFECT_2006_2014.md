# PRE-REGISTRATION FXI-75: independent-era check of the gold "night effect" (Asia + Europe hours up, New York hours down) on 2006-2014 (2026-11-22)

**Origin:** FXI-46 (2015-2020): ASIA +6.3%/yr, EUROPE +5.6%/yr, NY −3.9%/yr; ASIA − NY Holm .08, 5/6 years. A marginal timing fact, untradable daily. 2006-2014 has never been used for it. Fixed before any 2006-2014 session value is computed. Gold is validated 2003-2014 (6.120).

## Rules (frozen; the FXI-46 construction)

- **Sessions per FX day:**
  - ASIA 18:00 → 03:00 NY;
  - EUROPE 03:00 → 08:20;
  - NY 08:20 → 17:00.
- The last valid mid within 15 minutes.
- **T:** mean(ASIA + EUROPE − NY) > 0, one-sided Newey-West (5 lags) on the daily difference.

**Pass:**
- p < .05;
- positive in at least 6 of 9 years.

**Reported:**
- each session in %/yr;
- the "buy at the New York close vs buy at the New York morning" difference for a long-term buyer (descriptive).

## No rescue

The sessions are frozen.
