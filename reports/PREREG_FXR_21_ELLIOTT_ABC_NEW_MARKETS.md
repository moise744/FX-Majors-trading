# PRE-REGISTRATION FXR-21: the 4h Elliott ABC-resumption lead on six markets it has never touched (+ MAE/MFE-derived exits)

Written 2026-12-10 after FXR-20 (row 6.191: 4h cells averaged +0.145 R on ~50 trades each, not significant) and before any FXR-21 number. Detector and simulator imported unchanged from `scripts/fxr_20_elliott_abc.py`.

## Primary test (one)
4h bars, entry V1 (next bar after the valid ABC is first detected), with-trend filter M1 (daily trend agrees), exit S1 (stop beyond C, 2R target, 50 bars), lengths 4/8/16 pooled, instruments pooled:
- **GBPUSD, AUDUSD, USDCAD, USDCHF, NZDUSD 2015-2020** (owned from 2015 only) and **XAGUSD 2006-2014** (validated).
Pass: pooled mean R > 0, one-sided p < .05, and mean R > 0 in at least 4 of the 6 markets.

## Secondary (the adopted MAE/MFE method)
Exit S3: measured on FXR-20's already-inspected trades (gold/EURUSD/USDJPY 2006-2014, 4h, V1, M1, all lengths): stop = the 80th percentile of maximum adverse excursion and target = the median maximum favourable excursion, both in ATR(14) units over 50 bars; frozen before any new-market number, then applied. Reported with its own p; Holm over primary + secondary.

## Counterparty block (§37)
As FXR-20: counter-trend traders who faded the impulse are stopped out when the trend resumes; with the higher-timeframe trend the setup is a completed pullback. Prediction noise would not give: positive in most new markets, both sides.

## If it passes
One-shot check of the same frozen rule on gold/EURUSD/USDJPY 2015-2025 (never computed for this family); and a second-vendor re-run (FXCM where available) before any PROMISING label.

## Costs (added before any result)
Bar spread at entry + commission: GBPUSD/AUDUSD/USDCAD/USDCHF/NZDUSD 0.70 bp (as USDJPY); XAGUSD $0.035/oz (FXI-33 convention); tick 0.00001 (0.001 for silver).
