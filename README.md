# fraud-investigator

A payment fraud scoring project that I'm building step by step. The long-term goal is to recommend ALLOW, VERIFY or ESCALATE_TO_HUMAN with evidence a person can check.

**Status: in progress.** The data simulator and fraud model work. The investigation agent isn't built yet.

## What works now
- 9-table DuckDB schema
- Simulator for 5,000 payments with fraud rings and account takeovers
- SQL features that only look at earlier payments
- XGBoost with a time-based split, tuning and calibration
- Tests that check for data leakage

## Results (simulated data)
| Test metric | Without graph feature | With graph feature |
|---|---|---|
| PR-AUC | 0.870 | 0.972 |
| Recall at 1% false alarms | 0.792 | 1.000 |

The test set has only 24 fraud payments, and the simulator's fraud rings favour the graph feature. See [EVALUATION.md](EVALUATION.md) for details and limits.

## Future scope
- Agent with a verifier that checks its evidence
- 2-hop graph investigation and fraud policy search
- Testing on the real IEEE-CIS dataset
- GraphSAGE, API and web interface

## Run it
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.data_gen
python -m src.models.baseline_xgb
python -m pytest -q tests
```
On a Mac, if XGBoost fails with a `libomp` error, install it with `brew install libomp`.