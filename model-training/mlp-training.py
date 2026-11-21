import numpy as np
from sklearn.neural_network import MLPClassifier
from improved_mpl import improvedMLP
from pickle import dump

data = np.loadtxt(fname="data/final_dataset.csv", dtype="object", delimiter=",")

Y = data[1:,0]
Y = Y.astype(str)
Y = np.char.lower(Y)
X = data[1:,1:]

# MLP = MLPClassifier(random_state=20, hidden_layer_sizes=(200,), max_iter=1000)
MLP = improvedMLP(random_state=20, hidden_layer_sizes=(200,), max_iter=1000)

MLP.fit(X, Y)

with open("src/static/models/MLP_improved.pkl", "wb") as file:
    dump(MLP, file, protocol=5)