# Project Studify — ANN Training & Evaluation Report

- **Model Version:** `studify-asag-ann-v2.0` (`16 -> 64 -> 32 -> 16 -> 1`, GELU/SiLU/Sigmoid)
- **Dataset:** `backend/datasets/MohlerASAG` (`2279` unique deduplicated pairs across `87` question groups)
- **Splits (Question-Grouped, Zero Leakage):** Train=1614 (61 groups), Val=312 (13 groups), Test=353 (13 groups)
- **Loss & Optimizer:** `smoothl1` + `AdamW` (lr=0.002, batch=64, seed=42)
- **Best Epoch:** 35 / 150 (duration: 4.57s)

## Held-Out Evaluation Metrics

| Split | N | MAE [0,1] | RMSE [0,1] | MAE [0,5] | Pearson r | Spearman rho | F1 (@0.60) | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Train | 1614 | 0.1365 | 0.1922 | 0.6825 | 0.5621 | 0.5542 | 0.9094 | 0.7822 |
| Validation | 312 | 0.1250 | 0.1790 | 0.6248 | 0.6661 | 0.5791 | 0.9000 | 0.8217 |
| **Test (Held-Out)** | **353** | **0.1542** | **0.2039** | **0.7710** | **0.3781** | **0.3436** | **0.9165** | **0.7723** |

### Test Confusion Matrix (Threshold >= 0.60)
- TP=291, FP=27, TN=9, FN=26
- Prediction range: [0.0105, 1.0000], mean=0.8185 (target mean=0.8459), non-finite=0

## Known Limitations
- MohlerASAG contains 2,442 short CS answers across 87 questions and is skewed toward high scores (mean 4.19/5.0).
- Predicted similarity reflects surface/lexical/structural overlap against the reference answer and does **not** prove factual correctness.
