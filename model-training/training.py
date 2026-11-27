from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.metrics import balanced_accuracy_score, recall_score, precision_score
from simple_models import KNN, GNB, DT, RF, SVM, MLP
import numpy as np
import pandas as pd
from tabulate import tabulate

data = np.loadtxt(fname="data/final_dataset.csv", dtype="object", delimiter=",")

Y = data[1:,0]
Y = Y.astype(str)
Y = np.char.lower(Y)
X = data[1:,1:]

models = [KNN, GNB, DT, RF, SVM, MLP]

n = 5
k = 2
kfold = RepeatedStratifiedKFold(n_splits=n, n_repeats=k, random_state=20)
acc = np.zeros((len(models), n*k))
rec = np.zeros((len(models), n*k))
prec = np.zeros((len(models), n*k))

for i, (train, test) in enumerate(kfold.split(X, Y)):

    X_train = X[train]
    Y_train = Y[train]
    X_test = X[test]
    Y_test = Y[test]

    for j, model in enumerate(models):
        model.fit(X_train, Y_train)
        preds = model.predict(X_test)
        acc[j, i] = balanced_accuracy_score(Y_test, preds)
        rec[j, i] = recall_score(Y_test, preds, average="macro")
        prec[j, i] = precision_score(Y_test, preds, average="macro")

heading = ["", "KNN", "GNB", "DT", "RF", "SVM", "MLP"]
row1 = ["BA"]
row1b = ["BA std"]
row2 = ["Rec"]
row3 = ["Prec"]

row1.extend(np.average(acc, axis=1))
row1b.extend(np.std(acc, axis=1))
row2.extend(np.average(rec, axis=1))
row3.extend(np.average(prec, axis=1))

table = [heading, row1, row1b, row2, row3]

print(tabulate(table))

df = pd.DataFrame(table)
df.to_csv("model-training/results/simple_models_final_with_std.csv", index=False)

