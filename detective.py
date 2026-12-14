"""Reads the figures, the evidence and a saved AI answer, applies the limits and prints a report."""

import csv
import json
import sys
from pathlib import Path

LIKELIHOODS = ["Ruled out", "Unlikely", "Neutral", "Likely", "Very likely"]
RISK_LEVELS = ["minor", "low", "moderate", "elevated", "severe"]
NEUTRAL = LIKELIHOODS.index("Neutral")
# Any source not listed here counts as soft.
HARD_SOURCES = {"gst e-invoices", "gst returns", "bank statements", "our own count"}


def is_hard(signal):
    return signal["source"].strip().lower() in HARD_SOURCES


def limit_likelihood(hypothesis, evidence):
    """Return the hypothesis with its likelihood held to what its evidence allows."""
    proposed = hypothesis["likelihood"]
    if proposed not in LIKELIHOODS:
        raise ValueError(f"unknown likelihood: {proposed!r}")
    notes = []
    cited = {}
    for side in ("for", "against"):
        ids = hypothesis.get(side, [])
        cited[side] = [i for i in ids if i in evidence]
        notes += [f"{i} is not in evidence.csv, ignored" for i in ids if i not in evidence]
    hard = {side: any(is_hard(evidence[i]) for i in ids) for side, ids in cited.items()}

    level = LIKELIHOODS.index(proposed)
    if level != NEUTRAL:
        side = "for" if level > NEUTRAL else "against"
        if not cited[side]:
            level = NEUTRAL
            notes.append(f"no evidence {side} it")
        elif level in (0, len(LIKELIHOODS) - 1):
            if not hard[side]:
                level += 1 if level == 0 else -1
                notes.append("only soft evidence")
            elif hard["for"] and hard["against"]:
                level += 1 if level == 0 else -1
                notes.append("hard evidence on both sides")

    return {**hypothesis, **cited, "likelihood": LIKELIHOODS[level], "proposed": proposed,
            "hard_for": hard["for"], "hard_against": hard["against"], "notes": notes}


def limit_risk(risk, cases):
    """Return the borrower's risk level held to what the evidence across all cases allows."""
    proposed = risk["level"]
    if proposed not in RISK_LEVELS:
        raise ValueError(f"unknown risk level: {proposed!r}")
    risky = [h for case in cases for h in case["hypotheses"] if h["adds_risk"]]
    level = RISK_LEVELS.index(proposed)
    note = None

    cleared = all(h["hard_against"] and LIKELIHOODS.index(h["likelihood"]) < NEUTRAL for h in risky)
    if level < RISK_LEVELS.index("moderate") and not cleared:
        level = RISK_LEVELS.index("moderate")
        note = "not every risky hypothesis has hard evidence against it"

    proven = any(h["hard_for"] and LIKELIHOODS.index(h["likelihood"]) > NEUTRAL for h in risky)
    if proposed == "severe" and not proven:
        level = RISK_LEVELS.index("elevated")
        note = "no hard evidence for any risky hypothesis"

    return {**risk, "level": RISK_LEVELS[level], "proposed": proposed, "note": note}


def assess(evidence, answer):
    cases = []
    for case in answer["cases"]:
        flags = [h["adds_risk"] for h in case["hypotheses"]]
        if not all(isinstance(flag, bool) for flag in flags):
            raise ValueError("adds_risk must be true or false")
        if set(flags) != {True, False}:
            raise ValueError("each case needs a hypothesis that adds risk and one that does not")
        cases.append({**case, "hypotheses": [limit_likelihood(h, evidence) for h in case["hypotheses"]]})
    return {"cases": cases, "risk": limit_risk(answer["risk"], cases)}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def days_to_collect(row):
    return round(float(row["owed_by_customers"]) / float(row["sales"]) * 365)


def report(figures, evidence, facts, result):
    risk = result["risk"]
    lines = [f"Risk level: {risk['level']}", f"  AI's reason: {risk['reason']}"]
    if risk["note"]:
        lines.append(f"  Held at {risk['level']}, AI proposed {risk['proposed']}: {risk['note']}")
    lines.append("Figures, days to collect: " +
                 ", ".join(f"{row['year']} {days_to_collect(row)}" for row in figures))
    lines.append("Verified facts:")
    lines += [f"  {fact['id']} {fact['fact']}" for fact in facts]

    checks = []
    for case in result["cases"]:
        lines += ["", f"Anomaly: {case['anomaly']}"]
        for h in case["hypotheses"]:
            lines.append(f"  [{h['likelihood']}] {h['name']}" + ("  (adds risk)" if h["adds_risk"] else ""))
            for side in ("for", "against"):
                for i in h[side]:
                    kind = "hard" if is_hard(evidence[i]) else "soft"
                    lines.append(f"      {side}: {i} ({kind}, {evidence[i]['source']}) {evidence[i]['finding']}")
            if h["notes"]:
                lines.append(f"      AI proposed {h['proposed']}: {'; '.join(h['notes'])}")
            if h["likelihood"] not in (LIKELIHOODS[0], LIKELIHOODS[-1]):
                checks.append(h["check"])

    lines += ["", "Check next:"] + [f"  - {check}" for check in checks]
    return "\n".join(lines)


def main():
    folder = Path(__file__).parent
    try:
        figures = read_csv(folder / "figures.csv")
        rows = read_csv(folder / "evidence.csv")
        evidence = {row["id"]: row for row in rows}
        if len(evidence) != len(rows):
            raise ValueError("evidence.csv uses an id twice")
        facts = read_csv(folder / "facts.csv")
        answer = json.loads((folder / "ai_answer.json").read_text(encoding="utf-8-sig"))
        print(report(figures, evidence, facts, assess(evidence, answer)))
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Cannot make the report: {error!r}")


if __name__ == "__main__":
    main()
