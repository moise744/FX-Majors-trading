# The Playbook: how to trade FX and gold every day, using only what we have proven

Built from the Truth Sheet (`reports/TRUTH_SHEET_WHAT_MOVES_FX.md`). Every rule here comes from a tested result (the study IDs are in brackets). It is not a strategy: **no direction edge has been confirmed yet**. It is a way to avoid the losses that the evidence says are avoidable, and to measure yourself honestly while the search continues.

---

## 1. Every morning (5 minutes)

1. **Open today's risk calendar:** `reports/daily/RISK_CALENDAR_<date>.md`, or double-click `RUN_DAILY_RISK_CALENDAR.bat`. Mark:
   - **Red hours:** FOMC decisions (14:00 New York = 21:00 Kigali, plus the press conference 30 minutes later); Fed **Chair** speeches or testimony; ECB **President** speeches. *[FXI-8, FXI-10, FXD-1]*
   - **Orange hours:** other Fed Governors' and Vice Chairs' speeches, other ECB Board members, and high-importance US releases (8:30 / 10:00 New York). *[FXI-7, FXI-14]*
   - **Watch only:** Tokyo gotobi days (USDJPY tends to firm 07:00-09:55 Tokyo; weak, unproven). *[FXI-20]*
2. **Is today a news day or a quiet day?** If there is any red or orange item between 08:00 and 16:00 New York, it is a **news day**. *[FXI-17]*
3. **How volatile was the market in the last few hours?** Volatility persists: the last 2 hours' range is the best guide to the next 2 hours'. Use it for stop width and size (section 2). *[FXI-6]*

## 2. Risk rules (the part that is proven)

| Rule | Why (evidence) |
|---|---|
| **No new trade with a tight stop in the 15 minutes before a red or orange event, and none in the hour after a red one** | After a Fed policy speech a normal stop is hit about 30% more often (42% vs 32%); after the Chair, gold and USD move +63-76% more; the FOMC hour moves 17-27× normal *[FXENG-1, FXI-8, FXI-13, FXD-1]* |
| **If you must hold through a red event: halve the size and double the stop**, or close before it | The same risk, spread over a wider stop, keeps the money at risk constant |
| **Never trade the headline of a data release** (CPI, payrolls, …) | Two-thirds of the move happens in the first 5 minutes; after that the news carries nothing (gold: ρ +0.01, the trade loses $0.36/oz) *[FXI-14, FXD-1]* |
| **On news days, avoid breakout entries** | Morning-range breakouts lose 0.8-3.2 bp per trade on news days (whipsaw) *[FXI-17]* |
| **Size each trade so the stop risks a fixed small share of the account** (e.g. 1-2%), and set the stop from recent volatility, not a fixed number of pips | Volatility clusters; fixed-pip stops are too tight on busy days and too loose on quiet ones *[FXI-6]* |
| **Never martingale, never add to losers** | The project's standing integrity rule |

## 3. What to ignore (tested, adds nothing for direction)

- Data surprises (headline beats or misses) for direction after the first minutes *[FXI-1/2/14]*.
- "Busy news day" headlines and news-mood or tone sentiment *[FXI-3/6]*.
- Weekly hedge-fund positioning (COT) *[FXI-4]*.
- Carry ("earn the swap") at retail swap costs *[FXENG-2]*.
- Following the rate cycle, monthly *[FXI-16]*.
- Following the first FOMC move (it flipped after 2020) *[FXI-15]*.
- Dairy auctions for the NZD (the edge died around 2018) *[FXI-12]*.
- "Sell dollars into the month-end fix" (it worked 2015-2020 and stopped) *[FXI-18/19]*.
- Bank of Japan speeches for the yen *[FXI-11]*.

## 4. What to watch (hints only, being tested live; do NOT trade on them yet)

- ECB speeches more hawkish than recent ones → the euro tends to rise that day *[FXI-10, grade B, timing unknown]*.
- Bank of England, same idea → the pound *[FXI-11, grade C]*.
- Fed Chair more hawkish → the dollar up, gold down in the hour *[FXI-8/13, grade C]*.
- Gotobi pre-fix USDJPY firmness *[FXI-20, forward test F1]*.

## 5. Your journal: measure yourself against the evidence

Log **every** trade in `data/journal/trades.csv` (one row per trade; the template has an example row). Then run:

```
python scripts/journal_analyze.py
```

It tags each trade by whether it was opened in a red or orange window and shows your results inside vs outside those windows, by setup, by hour and by weekday, in money and in R (the profit or loss divided by the money risked). After 30-50 trades it will show **your** truth: which of your setups pay, and whether the risk rules save you money. That is how a real edge can be found: from your own measured trades, checked the same honest way.

## 6. The one-line summary

> Know the calendar; stay small or flat in the red hours; never chase a headline; don't use breakouts on news days; size by volatility; log every trade, and let the numbers, not opinions, decide.
