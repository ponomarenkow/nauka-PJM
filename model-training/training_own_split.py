""" The same models as in training.py, but tested on hands 'unknown' to the models. """

from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.metrics import balanced_accuracy_score, recall_score, precision_score
import numpy as np
from simple_models import KNN, GNB, DT, MLP


models = [KNN, GNB, DT, MLP]
kfold = RepeatedStratifiedKFold(n_splits=5, n_repeats=2)
acc = np.zeros((len(models)))
rec = np.zeros((len(models)))
prec = np.zeros((len(models)))

training_set = np.loadtxt(fname="data/PJM_training_data.csv", dtype="object", delimiter=",")
Y_train = training_set[1:,0]
Y_train = Y_train.astype(str)
Y_train = np.char.lower(Y_train)
X_train = training_set[1:,1:]

testing_set = np.loadtxt(fname="data/PJM_testing_data.csv", dtype="object", delimiter=",")
Y_test = testing_set[1:,0]
Y_test = Y_test.astype(str)
Y_test = np.char.lower(Y_test)
X_test = testing_set[1:,1:]

for i, model in enumerate(models):
    model.fit(X_train, Y_train)
    preds = model.predict(X_test)
    acc[i] = balanced_accuracy_score(Y_test, preds)
    rec[i] = recall_score(Y_test, preds, average="macro")
    prec[i] = precision_score(Y_test, preds, average="macro")

# for i, model in enumerate(models):
#     model.fit(X_test, Y_test)
#     preds = model.predict(X_train)
#     acc[i,1] = balanced_accuracy_score(Y_train, preds)
#     rec[i,1] = recall_score(Y_train, preds, average="macro")
#     prec[i,1] = precision_score(Y_train, preds, average="macro")

print("KNN, GNB, DT, MLP")
print("balanced accuracy")
print(acc)
print("recall")
print(rec)
print("precision")
print(prec)