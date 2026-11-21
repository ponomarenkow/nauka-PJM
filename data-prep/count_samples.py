import pandas as pd

data = pd.read_csv("data/final_dataset.csv")

data["label"] = data["label"].str.lower()

classes = data["label"].value_counts()

print(classes)