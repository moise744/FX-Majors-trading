# Phase B Pre-Registration — Tokyo Session → London-Open Momentum Carry (EUR/USD, GBP/USD)

**Pre-registered in full before this test is run or any result is seen.** Independently motivated follow-up to FX_H45 (Tokyo-session drift, statistical existence CONFIRMED, tradability REJECTED on the Tokyo session's own structurally wide spread) — asks whether the SAME underlying drift's own information carries forward into the immediately following London session, where the corpus's own real spread is far cheaper (~0.30bp EUR/USD per Phase A, vs. ~1.0bp during Tokyo). This is not a rescue of FX_H45 (its own classification is unchanged either way) — it is a genuinely distinct question about whether the information survives into a cheaper execution window, per RESEARCH_RULES.md §80.6 (session-transition family) combined with §80.9 (expected-vs-observed response).

## 1. A critical construction detail, verified before writing any join logic

`session_label`'s own Tokyo-session bars (Asia/Tokyo local hour 0-8) fall on UTC evening hours (empirically confirmed ~21:00-23:59 UTC, DST-dependent) — and for a GIVEN UTC calendar date D, London's own session bars (UTC ~07:00-15:00) occur EARLIER that same date, not later. **Directly verified via a synthetic timestamp check** (see session): on UTC date 2024-06-10, London bars appear at 07:00-09:00 while Tokyo bars appear at 21:00-23:59 — Tokyo(D) is chronologically AFTER London(D), meaning the London session that genuinely FOLLOWS a given Tokyo session is dated D+1 in UTC-date terms, not D. **The correct causal pairing used throughout this test is Tokyo(date D) → London(date D+1)** — the exact same class of day-boundary trap already documented and fixed in a sibling project's own session-pairing bug, caught here proactively before any join code was written, not after.

## 2. The candidate, stated precisely

Does the Tokyo session's own full-session cumulative return (last Tokyo-session close minus first Tokyo-session open, per UTC calendar date) predict the direction of the immediately following London session's own opening window (first 15 and 60 minutes of London-session bars, date D+1)? CONTINUATION (Tokyo's own direction persists into London's own open) vs. REVERSAL (London's own deeper liquidity corrects a thin-liquidity Tokyo move) — both tested with equal seriousness, no direction assumed in advance.

## 3. Construction — frozen before any result is seen

Group `session_label`-tagged bars by UTC calendar date. For each date with both a Tokyo session and a following date with a London session: `tokyo_return[D] = close(last tokyo bar, D) - open(first tokyo bar, D)`. Target: `london_open_return[D+1, h] = close(h bars into the London session, D+1) - open(first london bar, D+1)`, at h = 3 bars (15m) and h = 12 bars (60m). Primary test: mean of `sign(tokyo_return[D]) * london_open_return[D+1, h]` (continuation-signed) via block-bootstrap vs. zero, plus win-rate (P(same sign)) vs. 50%. Days with no Tokyo bars or no London bars (weekend edges, holidays) are dropped, not imputed.

## 4. Horizons and split

Primary: 60-minute London-open window (matching FX_H45's own primary horizon for consistency). Secondary: 15-minute, reported regardless of outcome. Split: identical to FX_H45 — development 2015-2020, validation 2021-2025, chronological, genuinely fresh (this exact daily cross-session construction has not been computed or seen before this test).

## 5. Pass criteria and cost

Two-gate standard: same-signed result in both blocks, ideally independently significant in both. Net-of-cost check included in this same pass: mean return net of the London session's own real spread (the corpus's own actual quoted spread on the relevant London bars, not Tokyo's), per §0.7.2's standing instruction. If reversed, absent, or cost-rejected, reported honestly as such — exactly as valuable a result as a confirmation.

## 6. What will NOT be done

No re-definition of session boundaries after seeing a result. No horizon added after seeing which one works. No sub-window slicing introduced post-hoc. Any independently-motivated refinement becomes a new, separately pre-registered candidate.
