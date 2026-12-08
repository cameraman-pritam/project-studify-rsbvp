# Project Studify — ANN Training & Evaluation Report

- **Model Version:** `studify-asag-ann-v2.0` (`16 -> 64 -> 32 -> 16 -> 1`, GELU/SiLU/Sigmoid)
- **Dataset:** `backend/datasets/MohlerASAG` (`2279` unique deduplicated pairs across `87` question groups)
- **Splits (Question-Grouped, Zero Leakage):** Train=1614 (61 groups), Val=312 (13 groups), Test=353 (13 groups)
- **Loss & Optimizer:** `mse` + `AdamW` (lr=0.002, batch=64, seed=42)
- **Best Epoch:** 36 / 56 (duration: 0.59s)

## Held-Out Evaluation Metrics

| Split | N | MAE [0,1] | RMSE [0,1] | MAE [0,5] | Pearson r | Spearman rho | F1 (@0.60) | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Train | 1614 | 0.1448 | 0.1904 | 0.7239 | 0.5754 | 0.5690 | 0.9112 | 0.7962 |
| Validation | 312 | 0.1354 | 0.1784 | 0.6768 | 0.6725 | 0.5769 | 0.9081 | 0.8350 |
| **Test (Held-Out)** | **353** | **0.1564** | **0.1973** | **0.7821** | **0.3918** | **0.3431** | **0.9236** | **0.7714** |

### Test Confusion Matrix (Threshold >= 0.60)
- TP=296, FP=28, TN=8, FN=21
- Prediction range: [0.0847, 0.9953], mean=0.7970 (target mean=0.8459), non-finite=0

## Known Limitations
- MohlerASAG contains 2,442 short CS answers across 87 questions and is skewed toward high scores (mean 4.19/5.0).
- Predicted similarity reflects surface/lexical/structural overlap against the reference answer and does **not** prove factual correctness.
