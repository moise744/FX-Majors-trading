import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.info.fedtone import score


def test_hawkish_pairs_and_phrases():
    r = score("We see rising inflation and strong growth. Further gradual increases will be appropriate.")
    # rising->inflation, strong->growth; phrases: "further gradual increases" and "gradual increases" (nested, both counted)
    assert r["hawk"] == 4 and r["dove"] == 0 and r["S"] == 1.0


def test_dovish_and_window():
    r = score("Inflation remains muted. We will be patient. Weak demand. The economy, in my view, is weak.")
    # "muted" after inflation: not counted; patient (phrase); weak->demand AND weak->economy (frozen rule ignores
    # sentence boundaries: "weak demand. the economy" puts weak 3 tokens before economy); "is weak" after economy: not counted
    assert r["dove"] == 3 and r["hawk"] == 0


def test_window_is_three_tokens_before():
    assert score("higher a b inflation")["hawk"] == 1      # 3 tokens before: counted
    assert score("higher a b c inflation")["hawk"] == 0    # 4 tokens before: not counted


def test_policy_content_and_zero():
    r = score("Monetary policy and the federal funds rate; interest rates and inflation.")
    assert r["P"] == 4                                      # monetary policy, federal funds, interest rates, inflation
    assert score("Community banks serve rural areas.")["S"] == 0.0
