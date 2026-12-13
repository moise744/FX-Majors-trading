# Research notes for the owner (plain language, newest last)

- 2026-10-07: New FX fundamental-to-technical framework adopted (RESEARCH_RULES.md v4.0). Phase 0 (data inventory) and Phase 1 (information sources) come first.
- 2026-10-07: Phase 0 done: price data clean; real retail costs will be higher than the data's spreads; avoid the 5 PM New York rollover. Phase 1 started: 22 candidate information sources mapped. Two new sources measure actual money flows (Japan weekly foreign buying/selling of securities, verified as not revised after the fact; Swiss central-bank deposits). These are the first things to test.
- 2026-10-07 (FXF-1): Japan's weekly foreign buying/selling of stocks and bonds does not move the yen, neither in the following days nor even in the same week. Null. The 'need for currency' idea fails for this data; other flow and information sources come next.
- 2026-10-07 (FXF-2): Swiss central-bank deposits (a sign of franc intervention) do not predict the franc either. Null. Both 'actual money flow' sources tested so far show nothing, even in the same week.
- 2026-10-07 (FXF-3): US weekly jobless claims DO move the dollar, and strongly, but the move happens within about one minute of 08:30 New York (14:30 Kigali). By the time a person can react, it's over; the rest of the day shows only a weak, unreliable drift. Useful lesson: how much the market cares about a type of news changes over time (it cared much more about jobs data in 2022-23).
- 2026-10-07 (FXF-4): When many pieces of early US economic news add up in one direction over the last month, the dollar has tended to drift that way over the following WEEK, slowly (not the next day). It's the right direction in every half of the data, but not strong enough yet to count as proven, and much of it comes from 2023. Status: marginal. Next: define a week-long trade rule now and test it once on 2024-25 data.
- 2026-10-07 (FXC-1): The 'US news adds up -> dollar drifts for a week' pattern was frozen as a rule and tested ONCE on 2015-2019 data it had never seen. It failed (lost about 2 pips per trade, no better than random). So it was a 2020s-only pattern, not a lasting edge. This is exactly what the one-shot test is for.
- 2026-10-07 (FXF-5): Checked whether a strong first market reaction to big US news (jobs, inflation, claims) keeps going for the rest of the day. It doesn't: it continues only 48% of the time, a coin flip, in both 2015-19 and 2020-23. Null.
- 2026-10-07 (FXF-6): Fed decision days: after the statement and press conference, the dollar's afternoon move does NOT reliably continue the next day or over 3 days (signs flip between periods). Null, with few events (about 8 a year).
- 2026-10-07 (FXF-7): Same check for the European Central Bank and EURUSD: the decision-day move does not reliably continue the next day or over 3 days. Null.
- 2026-10-07 (Review 1): After 7 tests, the picture is clear: economic news really moves currencies, but the market prices it within about a minute. Slower patterns found in 2020-23 didn't hold in 2015-19. The one free way left to look deeper is tick data (every price change, second by second), which Dukascopy provides free for currencies. I'm downloading it for US release days to measure whether anything is catchable after a realistic delay of 1-30 seconds. If something is, it would need an automated trading bot, not manual trading.
- 2026-10-08 (FXF-9): Tested whether Australian jobs data, released when Europe and the US are asleep, gets absorbed more slowly. It doesn't: the market reacts strongly within two minutes, then there is no follow-through. Null. Tick data download is about 3% done (the data provider keeps throttling).
- 2026-10-08 (FXF-10): When US jobless claims have recently been moving the dollar, the next release tends to move it more (a watch-this signal, not a direction signal). Strong when all years are pooled, but it mostly comes from 2022-23, so it's marginal. It doesn't solve the main problem (news is priced within a minute).
- 2026-10-08 (FXF-11, your 'anticipate and enter before the news' idea, tested on CPI): using the inflation nowcast built up before each CPI release, entering 30 min before in the expected direction with a stop lost money in every period. The expected direction was right only 44% of the time. Reason: the market already knows the public nowcast; prices move on the part of the number nobody could see coming. Next: the same idea with other accumulated information (e.g., jobless claims before payrolls) to check it's not CPI-specific.
- 2026-10-08 (FXF-12): Same 'anticipate before the news' idea for payrolls, using jobless claims built up over the month before. Same result: the expected direction was right only 43.5% of the time, and a tight stop made it worse (payroll days jerk price both ways). Two release types now agree: public information gathered before a release is already priced in by the time the number comes out.
- 2026-10-08 (risk rule + FXF-13): Your risk rule is now in the rulebook: risk about $4 per trade, aim for at least $8, stop for the day after 3 losses, and lot size calculated from the stop. The FX signals we have were run through exactly that rule and compared with random entries: none did better than random (the best was about breakeven). Good news: your capital would have been protected (small losses); bad news: we still need an entry signal that wins often enough. Every future signal must pass this same test.
- 2026-10-10 (FXF-14): Tested whether the amount of money the Fed puts into the system ("net liquidity") tells us where the dollar goes next week. There is a faint, consistent tilt: after liquidity grows over a month, the dollar tends to be a little weaker the following week, in every period from 2015 to 2023. But it can't be traded. On the strongest signals the dollar actually went the wrong way, so the trade lost about 18 pips each time and the opposite trade won. Marginal: interesting, not usable. I'm not going to massage it into a rule after seeing this. The tick download for FXF-8 is running again (about 25-30% done).
- 2026-10-11 (status): Tick download for FXF-8 was interrupted overnight (the computer probably slept) and is running again: EURUSD 31-39%, USDJPY 40-45% of release days per period (the test runs at 60% everywhere). No new test this hour: the remaining free ideas (month-end currency flows, weekend gaps) were already tested in the earlier FX program, and other central banks' complete decision histories aren't fully available for free. Waiting for the tick data is the most useful thing now.
- 2026-10-12 (FXF-15): Tested 8 'forced trading' moments in currencies: the Tokyo fix on gotobi days, the ECB fix, the New York 10am options expiry, and the London open. None works. The famous gotobi effect (Japanese firms buying dollars before the Tokyo fix) existed in 2015-17 but has disappeared since. Currencies at these moments are efficient after costs.

- **2026-10-14, FXF-16:** "Enter at the London or New York open and follow the first 5 minutes, with a $10 stop and a trailing stop" was tested on 7 currency pairs, 2015-2023 (10,102 trades). It loses in both periods: about −$0.25 to −$0.67 per trade at $10 risk, i.e. about −$0.5 to −$1.4 per day. Not usable.

- **2026-10-16, FXF-8:** "Trade the first seconds after US data releases with a fast robot" was tested on real tick data (597 releases, 2015-2023). Even with a half-second reaction it loses about 2-3 pips per trade in every period. Professional systems price the news before a retail robot can act. Not usable.

## 2026-10-18: three new FX tests (FXF-17, 18, 19), all failed
- **Home-hours weakness:** does a currency get sold during its own country's working hours? No. Asian currencies were, if anything, *stronger* in Asian hours. The dollar firms slightly in the European morning, but by less than the spread costs.
- **Stocks lead currencies at the US open:** a big Nasdaq opening move does carry through the day in the Nasdaq (that is our ODM1 edge), but not in the "risk" currencies. Currencies react in the same minutes and then stop.
- **Closing push reverses overnight in currencies:** no. The MNQ overnight reversal (OER1) does not show up in FX, and spreads just after the 17:00 rollover are expensive.
- **Plain conclusion:** the MNQ opening and closing auction effects belong to the stock market; they do not spill into FX.

## 2026-11-09: new focus EURUSD + USDJPY; first test (FXE-1) failed in the opposite direction
- **What changed:** on your direction the research now works on EURUSD and USDJPY. Data: the owned Dukascopy bars, with any promising result re-checked on a second free source before we trust it.
- **The idea (thinking like the other side):** hedge funds that borrow yen to buy dollars ("carry trade") are forced to buy yen back when fear spikes. If they are crowded, a fear spike should push USDJPY down for a few days.
- **Result:** the opposite. In 2020-2023, when funds were crowded and fear spiked, USDJPY kept going **up**, and the more crowded they were, the more it rose. In that period the crowd was riding a strong interest-rate trend, and the trend won.
- **Lesson:** "the crowd must be wrong" is not a rule. A crowd is only vulnerable when something forces it out, and fear spikes alone did not do that here.

## 2026-11-09: FXE-2, US government bond auctions -> USDJPY: real, but over within a minute
- **The idea:** when a US bond auction goes badly, the big banks that must buy the leftover bonds sell them on, pushing US interest rates up and the dollar up against the yen.
- **Result:** the auction does move USDJPY the right way, but only in the first minute after 13:00 New York (19:00 Kigali in winter). After that there is nothing left: +0.4 pips by the afternoon, before you could even react by hand.
- **Lesson:** public information that machines can read (auction numbers) is priced by machines in seconds. Our edge has to come from slower or less obvious things.

## 2026-11-09: FXE-3, Bank of Japan decisions: big moves, but no follow-through
- **The idea:** when the Bank of Japan surprises, Japanese insurers and pension funds adjust slowly over days, so the decision-day move should keep going.
- **Result:** no. Following the BoJ-day move lost about 6-9 pips on average over 1-3 days, and the big 2022-23 surprises reversed about as often as they continued. BoJ days are more volatile (about 28 pips vs 16 on a normal day), but the direction after the press conference is a coin flip.
- **Lesson:** the Fed, the ECB and now the BoJ: central-bank news is fully priced the same day.

## 2026-11-09: FXE-4, big breakout days for trend-following funds: nothing
- **The idea:** when a pair breaks its 1-month, 3-month and 6-month highs (or lows) on the same day, the big trend-following funds must all buy, and they spread that buying over days, so the move should continue.
- **Result:** no. One day later the trade was up about 1 bp (about 1 pip), three days later down about 3 bp. Random days did as well or better.
- **Lesson:** breakouts that everyone can see on a chart do not give a free follow-through after costs.

## 2026-11-09: FXE-5, Japanese companies' year-end yen buying: not there
- **The idea:** Japanese companies close their books on 31 March (and half-year on 30 September), so they bring money home and buy yen in the last days, pushing USDJPY down.
- **Result:** the opposite in 6 of 8 cases in 2020-2023; USDJPY usually rose in those days. Only 8 events, so this is weak evidence either way, but there is clearly no reliable easy trade.

## 2026-11-09: FXE-6, European inflation data step by step: could not be tested honestly
- **Why:** to do this properly we need the exact times each German and Eurozone inflation number came out and its first published value. The free official sources only give today's revised numbers, and the German statistics site now needs an account with your email (we keep that private). Guessing the times would be cheating, so it is marked blocked, not "no edge".

## 2026-11-09: FXE-8, a second independent price source is now set up
- **HistData.com** turned out to be a copy of the same Dukascopy prices with a different clock, so it cannot check anything.
- **FXCM** (a different broker) publishes free minute prices. They match ours within about 0.1 pip, and a known small effect looks the same on both. So our price data is trustworthy, and any future candidate will be checked on FXCM before we call it promising.

## 2026-11-12: FXE-9, does a lagging currency pair catch up? No
- **The idea:** when the dollar jumps against five currencies but EUR/USD (or USD/JPY) has not moved yet, it should follow a few minutes later.
- **Result:** it did not. Over the next 15 minutes the lagging pair moved about zero (even slightly the wrong way). After costs: −0.8 pips (EUR/USD) and −1.0 pip (USD/JPY) per trade, worse than random minutes.

## 2026-11-12: FXE-10, does a sudden Nasdaq move lead the currency pairs? No
- EUR/USD reacts in the same minute as the Nasdaq (so nothing is left to catch), and USD/JPY hardly reacts at all. Following the move for 15-30 minutes lost about 0.7-1.1 pips per trade.

## 2026-11-12: FX medium-frequency hunt finished
- Two new tests (lagging pairs, Nasdaq shocks), both lost money even before costs. At the speed you can trade, these two pairs price new information within a minute.

## 2026-11-14: Phase 0, what we already have (v6)
- We have minute prices for all 7 dollar pairs from 2015 to 2025, so the "time machine" replay can start in January 2015.
- For the US we already hold the real first-published numbers (payrolls, jobless claims, GDP and inflation nowcasts) back to 2015.
- Good surprise: a US calendar 2015-2024 that also shows what professionals expected before each release. That lets us test your main idea: whether our own estimate beats their forecast. It still needs checking against official numbers.
- For the other countries we mostly have only release dates. Finding free sources that kept the original numbers is the next step.

## 2026-11-14: Phase 1, where the information comes from
- We checked over 60 free sources for the eight currencies. Most official sources keep dated archives back to 2015: US data, the US, European, Japanese, Swiss and Canadian central banks, Canada's statistics, UK statistics (with old versions), and Japan's actual intervention records since 1991.
- The professionals' own forecasts ("consensus") are the hard part. We have them for the US from 2015 to 2024. For the other currencies the only free source (Forex Factory) needs you to check its terms of use first.
- Professionals work the way we planned: a calendar, the consensus, their own forecast, then the surprise. They say their forecast matters only when it differs from consensus. That is exactly what we will test.

## 2026-11-14: The daily collector is switched on
- From tonight your PC downloads 22 sources every 15 minutes: the central banks' news feeds (US, Europe, UK, Canada, Japan, Switzerland), the US GDP and inflation estimates, Japan's intervention records, US bond yields, and the Kalshi markets where people bet on US inflation, payrolls and the Fed.
- Each file is saved exactly as downloaded, with the time we got it. That makes a record nobody can change later.
- It only works while your PC is on and online. Gaps are recorded, not hidden. More hours on means a better record.

## 2026-11-14: The first history is in the time machine
- 37,785 dated pieces of US information from 2014-2026 are now stored, each with the minute it became public: payrolls, jobless claims, the Philadelphia factory survey, the GDP and inflation estimates (9,346 daily inflation estimates), the professionals' forecasts for US releases 2015-2024, and the US, European and Japanese central-bank decision times.
- Test: one minute before the May 2022 jobs report, the system knew the forecast (391,000) but not the result (428,000). At 08:30 New York time the result appears. That is exactly what we want.
- We caught a mistake in our own older file: two jobs reports were stored with the wrong numbers. The official archive confirms the right ones. It doesn't change any earlier conclusion, but from now on every series is checked against a second source.

## 2026-11-14 (night): More history in the time machine
- Central-bank decisions added: Switzerland (all 45 since 2015, including the January 2015 surprise), Canada (88), the UK (72 from 2017, plus four emergency or unlisted ones found by checking actual rate changes).
- UK inflation and core inflation as first published, each month since late 2015, and UK monthly GDP since 2018.
- An important catch: the UK statistics office's own records would have shown November 2020 inflation as known 9 days early. The time machine would have "seen the future". The system now accepts a date only when it is normal for that release; otherwise it uses a later date that is guaranteed safe.

