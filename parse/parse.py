import pickle, re
from collections import defaultdict
from itertools import islice
import pandas as pd
from drain3 import TemplateMiner
from drain3.masking import MaskingInstruction
from drain3.template_miner_config import TemplateMinerConfig

MAX_LINES = None
BLK = re.compile(r"blk_-?\d+")

def read_log():
    with open("data/raw/HDFS.log") as f:
        for line in islice(f, MAX_LINES):
            parts = line.rstrip().split(maxsplit=5)
            if len(parts) == 6:
                yield set(BLK.findall(line)), parts[5]

config = TemplateMinerConfig()
config.masking_instructions = [
    MaskingInstruction(r"blk_-?\d+", "BLK"),
    MaskingInstruction(r"(\d{1,3}\.){3}\d{1,3}(:\d+)?", "IP"),
]
miner = TemplateMiner(config=config)

splits = pd.read_csv("data/processed/splits.csv")
train_ids = set(splits[splits.split == "train"].BlockId)

# learn templates from training lines only
for blocks, msg in read_log():
    if blocks & train_ids:
        miner.add_log_message(msg)

# match every line; 0 means unknown
sequences = defaultdict(list)
for blocks, msg in read_log():
    cluster = miner.drain and miner.match(msg)
    event = cluster.cluster_id if cluster else 0
    for b in blocks:
        sequences[b].append(event)

templates = {c.cluster_id: c.get_template() for c in miner.drain.clusters}
with open("data/processed/sequences.pkl", "wb") as f:
    pickle.dump({"sequences": dict(sequences), "templates": templates}, f)

for i, t in templates.items():
    print(i, t)