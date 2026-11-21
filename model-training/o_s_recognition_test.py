from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.metrics import balanced_accuracy_score, recall_score, precision_score
import numpy as np
import pandas as pd
from improved_mpl import improvedMLP

data = np.loadtxt(fname="data/final_dataset.csv", dtype="object", delimiter=",")

Y = data[1:,0]
Y = Y.astype(str)
Y = np.char.lower(Y)
X = data[1:,1:]
X = X.astype(np.float32)


MLP = improvedMLP(random_state=20, hidden_layer_sizes=(200,), max_iter=1000)

n = 5
k = 2
kfold = RepeatedStratifiedKFold(n_splits=n, n_repeats=k, random_state=20)
acc = np.zeros(n*k)
rec = np.zeros(n*k)
prec = np.zeros(n*k)

for i, (train, test) in enumerate(kfold.split(X, Y)):

    X_train = X[train]
    Y_train = Y[train]
    X_test = X[test]
    Y_test = Y[test]

    MLP.fit(X_train, Y_train)
    preds = MLP.pred(X_test)
    acc[i] = balanced_accuracy_score(Y_test, preds)
    rec[i] = recall_score(Y_test, preds, average="macro")
    prec[i] = precision_score(Y_test, preds, average="macro")

print(np.average(acc))
print(np.average(rec))
print(np.average(prec))

df = pd.DataFrame([acc, rec, prec])
df.to_csv("model-training/results/improved_mlp.csv", index=False)

