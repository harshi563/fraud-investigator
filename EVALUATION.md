# Evaluation

All results are on **simulated data**: 5,000 payments with two fraud patterns (fraud rings and account takeovers). They don't show how the model would do on real payments.

## Setup
- Split by time: 60% train, 20% validation, 20% test
- Both models got the same tuning and Platt calibration on validation data
- The graph feature is the number of other cards that used the same device earlier

## Test results (1,000 payments, 24 fraud)

| Metric | Without graph | With graph |
|---|---|---|
| PR-AUC | 0.870 | 0.972 |
| ROC-AUC | 0.994 | 0.999 |
| Recall at 1% false alarms | 0.792 | 1.000 |
| Recall at 5% false alarms | 1.000 | 1.000 |
| Brier score (lower is better) | 0.0091 | 0.0040 |
| ECE (lower is better) | 0.0073 | 0.0054 |

PR-AUC gain from the graph feature, 95% bootstrap range: 0.034 to 0.198.

## Limits
- Only 24 fraud payments in the test data
- I designed the fraud rings to share devices, which favours the graph feature
- Fraud payments from the same case are related, so the real uncertainty is probably wider than the range above
- False alarms on shared university Wi-Fi are not measured yet
- Not yet tested on real data