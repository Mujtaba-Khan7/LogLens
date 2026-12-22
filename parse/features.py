import pickle
from collections import Counter
import pandas as pd

with open("data/processed/sequences.pkl", "rb") as f:
    data = pickle.load(f)

columns = [0] + sorted(data["templates"])
counts = {b: Counter(seq) for b, seq in data["sequences"].items()}
X = pd.DataFrame.from_dict(counts, orient="index").reindex(columns=columns).fillna(0).astype(int)
X.columns = ["unknown" if c == 0 else f"E{c}" for c in columns]

splits = pd.read_csv("data/processed/splits.csv").set_index("BlockId")
table = X.join(splits, how="inner")
table.to_pickle("data/processed/features.pkl")
print(table.shape)
print(table.groupby(["split", "Label"]).size())