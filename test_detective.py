import unittest

from detective import assess

EVIDENCE = {
    "S1": {"source": "manager's note"},
    "H1": {"source": "GST e-invoices"},
    "H2": {"source": "bank statements"},
    "X1": {"source": "market rumour"},
}


def hypothesis(likelihood="Neutral", adds_risk=True, for_=(), against=()):
    return {"name": "h", "adds_risk": adds_risk, "likelihood": likelihood,
            "for": list(for_), "against": list(against), "check": "c"}


def run(first, second=None, risk="moderate"):
    second = second or hypothesis(adds_risk=False)
    answer = {"cases": [{"anomaly": "a", "hypotheses": [first, second]}],
              "risk": {"level": risk, "reason": "r"}}
    return assess(EVIDENCE, answer)


def likelihood(**kwargs):
    return run(hypothesis(**kwargs))["cases"][0]["hypotheses"][0]["likelihood"]


class Likelihood(unittest.TestCase):
    def test_moving_needs_evidence_in_that_direction(self):
        self.assertEqual(likelihood(likelihood="Likely"), "Neutral")
        self.assertEqual(likelihood(likelihood="Likely", against=["H1"]), "Neutral")
        self.assertEqual(likelihood(likelihood="Unlikely", for_=["H1"]), "Neutral")

    def test_evidence_that_does_not_exist_is_ignored(self):
        self.assertEqual(likelihood(likelihood="Likely", for_=["E99"]), "Neutral")

    def test_soft_evidence_stops_at_likely_and_unlikely(self):
        self.assertEqual(likelihood(likelihood="Very likely", for_=["S1"]), "Likely")
        self.assertEqual(likelihood(likelihood="Ruled out", against=["S1"]), "Unlikely")

    def test_unlisted_source_is_soft(self):
        self.assertEqual(likelihood(likelihood="Very likely", for_=["X1"]), "Likely")

    def test_hard_evidence_reaches_the_ends(self):
        self.assertEqual(likelihood(likelihood="Very likely", for_=["H1"]), "Very likely")
        self.assertEqual(likelihood(likelihood="Ruled out", against=["H1"]), "Ruled out")

    def test_conflicting_hard_evidence_cannot_settle_it(self):
        self.assertEqual(likelihood(likelihood="Very likely", for_=["H1"], against=["H2"]), "Likely")
        self.assertEqual(likelihood(likelihood="Ruled out", for_=["H1"], against=["H2"]), "Unlikely")


class Risk(unittest.TestCase):
    def test_a_good_story_cannot_take_risk_below_moderate(self):
        story = hypothesis("Unlikely", against=["S1"])
        self.assertEqual(run(story, risk="minor")["risk"]["level"], "moderate")

    def test_hard_evidence_can_take_risk_below_moderate(self):
        cleared = hypothesis("Ruled out", against=["H1"])
        self.assertEqual(run(cleared, risk="minor")["risk"]["level"], "minor")

    def test_severe_needs_hard_evidence_of_something_risky(self):
        soft = hypothesis("Likely", for_=["S1"])
        harmless = hypothesis("Very likely", adds_risk=False, for_=["H1"])
        self.assertEqual(run(soft, harmless, risk="severe")["risk"]["level"], "elevated")
        hard = hypothesis("Likely", for_=["H1"])
        self.assertEqual(run(hard, risk="severe")["risk"]["level"], "severe")


class BadAnswer(unittest.TestCase):
    def test_needs_both_a_risky_and_a_harmless_hypothesis(self):
        with self.assertRaises(ValueError):
            run(hypothesis(), hypothesis())

    def test_unknown_words_are_refused(self):
        with self.assertRaises(ValueError):
            likelihood(likelihood="Certain")
        with self.assertRaises(ValueError):
            run(hypothesis(), risk="high")

    def test_adds_risk_must_be_true_or_false(self):
        with self.assertRaises(ValueError):
            run(hypothesis(adds_risk="false"))


if __name__ == "__main__":
    unittest.main()
