"""Dictionary tone scoring for Fed speeches, frozen in reports/PREREG_FXI_7_FED_SPEECHES.md (no AI reading of texts)."""
from __future__ import annotations

import re

POLICY_TERMS = ["inflation", "interest rate", "interest rates", "monetary policy", "federal funds", "policy rate",
                "balance sheet", "rate increase", "rate increases", "rate cut", "rate cuts"]
TARGETS = {"inflation", "inflationary", "prices", "wages", "growth", "economy", "employment", "demand", "activity", "rates"}
HAWK_MOD = {"increase", "increased", "increasing", "increases", "high", "higher", "rising", "rise", "strong", "stronger",
            "robust", "upward", "elevated", "accelerating", "tight", "tighter", "solid", "firm", "firming"}
DOVE_MOD = {"decrease", "decreased", "decreasing", "low", "lower", "falling", "fall", "weak", "weaker", "weakening",
            "downward", "subdued", "soft", "softer", "slow", "slower", "slowing", "sluggish", "muted", "modest"}
HAWK_PHRASES = ["remove accommodation", "removing accommodation", "further gradual increases", "gradual increases",
                "tighten", "tightening", "normalization", "normalize"]
DOVE_PHRASES = ["accommodative", "patient", "patience", "lower the federal funds rate", "easing", "ease", "downside risks",
                "act as appropriate", "support the economy"]
WINDOW = 3


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z]+", text.lower())


def _phrase_count(tok: list[str], phrase: str) -> int:
    p = phrase.split()
    n = len(p)
    return sum(tok[i:i + n] == p for i in range(len(tok) - n + 1))


def score(text: str) -> dict:
    tok = tokens(text)
    P = sum(_phrase_count(tok, t) for t in POLICY_TERMS)
    hawk = dove = 0
    for i, w in enumerate(tok):
        if w in TARGETS:
            before = tok[max(0, i - WINDOW):i]
            hawk += sum(b in HAWK_MOD for b in before)
            dove += sum(b in DOVE_MOD for b in before)
    hawk += sum(_phrase_count(tok, p) for p in HAWK_PHRASES)
    dove += sum(_phrase_count(tok, p) for p in DOVE_PHRASES)
    S = (hawk - dove) / (hawk + dove) if hawk + dove else 0.0
    return dict(P=P, hawk=hawk, dove=dove, S=S)
