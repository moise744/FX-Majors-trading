# What we have found — plain-language summary for the owner (2026-11-22)

About 90 pre-registered studies across FX, gold, silver and MNQ. Every result was tested honestly: rules were written down before the data, ideas were checked on years they were never tuned on, real costs were included, and look-ahead checks were run.

## 1. Strategy candidates (none proven with real money yet)

| Rank | Strategy | Market | Evidence | What it needs |
|---|---|---|---|---|
| 1 | **ODM1-T**: follow a strong first 5 minutes of the Nasdaq open, 1R trailing stop, out by the close | MNQ futures | +0.135 R per trade 2020-25 (about $17/trade, 1 micro, 74 trades/yr), 4/6 years positive; best overall candidate | A live/paper record (IBKR paper bot is built), about $4.4k per micro to trade safely |
| 2 | **GLD premium → silver, 5 days**: when the gold fund trades above its gold value, buy silver for 5 days (sell after a discount) | Silver CFD | **Passed discovery (2006-14) AND an untouched test (2015-25)**; robust; its cause is confirmed (fund creations follow premiums). As a trade: good 2006-14 and 2024-25, about break-even 2015-23 | Live forward test F11 from 1 December; daily tool `RUN_GLD_PREMIUM_SIGNAL.bat`; about $3k for one 0.01 lot |

## 2. Real effects that are too small to trade at retail cost

- Japanese importers' dollar buying at the 9:55 Tokyo fix (gotobi up, holidays down): real and explained, but about one spread in size (F1, F10).
- The GLD premium → gold and the Australian dollar: real, small (F9, F12).
- Fed and ECB speech days: much more movement (useful for risk), but no direction.

## 3. Things that only worked in some periods

- Currency trend-following: worked 2000-2008, faded after 2009.
- The dollar before Fed meetings: only in 2008-09 and 2015-20 (F7).
- The euro before ECB meetings: 2021-23 only (F8).
- Treasury auctions → USD/JPY: 2015-20 only (now priced within 3 minutes).

## 4. Myths that failed (safe to ignore)

- Chart patterns: breakouts, moving averages, RSI, Bollinger bands, round numbers.
- Stop-and-add-to-winners as an edge by itself.
- Data surprises, news mood, Wikipedia attention, COT, carry.
- Safe havens after crashes, the 4 pm fix, options-expiry pinning, month-end and commodity-index roll effects, oil → CAD.

## 5. Decisions only you can make (they would add NEW information)

1. **IBKR paper account**, to start ODM1-T's live record (the fastest way to real evidence).
2. **OANDA demo account**, for data on what other traders hold (never available to us so far).
3. **A small data budget** (e.g. Databento credit) for futures order flow or real option prices.
4. **Other instruments** (stocks, ETFs, other futures).

## 6. What runs automatically

- Live forward tests F1-F12 (from 1 December 2026, judged only at fixed dates).
- The news and calendar collector (healthy).
- The 2021-2023 news download (background).