## 2026-11-15: The history stage is finished (for free sources)
- The time machine now holds about 40,000 dated pieces of information from 2015 on, for all 8 currencies. Most are US (detailed data, forecasts, nowcasts); for the others: central-bank decisions, UK and Canadian inflation and jobs, Japan's interventions. Plus 133 central-bank statement texts.
- Every source was checked against a second source or known numbers. Twice that caught a problem that would have let the system "see the future", and both were fixed.
- What is missing (recorded): early euro-area and Japanese numbers, the ECB's texts after 2017, Australia and NZ meetings with no rate change, and professional forecasts outside the US.
- The rules for finding price moves are fixed. The next stage is building that finder and looking at the first moves.
- The collector was skipping runs while your laptop ran on battery. Now fixed.

## 2026-11-15: The price-move finder and the first case files
- Found 1,506 big intraday swings and 89 multi-week trends in the 7 dollar pairs, 2015-2020.
- "Jumps" (1-5 minute spikes) were dropped: currency minute moves have too many big spikes for the textbook rule, even after a fix. That is an honest result, not a hidden one.
- Each big swing gets up to 3 quiet comparison periods; in very busy times like 2020, no quiet period exists, and that is recorded rather than faked.
- 578 case files are ready: 248 big moves and 330 quiet periods, shuffled. Each "blind" file shows the information around the window without dates or price direction, so nobody (including me) can be fooled by knowing what happened. The answers are in separate "reveal" files.

