# GDELT 2.0 plan (SRC-67; RESEARCH_RULES.md v6 phase 3), 2026-11-14. Plan only, nothing downloaded

**Sizes from the official master file list (zipped, 2015-02-18 → 2025-12-31, one file per 15 minutes):**

| Stream | Files | Size | Decision |
|---|---|---|---|
| Events (`export`) | 373,738 | **38 GB** | Use, streamed and reduced (below) |
| Mentions | 373,738 | 65 GB | Not now: only needed to measure how fast a story spreads (programme F/L); revisit if events prove useful |
| GKG (themes, tone, entities) | 373,743 | **2,754 GB** | Not feasible on this machine. DATA-LIMITED; only a narrow, theme-filtered sample could ever be considered |

**Why GDELT at all:** it is the only free, timestamped, machine-readable news-event stream back to 2015. Each 15-minute file carries the time GDELT first saw the item, which is our first-known time. It never gives "the market moved because of X" labels, so it obeys the no-finished-labels rule (§5.3).

**Plan:**
1. **Raw-store exception:** GDELT files stay permanently available from GDELT with an MD5 hash in the master list. We store the master list (with hashes) and a manifest of what we processed, **not** the 38 GB of raw bytes. Each file's MD5 is verified on download, so the archive remains reproducible.
2. **Streamed reduction:** download one file at a time, verify the MD5, and keep only events with an actor or action country in the nine economies plus China, in the CAMEO root codes for economic, political, conflict and statement activity. Aggregate per 15 minutes and country: event count, Goldstein-scale mean, average tone, and the count of conflict and protest events. Then delete the file. The output is roughly a few hundred MB of parquet.
3. **Point-in-time:** an item's first-known time is the file's timestamp (end of its 15-minute window) plus 15 minutes, a conservative allowance for GDELT's own publication delay.
4. **Cost:** at a polite 1-2 files per second, about 3-5 days of background download. Run only after the higher-value backfills, and only if the movement-dossier phase needs news context.
5. **Use:** context items for dossiers (§13: "what was happening") and programme L (unexplained moves). It is never treated as an explanation without the G0-G4 grading.

**Disk:** the reduced output fits easily; the raw stream is never stored in full.

**Disk check (2026-11-15): drive C: has 18 GB free of 475 GB (97% used).** Even the reduced GDELT stream must download and delete file by file. The collector now skips runs when less than 2 GB is free, and the gap is logged. The owner should free disk space or add an external drive before any large backfill.
