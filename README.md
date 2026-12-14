# Borrower Detective

```
python detective.py
python -m unittest
```

Python only, with no internet and no keys. The words used here are defined in `GLOSSARY.md`.

| File | What it holds |
|---|---|
| `figures.csv` | The borrower's sales and what customers owe |
| `evidence.csv` | Information signals |
| `facts.csv` | Verified facts about the borrower |
| `ai_answer.json` | Stand-in for the AI, written by hand |

Version 1 does not connect to an AI: editing `evidence.csv` does not change the hypotheses or likelihoods until `ai_answer.json` is updated too. It keeps no history of past runs.

Hard sources are listed in `HARD_SOURCES` in `detective.py`. Every other source is soft.
