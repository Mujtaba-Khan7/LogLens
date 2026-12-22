import pandas as pd
from sklearn.ensemble import IsolationForest

table = pd.read_pickle("data/processed/features.pkl")

cols = []
for c in table.columns:
    if c != "Label" and c != "split":
        cols.append(c)

# learn only what normal looks like
normal_train = table[(table.split == "train") & (table.Label == "Normal")]
model = IsolationForest(n_estimators=100, random_state=42 , contamination='auto')
model.fit(normal_train[cols])

table["score"] = -model.score_samples(table[cols])  # higher = weirder
table[["split", "Label", "score"]].to_csv("data/processed/scores.csv")

print(table.groupby("Label").score.mean())