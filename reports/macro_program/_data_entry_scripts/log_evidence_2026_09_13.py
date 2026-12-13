"""One-time script: logs the first real evidence-ledger entries for the
Macro Information / Pre-Release Pricing program's own first daily
workflow run (2026-09-13). Not a permanent module -- a data-entry
script, kept for reproducibility/audit of how these rows were written.
"""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "evidence_ledger.csv"

rows = [
    dict(entry_id="EV-2026-09-13-001", pub_date="2026-03-09", pub_time="", pub_timezone="America/New_York",
         currency="USD", economic_variable="geopolitical",
         source_name="Axios", source_tier="2",
         source_url_or_reference="https://www.axios.com/2026/03/09/oil-prices-gas-iran-war",
         raw_information="Iran war (reported onset approx. February 2026) has driven a major oil-supply disruption; Axios reports the energy-price shock is \"likely to spiral economy-wide.\"",
         interpretation="A large, ongoing negative oil-supply shock raises US CPI via the energy component. Currency implication is genuinely ambiguous (Sec 0.6.4): could support USD via a more hawkish Fed reaction function (higher nominal/real yields), or could weigh on USD via a stagflation-risk/terms-of-trade channel. Logged as ambiguous, not forced to one sign.",
         directional_lean="ambiguous", policy_implication="hawkish", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-13"),

    dict(entry_id="EV-2026-09-13-002", pub_date="2026-07-29", pub_time="14:00:00", pub_timezone="America/New_York",
         currency="USD", economic_variable="policy_expectations",
         source_name="Federal Reserve (FOMC)", source_tier="1",
         source_url_or_reference="https://www.federalreserve.gov/monetarypolicy/fomcminutes20260729.htm",
         raw_information="FOMC held the federal funds target range at 3.50-3.75% at the July 28-29, 2026 meeting, on a 9-3 vote.",
         interpretation="A 9-3 vote (rather than unanimous) at a HOLD decision indicates a genuinely split committee with a meaningful hawkish minority already present before the September meeting -- relevant prior for interpreting the September decision.",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="as originally reported",
         logged_by_date="2026-09-13"),

    dict(entry_id="EV-2026-09-13-003", pub_date="2026-08-28", pub_time="", pub_timezone="America/Denver",
         currency="USD", economic_variable="policy_expectations",
         source_name="Fed Chair Kevin Warsh (Jackson Hole speech)", source_tier="1",
         source_url_or_reference="https://cambridgecurrencies.com/next-federal-reserve-interest-rate-decision/",
         raw_information="Per secondary reporting, Fed Chair Kevin Warsh's Jackson Hole speech (Aug 28, 2026) shifted market pricing toward a rise to 3.75-4.00% being seen as more likely than not.",
         interpretation="A market-moving hawkish communication from the Fed Chair himself, directly ahead of the September meeting -- source is Tier-1-adjacent (a Fed Chair speech) but this entry cites a Tier-2 summary of it, not the original transcript; the original speech text has not yet been independently retrieved and should be before this is upgraded past medium_value.",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-13"),

    dict(entry_id="EV-2026-09-13-004", pub_date="2026-09-13", pub_time="", pub_timezone="America/New_York",
         currency="USD", economic_variable="policy_expectations",
         source_name="FedRateCalc / fed-funds-futures-implied probability", source_tier="3",
         source_url_or_reference="https://fedratecalc.com/fed-rate-decision/",
         raw_information="Market-implied probability of a 25bp hike at the Sept 16, 2026 FOMC decision is quoted at 85% as of the retrieval date.",
         interpretation="A market-implied-expectation snapshot, not a fixed fact -- this probability moves daily and this entry is time-stamped to its own retrieval date; must not be treated as still-current beyond a few days without re-checking.",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="unverified",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="point-in-time snapshot, decays quickly",
         logged_by_date="2026-09-13"),

    dict(entry_id="EV-2026-09-13-005", pub_date="2026-03-01", pub_time="", pub_timezone="America/New_York",
         currency="USD", economic_variable="inflation",
         source_name="TradingEconomics (reporting BLS CPI data)", source_tier="2",
         source_url_or_reference="https://tradingeconomics.com/united-states/inflation-cpi/news/540879",
         raw_information="US annual CPI inflation reportedly rose to 3.3% in March 2026, the highest since May 2024, attributed primarily to higher energy costs linked to the Iran war.",
         interpretation="Concrete realized evidence the oil-shock-to-inflation channel (EV-001) is genuinely operative, not merely a theoretical concern -- raises confidence in the hawkish policy_implication logged on that entry.",
         directional_lean="ambiguous", policy_implication="hawkish", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="as originally reported by BLS for the March 2026 reference month; not independently vintage-checked against a later-revised figure",
         logged_by_date="2026-09-13"),

    dict(entry_id="EV-2026-09-13-006", pub_date="2026-09-10", pub_time="", pub_timezone="Europe/Berlin",
         currency="EUR", economic_variable="policy_expectations",
         source_name="European Central Bank (Governing Council)", source_tier="1",
         source_url_or_reference="https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.mp260910~314e508016.en.html",
         raw_information="ECB Governing Council raised the deposit facility rate 25bp to 2.50% (main refi to 2.65%, marginal lending to 2.90%), effective 2026-09-16 -- the second hike since the Iran war began.",
         interpretation="A genuine, already-realized hawkish policy action (not merely an expectation) -- ECB is actively tightening in direct response to the same energy/inflation shock affecting the Fed (EV-002/003) and BOJ (EV-010), a shared cross-currency theme worth tracking as one coherent macro narrative, not four independent stories.",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="high_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-13"),

    dict(entry_id="EV-2026-09-13-007", pub_date="2026-09-10", pub_time="", pub_timezone="Europe/Berlin",
         currency="EUR", economic_variable="growth",
         source_name="ECB President Christine Lagarde (press conference)", source_tier="1",
         source_url_or_reference="https://www.ecb.europa.eu/press/press_conference/monetary-policy-statement/2026/html/ecb.is260611~372040d313.en.html",
         raw_information="ECB staff projections: headline inflation averaging 3.0% in 2026, 2.5% in 2027, 2.1% in 2028 (all above the 2% target). Lagarde stated growth risks are tilted to the downside while inflation risks are tilted to the upside; future decisions meeting-by-meeting.",
         interpretation="A genuine stagflation-adjacent risk profile for the Eurozone (downside growth + upside inflation simultaneously) -- per Sec 0.6.4, the currency implication of further ECB hikes is NOT automatically EUR-positive if the growth deterioration is severe enough to eventually force a policy reversal; logged as a distinct, separate risk from EV-006's own hawkish action itself.",
         directional_lean="ambiguous", policy_implication="hawkish", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-13"),

    dict(entry_id="EV-2026-09-13-008", pub_date="2026-07-30", pub_time="12:00:00", pub_timezone="Europe/London",
         currency="GBP", economic_variable="policy_expectations",
         source_name="Bank of England (Monetary Policy Committee)", source_tier="1",
         source_url_or_reference="https://www.bankofengland.co.uk/monetary-policy-summary-and-minutes/2026/september-2026",
         raw_information="BoE held Bank Rate at 3.75% on 30 July 2026 (fifth consecutive hold), 6-3 vote -- Huw Pill, Megan Greene and Catherine Mann voted to raise to 4%, citing growing concern that higher energy prices could lead to more persistent inflation.",
         interpretation="Three hawkish dissents citing the SAME energy-price-driven inflation-persistence concern already logged for USD/EUR (EV-001/005/006) -- a genuinely cross-currency, not GBP-idiosyncratic, driver; the size and composition of the dissent (3 of 9, including the Chief Economist Pill) is itself informative about how close the Committee is to shifting.",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="high_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-13"),

    dict(entry_id="EV-2026-09-13-009", pub_date="2026-08-18", pub_time="", pub_timezone="Europe/London",
         currency="GBP", economic_variable="policy_expectations",
         source_name="Reuters poll of economists (as reported by HomeOwners Alliance)", source_tier="2",
         source_url_or_reference="https://hoa.org.uk/news/interest-rate-predictions-2/",
         raw_information="A Reuters poll conducted 13-18 August 2026 (64 economists) found ~90% (56 of 64) expect the MPC to hold Bank Rate at 3.75% for the rest of 2026; the September 17 decision carries no Monetary Policy Report (next full forecast round is 5 November).",
         interpretation="Consensus itself already leans firmly toward a hold for September -- per Sec 0.6.12, the research-relevant question is whether accumulating evidence (e.g. EV-008's own hawkish dissent) shifts the REALIZED probability of a hold materially away from this ~90% consensus baseline, not whether a hold happens at all.",
         directional_lean="neutral", policy_implication="neutral", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="point-in-time poll, may have shifted since 18 Aug",
         logged_by_date="2026-09-13"),

    dict(entry_id="EV-2026-09-13-010", pub_date="2026-07-31", pub_time="", pub_timezone="Asia/Tokyo",
         currency="JPY", economic_variable="policy_expectations",
         source_name="Bank of Japan (Policy Board)", source_tier="1",
         source_url_or_reference="https://www.cnbc.com/2026/07/31/boj-rates-yen-intervention-inflation-japan.html",
         raw_information="BOJ held its policy rate at 1% on 31 July 2026, 8-1 vote (board member Hajime Takata proposed a hike to 1.25%). BOJ warned core inflation is likely to accelerate to a level \"clearly above\" 2% from H2 of its FY2026 (Sept 2026-March 2027), citing wage pass-through, rising crude oil prices, and yen depreciation.",
         interpretation="JPY's own version of the SAME cross-currency energy/inflation-shock theme (EV-001/005/006/008), amplified by a genuinely JPY-specific channel (yen depreciation itself worsening imported-energy inflation, a feedback loop with no close analogue among USD/EUR/GBP) -- one dissenting hawkish vote (Takata) mirrors the pattern already seen at the Fed (9-3) and BoE (6-3).",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="high_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-13"),

    dict(entry_id="EV-2026-09-13-011", pub_date="2026-09-13", pub_time="", pub_timezone="Asia/Tokyo",
         currency="JPY", economic_variable="policy_expectations",
         source_name="centralbank.watch (TONA futures-implied probability)", source_tier="3",
         source_url_or_reference="https://centralbank.watch/bank-of-japan/",
         raw_information="Market-implied probability of a BOJ hike at the 17 September 2026 meeting quoted at approximately 62%, per TONA futures, as of the retrieval date (exact snapshot date within the source not fully confirmed).",
         interpretation="Point-in-time market-implied estimate, same discipline as EV-004 (USD) -- decays quickly, must be re-checked rather than assumed still current.",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="unverified",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="point-in-time snapshot, decays quickly; exact retrieval timestamp of the underlying source not fully confirmed",
         logged_by_date="2026-09-13"),

    dict(entry_id="EV-2026-09-13-012", pub_date="2026-09-11", pub_time="15:15:01", pub_timezone="America/Chicago",
         currency="USD", economic_variable="risk_sentiment",
         source_name="CNBC / Cboe (VIX)", source_tier="2",
         source_url_or_reference="https://www.cnbc.com/2026/09/10/fear-gauge-vix-hedges-volatility-stocks.html",
         raw_information="VIX closed at 15.84 on 11 September 2026 (quoted 16.34 in a separate, less precisely dated snapshot). Reporting notes the MOVE Index and VIX are both near their 10-year averages, and corporate credit spreads remain historically tight, despite investors reportedly seeking hedges given seasonal (Sept/Oct) and geopolitical risks.",
         interpretation="Genuinely notable, disclosed per Sec 0.6.14 -- broad risk-sentiment gauges are NOT signaling acute stress despite an active war and a global central-bank hiking cycle; do not force a risk-off regime label onto this picture merely because the geopolitical backdrop (EV-001) sounds alarming. Regime read for today: broadly calm-to-neutral risk sentiment, not risk-off.",
         directional_lean="neutral", policy_implication="not applicable", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-13"),

    dict(entry_id="EV-2026-09-13-013", pub_date="2026-09-13", pub_time="", pub_timezone="UTC",
         currency="JPY", economic_variable="market_price",
         source_name="Investing.com (USD/JPY live quote)", source_tier="2",
         source_url_or_reference="https://www.investing.com/currencies/usd-jpy",
         raw_information="USD/JPY quoted around 153.52 (day range 153.24-154.62) as of the retrieval date; exact intraday timestamp not confirmed.",
         interpretation="A weak-yen level consistent with JPY's own carry-funding-currency dynamics and the BOJ's own relatively dovish stance versus the Fed/ECB/BoE (EV-002/006/008 vs EV-010) -- market-price context, not itself an independent piece of macro evidence.",
         directional_lean="neutral", policy_implication="not applicable", evidence_quality="unverified",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="live quote, not vintage-controlled",
         logged_by_date="2026-09-13"),
]

fieldnames = ["entry_id", "pub_date", "pub_time", "pub_timezone", "currency", "economic_variable", "source_name",
              "source_tier", "source_url_or_reference", "raw_information", "interpretation", "directional_lean",
              "policy_implication", "evidence_quality", "is_new_information", "duplicate_of_entry_id",
              "known_before_target_date", "vintage_note", "logged_by_date"]

with open(OUT, "a", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    for r in rows:
        w.writerow(r)

print(f"Wrote {len(rows)} rows to {OUT}")
