import pickle
import pandas as pd

with open("data/processed/sequences.pkl", "rb") as f:
    data = pickle.load(f)
splits = pd.read_csv("data/processed/splits.csv")

window = 10                        # how many past events the model sees
END = max(data["templates"]) + 2   # marks "this block is over"
vocab_size = END + 1               # 0 is kept for padding

sequences = {}
for block, events in data["sequences"].items():
    sequences[block] = [e + 1 for e in events] + [END]


def make_input_sequences(block):
    seq = sequences[block]
    rows = []
    for i in range(1, len(seq)):
        rows.append(seq[:i + 1][-(window + 1):])   # past events + next event
    return rows