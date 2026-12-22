# Parsing

Parsing turns raw HDFS logs into a table of numbers that a model can learn from.

```
split.py  →  parse.py  →  features.py
```

## Input

Both files come from the HDFS_v1 dataset on [LogHub](https://github.com/logpai/loghub) and go in `data/raw/`. They are not committed to Git.

| File | What's in it |
|---|---|
| `HDFS.log` | Raw log lines |
| `anomaly_label.csv` | Each block ID, marked `Normal` or `Anomaly` |

## Steps

### 1. split.py

Divides the block IDs into train (70%), validation (15%) and test (15%). Each split keeps about the same share of anomalies, and the seed is fixed so the result can be repeated.

This happens first to avoid data leakage i.e. parser never learns from test data.

- **Input:** `anomaly_label.csv`
- **Output:** `data/processed/splits.csv` (`BlockId`, `Label`, `split`)

### 2. parse.py

Uses Drain3 to turn log lines into event templates. Block IDs and IP addresses are masked, so similar lines count as the same event.

Templates are learned from training blocks only. Lines that match no template are marked `0` (unknown).

- **Input:** `HDFS.log`, `splits.csv`
- **Output:** `data/processed/sequences.pkl`, holding the event order for each block and the list of templates

### 3. features.py

Counts how often each event appears in each block.

- **Input:** `sequences.pkl`, `splits.csv`
- **Output:** `data/processed/features.pkl`, with one row per block:

For eg :

| BlockId | unknown | E1 | E2 | E3 | Label | split |
|---|---|---|---|---|---|---|
| blk_111 | 0 | 2 | 1 | 1 | Normal | train |

