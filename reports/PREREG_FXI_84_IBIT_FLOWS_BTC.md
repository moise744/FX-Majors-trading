# PRE-REGISTRATION FXI-84 (cross-asset, R26 channel): do BlackRock IBIT creations predict bitcoin over the next 5 days? (discovery 2024-2025; held-out 2026) (2026-11-22)

Written before any IBIT-flow × BTC statistic has been computed.

**Data:**
- iShares IBIT "Data Download" (SpreadsheetML), sheet "Historical": daily NAV and **shares outstanding** (SO), 2024-01-05 → 2026-11-20 (725 rows). Personal use; not redistributed.
- BTC: Binance BTCUSDT hourly 2019-2025 (`../MNQ-Futures-trading/data/btc_binance/btcusdt_1h_2019_2025.csv`).
- **2026 is held out** (no BTC 2026 data owned; it would be downloaded only for a one-shot held-out test after a discovery pass).

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | IBIT creations require bitcoin purchases (cash creations: the trust buys BTC). Persistent investor flows and delayed sourcing could keep buying pressure on for days (the GLD channel, R26) |
| Counterparty | Authorized participants and the trust's execution agents buying BTC |
| Prediction a noise pattern would not make | Creations (scaled) predict positive BTC returns over the next 5 days **beyond BTC's own past 5-day return** (flows chase price, so the control is essential) |

## Definitions (frozen)

- **Flow:** f_T = (SO_T / SO_(T−1) − 1), the % change; z_T = f_T / the sd of f over the prior 60 rows (min 40).
- **Known from:** 16:00 ET on T+1 (conservative: shares outstanding are reported after the close and may lag one day).
- **Outcome:** the BTC log return 16:00 ET T+1 → 16:00 ET T+6 trading days (hourly closes).
- **Controls:** the BTC return over the prior 5 trading days (T−4 → T+1 at 16:00) and the return T → T+1.

## Test (discovery 2024-02 → 2025-12)

- **Primary:** the z coefficient > 0, HAC (10 lags), one-sided p < .05.
- **Also required:** positive in at least 3 of 4 half-years.

**Held-out (only if a pass):** 2026 one-shot (BTC 2026 downloaded then): coefficient > 0, p < .10.

**Reported:**
- the trade (long BTC 5 days when z > 1.5; cost 10 bp round trip + funding/financing ignored for spot, disclosed);
- the raw flow → past-return correlation (flows chase price?).

## Caveats (stated now)

- A short sample (about 470 days).
- BTC trading in Rwanda is subject to BNR restrictions (an owner decision before any use).

## No rescue

Frozen.
