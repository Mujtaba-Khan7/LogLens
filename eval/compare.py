import pandas as pd
from sklearn.metrics import precision_recall_fscore_support
from metrics import best_threshold

iso = pd.read_csv("data/processed/scores.csv", index_col=0)
lstm = pd.read_csv("data/processed/lstm_scores.csv", index_col="BlockId")


def scores(y, pred):
    return precision_recall_fscore_support(y, pred, average="binary", zero_division=0)[:3]


# choose both settings on validation
iso_val = iso[iso.split == "val"]
threshold = best_threshold(iso_val.Label == "Anomaly", iso_val.score)
val = lstm[lstm.split == "val"]
g = max(range(1, 16), key=lambda k: scores(val.Label == "Anomaly", val.max_rank > k)[2])

# score both on the same test blocks
test = lstm[lstm.split == "test"]
y = test.Label == "Anomaly"
predictions = {"Isolation Forest": iso.loc[test.index].score >= threshold,
               "LSTM": test.max_rank > g}

report = "| Model | Precision | Recall | F1 |\n|---|---|---|---|\n"
for name, pred in predictions.items():
    p, r, f1 = scores(y, pred)
    report += f"| {name} | {p:.3f} | {r:.3f} | {f1:.3f} |\n"

for name, pred in predictions.items():
    report += f"\n{name} missed: {list(test.index[y & ~pred][:3])}"
    report += f"\n{name} false alarms: {list(test.index[~y & pred][:3])}\n"

with open("results/comparison.md", "w") as f:
    f.write(report)
print(report)