## 2026-11-15: First answer from the case files (FXI-1)
- A fixed rule checked, for 108 big swings and their quiet comparison periods, whether a big US data surprise (actual far from the professionals' forecast) or a central-bank decision happened just before or during the window.
- Answer: big swings had such a surprise only a little more often than quiet periods (17% vs 12%), and the difference could easily be chance. **About 60% of big swings had no scheduled news trigger at all**, almost the same as quiet periods.
- What it means: most big moves in these pairs are NOT explained by the scheduled US data and decisions we have. They come from somewhere else: other countries' news, unscheduled headlines and speeches, or flows and positioning. That matches what the research literature says, and it points the next research at those sources.

## 2026-11-15: The same rule on all 819 other big swings (FXI-2)
- With 8 times more cases, the answer is clear: big US data surprises are NOT more common during or before big swings than during quiet periods (16% vs 14%; and 26% vs 28% in the day before).
- Central-bank decisions DO come with big swings (6% vs 1%). That is the method working as it should. But it explains only about 1 big swing in 17.
- About 59% of big swings have no scheduled US data surprise and no central-bank decision.
- A hint worth keeping: when a big US surprise happens during a swing, the swing goes the way the surprise points about 57-59% of the time. This is expected (prices react to news), not yet useful for trading.
- Conclusion: to explain most big moves we need information we do not yet have. Top of the list: other countries' forecasts (Forex Factory) and unscheduled news (GDELT).

## 2026-11-18: Our own forecast for US inflation (first test)
- We built our own estimate of each US inflation number from the Cleveland Fed's daily estimate (the latest before each release), and compared it with the professionals' forecast, 2016-2020.
- First, I caught a mistake in my own code (it used the wrong month); fixed before reading any result.
- Accuracy: our estimate is about as good as the professionals' (error 0.083 vs 0.080).
- The interesting part: in the 12 releases where our estimate clearly DISAGREED with the professionals, the real number came out on OUR side 10 times (83%). That is exactly your idea of "knowing the news before it comes out", and it fits the theory that professionals' forecasts get stale.
- But: 12 cases is too few to be sure (after correcting for testing several things, it does not pass), and the dollar's reaction in the first minutes did not follow it. So: promising, not proven. Next step: a better forecast (adding energy prices) and more releases.

## 2026-11-18: Testing "our own forecast" on three more releases
- Same idea (our view vs the professionals' forecast) on core PCE inflation, GDP, and the jobs report (using the ADP report 2 days earlier).
- Result: in all three, our view does NOT beat the professionals. They are as accurate or more accurate, because they already use the same public estimates (and for PCE they forecast after seeing CPI).
- So the CPI result from earlier (10 of 12) was most likely luck: a real effect would have shown up in these related releases too.
- What this teaches: building our own forecast from PUBLIC estimates (Cleveland, Atlanta Fed, ADP) does not give an edge, because professionals use exactly those. An edge from "our own news" would need information they don't easily have or don't combine well.

## 2026-11-18: What the "mystery" swings look like
- Big swings with no scheduled news look exactly like the ones with news: same hours of the day, same size, same speed.
- Most big swings (about 85%) are slow grinds lasting around 10 hours, not one sudden jump. That suggests big players moving money over hours (flows, positioning) or news that develops slowly, not a single surprise number.
- The "no news" swings are mostly on Mondays and Tuesdays, simply because few US numbers come out on those days.
- Lesson: big currency moves are mostly not created by data releases. The next things to look at are news flow (the GDELT test, soon) and how markets are positioned.

## 2026-11-18: Are big swings caused by crowded traders running for the exit? (FXI-4)
- Using the US regulator's weekly report of how hedge funds are positioned in euro, pound and yen.
- Answer: no. Big swings do not start more often when hedge funds are crowded on one side (22.5% vs 20.9% in quiet times), and they do not go against the crowd more than half the time (50%).
- So this weekly positioning report does not explain the big moves either. Its weakness: it is weekly and 3 days late, so faster position changes are invisible to us.

## 2026-11-18: The files from the browser session are checked and added
- Australia and New Zealand: every rate change matches the official records exactly, and the files add the meetings where rates were left unchanged (116 Australian, 80 New Zealand decisions since 2015).
- European Central Bank: all 187 links work; 54 statement texts from 2017-2020 are now saved (that gap is closed).
- UK 2015-2016: the file had the meeting day, not the announcement day (usually one day too early). I checked every official page and used the correct dates. Good reminder: even helpful downloads must be checked.
- Japan e-Stat: no application ID was created, so that one is still open (not urgent).

## 2026-11-19: Does world news explain the big swings? (FXI-3, the GDELT test)
- The news download is finished and checked: 200,900 of 200,905 files (the 5 missing are broken on GDELT's own server), no duplicates.
- Big swings come with a burst of news (at least double the normal amount for that hour) somewhat more often than quiet times do: 73.5% vs 70.2% during the swing, and 58.6% vs 53.3% in the 2 hours BEFORE it starts. Both pass our statistics bar.
- But it is a small difference, it held in only 4 of 6 years, and for USD/JPY it is the other way round.
- The news does NOT tell us the direction: whether the news is "good" or "bad" for a country matches the direction of the move only 49% of the time, a coin flip.
- Swings with no scheduled data release are not more news-driven than the others.
- Plain meaning: busy news hours slightly raise the chance that something big happens, but they don't say which way. It is a clue, not a strategy. Before believing it, I must test it on 2021-2023 (never looked at), with the rules written down first.
- I also re-checked everything after the data clean-up: all earlier conclusions are the same.

## 2026-11-19: Can a burst of news warn us that a big move is coming? (FXI-6)
- Last test showed big swings had a news burst before them a bit more often than quiet times. But that looked backwards from the swings. The fair question is forwards: every time news suddenly gets busy, does the market then move more than usual?
- Answer: no, not in a useful way. Over about 2,200-4,600 news bursts per pair (2015-2020), the next 2 hours were only 0-3% more volatile than expected from the time of day and the last 2 hours. Only EUR/USD passed, and even it failed once scheduled data releases were removed.
- What does predict the next 2 hours well: how volatile the last 2 hours were. Volatility clusters; news counts add almost nothing.
- So the "news before swings" pattern was a trick of looking backwards (if you only look at days when something big happened, you always find some news before it). Good thing we checked it this way before believing it.
- The 2021-2023 data stays unused, saved for an idea that deserves it.

## 2026-11-19: Do Fed speeches move the dollar? (FXI-7)
- I downloaded 326 speeches by the Fed Chair, Vice Chairs and Governors (2015-2020), each with its exact time, and scored each one hawkish or dovish with a fixed word list written before I saw any text.
- To be fair, I removed every speech within 2 hours of a scheduled US data release (so data news can't be mistaken for the speech). That was stricter than I expected: it left only 50 policy speeches.
- Result: after a policy speech, the dollar moves about 15% more than normal in the next hour. Speeches with no policy content (e.g. on community banking) show almost nothing (+2%). That makes sense and the statistics are strong. But our rule demands the effect in at least 4 separate years, and with only 50 speeches just 3 years had enough cases (all 3 positive). So it is recorded as "promising but under-powered", not proven.
- Does the speech's tone tell the direction? Slightly in the right way (65% of 23 clear cases), but far too few cases to trust.
- Lesson I took: count how many cases survive the rules BEFORE locking the test, so the power estimate is real. Added to the lessons file.

## 2026-11-19: The Fed-speech effect is confirmed on new speeches (FXI-7b)
- I re-tested on the 47 policy speeches the first test had to throw away (now excluding only speeches near the BIG releases: payrolls, CPI, FOMC and the like).
- Result: after these speeches the dollar moved about 22% more than normal in the next hour. It held in 4 of 6 years. Speeches without policy content in the same conditions: only +2%.
- So it is now seen in two separate groups of speeches: when a senior Fed official talks about policy, the dollar becomes more active for about an hour.
- What it is NOT: it does not tell us which way the dollar goes (the hawkish/dovish word score gave nothing for direction).
- What it could be used for: timing and risk. For example, avoid opening a trade with a tight stop just before a Fed policy speech, or expect bigger moves after one.
- Next: one test on 2021-2023 (data this study has never used), with all rules locked first.

## 2026-11-19: First finding that survives a test on unseen years (FXI-7-V1)
- I tested the Fed-speech effect once on 2021-2023, years this idea had never touched, with every rule locked beforehand.
- Result: after a policy speech by a senior Fed official, the dollar again moved about 15% more than normal in the next hour. It held in all 3 years (2021, 2022, 2023). Speeches without policy content: no effect (-6%).
- It is now seen three separate times: +15% (2015-2020, first group), +22% (2015-2020, second group), +15% (2021-2023).
- What it means: Fed policy speeches are a reliable "the dollar is about to get busier" signal. That is real, useful information for timing and risk.
- What it does NOT mean: it does not tell us whether the dollar goes up or down, so it is not a trading strategy by itself.
- Still to do before we rely on it: one test on 2024-2025, a check on a second price source (FXCM), and the live record. After that, the question is whether it can be used profitably (for example, how to set stops around speeches), which is a separate study.

## 2026-11-19 (late): Confirmed on a second price source (FXCM)
- Our rule: a finding must also show up on prices from a different provider, so it can't be a quirk of one data feed. I downloaded FXCM's free 1-minute prices (7 pairs, 2015-2023) and re-ran all three Fed-speech tests unchanged.
- Results, Dukascopy vs FXCM: +15% vs +13%, +22% vs +21%, +15% vs +15%. The speech-by-speech numbers agree almost perfectly (correlation 0.95-1.00).
- So the effect is a real market feature: after a Fed policy speech, the dollar is about 15-20% more active for an hour. It is now our first finding that has passed both the unseen-years test and the second-source test.
- Still not a direction signal, and not yet a strategy. Remaining: one final test on 2024-2025 and the live record; then a study of how to use it (e.g. stops and timing around speeches) after costs.

## 2026-11-20: The last test on held-back years (2024-2025) also passed, but the effect is getting smaller
- I tested the Fed-speech effect one final time on 2024-2025 (rules locked first). Because our calendar stops in 2024, I rebuilt the list of big US releases for 2025 from official sources and checked it against 2023 and 2024 (98% agreement) before using it.
- Result: after a Fed policy speech, the dollar moved 8.6% more than normal in the next hour, positive in both years, so it passes. But 2025 alone was only +3.7%, much smaller than the +13% to +22% we saw before.
- Note: this time no speeches by the Chair (Powell) were included, because our rule set them aside (their own calendar entry counted as a "big release"). So 2024-2025 measured the Vice Chairs and Governors only.
- Plain meaning: the effect is real across 11 years and two price sources, but it may be fading, or 2025 may be a different period (a lot of policy news came from outside the Fed). Before we use it for anything, the live record we are collecting now must show it is still there.
- All the held-back years for this idea are now used up. The honest next steps: (1) let the live record build; (2) meanwhile, study whether this "busy dollar after Fed speeches" could be used profitably (for example, where to put stops), on the data we already used, clearly labelled as engineering, not proof.

## 2026-11-20: Can we make money from the "busier dollar after Fed speeches"? Not with a breakout
- I tested the most common way to trade "a big move is coming but I don't know which way": a breakout bracket (buy order above the price, sell order below, a stop, and exit after an hour), on EUR/USD and USD/JPY after 230 Fed policy speeches from 2015 to 2025, with real spreads and slippage.
- Result: it loses about 1.5 to 2 pips per trade, and it does no better than the same bracket at quiet times. The dollar moves more after a speech, but back and forth: it breaks one way, then comes back, so the bracket gets stopped out.
- What IS useful: if you already have a trade open when a Fed official gives a policy speech, a normal-size stop is about 30% more likely to be hit in the next hour (about 42% vs 32%). Practical rule for you: around a Fed policy speech, either use a wider stop with a smaller position, or don't open a new tight-stop trade just before it.
- So the finding is real, but it is a risk-management tool, not a money-maker by itself.

## 2026-11-20: Review 2, "what are we missing?"
- Where we are: no public, free information we have tested tells us which way the big currency moves go. The one solid finding (busier dollar after Fed speeches) tells us when, not which way, and works as a risk rule.
- Something our own rules were hiding: our "set aside speeches near big releases" rule also set aside most speeches by the Fed Chair (Powell), because the calendar counts his speeches as big releases. So the most important speeches were never tested for direction. That is the next study (FXI-8).
- Done today: the collector now also saves the Fed's calendar of UPCOMING speeches every hour, with their planned times. From now on we know about each speech before it happens, which is what a clean live test needs.

## 2026-11-20: The Fed Chair moves the dollar far more than anyone else (FXI-8)
- I tested speeches and testimony to Congress by the Fed Chair (Yellen, then Powell), 2015-2020.
- After the Chair talks about policy, the dollar moves about 76% more than normal in the next hour. Other Fed officials: about 15-20%. It held in every year. When the Chair talks about other topics: nothing.
- Direction: when the Chair sounds more hawkish than recent Fed talk, the dollar went up 71% of the time (17 of 24). That is the first real direction hint in the whole FX program, but 24 cases are too few to be sure (it misses our statistics bar: p .077).
- I am NOT using the 2021-2023 test years on it yet, because by our rules a hint that did not pass does not get a one-shot test. Instead, the live record (which now saves the Fed's calendar of upcoming speeches) will collect new Chair events. If you want, we could spend the 2021-2023 years on the direction question; that is your call, and I would count the cases first.
- Practical rule for you now: the hour after a Fed Chair policy speech or testimony is the most volatile hour we have found. Don't hold a tight stop through it.

## 2026-11-20: Does a Fed speech affect the NEXT day? No (FXI-9)
- After a Fed policy speech, the next trading day is not busier than normal (-1.4%, nothing), and the dollar's move in the speech hour says nothing about the next day's direction.
- So the effect is short: about an hour. After that, the market is back to normal.

## 2026-11-20: ECB speeches move the euro, and the tone hints at the direction (FXI-10)
- I tested 2015-2020 speeches by ECB Board members (Draghi, Lagarde, Lane, Schnabel and others), using a "euro index": the euro's value against all 7 other major currencies, so that dollar moves don't confuse the picture.
- On days with an ECB policy speech, the euro is about 6% more active than on similar days. On days when the ECB President speaks: about 10%. Non-policy speeches: nothing. This matches what we found for the Fed.
- Direction: when the speech sounds more hawkish than recent ECB speeches, the euro tends to go up that day (a small but steady link, positive in 5-6 of 6 years). It also shows up on the second price source (FXCM).
- This is the first direction result in our whole FX research that passed our tests. But there is a catch: the ECB file only gives the date of each speech, not the time. So I can't tell whether the euro moved after the speech or earlier that day. It is not tradable yet.
- I did not use the 2021-2025 test years: there are too few ECB speeches there for the test to be reliable (power about 0.3). The live collector already saves the ECB's press feed with exact times, which is the clean way to check it going forward.

## 2026-11-20: No free source has the old ECB speech times
- I checked the ECB website itself, old saved copies of the ECB news feed (Internet Archive) and the BIS speech database. All of them give the date only; the old ECB feed even shows every speech at "00:00", which just means "no time recorded".
- So the ECB direction hint can only be checked properly with the live record, which has saved exact ECB times since 14 November 2026. It will take months to collect enough speeches (about 50-80 a year).

## 2026-11-20: Do other central banks' speeches move their currencies? Mostly not provably (FXI-11)
- New data: the BIS (the central banks' own bank) publishes full texts of central bankers' speeches. I tested 6 banks (Bank of England, Bank of Japan, Swiss National Bank, Bank of Canada, Reserve Bank of Australia, Reserve Bank of New Zealand), 2015-2020.
- Result: none passed our statistics bar. So "every central bank's talk moves its currency" is not shown; it is clear only for the Fed and the ECB.
- Interesting details:
  - Bank of Japan speeches do nothing to the yen. The yen follows US interest rates, not what the BoJ says.
  - Australia: the Aussie dollar is about 9% more active on RBA policy-speech days (close to passing, but not quite).
  - Bank of England: when its speeches sound more hawkish than before, the pound tends to rise that day. This is the strongest direction link of any bank (correlation 0.26), but after correcting for testing 6 banks it just misses our bar.
- Next sensible step: check whether 2021-2023 has enough Bank of England speeches for a fair one-shot test of the pound direction hint (counting first, before using any prices).

## 2026-11-20: Dairy auctions DO move the NZ dollar, but the easy money disappeared after 2017 (FXI-12)
- Data first: I checked the dairy auction data 9 ways (arithmetic, copies, known famous results like +14.8% on 18 Aug 2015, the official schedule). All good; 6 Wednesday auctions are real schedule shifts confirmed from the official calendar.
- Result 1 (solid): after the dairy auction results, the NZ dollar moves about 30% more than normal in the next hour, every year 2015-2020, on both price sources.
- Result 2 (direction): when dairy prices rise, the NZ dollar rises in the following hour, and the Australian dollar does not (so it really is dairy). It passed our tests on both price sources.
- BUT look at it year by year: very strong in 2015-2016 (a simple trade made about +15 and +8 pips per auction), weaker in 2017, and gone or reversed in 2018-2020 (the trade lost 2-5 pips per auction). This is what a real edge looks like when the market learns it: traders started using dairy futures to see it coming.
- Lesson (now in the Truth Sheet): an edge can be true and still die. We always check year by year.
- Next: one test on 2021-2023 to see if anything is left.

## 2026-11-20: Dairy → NZ dollar: the edge is gone (2021-2023 test)
- The one-shot test on 2021-2023 failed. What is left is small (about +1 pip per auction) and happens in the first 5 minutes after the results, faster than you could realistically act.
- The full story: a real edge in 2015-2016 (about +15 pips per auction), fading in 2017, gone since 2018. The market learned it.
- This is one of the most useful lessons for you: when you hear "trade the dairy auction" or any famous news trick, ask "when did it work, and does it still?" Many worked once and stopped.

## 2026-11-20: Gold data checked: trustworthy
- 11 years of gold minute prices (2015-2025) checked: no duplicates, normal spreads, and the only big jumps are real events (the gold flash crashes of 20 July 2015 and 9 August 2021).
- Independent check: our monthly average gold price matches the World Bank's official figures within 0.07% on average (worst month 0.7%), over 132 months.
- The "frozen" minutes are mostly the daily 1-hour trading break, which is normal.
- So gold is ready for research. 2026 stays sealed for the final test.

## 2026-11-20: Fed speeches move gold too (FXI-13, first gold study)
- After a Fed official's policy speech, gold moves about 18% more than normal in the next hour (5 of 6 years). After a Fed CHAIR policy speech: about 63% more. Non-policy speeches: almost nothing.
- Direction: when the Fed sounds more hawkish, gold tends to fall (as expected, because higher interest rates make gold less attractive), and this held in every year we could check, but it is weak and not yet proven (83 speeches).
- At those moments gold mostly moves as the mirror image of the dollar.
- Practical rule (added to the Truth Sheet): the same as for currencies, don't hold a tight gold stop through a Fed Chair or Fed policy speech.

## 2026-11-21: "Trade the news" on gold is an illusion at our speed (FXI-14)
- Over 950 US data releases (2015-2020): in the first 5 minutes gold reacts strongly and exactly as theory says (strong US data → gold down).
- But after those 5 minutes the news says nothing more. A trader who sees the headline and sells gold at minute 5 loses on average about $0.36 per ounce (about $36 per 100 oz), winning only 45% of the time.
- So when someone says "watch the news and trade it", the truth is: the news matters a lot, but it is priced before an ordinary trader can act. It is a risk time, not an opportunity.

## 2026-11-21: How fast is each kind of news priced? (FXD-1, the speed map)
- US data (CPI, payrolls, …): half of the move happens in the FIRST MINUTE, two-thirds within 5 minutes. Too fast for us.
- Fed rate decisions (FOMC): the dollar and gold move 17-27 times more than in a normal hour, and only about a third of that movement is done after 5 minutes; half is still to come after 15 minutes (the press conference at 14:30 New York keeps it going). This is the one big event where a lot happens AFTER we could react.
- Fed Chair speeches: about half still to come after 5 minutes.
- Other Fed officials: the price just goes back and forth (no bigger net move), which is why the breakout trade lost.
- Dairy auction: the NZ dollar moves a few minutes after the auction closes (the results are published a bit later).
- Next: test whether the first move after an FOMC decision tends to continue for the rest of the hour (a direction test that needs no text, just the market's own first reaction).

## 2026-11-21: FOMC: the first move tends to continue (FXI-15), our best direction lead so far
- At 14:00 New York the Fed announces its decision. I looked at the first 5 minutes (14:00-14:05) and then the rest of the hour (14:05-15:00), 2015-2020, 47 meetings.
- Result: the rest of the hour tends to go the SAME way as the first 5 minutes, for both the dollar and gold (correlation +0.35 each). On normal Wednesdays at 14:00 there is no such pattern, so it is really about the Fed decision.
- A simple rule "at 14:05, follow the first move; exit at 15:00" made about +10.6 pips per meeting on EUR/USD (67% of meetings won) and +$1.65 per ounce on gold. It also shows on the second price source (FXCM).
- Warning: it was weaker in 2018-2020, and 2020 was slightly negative, so it may be fading. Only 47 meetings.
- Next: one test on 2021-2023 (24 meetings). Rules locked first. Nothing to trade until it passes.

## 2026-11-21: FOMC "follow the first move" failed on 2021-2023: it flipped
- On 2021-2023 the rule lost: about -7.9 pips per meeting on EUR/USD and -$1.12/oz on gold. In 2022 (the year of fast rate hikes) the first move strongly REVERSED.
- So the full story: 2015-2019 the first move continued; from 2020 it tended to reverse. A rule that changes sign with the market regime is not an edge we can trust.
- Good news in a way: we found this out on paper, before any money. This is exactly why we keep the 2021-2023 years untouched until the very end.
- The FOMC hour stays in the Truth Sheet as the biggest risk hour (17-27x normal movement), but with no direction rule.

## 2026-11-21: Review 3, and a new safety rule
- New rule (from today): if a discovery looks good overall but its last two years are already going the wrong way, we don't spend the precious test years on it. We mark it "decay-flagged" and let the live record decide. This would have warned us early on both the dairy and the FOMC rules.
- Next practical step: a DAILY RISK CALENDAR for you, made automatically from the live collector: every morning, today's Fed/ECB speeches (with time and how important the speaker is), central-bank decisions and big US releases, each with how much the market typically moves (from our proven results). This turns the research into something you can use every day, and it builds the timed record we need for the direction hints.

## 2026-11-21: Your daily risk calendar is ready
- File: reports/daily/RISK_CALENDAR_<today>.md, with every high-risk window of the next 7 days: Fed and ECB speeches (with speaker and time), FOMC and other decisions, big US releases, dairy auctions, each with what our tests measured, in New York AND Kigali time.
- Example this week: Lane (ECB) Monday 16:30 Kigali; US GDP + PCE + new-home sales Wednesday 15:30-17:00 Kigali (claims moved to Wednesday because Thursday is Thanksgiving); no Fed speeches (quiet week before the 9 December FOMC).
- To make it run by itself every morning at 06:00, open a Command Prompt and paste once:
  schtasks /Create /TN "FX Daily Risk Calendar" /TR "C:\Users\USER\Desktop\FX-Majors-trading\RUN_DAILY_RISK_CALENDAR.bat" /SC DAILY /ST 06:00 /F
  (or just double-click RUN_DAILY_RISK_CALENDAR.bat whenever you want a fresh one).

## 2026-11-21: The carry trade ("earn the interest") does not pay at retail costs (FXENG-2)
- Rule tested: every month, buy the 3 currencies with the highest interest rates and sell the 3 with the lowest (out of USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD). Rates checked against official records first.
- 2015-2025: the interest you earn was only about +1% a year (rates were near zero in most of these years). A normal retail broker takes about 0.5-2% a year in swap mark-ups, so the net was about zero or negative.
- $500 at 5:1 leverage would have ended at about $423 after 11 years, after dropping to $327 at the worst point.
- So "earn the swap" is not an income source for us at current broker costs. If you want, check your own broker's swap table: if their swaps are very close to the interest-rate differences, this changes; usually they are not.

## 2026-11-21: Your idea tested in its first form: fundamentals + technicals (FXI-16)
- Fundamentals alone (buy currencies whose central bank is raising rates faster than the Fed, monthly): about 0 after costs. The market already prices the rate cycle.
- Technicals alone (follow the last 3 months' trend): lost about 4.7% a year.
- Trend only when the rate cycle agrees: lost only about 2% a year, so it looks better. BUT trend only when the cycle DISAGREES did about the same (-2.3%). So the improvement came from trading less, not from the fundamentals knowing the direction.
- Important lesson (added to the lessons file): whenever a filter "improves" a strategy, we must also test the opposite filter. Otherwise "trading less" fools us into seeing an edge.
- Your general idea is still right; this was just the first, simplest form (monthly, policy cycle). Next I want to try it where our knowledge is strongest: inside the DAY, using the calendar of when markets are busy or quiet.

## 2026-11-21: Intraday technicals on quiet vs news days (FXI-17)
- Two classic day-trading rules, tested on EUR/USD, USD/JPY and gold (2015-2020), separately on quiet days (no big news) and news days:
  - "fade the stretch" (price far from its morning average → bet it comes back): about zero on quiet days, slightly negative on news days;
  - "trade the breakout of the 8-10 am range": NEGATIVE on news days for all three (-0.8 to -3.2 bp per trade), about zero on quiet days.
- So my guess (breakouts work better on news days) was WRONG: news days are whipsaw days. A useful practical rule: if you trade technicals, be most careful (or stay flat) on news days.
- No edge yet; the knowledge map keeps growing.

## 2026-11-21: The month-end "London fix" pattern looked perfect, then failed (FXI-18/19)
- The planned test (month's stock performance → dollar into the 4pm London fix) did not pass.
- But I spotted something that looked amazing in 2015-2020: the dollar fell into the month-end fix EVERY year, and a simple trade made about +6 pips each month-end, positive in all 6 years, on both price sources, and only on fix days (not mid-month).
- Because I found it AFTER looking, our rules said: test it once on years nobody has looked at. On 2021-2023 it failed: no dollar weakness (+0.9 bp), and the trade lost about 3 pips per month.
- This is the most important lesson of the day: even a pattern that is consistent EVERY year for 6 years can be a period effect. Without the held-back years, we would have believed it and lost money.

## 2026-11-21: Tokyo "gotobi" days: the most persistent pattern so far, but weakening (FXI-20)
- On the 5th, 10th, 15th, 20th, 25th and the last day of each month, Japanese companies traditionally buy dollars at the 9:55 Tokyo fix.
- 2015-2020: USD/JPY rose about 3 bp more than on normal days between 7:00 and 9:55 Tokyo time, EVERY year, on both price sources. A simple trade (buy 7:00, sell 9:55) made about +1.7 pips per gotobi day.
- 2021-2023 test: still positive every year (so the direction never flipped, unlike dairy, FOMC or the month-end fix), but only about half as strong, and not strong enough to pass our statistics bar. Trade about +1.3 pips per gotobi.
- Verdict: not proven, not tradable now, but the most persistent flow pattern we have found (right direction 9 years out of 9). Because the gotobi calendar is known years in advance, the live record can keep checking it cleanly (about 70 days a year).

## 2026-11-21: Your Playbook and trade journal
- reports/PLAYBOOK_DAILY_TRADING.md: what to check every morning, the risk rules, what to ignore and what to watch, each rule with the study that proves it.
- data/journal/trades.csv: log every trade (open/close time in Kigali time, instrument, direction, entry, stop, exit, size, money risked, profit/loss, setup name, notes). Delete the example row when you start.
- Run "python scripts/journal_analyze.py" any time: it shows your results inside vs outside the risky hours, by setup, by hour and by weekday, in dollars and in R (profit divided by money risked). After 30-50 trades it will show which of YOUR setups really work.

## 2026-11-21: "Currencies weaken during their own country's working hours"? Not in general (FXI-21)
- A published study (2013) said each currency tends to fall while its own country is at work. Tested for 8 currencies, 2015-2020: not true in general (the yen, Aussie and Swiss franc actually ROSE in their home hours).
- Two currencies did fit, every year: the euro (about -1.6 bp per day during European hours) and the NZ dollar. But picking 2 out of 8 after looking is not proof.
- Because this happens every day (about 250 times a year), the live record can test it quickly: a forward test is now written down (12- and 24-month checkpoints). We trade nothing before it passes.

## 2026-11-21: The London gold fix: nothing to trade (FXI-22)
- Twice a day (10:30 and 15:00 London) the official gold price is set by auction. Old studies (before 2015) found price spikes and patterns around it.
- 2015-2020: no special activity and no reversal around the fixes. Betting against the move into the fix loses about 2 bp per trade after the spread.
- The modern auction (since 2015) seems to have removed the old pattern.

## 2026-11-21: "Weekend gaps always get filled"? A myth for the major pairs (FXI-23)
- When the market reopens on Sunday evening, price often opens away from Friday's close. Many traders bet it will come back ("fill the gap").
- 2015-2020, 7 major pairs, about 300 weekends each: weekend gaps actually fill LESS often (62-74%) than the small ordinary gaps at the daily 17:00 rollover, and betting on the fill is about break-even overall (for GBP/USD it lost about 14 pips per gap).
- Only AUD/USD behaved like the belief (every year), but one pair out of seven is not proof.

## 2026-11-21: "Some hours always go up or down"? Real, but smaller than the spread (FXI-24)
- I scanned every hour of the day for 7 pairs + gold (184 combinations), 2015-2020, with strict protection against lucky findings.
- A few patterns are real and repeat every year (e.g. the Aussie and NZ dollar rise about 1 bp at 05:00 UTC, the end of their trading day), but the spread you pay is bigger than the move. Nothing is tradable after costs.
- The euro tends to dip around noon Frankfurt time, which matches the euro "home hours" lead we already test live.

## 2026-11-21: Review 4, the big insight: COST is what stands between us and the small edges
- Several small patterns are REAL and repeat every year (gotobi USD/JPY, the Aussie/NZ dollar rise at 05:00 UTC, the euro dip around noon Frankfurt). But each is smaller than the spread you pay to trade it.
- In other words: the market is efficient up to the cost of trading. Big public news is priced in minutes; only tiny recurring flows survive, and they survive BECAUSE they are too small to profit from at normal retail costs.
- What would help: your broker's real costs. If you send me (screenshot or numbers) the typical spread and any commission for EUR/USD, USD/JPY, AUD/USD, NZD/USD and gold at your broker, I can recompute whether any of these small effects becomes profitable for YOU.

## 2026-11-21: Gold "fear premium" (option prices) says nothing about next week (FXI-25)
- New information: gold option prices (the GVZ index, checked against a second source on every day).
- When gold options are expensive compared with how much gold has actually moved, the next week was NOT better (if anything slightly worse). A sudden jump in option prices also says nothing about direction.

## 2026-11-21: Weekday patterns: nothing proven, one interesting hint (FXI-26)
- No weekday is reliably up or down for any major pair or gold once we correct for testing 40 combinations.
- Hint (not proven): on Fridays, gold rose and the yen strengthened in every year 2015-2020, as if traders buy "safe havens" before the weekend. Too weak statistically to count.

## 2026-11-21: Real broker costs make the small effects even smaller
- Published costs (not Interactive Brokers): Pepperstone Razor-type accounts average about 0.1 pip spread on EUR/USD and AUD/USD, 0.2 on USD/JPY, plus about $7 commission per lot round trip (IC Markets and Exness are similar).
- Important: my tests had charged the spread but not the commission. With the commission, real costs are HIGHER than I assumed.
- After real costs, per trade on 1 lot: gotobi about +0.4 to +0.9 pips (and in 2021-2023 most of that was just the general USD/JPY uptrend); euro home-hours about +1 pip per day (but not proven); the other hour patterns lose.
- So no: cheaper broker costs do not turn these into a proven edge. The two best (gotobi, euro home-hours) stay in the live test, now with commission included in the pass rules.

## 2026-11-21: AUD/NZD and EUR/GBP "range trading" looked great, then weakened (FXI-27)
- 2015-2020: when AUD/NZD stretched far from its 120-day average, it came back within weeks, every year, on both price sources. A simple "fade the stretch" trade made about +113 pips per trade, winning 75% (24 trades). This was the best result of the whole program.
- The one-shot test on 2021-2023: the effect was about 60% weaker and not significant. AUD/NZD lost about 360 pips in 2022. EUR/GBP still pulled back every year (so 9 out of 9 years), but too weakly to prove.
- Why: 2015-2020 was a "range-bound" period for many currencies; 2021-2023 had strong trends (rate hikes). Range trading works in calm ranges and fails in trends.
- Lesson: a strategy can be real in one market climate and not in another. EUR/GBP goes on the live watch list.

## 2026-11-21: "Range-trade the neighbour crosses only when both central banks agree" — tested, no (FXI-28)
- My idea: AUD/NZD and EUR/GBP stay in a range when their central banks move together, and trend when one moves away (like 2022).
- Test: the pull-back was the same whether the banks agreed or not (AUD/NZD), and for EUR/GBP it was even stronger when they disagreed. So the idea is wrong, even though it sounded very logical.
- This is your "fundamentals as a filter" idea in a second form; again the "opposite filter" check protected us from a nice-sounding story.

## 2026-11-21: "Know the market climate and switch strategy" — the first version failed (FXI-29)
- I used a well-known measure (the variance ratio) to decide each day whether a currency is in a "range" climate or a "trend" climate, then range-traded or trend-followed accordingly.
- Result: the switching strategy lost (-0.5% a year), and was even worse than simply always range-trading (+1.4% a year in 2015-2020, which is the same range-era effect that faded later).
- So this climate measure doesn't tell us when to switch. Other climate measures (volatility, interest-rate cycles) are possible but must be tested the same honest way.

## 2026-11-21: Range trading works better AFTER volatile periods, not calm ones (FXI-30)
- My idea: range-trade only when the market is calm. Result: the opposite. Range trading on the 7 major pairs made about +1.1% a year in turbulent periods vs +0.35% in calm ones (2015-2020). This matches research saying that after sharp moves, prices overshoot and come back more.
- Important truth about our data: a strategy that makes a modest steady return (Sharpe about 0.4) needs about 20 years of data to PROVE it statistically. We have 11 years of prices, so history alone can never prove such a strategy. Only a long live record can. So this one goes straight into the live tests (now 6).

## 2026-11-21: "Fade the spike" loses money (FXI-31)
- When price moves sharply in 30 minutes, many traders bet it will snap back, especially if there was no news. Tested on about 1,300 such spikes per instrument (EUR/USD, USD/JPY, GBP/USD, AUD/USD, gold), 2015-2020.
- Result: spikes do NOT snap back within the next hour; they continue slightly (more so when there was news). Betting against them lost 1.4-3.2 bp per trade, every single year, on every instrument.
- Practical rule (added to the Truth Sheet): don't fade sharp intraday spikes.

## 2026-11-21: "Follow the news spike" failed on 2021-2023 (FXI-32)
- In 2015-2020, sharp moves that came with news kept going for an hour on all 5 instruments (gold +8.7 bp). Tested once on 2021-2023: gone (gold +0.8 bp; following the spike lost about 3 bp per trade overall).

## 2026-11-21: The gold/silver ratio does not "snap back" (FXI-33)
- Idea: gold is usually worth about 75-80 ounces of silver. When it gets far from normal, bet on it coming back (sell the expensive metal, buy the cheap one).
- First I downloaded silver for 2019-2020 and checked all 2015-2020 silver data:
  - it matches the World Bank's official monthly silver prices within 0.2% typically;
  - no duplicates, clean spreads;
  - one stuck quote found (7 April 2020, 11 minutes) that does not affect a daily study.
- Result: in 2015-2020 the ratio did not come back over the following month. The trade lost about 1.4% per trade after costs, 23 trades, and lost badly in 2020 (the ratio shot above 120 during COVID and stayed stretched).
- Silver is also expensive to trade (about 0.4% round trip), much more than gold or currencies.
- Rule for the Truth Sheet: the gold/silver ratio is not a rubber band; don't trade it as one.

## 2026-11-21: Your "enter, stop, let it run, add when winning" plan, tested honestly (FXI-34)
- Rules: every day at the New York close, if not in a trade, enter in the direction of the last 20 days. Stop at 2 × the normal daily range. Trail the stop as price moves your way. Add one more position each time price moves another normal day's range in your favour, up to 4 positions. Costs: spread, $7 commission, and overnight financing.
- 8 markets (7 major currencies + gold), 2015-2020, 616 trades.
- Result: about −0.26 of the risked amount per trade. And the important check: **the same rules with a coin-flip direction lost a bit less (−0.19).** So picking the direction from the trend was no better than flipping a coin.
- Adding to winners made it worse (without adding: −0.11), because many "adds" happened just before a pull-back hit the tighter stop.
- How it would feel: you win only 14% of trades. Wins are big (+5 times your risk on average, best +21), but you'd once have had **84 losing trades in a row**. That is very hard to live through.
- Lesson: your plan has exactly the right *shape* (small losses, big wins), but the shape is not the edge. The edge has to come from WHERE and WHICH WAY you enter. If the entries are no better than a coin flip, no stop or add rule can save it. We now look for entries that beat a coin flip first, and only then add your stop / trail / add rules on top.

## 2026-11-21: 12 classic chart entries + your exit plan, each vs a coin flip (FXI-35)
- I took 12 well-known daily entries (20- and 55-day breakouts, the 50/200 moving-average cross, RSI-2 pullbacks, Bollinger bands, NR7 and inside-day breakouts, the prior-week high/low break, fading 3-day streaks, following or fading big days, the "squeeze") and gave each your stop / trail / add-to-winners exit. Each was compared with a coin-flip direction on the *same days*.
- Result: none passes. Breakouts and trend entries were no better than (or worse than) a coin flip. The 50/200 cross was the worst.
- The only entries better than a coin flip were the "buy the dip / sell the rip" ones (Bollinger, fade a 3-day streak). That is the same 2015-2020 "range market" effect we already saw fading in 2021-2023, and even they didn't make reliable money.
- So: textbook chart entries + good money management = no edge on daily currencies and gold.

## 2026-11-21: Does good news about a country push its currency up tomorrow? No, slightly the opposite (FXI-36)
- I used our world-news database (GDELT, every 15 minutes, 2015-2020) to measure each economy's news "mood" each day, and asked whether a better mood today means a stronger currency tomorrow.
- Result: no. If anything the **opposite**: currencies with improving news mood fell slightly the next day, in all 6 years (strongest for the Swiss franc, pound, yen and Canadian dollar).
- But it's small. Trading it every day costs more than it earns, and a slower 5-day version is about zero after costs.
- Because this reversed pattern wasn't my prediction, I've locked a separate test on 2021-2023 and started downloading that news data (free; it runs in the background and takes a while). Even if the pattern holds, it's more a "fact about markets" than a money-maker.
- Practical rule: don't buy a currency just because its news is good.

## 2026-11-21: Does a rush of ordinary people reading about gold mark a top? Not reliably (FXI-38)
- Idea (thinking like the other side of the trade): when the public suddenly reads a lot about gold or a currency on Wikipedia, late buyers are arriving, so the move may be ending.
- Data: free daily Wikipedia page views for "Gold", "Gold as an investment" and the 8 currencies. Checked first: complete, no gaps, a few odd one-day spikes (some real, like the day after the Brexit vote, some look like automated traffic).
- Result: for gold, more attention was followed by slightly weaker gold in each year 2015-2020, but not strongly enough to pass. And on the very biggest attention days gold actually kept rising the next week (+0.8%), so betting against those days lost money. For currencies, nothing.
- Wikipedia traffic turns out to be only loosely linked to what these markets do on the day. Not an edge.

## 2026-11-21: Round numbers (1.1000, 150.00, $1,800): do they act as walls? No (FXI-39)
- Many traders believe round prices are "support/resistance" where price bounces, because people put take-profit orders there. Research on a real bank's order book (Osler, 2003) found exactly that clustering, plus stop-loss orders just beyond, which push price faster once broken.
- Tested on about 1,000-2,000 round-number touches per market (EUR/USD, GBP/USD, AUD/USD, USD/CAD, USD/JPY, gold) in 2015-2020, compared with ordinary price levels touched the same way.
- Result: round numbers do NOT make price bounce. If anything, price goes a little further through them (about 0.02%), consistently on EUR/USD, USD/JPY and gold. That fits the "stops sit beyond round numbers" story.
- But the effect is tiny: betting on a bounce lost money, and betting on the break-through also lost after costs.
- Practical rule: don't place trades just because price is at a round number, and don't put your own stop just beyond one (that's where everyone's stops get hit).

## 2026-11-21: The dollar before Fed meetings: the closest we've come, but not proven (FXI-40/41)
- Research (Lucca-Moench 2015; Mueller et al. 2017) says investors are paid for holding risk into Fed decisions. My test: does the dollar weaken in the 24 hours before each scheduled Fed decision (2 pm New York)?
- **2015-2020 (47 meetings): yes, clearly.** The dollar fell about 0.14% on average in those 24 hours, against about zero on ordinary days at the same time. It happened in all 6 years, on both data sources, against all 7 currencies. Shorting the dollar for those 24 hours made about +0.12% per meeting after costs, winning 64% of the time.
- **The real test, 2021-2023 (24 meetings), used only once: it just missed.** The dollar still fell (−0.085%, about 60% of the earlier size; 2 of 3 years), but the statistics came in at p 0.07 against the 0.05 bar we fixed in advance. So by our rules it is **not an edge yet**.
- What happens now: I've locked it as a live forward test (F7) from 1 December 2026. There are only 8 Fed meetings a year, so the verdict comes around 2029. I will not use the 2024-2025 data to "rescue" it.
- Even if real, it's small: about 8 trades a year at about +0.1% each. A helpful lean ("don't be long the dollar into a Fed meeting"), not an income source.

## 2026-11-21: Does the dollar also weaken before jobs and inflation reports? Only a little (FXI-42)
- Following the Fed result, I tested the same 24-hour "before the news" window for the US jobs report (63 cases) and the inflation report (65 cases), 2015-2020.
- The dollar leaned weaker before both (−0.04% and −0.07%), but much less than before Fed meetings and not consistently from year to year. Neither passes.
- So the pre-Fed dollar weakness looks special to the Fed (that matches the research on stocks, where the pre-news drift exists only before Fed meetings). The Fed version stays in the live forward test (F7).

## 2026-11-21: The euro before ECB meetings: passed one tough test, failed the next (FXI-43/44)
- In the 2015-2020 data I noticed the euro tended to rise in the 24 hours before ECB (European Central Bank) decisions. Because I noticed it after the fact, it had to pass on years it had never seen.
- **2021-2023 (24 meetings): it passed.** The euro rose about +0.11% before meetings vs about 0 on ordinary days; confirmed on a second data source; two meetings in three were up.
- **2024-2025 (14 meetings): it failed.** The euro was slightly *down* before meetings.
- My reading: the 2022-2023 strength was probably markets expecting the ECB to keep raising rates (the hiking cycle), an "era" effect, not a permanent pattern. That's exactly why we demand two separate held-out tests.
- It's now a live forward test (F8). Not an edge.

## 2026-11-21: Does gold get "pinned" to popular strike prices on options-expiry day? No (FXI-45)
- On the day gold options expire, dealers' hedging can pull prices toward popular strikes like $1,800 or $1,825 (this happens in stocks). Tested on all 72 gold expiry days 2015-2020.
- Result: no pull. Gold drifted slightly *away* from $25 levels on expiry days, and trading toward them lost money.
- (A first check showed the SNB intervention idea was already tested earlier, with nothing found, so I didn't repeat it.)

## 2026-11-21: Does gold rise at night (Asia) and fall in New York? A little, but you can't trade it (FXI-46)
- 2015-2020: gold gained about 6% a year during Asian hours and 6% during European hours, and *lost* about 4% a year during New York hours. Asia beat New York in 5 of 6 years, but not strongly enough to pass our bar.
- Trading it (buy gold every evening, sell every morning) costs about 0.036% a day in spread and commission, more than the effect, so it lost money.
- Useful only as a small habit: if you ever buy gold to hold, New York hours have tended to be the cheaper time to buy.

## 2026-11-21: The daily 4 pm London "fix" leaves no trace to trade (FXI-47)
- Every day at 4 pm London, a benchmark rate is set that big companies and funds trade at. Research found that banks moved prices just before it, and prices bounced back after it.
- On ordinary days in 2015-2020 (about 1,300 days × 7 currency pairs): no bounce-back at all, and betting on one lost money on every pair.
- The likely reason: after the 2013-2014 scandals, the fix was reformed in 2015 (a longer window), which removed this footprint. A good example of a published edge that disappeared once everyone knew about it.

## 2026-11-21: Progress check, and one decision for you
- 0 edges confirmed so far. Two "leans" (the dollar before Fed meetings, the euro before ECB meetings) are now in live forward tests.
- The one big kind of information we have never had: **what other traders are actually holding** (how many retail traders are long or short, where their orders sit). That's the "other side of the trade" directly.
- Dukascopy shows this, but its rules forbid downloading it automatically, and it only keeps about a month, so I won't use it.
- **Your decision:** OANDA (a large broker) gives its API users position and order-book data. If you open a free OANDA demo account and create an API key (kept only on your computer), I could check how much history it offers and test whether retail positioning predicts moves. No personal information would be sent by me. If you'd rather not, I continue with other ideas.

## 2026-11-21: Gold ETF buying today: does it push gold up tomorrow? Only a whisper (FXI-48)
- The biggest gold fund (GLD) reports every day how many tonnes of gold it holds. When investors pour money in, the fund must buy real gold, so maybe gold keeps rising the next day.
- Checked the data first (clean: holidays marked, no errors). Same day: yes, holdings and gold move together strongly. Next day: gold rose slightly after inflow days in 5 of 6 years, but too weakly to pass, and a trade on big inflow days made only about +0.02% per trade after costs. 5 days later: nothing.
- So by the time the fund reports its buying, gold has already moved. Not an edge.

## 2026-11-21: Gold ETF "premium" signal: passed one test, failed the next (FXI-49/50/51)
- When the gold fund GLD trades above the value of its gold (a "premium"), its dealers profit by creating new shares and buying real gold. So maybe gold rises in the following days.
- The next-day test I registered failed. A 5-day version looked good in 2015-2020, but I hadn't registered it (my script printed it by accident from the previous study), so I treated it as a "found after the fact" idea that had to pass on unseen years.
- **2021-2023: passed** (gold stronger after a premium, all 3 years; about +0.31% per 5-day trade after costs).
- **2024-2025: failed** (positive in 2024, negative in 2025).
- That's twice today that an idea passed one unseen period and failed the next. That's why we insist on two. It's now a live forward test (F9). Not an edge.

## 2026-11-21: After a stock-market crash day, do the yen, franc or gold keep rising? No (FXI-52/53)
- Common belief: after stocks fall sharply, "safe havens" (Japanese yen, Swiss franc, gold) keep rising the next day as investors cut risk.
- 2015-2020 (60 sharp-drop days): no. The yen gained only a little, the franc fell slightly, and gold actually **fell** about 0.3% the next day (possibly people selling gold to cover losses).
- That gold drop wasn't my prediction, so I tested it once on 2021-2023: gone (gold did the same as on normal days).
- So neither "buy safe havens after a crash" nor "sell gold after a crash" works the next day.

## 2026-11-21: Connecting FX knowledge to the Nasdaq strategy (ODM1-T)
- I used what we learned in FX (when the Fed shakes markets, and overnight "fear" moves in gold and the yen) to check whether ODM1-T (follow the strong Nasdaq opening move) does better or worse on those days. MNQ data from Databento only, 444 trades 2020-2025.
- **Fed decision days (15 trades): ODM1-T lost on average (−0.20 R vs +0.15 R on other days).** Days when the Fed Chair speaks during the trade (9 trades): also worse (−0.33 R). Both were worse in 2020-22 AND 2023-25. That matches the earlier finding that ODM1 does worse on big-news mornings: a Fed shock in the middle of the day breaks the morning trend.
- But 15 and 9 trades are too few to prove it (not significant after correction). So: not a rule, just a watch-point for the live record.
- Overnight fear moves in gold or the yen: no effect on ODM1-T.
- Practical: if you ever trade ODM1-T live, Fed decision days and Fed Chair speech days are the ones to watch (or sit out). The difference is small in money (about +0.5 R a year).

## 2026-11-21: The fair trend test over 1999-2014: trends WORKED until 2008, then stopped (FXI-55)
- You asked why we see trends on charts but find no edge. Our earlier trend tests only used 2015-2020 (a sideways period), so I tested a long, completely fresh period: 1999-2014 (official Federal Reserve daily rates, checked against our other data first).
- **Classic trend-following** (each month, follow each currency's 12-month direction): it did beat random directions, but after costs it made only about +1.5% a year, with a −28% worst drop. **It made money in 2000-2008 almost every year (best +15% in 2003), and lost in almost every year since 2009.**
- **Your system** (stop, trail, add to winners): about +0.13 of the risk per trade vs +0.03 for a coin flip, close to significant, again with all the profit in 2001-2008.
- So you're right that trends exist and were tradeable: before 2009. Since then, the big currencies trend much less cleanly (central banks keep rates low and similar, so fewer big, steady moves). That's why our 2015-2020 tests failed.
- Not an edge for today, but an important truth.

## 2026-11-21: US bond auctions and the yen: the market learned to be faster (FXI-56/57)
- When the US Treasury sells bonds (1 pm New York) and demand is strong, US yields fall and the dollar weakens against the yen. Question: does USD/JPY keep moving after the first few minutes (so a normal trader could catch it)?
- **2015-2020 (281 auctions): yes.** After the first 3 minutes, USD/JPY kept drifting in the expected direction until 2 pm, in all 6 years, on both data sources.
- **2021-2023 (181 auctions, tested once): no.** The first 3 minutes now carry an even bigger reaction, and nothing is left after that.
- So this one was real but has been "competed away": by 2021 the market priced it within minutes. Not an edge.

## 2026-11-21: Oil and the Canadian dollar: they move together, but oil doesn't "lead" (FXI-58), and a bug I caught
- Canada exports oil, so maybe the Canadian dollar follows oil with a delay (a day or a week). Tested on 1999-2014 with official daily data.
- My first run showed a spectacular weekly effect (worked in 15 of 16 years!). That was too good, so I checked the code and found a mistake: my "next week" price was accidentally taken from *before* the oil week had finished, so I was partly using the future. Fixed it.
- Corrected result: no delay at all. Oil and the CAD move together on the same day (very strongly), but after that oil tells you nothing about where the CAD goes next.
- Lesson recorded so the same mistake can't happen again. This is exactly why "too good to be true" results always get checked before anything else.

## 2026-11-21: Our most consistent FX finding yet: the yen on Japanese holidays (FXI-59/60/61)
- Background: on Japanese "gotobi" settlement days, the dollar rises against the yen in the Tokyo morning, because Japanese importers buy dollars at the 9:55 am Tokyo "fix" (forward test F1).
- Check: on Japanese public holidays there is NO Tokyo fix. If the theory is right, that morning dollar buying should vanish. **It does**: on holidays the dollar actually *falls* against the yen in the Tokyo morning (07:00-09:55 Tokyo time). That supports the gotobi explanation.
- That "falls on holidays" pattern was new, so I tested it on unseen years:
  - **2021-2023: passed strongly** (dollar −0.055% vs +0.010% on normal days; all 3 years; both data sources).
  - **2024-2025: same direction in both years** (−0.034% vs 0%), but too few holidays (27) to be statistically sure.
- So it's consistent across 2015-2025, and it has a sensible reason. **But it's small**: about 15 holidays a year, about +0.02-0.04% per trade after costs. A real but tiny effect.
- Before any money: check the real broker spread at that hour (07:00 Tokyo = 23:00/00:00 Kigali, close to the daily rollover, when spreads widen). It's now a live forward test (F10).

## 2026-11-21: Two checks on the "local business flows" idea (FXENG-3, FXI-62)
- **Real costs for the Japan-holiday yen trade:** at real broker prices the cost is about 0.02% per trade; the trade still made about +0.028% per trade over 2015-2025, but only +0.005% in 2024-2025. That's about $40 a year on a $10,000 position: real but tiny.
- **Euro and NZ dollar on their holidays:** on normal days both tend to weaken during their own business hours (local importers selling them). On their public holidays, both instead *rose* (euro +0.05-0.08%, kiwi +0.01%). That fits the "importers are away" explanation, but there are only about 20 holidays each, so it's not proven.
- Together with the yen result, there's a consistent picture: **local commercial money flows move currencies a little during home hours, and those flows switch off on holidays.** The effect is real-looking but small, smaller than what a retail trader can earn after costs, except perhaps the yen holiday trade, which is in the live forward test (F10).

## 2026-11-21: The "Tokyo fix calendar" as one strategy, at real costs: breaks even, not tradable (FXENG-4)
- I combined the two frozen pieces (buy USD/JPY on gotobi mornings, sell on Japanese-holiday mornings) into one plan and priced every trade at the real broker bid/ask plus commission, 2015-2025.
- 921 trades (84 a year): about +0.005% per trade, basically zero. The gotobi part's effect (+0.02%) is the same size as the cost of trading it (about 0.02%), so it earns nothing; only the holiday part earns a little (15 trades a year). 2024-2025 was negative.
- On a $10,000 position: +$499 in 11 years, with only 5 good years out of 11.
- Bottom line: we found a REAL cause (Japanese importers' dollar buying at the 9:55 fix), but it moves the price by about one spread, so a retail trader can't make money from it. That's the honest state of FX: the effects we can prove are smaller than the costs.

## 2026-11-21: Gold's "autumn season" (September and November): close, but not proven (FXI-64)
- Research says gold tends to rise in September and November (Indian festival and wedding-season buying). Monthly trades cost almost nothing, so this is the kind of bigger move we're now looking for.
- I first checked gold prices back to 2003 against the World Bank (match within 0.1% typically).
- 2003-2014: September + November averaged +2.3% a month vs +0.5% in other months. That's the right direction, in 8 of 12 years, but just short of our bar (p 0.09).
- And the worry: holding gold only in Sep/Nov made money every year 2003-2010, then **lost in 2011, 2013 and 2014** when the big gold boom ended. So it may just be the boom era, not a reliable season. Not an edge.

## 2026-11-21: The "dollar weakens before Fed meetings" lean, checked on 2008-2014: mostly a crisis thing (FXI-65)
- Our F7 lean (the dollar weakens in the day before Fed decisions) passed 2015-2020 and just missed 2021-2023. I checked it on 2008-2014, which no test had used.
- On average: yes, the dollar weakened before meetings (−0.14%, the same size). BUT nearly all of that came from 2008-2009, the financial crisis, when the Fed was slashing rates and printing money; in 2010-2014 it was about zero.
- So this lean shows up in turbulent periods and vanishes in calm ones. It stays in the live forward test, but I trust it less now.

## 2026-11-21: The gold-fund premium signal: our most promising FX/gold finding so far (FXI-66)
- Signal: when the gold fund GLD closes at a premium to the gold it holds, gold has tended to rise over the next 5 days (dealers create new shares and buy real gold).
- New check on 2005-2014 (years never used before; gold prices checked against the World Bank first): **passed clearly**, in 9 of 10 years (only 2013, the gold crash, went the other way). It also works with nearby settings (40-120 day windows, 5-10 day holds), so it isn't a fluke of one number.
- Full record: works in 2005-2014, 2015-2020 and 2021-2023; **failed in 2024-2025**. So three periods good, the most recent bad.
- As a trade: about 17 trades a year, about +0.28% per 5-day trade before overnight financing. Next I'll subtract the broker's overnight financing for holding gold 5 days and show you the realistic yearly money.
- Still not an "edge" by our rules (the latest years failed, and the live forward test hasn't started), but this is the best candidate FX/gold has produced.

## 2026-11-21: The gold-fund premium trade with ALL real costs (FXENG-5)
- I priced every trade 2005-2025 like a real gold CFD account: spread, commission, AND overnight financing for holding 5 days.
- About 15 trades a year. Total on a $10,000 position: **+$4,457 over 21 years (about $210 a year)**, 12 of 21 years positive, worst drop −$2,352.
- Important check: gold rose a lot over these 21 years, so any "buy" looks good. Compared with buying or selling on random days, the signal is genuinely better on both sides (about +0.3% better on buys, +0.24% better on sells). So the information is real.
- But the money is modest and bumpy. With leverage you'd scale both the profit and the drawdowns.
- Honest status: the best FX/gold signal we have, real information, but small and lumpy. It's in the live forward test (F9). I would not trade it with real money yet.

## 2026-11-21: FIRST FX/gold-programme signal to pass both tests: the gold-fund premium predicts SILVER (FXI-67)
- Idea: when the gold fund GLD trades above the value of its gold (a premium), investors are piling into precious metals; silver tends to follow over the next 5 days.
- I first checked our silver data year by year against the World Bank: 2003-2005 is broken (fake price spikes), so I only used 2006-2025.
- **Discovery 2006-2014: passed** (8 of 9 years).
- **The one-time check on 2015-2025 (never used for silver): passed too**, 9 of 11 years, including 2024 and 2025, the years the gold version failed.
- With ALL real costs (spread, commission, overnight financing): about 15 trades a year; on a $10,000 position about **+$10,000 over 20 years (about $500/year)**, 14 of 20 years positive, worst drop about −$4,100. Compared with buying/selling silver on random days, the signal is clearly better on both sides.
- Honest caveats: it's lumpy (big good years, some bad years like 2022 −$3,400); silver is volatile; and the trade returns in 2015-2023 were weak even though the overall statistics passed.
- Status: **statistically supported, the best FX/gold result we have.** Before any money: check a real broker's silver CFD (lot size, spread, overnight swap), and run it on the live forward record (F11, from 1 December).

## 2026-11-21: The silver signal passed its robustness checks (FXI-67)
- All 18 nearby versions (different look-back windows and 3/5/10-day holds) are positive in both 2006-2014 and 2015-2025. Over 2006-2025 the statistics are very strong (t 3.6).
- It doesn't depend on wild periods (still strong after removing 2020 and the 2025 silver squeeze), works on both premium and discount days, and still works if you enter an hour later (10:30 instead of 09:30 New York = 17:30 Kigali in winter).
- Broker reality (IC Markets public page): silver spread about $0.03/oz plus $3.50 per lot per side; micro-lots (0.01) allowed; metals pay triple overnight swap on Wednesdays. That matches the costs I used.
- How you'd use it (once it passes the live test): each evening check GLD's premium (SPDR publishes it daily); if it's unusually high (z above 1.5) buy silver next morning and hold 5 trading days; if unusually low, sell silver for 5 days. About 15 trades a year.
- Still: no real money until the live forward record (F11) confirms it. It's the best candidate we have in FX/gold.

## 2026-11-21: Daily silver/gold signal tool built (for the live record), and what it means for a small account
- New one-click tool: **RUN_GLD_PREMIUM_SIGNAL.bat** (in FX-Majors-trading). Each evening it downloads GLD's official daily file, computes the signal exactly as in the research (checked: 100% identical on 2,511 past days), and prints BUY / SELL / NO TRADE for silver (and gold) for the next morning. It places no trades; it records each day so the live forward test is clean.
- Today: no trade (premium normal).
- Size reality: silver moves a lot. One small position of 50 oz (about $1,900 of silver; one 0.01 micro-lot at many brokers) would have earned about $95 a year, with worst drops of about −$790. To keep that drop under 25% of the account you'd want about $3,100. With $200-500, only a 10 oz position fits (about $19 a year).
- So: the signal is real and the best we have in FX/gold, but at small account sizes the money is small. That's honest.

## 2026-11-22: The gold-fund premium also predicts the Australian dollar (FXI-68)
- Australia is one of the world's largest gold producers, and its dollar tends to move with gold. Test: does the GLD premium predict AUD/USD over the next 5 days?
- 2005-2014: yes (7 of 10 years). 2015-2025 (checked once): yes again, but weaker (7 of 11 years; just inside the bar we set in advance).
- In money it's small for the AUD (about +0.07% per trade lately). But it matters as evidence: the GLD premium now predicts gold, silver AND the Australian dollar on years it was never tuned on. That makes it much more likely to be a real signal of precious-metals demand, not luck.
- Silver remains the best way to use it (F11). All three are in the live forward test from 1 December.

## 2026-11-22: Why the gold-fund signal works: the cause is confirmed (FXI-69), plus a progress check
- The explanation was: when GLD trades above its value, dealers create new fund shares and buy real gold for it over the next days, and that buying lifts gold (and silver and the Aussie dollar with it).
- Test: if that's true, a high premium must be followed by GLD's gold holdings growing. **It is**: after big premiums, holdings grew +0.34% the next week vs +0.04% after big discounts; strongly significant over 21 years (14 of 21 years).
- So we now have something rare: a signal that (1) passed on years it was never tuned on, for silver, gold and the AUD, (2) survives all real costs, (3) is robust to settings, and (4) has its cause confirmed in separate data.
- Progress check (about 30 studies since the last one): this GLD-premium family is our first real FX/gold finding. Everything else was either too small (Tokyo fix effects), period-specific, or nothing. Biggest missing piece: data on what other traders hold (your OANDA demo decision).
- Next: the live forward record from 1 December (run RUN_GLD_PREMIUM_SIGNAL.bat each evening, or I can run it), and a search for similar "fund dealer buying" signals elsewhere.

## 2026-11-22: Commodity-index "roll days" don't push spot gold (FXI-70)
- Big commodity index funds must swap their gold futures on fixed days (5th-9th business day of Jan, Mar, May, Jul, Nov). That's forced trading, but it mostly affects the futures contracts themselves.
- 2006-2014: spot gold was actually slightly *stronger* in those windows, not weaker. No effect on the gold price you'd trade as a CFD. Not an edge.

## 2026-11-22: Your stop/trail exit on the silver signal, and an honest caveat (FXENG-7)
- I tried 4 exits for the silver signal, chose on 2006-2014 and checked once on 2015-2025: hold 5 days, hold 10 days, your stop + trail, and your stop + trail + add to winners.
- Your stop/trail versions are clearly worse (2015-2025: −1.2% and −1.5% per trade; with adding, the worst drop on $10k was −$30,000). Silver swings so much day to day that the stops get hit before the effect arrives. **The simple 5-day hold stays.**
- The caveat I must tell you: the 5-day trade itself was only about break-even after costs over 2015-2023 (+0.06% per trade for 2015-2025, carried by 2024-2025). The statistics pass (higher premiums really do mean higher silver later, on average), but the "trade only the strong signals" version earned money mainly in 2006-2014 and 2024-2025.
- So: a real signal, but its money-making is not proven for normal years. The live forward test (F11) is the judge. New lesson recorded: "a significant relationship isn't the same as a profitable trade."

## 2026-11-22: Using the gold-fund signal all the time (not just on extreme days) (FXENG-8)
- I held a silver (and gold) position every day, sized by how strong the GLD signal was, with all real costs.
- The signal beat random signals in EVERY period for both metals, so the information is definitely real.
- But after costs (rebalancing about 20 times a year plus overnight financing) the result is mixed: silver +5% / −9% / −1% / +25% a year in 2006-14 / 2015-20 / 2021-23 / 2024-25; gold +1% / +7% / +5% / −4%. No version made money in every period.
- Honest bottom line on the GLD signal: a genuine discovery about how gold-fund buying moves metal prices, but for a retail trader paying spreads and overnight fees it's marginal and period-dependent. The live test (F11/F9/F12) will show whether it pays going forward.

## 2026-11-22: Gold at month-end: nothing special (FXI-71)
- Big funds rebalance at month-end, so maybe gold moves in a particular way in the last 3 days of each month. 2006-2014: no, gold at month-end behaved like any other 3-day stretch. Not an edge.

## 2026-11-22: EUR/GBP reversion on 1999-2014: not there (FXI-72); full summary written
- The EUR/GBP "returns to normal" pattern (forward test F5) did not exist in 1999-2014; it was a 2015-2020 thing. AUD/NZD showed a weak, steady reversion, too small to trade.
- I wrote a one-page summary of everything so far: reports/SUMMARY_FINDINGS_2026-11-22.md

## 2026-11-22: "Turbulent markets snap back" (F6) on 1999-2014: no (FXI-73), and a big-picture lesson
- The rule that bets on stretched currencies returning to normal after turbulent periods lost money in 1999-2014 (−0.7% a year; −14% in 2008 alone).
- Put together with the trend test: **in the 2000s currencies trended (trend-following won, reversion lost); in 2015-2020 they ranged (reversion won, trend lost).** Neither style works across all eras, and you can't know in advance which era you're in. That's a key reason simple chart strategies keep failing on the big currencies.

## 2026-11-22: Can interest-rate gaps tell us when to follow trends vs fade them? No (FXI-74)
- Idea: when central-bank rates are far apart, currencies trend; when they're close together, they range. So switch between trend-following and fading based on how far apart rates are.
- 1999-2014 (official OECD rates, checked first): the direction was slightly right (trend-following a bit better when rates were far apart), but weak, and the switching strategy lost money (−0.4% a year), worse than just trend-following. Not an edge.

## 2026-11-22: Gold's "night effect" doesn't hold in 2006-2014 (FXI-75)
- In 2015-2020 gold tended to rise in Asian hours and fall in New York hours. In 2006-2014 (checked fresh) it was different: New York hours were strongly UP (+10% a year) and European hours down. So the "buy gold in New York hours" hint was just a 2015-2020 pattern. Removed from our timing tips.

## 2026-11-22 morning: the laptop slept overnight
- Your computer went to sleep from about 01:30 to 06:55 Kigali time, so the news collector missed about 5.7 hours (logged). Everything restarted on its own when it woke.
- Tip: if you want the collector to run 24/7, set Windows power settings to "never sleep when plugged in" (Settings → System → Power → Screen and sleep).
- The old USD/JPY download (2006-2014, for re-checking the Tokyo effects) is about 35% done; the data server is slowing us down a lot, so it may take many more hours. It keeps going in the background.

## 2026-11-22: The Tokyo "gotobi" effect confirmed on 2006-2014, but still too small to trade (FXI-76)
- I downloaded 9 more years of USD/JPY minute prices (2006-2014) and checked them first: clean, matching the Federal Reserve's official rate within 0.05% on average.
- **Gotobi days (Japanese settlement days): the dollar rose in the Tokyo morning again**, more than on normal days, in 6 of 9 years, statistically significant. So this is now confirmed in two separate decades: a real fact about Japanese importers buying dollars at the 9:55 fix.
- **But as a trade**, after the real spread and commission, it makes only about +0.01% per trade, basically nothing.
- The Japanese-holiday pattern (dollar falls) did NOT show clearly in 2006-2014, so I trust that one less.
- Lesson again: a real, explainable effect can still be smaller than the cost of trading it.

## 2026-11-22: Bond auctions and the yen, 2012-2014 (FXI-77)
- With the new older USD/JPY data I checked whether the "yen keeps moving after US bond auctions" pattern also existed in 2012-2014. It did, a little (right direction in all 3 years, just short of our bar).
- So the story is: a real pattern from about 2012 to 2020 that the market then learned to price within minutes (gone by 2021). A good example of an edge that got competed away. Nothing to trade today.

## 2026-11-22: Fed speeches move the dollar more, checked on 2009-2014 too (FXI-78)
- I downloaded all 515 Fed speeches from 2006-2014. Problem found first: the Fed's own archive has no time of day for 2006-2008 speeches, so I could only use 2009-2014.
- Result: after Fed policy speeches the yen-dollar moved about 9% more than usual (the same size as in 2015-2025), in 4 of 6 years, and non-policy speeches showed almost nothing. That's consistent, but with only 68 speeches on one currency pair it's not statistically certain.
- Practical meaning is unchanged: Fed policy speeches (especially the Chair's) are moments of extra movement. Good to know for safety (wider stops or smaller size), not a direction signal.

## 2026-11-22: Does a "hawkish" Fed Chair push the dollar up? Not in 2009-2014 (FXI-79)
- In 2015-2020 a more hawkish-than-usual Chair speech was often followed by a stronger dollar (a hint, only 24 cases). On 2009-2014 (Bernanke and Yellen, 19 speeches) there was no such pattern (if anything slightly the other way).
- So reading the Chair's tone for direction is not reliable. The useful fact remains: Fed speeches bring extra movement, not a predictable direction.

## 2026-11-22: The old euro data download is paused
- Dukascopy's data server stopped answering us (our internet is fine; it's probably limiting us after the big yen download). I stopped instead of hammering it, and will try again later, slowly. The euro test waits until then.

## 2026-11-22: Confirmed in a second decade: Fed speeches make GOLD move more (FXI-81)
- 2009-2014 (fresh years): after Fed policy speeches, gold moved about 19% more than usual in the next hour, in all 6 years; after the Chair's speeches about 38% more. Speeches without policy content: no effect.
- 2015-2020 showed the same (+18%). So this is now one of our most solid facts (grade A).
- How to use it: on days the Fed Chair or a Governor gives a policy speech, expect bigger gold swings in the hour after. If you hold gold, use a wider stop or a smaller size then, or wait until after the speech to enter. It does NOT tell you the direction.

## 2026-11-22: Does a hawkish Fed speech push gold down? Not reliably (FXI-82)
- 2009-2014: no. If anything the opposite sign, and not consistent across years. So Fed speeches tell you gold will move MORE (confirmed, grade A), but not WHICH WAY.
- (Also today: full week/month/year statistics of the gold-fund premium strategy, in reports/GLD_PREMIUM_STRATEGY_STATS_2026-11-22.md.)

## 2026-11-22: Bitcoin ETF inflows don't predict bitcoin (FXI-84)
- Same idea as the gold fund: when money flows into BlackRock's bitcoin fund (IBIT), the fund must buy bitcoin. Does bitcoin then keep rising for days?
- 2024-2025: no reliable effect. The inflows mostly FOLLOW bitcoin's recent rises (people buy after it goes up), so they don't tell you anything new. Unlike gold, there's no delay in the buying that a trader could ride.

## 2026-11-22: Your "scan for what can kill the trade" plan, tested (FXI-85)
- Plan: before London opens, mark the Asian high/low; enter on a break between 08:00-11:00 London; ALWAYS a stop (half the normal daily range), sized so a stop = $15; trail the stop to catch big moves; skip "danger days" (Fed, ECB, BoJ, big US data, holidays) and exit 30 minutes before any danger event while in a trade. Gold, EUR/USD, USD/JPY, 2015-2020, 3,606 trades, real costs.
- What we learned:
  - Danger days are a bit worse (−0.04 R per trade vs −0.01 R on clear days), so your instinct is right: they do hurt. But the difference is small and not reliable.
  - Skipping them helps no more than skipping random days, so most of the "improvement" is just trading less.
  - Exiting before events didn't help.
  - 73% of London sessions have some danger event (US data or a Fed speech), so a strict "only clear days" plan trades only about 1 day in 4.
  - The full plan made about −0.01 R per trade: roughly break-even, not a winner. Gold was the best (+0.05 R per trade, about +$39 a year at $15 risk), EUR/USD the worst.
- The key lesson (again): avoiding danger reduces damage, but the entry itself has to have an edge. The London breakout of the Asian range doesn't have one after costs.
- Good news for your trading habits: your rules (always a stop, $15 fixed risk, size by the stop, trail, avoid big events) are sound RISK rules. They just need an entry with a real edge underneath them.

## 2026-11-22: The silver signal with YOUR rules (stop always, $15 risk): it fits, but earns almost nothing (FXENG-9)
- I added a wide "safety stop" (3× silver's normal daily range) to the silver signal, held 5 days, sized so a stop costs exactly $15.
- The stop is fine: it's hit only about 5% of the time and costs almost nothing.
- But at $15 risk the position is small (about 8-10 oz of silver), and the result is about **+$1 to +$5 a year**. The edge is only about +0.01 of your risk per trade.
- Why the earlier "+$500 a year" looked bigger: that was for a $10,000 silver position, about 10× more risk than your $15 rule.
- Honest summary: this signal is real but far too small to make meaningful money at $15 risk.

## 2026-11-22: ODM1-T with YOUR rules ($15 risk, always a stop): the best fit we have
- ODM1-T (follow a strong first 5 minutes of the US Nasdaq open, 1R stop that trails, out by the close) traded on a Nasdaq-100 CFD, sized so every stop = $15.
- Backtest July 2020 to May 2026 (480 trades): about **+$100 to +$160 a year** depending on the broker's extra spread; worst drop about −$160 to −$200; longest losing streak 9 trades (−$135).
- Years: 2 losing (2020, 2023), 4 winning (best 2024 +$443).
- It's the only strategy in either project with a meaningful edge per trade (+0.13 of your risk). Still a backtest: it needs a live paper record first. You'd need a broker with a tight Nasdaq-100 CFD spread and small position steps (about $0.25 per point).

## 2026-11-22: ODM1-T + "add when winning" at $15 risk: the best plan we have for your rules
- Same ODM1-T trade ($15 stop, trailing, out by the close), plus ONE extra position when the trade reaches +1R in profit (at that moment the first position's stop is already at breakeven, so your maximum loss is still about $15).
- Backtest July 2020 to May 2026: about **+$180 to +$240 a year** at $15 risk (depending on the broker's extra spread), worst single trade about −$16, worst drop about −$200.
- Years: 2020 −$215, 2021 +$455, 2022 +$187, 2023 −$64, 2024 +$638, 2025 +$222.
- Catch: up to 17 small losses in a row (many "add" days end at breakeven with small costs). Each is tiny, but you must be patient.
- This is the strongest plan that fits all your rules (always a stop, $15 max risk, catch big moves). It's still a backtest; the next real step is a paper record on a demo account.

## 2026-11-27: the euro "home-hours weakness" passed a second, older era

- The idea: during European working hours (09:00 to 17:00 Germany time) the euro tends to slip a little against the dollar.
- We found it in 2015-2020. Today we tested 2006-2014, nine years the idea had never seen, with the test written down before the data arrived.
- Result: the euro fell during those hours on average in **all 9 years** (about −2.3 basis points a day). Together with 2015-2020 that is **15 out of 15 years**. That is one of the most consistent patterns we have found.
- But it is tiny: selling at 09:00 and buying back at 17:00 made about **+0.9 basis points a day after costs** (about $0.90 a day per $10,000), and a normal day's swing is about 40 basis points. With your rule of a stop and $15 risk, that is roughly $0.30 a day: not worth trading on its own.
- The "holiday flip" (the euro strengthening on European holidays) did **not** repeat in 2006-2014.

## 2026-11-27: letting the data choose the stop (your request)

- **ODM1-T (Nasdaq):** the data prefers a slightly tighter stop than ours (about 55-75 points instead of about 90) with no trail, holding the winners to the close. It made **+0.21 R per trade (about $253 a year at $15 risk) vs +0.135 R ($164)**, but only 22% of trades win, and on the check years it was not clearly better than the current rule (it could be luck). It is kept as a "shadow" version to watch on the demo; the current rule is unchanged.
- **Gold/silver (GLD premium):** we tried 21 stop and exit choices, from very tight to very wide. The one picked on 2006-2014 lost money on 2015-2025. The best any stop gets is about +0.05 R per trade (about $15 a year at $15 risk). The stop is not what limits this strategy: its edge is simply small compared with how much silver moves.

## 2026-11-27: gold trend following (catch the big moves), stop chosen by the data

- We tested three ways to ride gold trends: 20-day and 55-day breakouts, and "follow the 12-month direction". We tried 6 stop sizes, from 1 to 6 times the average daily move, on 2004-2014.
- **Breakouts:** nothing.
- **12-month direction:** the most interesting. It was positive at every stop size and beat both random coin flips and "always buy gold" (important, because gold rose a lot in those years). The best setting (a wide stop, 4 × the daily move) won 65% of trades at +0.48 R per trade.
- But it missed the pass mark we fixed in advance (p 0.018 vs 0.0167) on only 31 trades in 11 years. At $15 risk that is only about $28 a year, because the trades are so rare. We did not look at 2015-2025 (that would be cheating after a fail).

## 2026-11-27: the ODM1 idea tried on the yen at the Tokyo stock-market open

- ODM1 works on the Nasdaq: a big move in the first 5 minutes of the US stock session tends to keep going. We tried the same rule on USD/JPY at the Tokyo stock open (09:00 Tokyo), which had never been tested.
- Result: a faint version of the same pattern (only the biggest opening moves kept going a little), but too small to count: about +0.05 R per trade, around +$43 a year at $15 risk, and not significant. So far, the opening-move edge exists only on the Nasdaq.

## 2026-11-28: silver trend following (a second look at the gold idea)

- Gold's "follow the 12-month direction" came close yesterday. To check it is a real metals effect and not luck, we tested the same rule on silver (2007-2014), with the stop again chosen by the data.
- Result: no. Silver's trend trades were no better than random coin flips at any stop size (best about +0.05 R per trade, about $9 a year at $15 risk). So the gold result looks gold-specific or chance. Metals trend-following is now closed on our data.

## 2026-11-28: every chart pattern we could think of (MNQ, EUR/USD, USD/JPY, gold)

- Tested at once: engulfing, inside bars, pin bars/hammers, morning/evening stars, three soldiers/crows, W and M (double bottom/top), V reversals, U shapes (rounding), support/resistance breaks, and maths models (mean reversion, a trend-flip model, a "trending or choppy" regime filter). Each on 5-, 15- and 60-minute charts, with and without agreeing with the daily trend, with 2 stop sizes, after real costs.
- **MNQ:** 0 of 156 combinations passed (the best looked good but could easily be luck).
- **FX and gold:** 0 of 468; on average they lose 0.12-0.20 R per trade after spread and commission. Only 33 of 468 made any money at all.
- Honest lesson: the patterns people learn on YouTube do not carry an edge in this data once costs are paid. The longer charts (60 minutes) and trading with the daily trend lose least, but none pay.

## 2026-11-28: support/resistance levels on EUR/USD, USD/JPY and gold

- Same test as on MNQ: yesterday's high/low/close, the Asian-session high/low, pivot points (PP, R1, S1) and last week's high/low; "bounce" vs "break" at the first touch, 3 stop sizes chosen by the data, real costs, 2015-2020.
- Result: 0 of 180 passed. On average a bounce loses 0.11 R and a break 0.07 R per trade. The least bad is breaking last week's high or low (about +0.06-0.08 R, not significant), the same small tilt seen on MNQ.
- So on our data, levels alone do not give the month-end profit people talk about. When it works for traders, it is likely from something extra (speed, order-flow reading, discretion, or luck), not the level itself.

## 2026-11-28: crypto (bitcoin, ether) trend following with a stop

- Free Binance data 2017-2025, checked first (no gaps; matches our hourly file exactly).
- 2017-2021: following the 1-week, 4-week or 12-week direction, with stops chosen by the data, made money in all 48 versions (+0.1 to +0.6 R per trade). But individually none passed our strict "could this be luck across 48 tries" bar.
- So we did one honest, pre-written check on 2022-2025 (data never looked at): the effect was still mostly positive (32 of 48 versions; better than just holding) but it shrank to about a quarter, and was not significant. The best simple version (bitcoin, 4-week direction, stop 2× the daily move) made about +0.11 R per trade, about $38 a year at $15 risk; the buy-only version about $54 a year.
- Verdict: crypto trends were strong in the 2017-2021 boom and much weaker since. Marginal, not a strategy to put money on. (Also remember Rwanda's central bank caution on crypto.)

## 2026-11-29: two famous research strategies for currencies

- **Currency momentum** (buy the currencies that rose most last month, sell those that fell most; Menkhoff et al. 2012): lost money in 1991-2005, with stops. NULL.
- **"Dollar carry"** (when interest rates abroad are higher than in the US, own foreign currencies; otherwise own the dollar; Lustig et al. 2014): this one was genuinely good on 1991-2005: about +2.9% a year, 12 of 15 years positive, and per trade only 45% wins but winners about 1.6× the size of losers, so +0.25 R per trade. Exactly the "40% win rate can still make money" kind of strategy.
- Then we ran the one honest check on 2006-2025 (written in advance, never looked at): it made **−0.2% a year**, half the years positive. It stopped working around the time it became famous and when interest rates went to zero (2009-2021).
- Lesson (again): many published strategies were real in their own era and fade after publication. That is why we always test on years the idea has never seen.

## 2026-11-29 (later): oil trends and weekly currency reversal

- **Oil trend following** (follow the 1-, 3- or 12-month direction of crude oil, with a trailing stop chosen by the data, 1987-2005): lost money in all 9 versions. Oil moves a lot, but it reverses too often for a trend rule.
- **Weekly currency reversal** (buy last week's two biggest losers, sell the two biggest winners, with stops): −1.1% a year in 1991-2005. Frequent rebalancing pays costs every week and the idea had no edge to cover them.

## 2026-11-29: the famous "buy the dip in an uptrend" rule (Connors' book), Nasdaq-100 daily

- Rule (exactly as in the book): if the Nasdaq-100 is above its 200-day average and the 2-day RSI drops below 10, buy at the close; sell when it closes above its 5-day average, or after 10 days, or at a stop (2-4× the average daily move).
- 1987-2005: about 9 trades a year, it won **about 70% of trades**, +0.10 R per trade on average, positive in 13 of 17 years, better than random entries. But it just missed our pass mark (p 0.051 vs 0.050), and deeper dips did not bounce more (the logic behind it did not show). Money at $15 risk: only about $14 a year.
- We did not peek at 2006-2025 (that would be cheating after a miss).

## 2026-11-29: the one thing that really "earns almost every day": bitcoin cash-and-carry

- What it is: buy $1,000 of bitcoin and, at the same time, short $1,000 of the bitcoin perpetual futures. Price moves cancel out (you neither win nor lose when bitcoin goes up or down). You collect the "funding" payment the futures pay every 8 hours.
- Record (Binance 2020-2025): funding was positive on 89% of days and 96% of months; in 2024 and 2025 **every single month was positive** (worst month +0.1-0.2%).
- But the amount is small and shrinking: about **+5.8% a year on your capital in 2024, +2.4% in 2025** (after fees, with about $2,000 of capital for a $1,000 hedge). On $2,000 that is roughly $50-120 a year.
- Risks: the exchange itself (if it fails, you can lose everything there), the short side can be liquidated in a sudden spike if you use too little collateral, funding sometimes turns negative, and Rwanda's central bank cautions against crypto.
- It needs no stop in the usual sense (it is hedged), but it is not risk-free.

## 2026-11-29: your idea, test 1 (US jobs report, NFP): forecasters already know what we know

- What we did: for each monthly jobs report 2015-2020 (72 reports), we took 7 numbers that come out earlier in the month (ADP jobs, weekly jobless claims, consumer confidence, job openings, Chicago and ISM business surveys). For each, we measured how much it beat or missed *its own* forecast, and combined them into our own guess: "the jobs report will beat / miss expectations".
- Data checked first: the calendar's actual numbers match the official first prints (119 of 120), and its forecasts match Reuters/CNBC/Refinitiv within 2k jobs.
- Result: our guess was **wrong more often than right** (correlation −0.19). Two of the ingredients pointed the wrong way. The professional forecasters already include these numbers in their forecast; what remains in the surprise is not predictable from public data.
- The jobs surprise itself does move the dollar (yen up to 0.3 correlation), so the reaction is real; we just could not see it coming.
- Trading it: entering 5 minutes before the release with a stop lost about −0.8 R per trade, won only 24%, and losses were bigger than the stop (about −1.3 R) because the price jumps through the stop at 08:30.
- Lesson: to beat the consensus we need information the forecasters do not use (news tone, alternative data), not more public releases. Next: test whether news coverage (GDELT, when the download finishes) adds anything, and try CPI the same honest way.

## 2026-11-29: your idea, test 2: entering early (from the Asian session) before the jobs report

- We entered only before the news: 13 hours before (Asian session, the evening before), 10, 6, 3 and 1 hours, 30 and 5 minutes before. We exited just before the news (08:29), or held into it until 09:00 or 09:30. That made 42 combinations on USD/JPY and EUR/USD, 2015-2020.
- Result: **41 of 42 lost money**; the only winner was weak and could easily be luck.
- What we learned: entered very early (6-13 hours before), the price did drift a little our way before the news (about +0.2 R without a stop). But the overnight wiggles hit the stop first, so with a stop it lost. After the news, the move went against our forecast.
- Conclusion: the timing is not the problem; our forecast is. The public numbers we used do not tell us anything the professional forecasters don't already know.

## 2026-11-29: step 1 of your plan: what do the forecasters look at?

- Method: for every release 2015-2020 we listed what was known before it (earlier numbers, surveys, petrol prices, the Cleveland Fed's daily inflation estimate, etc.). A model learned which of these explain the forecasters' number. We then checked the model on 2021-2024, years it had never seen.
- Data checked first: the forecasts and actual numbers match the real history; new petrol price data checked against known records ($5.006 in June 2022).
- **US inflation (CPI): we found it.** The forecasters follow mostly the **Cleveland Fed daily inflation estimate** and **petrol prices**, plus producer and import prices. Our model predicted their forecast very well on unseen years (it explained about 78% of it). The same inputs also explain much of the real number (about 55%).
- **US jobs (NFP):** the forecasters mostly repeat last month's number with small changes. Nothing we have predicts the real number well.
- **Core inflation:** nothing clear (the numbers barely move: 0.1-0.4%).
- **Other currencies (GBP, NZD...):** we have their actual numbers but not the forecasters' history, so this step can't be done for them yet.
- Next (step 2): for US inflation, see whether the days when our own estimate differs from the forecasters' are the days the market gets surprised, and whether entering early (before the release, never after) in our direction pays.

## 2026-11-29: step 2 on US inflation: are we on the same side as the surprise?

- Our call: if the Cleveland Fed's daily inflation estimate was higher than the forecasters' number, we said "inflation will come out higher than expected" (and the opposite).
- 2015-2020: our call was on the correct side **11 times out of 14 (79%)**. That looked promising, but it was few cases.
- But in those years the dollar did not react reliably to inflation surprises (the yen pair moved the expected way only 45% of the time), so even correct calls did not make money with early entries: 0 of 84 entry/exit combinations passed.
- Then the honest test on years the method had never seen (2021-2024, the big inflation period): our call was right only **6 times out of 20 (30%)**, worse than a coin. The smarter model version was 65% right (11 of 17), not enough to be sure.
- Conclusion: the 2015-2020 result was luck or a period effect. The forecasters already watch the Cleveland estimate, and in 2021-23 they moved beyond it.

## 2026-11-29: we found a real "anticipation" pattern (anchoring), but on a small release

- Idea from published research (Campbell & Sharpe 2009): forecasters stay too close to last month's number. So if they forecast a rise, the real number tends to rise even more, and the reverse for a fall. That gives us a "good or bad vs expectations" call days before the release, from information everyone can see.
- We tested it on all 47 US releases with forecast history. 2015-2020: right side 54.4% of the time (3,213 calls). On years it had never seen (2021-2024): 53.6% (2,151 calls). Small, but it held.
- On one release it is strong: **US Business Inventories**, right side **80% in 2015-2020 and again 80% in 2021-2024** (16 of 20). That passed our strict one-shot test. Housing starts looked good at first (71%) but fell to 56% on the new years, so it failed.
- Caution: business inventories is a minor release, and we don't yet know if the dollar moves on it. Next step: measure that on 2015-2020 prices before planning any early entry.

## 2026-11-29: Business Inventories and Retail Sales

- Business Inventories: our anticipation was right 80% of the time, but the dollar does not react to that release at all, so it cannot make money.
- Retail Sales (same morning, 08:30) is the opposite: the dollar reacts strongly (about 8-11 bp in the surprise direction within 15 minutes, 4-5× the cost). So we tried to anticipate it.
- Ingredients we used, all known the day before: car sales (downloaded exactly as first published, checked against history: the April 2020 record low of 8.6 million), petrol prices, consumer confidence, jobless claims, and the forecasters' anchoring.
- Result: right side about 58% of the time (2015-2020). Before testing, we calculated that we need about 65% to pay for trading costs, so it fails. The forecasters already use these ingredients.

## 2026-11-29: news mood and gold

- The 2021-2023 news download finished and passed every check (no missing files except two days where GDELT itself has gaps, no duplicates).
- The old news-mood test (currencies fall the day after good news) was run once on 2021-2023: it failed. That pattern was only in 2015-2020.
- News as our anticipation: we added up the US news mood day by day from one release to the day before the next, and asked "good mood → the jobs/inflation/retail number beats expectations?". Result: right side only 46% of the time (no better than a coin). General news mood does not tell us how a specific number will come out.
- Gold (you were right to include it): gold reacts **the most** to US release surprises. In the 15 minutes after a jobs-report surprise it moves about 25 bp in the surprise direction (stronger US → gold down), about twice as much as the yen or euro, for a cost of about 6 bp. So if we ever get a reliable anticipation, gold is the best market to express it. The anticipation still needs to be right about 65% of the time to pay.

## 2026-11-29: before AND after the news, on gold, yen and euro

- Before the release: we used our anticipation (anchoring) and entered with fixed rules: the evening before, at 08:00, at 08:25, on a breakout from a quiet sideways range, or only when the 4-hour trend agreed. Stops always. Result: 80 combinations, 12 slightly positive, none convincing. Average −0.08 to −0.57 R per trade depending on the entry.
- After the release: we waited for the number, then entered in the direction of the surprise at 08:31, 08:35, 08:45 or 09:00 and held to 10:00, noon or 16:00. Result: 108 combinations, none convincing; average −0.31 R. Even big surprises did not keep going after the first minute.
- What this teaches: the market prices the surprise within about one minute. After that, entering in the surprise direction is no longer an advantage. Before the release, our anticipation is right only a little more than half the time, which is not enough to survive the jump and costs.

## 2026-11-29: other currencies (AUD, CAD, EUR, GBP)

- Found a free archive with forecasts for all currencies 2007-2025 (Forex Factory calendar). Checked it before use: the actual numbers match the official statistics offices 95-100%; its forecasts tell the same "beat or miss" story as our US source 88-99% of the time. One problem found and handled: its times of day are wrong, so we use only its dates and take the release times from the official schedules.
- Test: for 12 important releases (Australia and Canada jobs, unemployment, retail sales, Canada GDP and inflation, German business surveys, UK inflation and retail sales) we used two calls: "forecasters keep missing in the same direction" and anchoring.
- 2015-2020: forecasters underestimated Australian and Canadian job numbers about 66% of the time, above our 65% bar.
- Honest check on 2021-2024: Australia 63% (on only 19 releases, not enough to be sure), Canada 51%. Both fail. The bias faded.

## 2026-11-29: job adverts (Indeed) as our anticipation for jobs reports

- New information source: Indeed's daily count of job adverts for the US, Canada, Australia, UK and Germany. We rebuilt exactly what was public each week from its update history (305 weekly snapshots since February 2021), because later revisions were big (up to 25 points). We checked our rebuilt data against FRED's archive: identical to the last digit.
- Our call: if job adverts grew faster in the last 30 days than their recent average, the jobs report will beat the forecast (for the UK claimant count: fewer claimants than forecast).
- Result 2021-2022 (88 jobs reports): right side 53%, not enough. By country: Australia 68%, UK 64%, Canada 55%, but the US only 27% (the opposite). When the job-advert signal was strong, the call was right 66% of the time; when weak, 41%. This is interesting but was not the pre-set test, so using it now would be cheating; it stays a note only.
- Conclusion: job adverts do not reliably beat the professional forecasts either.

## 2026-11-29: weekly jobless claims, and betting against crowded speculators

- Weekly US jobless claims: the market does react to the surprise, but only 2-4 bp (about the cost), and it fades within the hour. Not worth anticipating.
- Speculator positioning (official CFTC data 1986-2025, checked: identical to a second CFTC file over 807 weeks). Idea: when speculators are at a 3-year extreme, bet against them for 4 weeks, with a stop. Result 1993-2005: 431 trades, −0.12 R per trade; gold 2004-2014 −0.02 R. It fails. Betting against crowded speculators loses, especially against crowded buying: their positions follow the trend, and the trend keeps going for longer than a month.

## 2026-11-29: central-bank surprises

- When a central bank surprises (decision different from the forecast; checked against official Fed, ECB, Australian and NZ records), does the currency keep moving the same way for the next 1-4 weeks? We entered the day AFTER the decision (not chasing the first jump), with a stop.
- 2007-2016: 51 surprises. Average +0.19 R per trade, positive whether we held 1, 2 or 4 weeks and for both rate hikes and cuts. But 51 cases is too few to be sure (p .16), and random directions on the same days reached +0.26 in 5% of cases. It fails the pre-set bar; a promising lead, not an edge.

## 2026-11-29: do big data surprises keep pushing a currency for weeks?

- Tested every big surprise (much better or worse than forecast) in 65 important releases across the major currencies, 2007-2016: 675 surprises. We entered the next day in the surprise direction and held 1, 2 or 4 weeks with a stop.
- Result: no. About 0 R per trade after 1-2 weeks and −0.22 R after 4 weeks (the move tends to fade). Even the biggest surprises did not keep going.
- So the market prices data surprises quickly and completely. The small positive lead after central-bank surprises (last test) is not part of a general pattern.

## 2026-11-29: gold vs real interest rates, and where we stand

- Gold usually moves opposite to US real interest rates (checked: the data matches the US Treasury exactly). Idea: when gold is far above or below the level real rates imply, it comes back within 4 weeks. Result 2004-2014: −0.14 R per trade. Selling "too expensive" gold lost money because gold kept rising for years. FAIL.
- Overall after about 20 studies today: the data and the method are solid (every source checked against a second one), but the market is efficient at this level: public information is priced fast. No edge found yet. Still to try: gold and geopolitical risk (waiting for that website), and options information once our daily option-price collection has enough history.

## 2026-11-30: your Elliott Wave (5-wave reversal) idea

- We rebuilt the LuxAlgo indicator exactly in code (same turning points, same 5-wave rules) and checked it on hand-made examples.
- Important: the indicator redraws. When price keeps going after a "(5)", it moves the label, and failed patterns fade away. So on a chart you mostly see the ones that worked. We traded every pattern only at the moment it first appeared.
- Result 2015-2020 on gold, EUR/USD and USD/JPY: 54 combinations (5-minute, 15-minute, 1-hour; lengths 4/8/16; two exit styles): none passed. On 5-minute charts it loses about −0.34 R per trade (patterns appear about once a day per market, mostly noise plus costs). On 1-hour charts it is about break-even. Betting the opposite way (trend continues) also loses.
- One useful clue: bigger patterns (longer timeframes, longer settings) lose less, and the biggest ones on the 1-hour chart were positive for all three markets (+0.25 to +0.56 R), but on only about 70 trades each, so not proven.

## 2026-11-30: Elliott Wave, second round (bigger charts, multiple timeframes, new years 2006-2014)

- The promising 1-hour result from round one (positive on all three markets) did NOT repeat on 2006-2014: −0.23 R per trade over 304 trades, negative on gold, EUR/USD and USD/JPY. It was luck.
- 4-hour charts: none of 36 combinations worked (average −0.13 R).
- Daily charts: these 5-wave patterns are rare (5-14 per market in 9 years), too few to judge.
- Multiple-timeframe check: almost every 5-wave reversal trade goes against the bigger trend, because the 5-wave move is what creates that trend. "Reversal with the bigger trend" basically never happens.
- Conclusion: the "5 waves then reverse" signal does not work on these markets, at any chart size, in either period.

## 2026-11-30: Elliott Wave, third round: trend resumes after the ABC correction

- Idea: after 5 waves and an A-B-C pullback, the trend continues. We entered in the trend direction at C, at the break of B, or at the indicator's "new wave 1" signal, with a stop beyond C, with or without the bigger trend agreeing. 2006-2014, gold, EUR/USD, USD/JPY, 1-hour and 4-hour charts.
- Result: nothing passed. These complete patterns are rare (often only a few per year), so most combinations had too few trades. Average about −0.07 R per trade on 1-hour charts.
- Small clue: on 4-hour charts the average was positive (+0.15 R), and agreeing with the bigger trend helped a little, but each had only about 50 trades, too few to trust.

## 2026-12-10: Elliott Wave, final check, and what we took from the other project

- From your "fx and gold" project we adopted three good habits: stops/targets chosen from the data's own adverse/favourable move distributions (MAE/MFE), re-checking any winner on a second data vendor, and citing papers only after reading them.
- Final Elliott test: the one positive clue (4-hour ABC pullback then trend resumes) on six markets it had never seen (GBP, AUD, CAD, CHF, NZD 2015-2020, and silver 2006-2014). Result: all six lost money, with both the indicator's stop and the new data-chosen stop. The clue was luck.
- Elliott Wave is now fully tested: reversal after 5 waves, continuation, ABC pullback-then-resume, with and without the bigger trend, from 5-minute to daily charts, two periods, nine markets. No edge anywhere.

## 2026-12-10: the "advanced AI" test (Amazon Chronos, a large pre-trained forecasting model)

- The model was trained by Amazon on huge numbers of time series; we used it as is (not trained on our data, so it could not memorise our history). Each day it read the last 256 prices and forecast tomorrow.
- 2006-2014: it made money (+9% a year), but simple trend-following (direction of the last 20 days) made the same; the model was mostly copying the trend during the big gold and silver bull market.
- Honest check on 2015-2025, nine markets: it LOST money (−3.5% a year), negative on 8 of 9 markets, right only 50.1% of the time (a coin is 50%).
- Answer to the "billion parameters" question: a bigger, smarter model reading the same prices cannot find what is not in the prices.

## 11 December 2026: the video's "stack the probabilities" setup (FXR-23)
We coded the video's exact example: above the 50 EMA, higher highs and lows, pullback to old support, momentum slowing, engulfing candle; 2R or 3R target. Tested on MNQ, gold, EUR/USD and USD/JPY, 15-minute and 1-hour charts, about 1,800 full-setup trades, costs included.
- Adding the conditions one by one did NOT improve results: engulfing alone −0.12 R per trade, the full five-condition setup −0.13 R.
- The full setup lost on all four markets. Win rate 30-40%, as the video says is fine, but the winners were not big enough.
- The video's maths is right (win rate × reward-to-risk decides profit). The missing piece is a real edge to apply it to; chart conditions alone did not provide one.

## 11 December 2026: the combined book of our proven signals (FXR-24)
Silver after a gold-ETF premium, the MNQ US-open move, and USD/JPY on Japanese-holiday mornings, each at the same $15 risk, July 2020 - December 2025.
- Together: about +$218 a year, 65% winning months, worst month −$83, biggest drop −$118. Steadier than any single one (they don't move together).
- But the money is small at $15, and about three-quarters comes from the MNQ open signal.
- All of this is on years we have already studied; only a live/paper record can confirm it.

## 11 December 2026: hedge-fund style statistical arbitrage (FXR-25)
The method: remove the common "dollar" and "metals" moves from 9 markets (PCA), then bet that each market's private leftover move snaps back (Ornstein-Uhlenbeck model, Avellaneda & Lee 2010). Result 2016-2020: it lost about 10% a year even before costs, and about 16% a year after costs. In currencies, a market's private move is usually real news (a central bank, trade), so it keeps going instead of snapping back. Failed; later years not opened.

## 12 December 2026: "if I enter here, what are my chances?" (FXR-26)
The question: not where price goes, but the chance it reaches +1 ATR before −1 ATR from here. With no edge that chance is 50%. A model (logistic and gradient-boosted trees) learned it from 12 facts known at entry (recent moves, session position, distance from averages, volatility, RSI, streaks, prior-day high/low, time of day) on 7 markets, then was judged on years it never saw. Result: the chance stayed at 49-52% everywhere; when the model said 58%, reality was about 50-54%. No market passed; check years stay closed.
