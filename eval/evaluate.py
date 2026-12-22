from pathlib import Path
import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from metrics import best_threshold

df = pd.read_csv("data/processed/scores.csv")
val, test = df[df.split == "val"], df[df.split == "test"]

threshold = best_threshold(val.Label == "Anomaly", val.score)
y_true = test.Label == "Anomaly"
y_pred = test.score >= threshold

p, r, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="binary", zero_division=0)
report = (f"# Isolation Forest baseline\n\n"
          f"- Threshold: {threshold:.4f}\n- Precision: {p:.3f}\n"
          f"- Recall: {r:.3f}\n- F1: {f1:.3f}\n"
          f"- Confusion matrix [[TN, FP], [FN, TP]]: {confusion_matrix(y_true, y_pred).tolist()}\n")

Path("results").mkdir(exist_ok=True)
Path("results/baseline.md").write_text(report)
print(report)