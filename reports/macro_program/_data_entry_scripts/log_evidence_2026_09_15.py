"""Third daily workflow run (2026-09-15) -- Macro Information / Pre-
Release Pricing program."""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "evidence_ledger.csv"

rows = [
    dict(entry_id="EV-2026-09-15-001", pub_date="2026-09-15", pub_time="08:30:00", pub_timezone="America/New_York",
         currency="USD", economic_variable="growth",
         source_name="Federal Reserve Bank of New York (Empire State Manufacturing Survey)", source_tier="1",
         source_url_or_reference="https://www.newyorkfed.org/survey/empire/empiresurvey_overview",
         raw_information="Empire State Manufacturing Survey General Business Conditions index fell to -8.7 in September 2026, the first negative reading since June -- a sharp reversal from +20.6 in August (itself up from +15.6 in July).",
         interpretation="A real, dated, Tier-1 regional growth signal running COUNTER to the inflation-side hawkish narrative (EV-2026-09-14-001) -- lands the same day the FOMC meeting itself begins. Logged as its own distinct growth_lean update, not blended into the already-logged inflation/policy leans, per Sec 0.6.4's own explicit warning against collapsing layers. One regional survey reading is not itself decisive (single-month, single-region), but is the first real USD growth-side data point this program has logged (growth_lean was previously not_yet_tested).",
         directional_lean="negative", policy_implication="dovish", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="as originally reported for the September 2026 survey month",
         logged_by_date="2026-09-15"),

    dict(entry_id="EV-2026-09-15-002", pub_date="2026-09-13", pub_time="", pub_timezone="America/New_York",
         currency="USD", economic_variable="policy_expectations",
         source_name="CME FedWatch Tool (via multiple secondary reports, cross-checked)", source_tier="3",
         source_url_or_reference="https://www.forbes.com/sites/digital-assets/2026/08/31/cme-fedwatch-provides-a-66-chance-fed-will-hike-rates-in-september/",
         raw_information="CME FedWatch-implied probability of a 25bp hike at the Sept 16 meeting: ~62.4% on Sept 10 (pre-CPI), rising to ~85.5% by Sept 12-13 (post the Sept 11 hot-core-CPI print, EV-2026-09-14-001). A separate secondary source (Chase) cited an already-stale ~65% figure without a clear retrieval date.",
         interpretation="Reconciles an apparent discrepancy found today (a ~65% figure vs. the already-logged ~85% figure, EV-2026-09-13-004) -- resolved as a genuine TREND, not a real disagreement: the probability jumped concretely after the CPI surprise, and the lower figures found today were simply stale relative to the most current reading. A concrete, real-world demonstration of this program's own standing caution (EVIDENCE_FRAMEWORK.md Sec 3) that market-implied-probability snapshots decay quickly and must be dated precisely, not treated as a single fixed number -- the discipline caught a real problem before it became a logging error.",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="unverified",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="a trend across several point-in-time snapshots (Sept 10, Sept 12-13), each individually decaying quickly",
         logged_by_date="2026-09-15"),

    dict(entry_id="EV-2026-09-15-003", pub_date="2026-09-15", pub_time="", pub_timezone="America/New_York",
         currency="USD", economic_variable="geopolitical",
         source_name="House of Commons Library / Wikipedia (secondary summary of the Iran war timeline)", source_tier="2",
         source_url_or_reference="https://commonslibrary.parliament.uk/research-briefings/cbp-10637/",
         raw_information="A US-Iran ceasefire (including Israel) held from approximately April 7-8 to July 2026; a memorandum of understanding announced June 14 became largely defunct in July after Iran struck three commercial vessels, and fighting has continued since. Core disputes (Iran's nuclear program, the Strait of Hormuz, sanctions relief) remain unresolved as of mid-September.",
         interpretation="Clarifying context, not a new shock -- confirms the war (EV-2026-09-13-001) is not a single continuous event but has already gone through one failed ceasefire attempt, informing how much weight to place on any FUTURE ceasefire announcement (a prior one collapsed within weeks) rather than assuming a ceasefire, if announced, would be durable.",
         directional_lean="ambiguous", policy_implication="not applicable", evidence_quality="medium_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="",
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
