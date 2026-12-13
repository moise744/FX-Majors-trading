"""Second daily workflow run (2026-09-14) -- Macro Information / Pre-
Release Pricing program. See log_evidence_2026_09_13.py for the first
run's own conventions, reused identically here."""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "evidence_ledger.csv"

rows = [
    dict(entry_id="EV-2026-09-14-001", pub_date="2026-09-11", pub_time="08:30:00", pub_timezone="America/New_York",
         currency="USD", economic_variable="inflation",
         source_name="Bureau of Labor Statistics (CPI, August 2026 reference month)", source_tier="1",
         source_url_or_reference="https://www.bls.gov/news.release/cpi.nr0.htm",
         raw_information="US CPI for August 2026 (released Sept 11): headline +0.4% m/m (vs +0.1% in July), 3.4% y/y (unchanged from July). Core CPI (ex food/energy) +0.3% m/m -- hotter than the +0.2% consensus -- with core y/y at 2.4%. Gasoline +27.4% y/y (up from 24.6% in July); fuel oil +52% y/y (up from 39.1% in July).",
         interpretation="Headline met consensus; core came in hotter than expected -- a genuine, if modest, positive inflation surprise landing 5 days before the Sept 16 FOMC decision. The accelerating gasoline/fuel-oil components are concrete, realized confirmation the oil-shock-to-inflation channel (EV-2026-09-13-001/005) continues to intensify, not merely persist. This data point is the most decision-proximate evidence available ahead of FOMC and plausibly already substantially reflected in the 85% hike-probability snapshot already logged (EV-2026-09-13-004, retrieved Sept 13, i.e. after this release) -- logged here as the underlying fact itself, per Sec 0.6.9's own 'build the evidence record first' discipline, not assumed redundant with the derived market probability.",
         directional_lean="ambiguous", policy_implication="hawkish", evidence_quality="high_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="as originally reported by BLS for the August 2026 reference month; not independently vintage-checked against a later-revised figure",
         logged_by_date="2026-09-14"),

    dict(entry_id="EV-2026-09-14-002", pub_date="2026-09-08", pub_time="", pub_timezone="Asia/Riyadh",
         currency="CAD", economic_variable="commodity",
         source_name="NPR / CNN / Bloomberg (Houthi attacks on Saudi energy facilities)", source_tier="2",
         source_url_or_reference="https://www.npr.org/2026/09/08/g-s1-142296/houthi-attacks-saudi-arabia",
         raw_information="Yemen-based, Iran-aligned Houthis attacked Saudi Aramco facilities at Jazan, Najran, and Abha plus King Khalid Air Base with ballistic missiles/drones on Sept 8, 2026, wounding 73 and forcing a halt to operations at some energy sites. Brent subsequently rose to a 4-month high near $104/bbl; WTI above $100. Oil is up more than 18% in September so far, per CNBC reporting the same week.",
         interpretation="A genuine escalation of the broader Iran-proxy conflict (distinct from, and additive to, the already-logged direct US-Iran fighting, EV-2026-09-13-001) -- for CAD specifically, this is a POSITIVE commodity-export-channel shock (CURRENCY_MAPS.md's own named CAD/oil candidate relationship, RISK_SENTIMENT_AND_COMMODITY_FRAMEWORK.md), structurally the OPPOSITE sign of the same event's implication for the energy-IMPORTING currencies (EUR, JPY, and to a lesser extent GBP) -- a concrete illustration of Sec 0.6.24's own mechanism-decomposition discipline: one shock, currency-specific signs.",
         directional_lean="positive", policy_implication="not applicable", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-14"),

    dict(entry_id="EV-2026-09-14-003", pub_date="2026-09-08", pub_time="", pub_timezone="Asia/Riyadh",
         currency="JPY", economic_variable="commodity",
         source_name="NPR / CNN / Bloomberg (Houthi attacks on Saudi energy facilities)", source_tier="2",
         source_url_or_reference="https://www.npr.org/2026/09/08/g-s1-142296/houthi-attacks-saudi-arabia",
         raw_information="Same event as EV-2026-09-14-002 (Houthi attack on Saudi Aramco facilities, Sept 8; Brent near $104, WTI above $100, oil +18% in September).",
         interpretation="For JPY specifically, this is a NEGATIVE terms-of-trade shock (Japan's own large net energy-import dependence, CURRENCY_MAPS.md) compounding the already-logged yen-depreciation/imported-inflation feedback loop (EV-2026-09-13-010) -- reinforces, does not newly establish, JPY's own already-logged hawkish-shifting BOJ-policy-expectation state; treated as confirming evidence, not a fresh escalation of that state.",
         directional_lean="ambiguous", policy_implication="hawkish", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-14"),

    dict(entry_id="EV-2026-09-14-004", pub_date="2026-09-02", pub_time="", pub_timezone="America/Toronto",
         currency="CAD", economic_variable="policy_expectations",
         source_name="Bank of Canada", source_tier="1",
         source_url_or_reference="https://tradingeconomics.com/canada/currency",
         raw_information="BoC held its policy rate at 2.25% on Sept 2, 2026, as widely expected, but noted inflation risks had increased while new tariffs had made the growth outlook more uncertain.",
         interpretation="First macro-state entry for CAD under this program. A genuinely mixed signal, distinct in STRUCTURE from the USD/EUR/GBP/JPY story: a hold (not a hike) alongside an explicitly flagged upside inflation risk (a hawkish-leaning communication despite the hold itself) plus a newly-introduced tariff-driven growth-uncertainty complication (a CAD-specific geopolitical/trade factor named in CURRENCY_MAPS.md, now with a concrete dated instance) -- the two factors point in different directions for CAD's own growth-vs-inflation tradeoff, logged as such rather than collapsed into one label.",
         directional_lean="ambiguous", policy_implication="hawkish", evidence_quality="high_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-14"),

    dict(entry_id="EV-2026-09-14-005", pub_date="2026-09-11", pub_time="", pub_timezone="America/Toronto",
         currency="CAD", economic_variable="market_price",
         source_name="Vantage Markets / FXStreet (USD/CAD market commentary)", source_tier="2",
         source_url_or_reference="https://www.vantagemarkets.com/market-analysis/usdcad-oil-four-month-high-us-cpi-september-11-2026/",
         raw_information="USD/CAD held near 1.3838 on Sept 11, 2026, as oil topped $103 and the BoC's own inflation-risk commentary (EV-2026-09-14-004) was cited as CAD-supportive; reporting frames the pair's near-term expected range as 1.37-1.41.",
         interpretation="Concrete, contemporaneous market-price evidence that the CAD/oil relationship (RISK_SENTIMENT_AND_COMMODITY_FRAMEWORK.md's own named candidate) is at minimum consistent with the current oil-price surge and the BoC's own hawkish-leaning commentary moving together -- market-price context, not itself independent macro evidence, and not yet a tested lead-lag relationship (Sec 0.6.20's own 'named candidate, not yet tested' distinction still applies).",
         directional_lean="neutral", policy_implication="not applicable", evidence_quality="unverified",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="live/near-live quote, not vintage-controlled",
         logged_by_date="2026-09-14"),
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
