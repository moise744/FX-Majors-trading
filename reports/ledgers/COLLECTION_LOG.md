# Collection Log (RESEARCH_RULES.md v6 §9.2)

Machine-readable records: `data/archive/manifest.jsonl` (every retrieval), `data/archive/runs.jsonl` (every run, with the gap in minutes since the previous run), `data/archive/collector_console.log`. This file records start-ups, source changes, outages and gaps in words.

| Date (UTC) | Event |
|---|---|
| 2026-11-14 19:19 | **Forward capture started.** First complete run: 22 of 22 sources OK (`scripts/collect_info.py`, list in `engine/info/sources.py`). A first test run minutes earlier (uncompressed storage) was discarded before compression was added; no information lost. |
| 2026-11-14 19:21 | Windows Task Scheduler task "FX Information Collector" registered: every 15 minutes (`COLLECT_INFO.bat`). **Limits:** runs only while the owner's PC is on and logged in, with internet. Every gap appears in `runs.jsonl` as `gap_min_since_prev`. |

**Sources in forward capture (22):**
- **feeds with publication times:** Fed, ECB, BoE, BoC, BoJ and SNB press RSS; ONS release calendar;
- **pages:** Eurostat euro indicators, StatCan *The Daily*, Statistics Bureau Japan CPI, GlobalDairyTrade;
- **nowcasts:** Cleveland Fed (month and quarter), Atlanta Fed GDPNow;
- **prediction markets:** Kalshi CPI, Fed and payrolls markets (prices exist only when captured);
- **data files:** MoF interventions, Treasury yield curve, FRED claims, payrolls and CPI.

**Not yet captured, with reasons:**
- BLS schedule and RSS (403 to our client);
- RBA (403);
- RBNZ, BEA, ABS, StatCan RSS (feed address not found);
- Forex Factory and investing.com (owner decision on terms);
- e-Stat (owner decision on registration).
| 2026-11-14 19:54 | First scheduled run (the 21:37 Kigali slot did not run; the next ran at 21:54, gap 33.7 min logged). 9 sources failed with a DNS error (internet briefly unavailable). **Bug fixed:** failed sources were marked as collected and waited a full interval; they are now retried on the next run. Manual retry at 19:56: 9/9 OK. |
| 2026-11-15 00:15 | Disk check: C: 18 GB free (97% used). A disk guard was added to `collect_info.py`: a run is skipped and logged when less than 2 GB is free. The archive is about 0.02 GB after the first day, so it grows by roughly 5-10 GB per year (dominated by the daily Cleveland Fed nowcast files). |
| 2026-11-15 00:40 | Owner freed disk space (MNQ MBO data deleted): C: now 135 GB free. FX data and the information archive verified intact; collector unaffected (last run 22:22 UTC OK). |
| 2026-11-15 01:37 | **Gap 00:52 → 01:37 UTC (45 min):** the laptop was running on battery (57%), and the task had Windows' default "do not start on batteries". **Fixed:** the task now runs on battery, does not stop when the power changes, starts missed runs when possible, and has a 30-minute time limit. A manual catch-up run was done at once. |
| 2026-11-15 12:03 → 20:45 UTC | **Internet outage of about 8.7 hours** (14:03 → 22:45 Kigali). The collector ran every 15 minutes and every source failed, all logged; nothing can be recovered for that period from the live pages, so it stays a recorded gap. The GDELT job waited ("internet lost; waiting") and resumed at 22:45 with nothing skipped. The status checker now also reports runs with no internet. |
| 2026-11-16 20:27 UTC | **Collector fix:** while offline, each run waited for a 60-second timeout on every source, so one run lasted about 18 minutes and blocked the next slot (gaps of 57 and 93 minutes on 16 Nov). Each run now first does a 10-second internet check; if offline, it records an `offline` run and exits at once. Evening internet on 16 Nov was unstable: drops at 17:46-18:09, 19:03-19:20 and 20:52-21:30 Kigali. GDELT paused and resumed each time, with nothing skipped. |
- **2026-11-22 01:32 → 06:55 Kigali: the laptop slept** (Windows Kernel-Power event 42 at 01:32:48; wake at 06:55). The FX Information Collector had no runs from 01:22 to about 07:07 (about 5.7 h gap); the scheduled tasks themselves are healthy (last result 0). Not a collector bug. The USDJPY 2006-2014 background download also paused and resumed; after waking, Dukascopy was throttling heavily (about 2 files/50 s, HTTP 503 and read timeouts).
| 2026-11-22 ~17:30 → 2026-11-27 21:58 Kigali | **GDELT 2021-2023 backfill had stopped** (no process; about 51.6k of the files still to do; agg_2022 last written 22 Nov 17:24, after repeated internet drops). Restarted detached (`run_2021_2023b.log`); 50,676 files left. Resumes from `processed.txt` (no duplicates). FXI-37 waits for it. |
- 2026-11-29 17:53 Kigali: GDELT 2021-2023 backfill finished. Verified: processed 104,250 + bad 90 = master list 104,340; bad files 2022-11-10/11 (83) and 2023-03-23 (7), missing on GDELT's side; no duplicate rows.
- 2026-11-29 19:25-19:45 Kigali: Caldara-Iacoviello GPR daily index (matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls; dated weekly vintages exist as data_gpr_daily_recent_YYYYMMDD.xls) UNREACHABLE: curl timeouts (HTTP 000 after 25-84 s) while FRED and Hugging Face answered in < 2 s; the web-fetch route also failed. Retry later; the gold-geopolitics study waits for it.
- 2026-11-29 22:xx Kigali: the MNQ-repo option-chain collector (`scripts/options/collect_chains.py`) has only one snapshot (2026-11-05): it was never scheduled (Windows task creation was blocked; the owner command was not run). Today Cboe's delayed-quotes endpoint returns HTTP 403 for every symbol, also with a browser-like user agent, so the free route is closed; not circumvented. A `--help` call ran the collector by mistake (it parses no arguments); it wrote nothing (all 403). Lesson re-confirmed: check a script's argument handling before calling it with flags.
