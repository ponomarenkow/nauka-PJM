import numpy as np
from pickle import load
from sklearn.utils.multiclass import unique_labels
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay

data = np.loadtxt(fname="data/final_dataset.csv", dtype="object", delimiter=",")

Y = data[1:,0]
Y = Y.astype(str)
Y = np.char.lower(Y)
Y = Y.squeeze()
X = data[1:,1:]
X = X.astype(np.float32)

with open("src/static/models/MLP_improved.pkl", "rb") as file:
    MLP = load(file)

labels = unique_labels(Y)

Y_pred = MLP.pred(X)

matrix = confusion_matrix(Y, Y_pred)
ConfusionMatrixDisplay(matrix, display_labels=labels).plot().figure_.savefig("model-training/results/matrix-mlp-improved.png")