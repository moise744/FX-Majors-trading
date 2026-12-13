"""Same-day follow-up (2026-09-15, third pass): USD labor market gap
closed, JPY consensus firms up. Macro Information / Pre-Release
Pricing program."""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "evidence_ledger.csv"

rows = [
    dict(entry_id="EV-2026-09-15-010", pub_date="2026-09-04", pub_time="08:30:00", pub_timezone="America/New_York",
         currency="USD", economic_variable="labor_market",
         source_name="Bureau of Labor Statistics (Employment Situation, August 2026 reference month)", source_tier="1",
         source_url_or_reference="https://www.forbes.com/sites/investor-hub/article/fed-meeting-tracker-interest-rate-strategy/",
         raw_information="August 2026 nonfarm payrolls report (released Sept 4): payrolls +162,000; unemployment rate unchanged at 4.1%; average hourly earnings +0.3% m/m. Reporting characterizes this as 'a solid jobs print [that] removes one of the main arguments against tightening.'",
         interpretation="Closes a genuine, disclosed gap in this program's own USD coverage -- labor_market_lean had been not_yet_tested through days 1-3 despite this being one of the four core categories in CURRENCY_MAPS.md's own USD entry. A solid (not spectacular, not weak) print that removes a dovish argument rather than actively strengthening the hawkish one -- read as mildly positive/hawkish-consistent, not a decisive new escalation on its own.",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="high_value",
         is_new_information="true", duplicate_of_entry_id="", known_before_target_date="", vintage_note="as originally reported by BLS for the August 2026 reference month; not independently vintage-checked against a later-revised figure",
         logged_by_date="2026-09-15"),

    dict(entry_id="EV-2026-09-15-011", pub_date="2026-09-02", pub_time="", pub_timezone="Asia/Tokyo",
         currency="JPY", economic_variable="policy_expectations",
         source_name="Bank of Japan Governor Kazuo Ueda (via Bloomberg/Japan Times) + Reuters analyst poll", source_tier="1",
         source_url_or_reference="https://www.bloomberg.com/news/articles/2026-09-02/boj-s-ueda-to-decide-on-policy-with-upside-price-risks-in-mind",
         raw_information="BOJ Governor Ueda stated the Board will decide policy 'with upside price risks in mind' ahead of the Sept 17-18 meeting -- a genuine hawkish hint from the Governor himself, not merely market inference. A Reuters poll of analysts subsequently shifted to EXPECTING a hike to 1.25% at this meeting specifically (not merely assigning it a bare majority probability), with a further projected path to 1.5% by end-March 2027 and 1.75% by Q2 2027.",
         interpretation="A material firming of JPY's own already-logged hawkish-shifting lean (EV-2026-09-13-010/011) -- moves from 'a real probability, genuinely uncertain' (the ~62% TONA-futures-implied figure logged on day 1) to 'the base-case analyst expectation, with an already-sketched multi-meeting hiking path.' Directly from the Governor's own words, Tier 1 by RESEARCH_RULES.md Sec 108's own convention for central-bank communication -- upgraded confidence relative to the day-1 market-implied-probability-only reading.",
         directional_lean="positive", policy_implication="hawkish", evidence_quality="high_value",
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
