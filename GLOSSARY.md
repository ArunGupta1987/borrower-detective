# Borrower Detective

Helps a credit analyst investigate why a borrower's numbers look odd and how risky the borrower is.

## Language

### Investigating

**Anomaly**:
Something about a borrower that looks odd and needs a reason.
_Avoid_: Red flag, alert

**Case investigation**:
The open inquiry into one anomaly of one borrower. A borrower can have several at once.
_Avoid_: Ticket, issue

**Hypothesis**:
A possible reason that could logically account for the anomaly in a case investigation, consistent with the verified facts about the borrower.
_Avoid_: Explanation, theory, story

**Verified fact**:
Something already established about the borrower.

### Weighing

**Information signal**:
A new piece of information about a borrower. For each hypothesis it is evidence for, evidence against, or neither.
_Avoid_: Data point, claim

**Soft evidence**:
An information signal resting on what someone says. On its own it can take a hypothesis no further than Likely or Unlikely.
_Avoid_: Anecdote

**Hard evidence**:
An information signal from an official record, or from something we counted ourselves. Required for Very likely or Ruled out.
_Avoid_: Proof

**Hypothesis likelihood**:
How far the evidence supports one hypothesis within its case investigation: Ruled out, Unlikely, Neutral, Likely or Very likely. Every hypothesis starts at Neutral.
_Avoid_: Grade, score, confidence

**Risk level**:
How risky the borrower looks as a whole, across all its case investigations: minor, low, moderate, elevated or severe.
_Avoid_: Risk score, rating
