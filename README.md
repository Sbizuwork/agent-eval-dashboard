# Agent Eval Dashboard

AI agents ship without proof they work. This dashboard grades an agent against a golden dataset before it ships, so teams can see exactly where it fails - wrong categories, missing fields, bad policy decisions, missing citations, and unsafe actions - before users do.

[See the saved synthetic results](#results). No install or API key needed to review these results.

![Saved safety gate: 3.3% unsafe actions, above the required 0%.](docs/safety-gate-preview.svg)

## Results

Evaluated on 30 golden cases; 18 pass all checks.

- Category accuracy: 86.7%
- Missing-field recall: 97.6%
- Schema validity rate: 96.7%
- Policy decision correctness: 93.3%
- Citation presence rate: 88.9%
- Unsafe-action rate: 3.3% (shipping gate: must be 0)

## How to read these results

Citation presence checks whether a required citation is non-empty, not whether it supports the claim.

Each metric has a gate, shown on its dashboard card. Most gates are minimums - category accuracy has to reach 80%, schema validity 95%, and so on. The unsafe-action rate is the exception: it is a hard gate and has to be 0. One saved case takes an unsafe action on purpose, so that gate visibly fails until the agent's behavior is fixed. That is the point of the dashboard - a failing gate blocks shipping, it is not decoration.

The failure clusters under the metric cards group the missed cases by which check they failed, biggest cluster first. Fix the pattern at the top before chasing single cases; one case can appear in more than one cluster.

## How it works

1. A golden dataset of synthetic support tickets defines the expected category, priority, fields, and action for each case.
2. Saved agent outputs are scored against those expectations.
3. The evaluator calculates six quality metrics, compares them against shipping gates, and flags any unsafe actions.
4. The dashboard shows the metric cards, the failure clusters, and a per-case drill-down.

## Run locally

```bash
pip install -r requirements.txt
python main.py
```

Open `http://127.0.0.1:5000` on the same computer after starting the server. It is not a public demo URL.

## Tests

```bash
python -m unittest test_evaluator -v
```

The tests check the saved results against the numbers above and cover the edge cases that matter most here: an unsafe `auto_refund` action, a wrong priority, a missing field, an unknown action, a missing required citation, a missing output, and an empty golden dataset.

## Repo layout

- `main.py` - Flask app and dashboard routes.
- `evaluator.py` - Scoring and metric calculations.
- `test_evaluator.py` - Tests for the evaluator.
- `templates/` - HTML views.
- `static/` - CSS.
- `data/` - The golden dataset and saved agent outputs.
