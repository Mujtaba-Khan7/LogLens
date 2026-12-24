import numpy as np
from sklearn.metrics import precision_recall_fscore_support
from tensorflow.keras.models import load_model
from tensorflow.keras.utils import pad_sequences
from dataset import splits, window, make_input_sequences

model = load_model("models/lstm.keras")
table = splits[splits.split.isin(["val", "test"])].copy()

# collect each different question only once (much faster)
block_rows = {}
unique = set()
for block in table.BlockId:
    block_rows[block] = [tuple(row) for row in make_input_sequences(block)]
    unique.update(block_rows[block])
unique = list(unique)

padded = pad_sequences(unique, maxlen=window + 1, padding="pre")
X, y = padded[:, :-1], padded[:, -1]
probs = model.predict(X, batch_size=2048)

# rank 1 = the real next event was the model's first guess
real = probs[np.arange(len(y)), y]
ranks = (probs > real[:, None]).sum(axis=1) + 1
rank_of = dict(zip(unique, ranks))

table["max_rank"] = [max(rank_of[r] for r in block_rows[b]) for b in table.BlockId]
table.to_csv("data/processed/lstm_scores.csv", index=False)

val = table[table.split == "val"]
for g in range(1, 16):
    p, r, f1, _ = precision_recall_fscore_support(
        val.Label == "Anomaly", val.max_rank > g, average="binary", zero_division=0)
    print(f"g={g}  precision={p:.3f}  recall={r:.3f}  f1={f1:.3f}")