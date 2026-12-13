# PRE-REGISTRATION FXI-80: independent-era check of the euro home-hours weakness (F2) and its holiday reversal (FXI-62), EURUSD 2006-2014 (2026-11-22)

Written **before the EURUSD 2006-2014 minute data exists** on this machine (the download started at the same time; validation first, as in 6.142).

**Record:**
- FXI-21 (2015-2020): EUR index 09:00 → 17:00 Berlin −1.61 bp/day, 6/6 years → forward F2;
- FXI-62: on TARGET holidays the weakness flips (+4.6 / +7.9 bp, n about 19, Holm .08-.19).

**Deviation (forced by the data):** before 2015 only EURUSD and USDJPY minute data are owned, so the measure is **EURUSD** (EUR vs USD), not the 7-currency EUR index. Disclosed.

## Data validation first (must pass)

EURUSD 2006-2014, per year:
- rows, sorted, duplicates;
- frozen share;
- spread median and p99;
- minute jumps > 1%;
- monthly mean vs FRED DEXUSEU median \|dev\| < 0.1%, max < 0.5%.

## Tests

- **T1 (F2 check):** the mean EURUSD log return 09:00 → 17:00 Europe/Berlin on ordinary weekdays < 0, one-sided Newey-West (5 lags), p < .05; negative in at least 6 of 9 years.
- **T2 (FXI-62 check):** the mean on TARGET holidays (`holidays.financial_holidays("ECB")`) > the mean on ordinary weekdays, one-sided Welch, p < .10 (disclosed: n about 35, underpowered).

**Reported:**
- per year;
- the trade (sell EURUSD at 09:00 Berlin at the bid, buy back at 17:00 at the ask + $7 commission) on ordinary days.

## No rescue

Windows and calendars are frozen.
