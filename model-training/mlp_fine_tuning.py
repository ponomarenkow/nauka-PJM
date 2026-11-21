from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.metrics import balanced_accuracy_score, recall_score, precision_score
import numpy as np
import pandas as pd
from sklearn.neural_network import MLPClassifier
from tabulate import tabulate

data = np.loadtxt(fname="data/final_dataset.csv", dtype="object", delimiter=",")

Y = data[1:,0]
Y = Y.astype(str)
Y = np.char.lower(Y)
X = data[1:,1:]

MLPs = [] 
row0 = ["neurons"]

# for i in range(10, 150, 10):
#     MLPs.append(MLPClassifier(random_state=20, hidden_layer_sizes=(i,), max_iter=1000))
#     row0.append(i)

# for i in range(150, 1000, 50):
#     MLPs.append(MLPClassifier(random_state=20, hidden_layer_sizes=(i,), max_iter=1000))
#     row0.append(i)

for i in range(150, 260, 5):
    MLPs.append(MLPClassifier(random_state=20, hidden_layer_sizes=(i,), max_iter=1000))
    row0.append(i)

n = 5
k = 2
kfold = RepeatedStratifiedKFold(n_splits=n, n_repeats=k, random_state=20)
acc = np.zeros((len(MLPs), n*k))
rec = np.zeros((len(MLPs), n*k))
prec = np.zeros((len(MLPs), n*k))

for i, (train, test) in enumerate(kfold.split(X, Y)):

    print("Kfold" + str(i))

    X_train = X[train]
    Y_train = Y[train]
    X_test = X[test]
    Y_test = Y[test]

    for j, MLP in enumerate(MLPs):
        MLP.fit(X_train, Y_train)
        preds = MLP.predict(X_test)
        acc[j, i] = balanced_accuracy_score(Y_test, preds)
        rec[j, i] = recall_score(Y_test, preds, average="macro")
        prec[j, i] = precision_score(Y_test, preds, average="macro")


row1 = ["BA"]
row2 = ["Rec"]
row3 = ["Prec"]

row1.extend(np.average(acc, axis=1))
row2.extend(np.average(rec, axis=1))
row3.extend(np.average(prec, axis=1))

table = [row0, row1, row2, row3]

print(np.average(acc, axis=1))

df = pd.DataFrame(table)
df.to_csv("model-training/results/mlp_neurons_comparision_final.csv", index=False)

