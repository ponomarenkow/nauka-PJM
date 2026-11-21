import numpy as np
from pickle import load
from tabulate import tabulate

data = np.loadtxt(fname="data/final_dataset.csv", dtype="object", delimiter=",")

X = data[1:,1:]
X = X.astype(np.float32)

data2 = np.loadtxt(fname="data/invalid_signs.csv", dtype="object", delimiter=",")

X_other = data2[1:,1:]
X_other = X_other.astype(np.float32)

header = ["gesture type", "min prob.", "average prob.", "max prob.", "std."]

with open("src/static/models/MLP.pkl", "rb") as file:
    MLP = load(file)

Y_prob = MLP.predict_proba(X)
correct = np.max(Y_prob, axis=1)

row1 = ["valid sign"]
row1.append(np.min(correct))
row1.append(np.average(correct))
row1.append(np.max(correct))
row1.append(np.std(correct))


other_prob = MLP.predict_proba(X_other)
other = np.max(other_prob, axis=1)

row2 = ["other gesture"]
row2.append(np.min(other))
row2.append(np.average(other))
row2.append(np.max(other))
row2.append(np.std(other))

table = [header, row1, row2]

print(tabulate(table))

print((correct >= np.average(correct) - (np.std(correct))).sum())
print((other >= np.average(correct) - (np.std(correct))).sum())