import pandas as pd
from sklearn.model_selection import train_test_split

df = pd.read_csv("data/raw/anomaly_label.csv")

# splitting data into train(70%),test(15%),validation(15%)
train, rest = train_test_split(df, test_size=0.3, stratify=df.Label, random_state=42)
val, test = train_test_split(rest, test_size=0.5, stratify=rest.Label, random_state=42)

out = pd.concat([train.assign(split="train"), val.assign(split="val"), test.assign(split="test")])
out.to_csv("data/processed/splits.csv", index=False)
print(out.groupby(["split", "Label"]).size())