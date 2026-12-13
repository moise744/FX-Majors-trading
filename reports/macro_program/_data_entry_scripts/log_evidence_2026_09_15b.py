"""Same-day follow-up (2026-09-15, second pass): first-ever AUD/NZD/CHF
evidence for the Macro Information / Pre-Release Pricing program."""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "evidence_ledger.csv"

rows = [
    dict(entry_id="EV-2026-09-15-005", pub_date="2026-08-05", pub_time="", pub_timezone="Australia/Sydney",
         currency="AUD", economic_variable="inflation",
         source_name="Reserve Bank of Australia / ABS (via secondary reporting)", source_tier="2",
         source_url_or_reference="https://www.rba.gov.au/monetary-policy/int-rate-decisions/",
         raw_information="RBA held cash rate at 4.35% in August 2026. Annual (headline) inflation eased to 3.5% in July (from 3.8% in June); trimmed mean core inflation held at 3.6% -- both measures still above the RBA's own 2-3% target range. RBA's own language: inflation remains too high, and it could raise the cash rate again if upside inflation risks materialize.",
         interpretation="First-ever AUD evidence for this program. Genuinely DIFFERENT trajectory from USD/EUR/GBP/JPY: Australian inflation is actually EASING month-to-month (3.8%->3.5%), not accelerating -- even though it remains above target and the RBA retains an explicit hawkish conditional bias. Next RBA decision is Sept 29, 2026 -- notably NOT part of this week's synchronized Sept 16-17 cluster, a genuinely different timeline.",
         directional_lean="ambiguous", policy_implication="hawkish", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-15"),

    dict(entry_id="EV-2026-09-15-006", pub_date="2026-09-15", pub_time="", pub_timezone="Australia/Sydney",
         currency="AUD", economic_variable="policy_expectations",
         source_name="Finder / Aussie.com.au (bank economist forecast survey)", source_tier="2",
         source_url_or_reference="https://www.finder.com.au/rba-cash-rate",
         raw_information="Australia's 'big four' banks are split on timing: NAB expects a 25bp hike at the Sept 29 decision (to 4.60%); ANZ, CBA, and Westpac all expect the hike to come instead at the November meeting. All four now forecast a hike before year-end 2026 -- the disagreement is about timing, not direction.",
         interpretation="A genuine, disclosed timing disagreement among major forecasters (distinct from EV-2026-09-15-004's own USD-side JPMorgan-vs-Goldman DIRECTION disagreement) -- here all four agree a hike is coming, they differ only on which of two meetings it lands at. Useful as a template for how this program should log forecaster splits generally: direction vs. timing are separable questions.",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="point-in-time forecast survey",
         logged_by_date="2026-09-15"),

    dict(entry_id="EV-2026-09-15-007", pub_date="2026-09-02", pub_time="", pub_timezone="Pacific/Auckland",
         currency="NZD", economic_variable="policy_expectations",
         source_name="Reserve Bank of New Zealand (Monetary Policy Committee)", source_tier="1",
         source_url_or_reference="https://www.rbnz.govt.nz/monetary-policy/monetary-policy-statement/monetary-policy-statement-filtered-listing-page/2026/sep-0209/monetary-policy-statement-september-2026",
         raw_information="RBNZ raised the Official Cash Rate 25bp to 2.75% on Sept 2, 2026 -- a unanimous decision, the second consecutive hike since tightening resumed in July. Inflation rose to 4.1% in the June 2026 quarter, driven by fuel prices linked to the Middle East conflict (the same oil-shock channel already logged for USD/EUR/JPY/CAD, EV-2026-09-13-001 and related). Forward guidance signals a likely PAUSE in October and a further 25bp hike to 3.00% in December; Governor Breman stated the Committee is 'not on a preset course' and timing remains 'highly uncertain.'",
         interpretation="First-ever NZD evidence -- confirms the Middle-East/oil-shock inflation channel is genuinely global, not confined to the four largest economies already tracked. A hawkish ACTION (a real, already-delivered hike) with an explicitly softer-than-expected forward-guidance TONE -- see EV-2026-09-15-008 for the market's own reaction to this specific combination.",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="high_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-15"),

    dict(entry_id="EV-2026-09-15-008", pub_date="2026-09-02", pub_time="", pub_timezone="Pacific/Auckland",
         currency="NZD", economic_variable="market_price",
         source_name="Karmactive / OrbitRemit (market reaction reporting)", source_tier="2",
         source_url_or_reference="https://www.karmactive.com/new-zealand-ocr-raised-2-75-percent-rbnz-september-2-2026-inflation/",
         raw_information="NZD weakened after the Sept 2 hike (EV-2026-09-15-007), falling from ~US$0.59 to ~US$0.5842 -- reporting attributes this to the statement's tone being softer than some had anticipated, with the market subsequently pricing only ONE further 25bp hike this year (versus the RBNZ's own two-more-hikes forward guidance).",
         interpretation="A concrete, real, dated instance of this program's own Sec 0.6.20(2b) outcome-E pattern (price moves opposite to what the raw action alone would suggest) -- a genuine HIKE produced CURRENCY WEAKNESS because the accompanying guidance disappointed a more-hawkish market expectation. A directly relevant, real-world illustration of why this program insists on tracking the EXPECTED-vs-OBSERVED response (Sec 0.6.20's own core methodology), not merely whether a hike happened.",
         directional_lean="negative", policy_implication="not applicable", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
         logged_by_date="2026-09-15"),

    dict(entry_id="EV-2026-09-15-009", pub_date="2026-09-14", pub_time="", pub_timezone="Europe/Zurich",
         currency="CHF", economic_variable="policy_expectations",
         source_name="Reuters poll of economists (via Yahoo Finance / ING)", source_tier="2",
         source_url_or_reference="https://finance.yahoo.com/news/snb-hold-rates-zero-september-120433916.html",
         raw_information="The SNB is expected to hold its policy rate at 0.00% at the Sept 25, 2026 decision, per all but one of 41 economists in a Reuters poll -- consensus is for a hold throughout all of 2026. The SNB held at 0% at both the March 19 and June 18, 2026 assessments; SNB Chairman Martin Schlegel has cited 'undesirable side effects' of negative rates as a reason the bar for going below zero remains high, even as inflation gradually picks up.",
         interpretation="First-ever CHF evidence -- and a GENUINE, STARK CONTRAST to every other currency logged so far: CHF is the only one of the 8 majors (USD/EUR/GBP/JPY/CAD/AUD/NZD all show a hawkish-shifting lean) with NO hiking pressure and a near-unanimous hold consensus through year-end. Worth flagging explicitly for section 5's own divergence discussion -- a real, disclosed exception to what would otherwise look like a uniformly synchronized global hiking cycle.",
         directional_lean="neutral", policy_implication="neutral", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="point-in-time poll",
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
