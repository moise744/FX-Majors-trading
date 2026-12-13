"""Same-day follow-up (2026-09-15, fourth pass): UK labour market and
CPI evidence for GBP. Also documents (does NOT log as evidence) an
unverified, likely-erroneous search result claiming the Fed already
cut rates -- see the daily report's own addendum for the full
investigation per RESEARCH_RULES.md Sec 99."""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "evidence_ledger.csv"

rows = [
    dict(entry_id="EV-2026-09-15-012", pub_date="2026-09-15", pub_time="07:00:00", pub_timezone="Europe/London",
         currency="GBP", economic_variable="labor_market",
         source_name="Office for National Statistics (UK Labour Market, September 2026 release)", source_tier="1",
         source_url_or_reference="https://www.ons.gov.uk/releases/uklabourmarketseptember2026",
         raw_information="UK Labour Market September 2026 release scheduled/published today (Sept 15, 7:00am London) -- specific new figures for this release were not found in this search pass. Most recent available reference data (April-June 2026): 34.47 million people aged 16+ in employment; unemployment rate 4.9% (1.77 million unemployed); unemployment has risen by 88,000 over the preceding year.",
         interpretation="First-ever GBP labor-market evidence logged. The reference data shows a genuinely deteriorating UK labor market over the past year (unemployment +88k) even before today's own release -- a real, disclosed growth/labor-side concern for GBP that has not yet been logged as its own risk (GBP's growth_lean remains not_yet_tested). Today's own actual release figures should be re-checked in a future pass since this search did not surface them specifically.",
         directional_lean="negative", policy_implication="dovish", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="reference figures are for the April-June 2026 period, not today's own September release, which was not found in this specific search pass",
         logged_by_date="2026-09-15"),

    dict(entry_id="EV-2026-09-15-013", pub_date="2026-08-20", pub_time="", pub_timezone="Europe/London",
         currency="GBP", economic_variable="inflation",
         source_name="Office for National Statistics (UK CPI, July 2026 reference month)", source_tier="1",
         source_url_or_reference="https://www.ons.gov.uk/releases/consumerpriceinflationukseptember2026",
         raw_information="UK CPI rose to 2.90% in July 2026 (from 2.60% in June) -- the largest upward contribution came from housing and household services (4.1% vs 2.7% in June), reflecting a 13% hike in Ofgem's energy price cap and a 14.7% surge in gas prices, the biggest increase since October 2022. The August 2026 CPI reading is scheduled for release tomorrow, Sept 16, 7:00am London -- one day before the BoE's own Sept 17 decision.",
         interpretation="A genuinely UK-specific energy-inflation transmission channel (the Ofgem regulatory price-cap mechanism), distinct in MECHANISM from the Brent/WTI-driven channel already logged for USD/EUR/JPY/CAD/NZD, even though the underlying global energy-shock context is plausibly related -- worth keeping these mechanistically distinct rather than assuming they are the same causal story. Directly reinforces GBP's already-logged inflation_lean=accelerating. The August CPI print (tomorrow, before Thursday's BoE decision) is now flagged as a specific, near-term, highly decision-relevant release to check in a future pass.",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="high_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="as originally reported for the July 2026 reference month",
         logged_by_date="2026-09-15"),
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
