import numpy as np
import matplotlib.pyplot as plt
from pickle import load
from sklearn.utils.multiclass import unique_labels
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay, balanced_accuracy_score

data = np.loadtxt(fname="data/final_dataset.csv", dtype="object", delimiter=",")

Y = data[1:,0]
Y = Y.astype(str)
Y = np.char.lower(Y)
Y = Y.squeeze()
X = data[1:,1:]
X = X.astype(np.float32)

with open("src/static/models/MLP.pkl", "rb") as file:
    MLP = load(file)

labels = unique_labels(Y)

Y_pred = MLP.predict(X)
print(balanced_accuracy_score(Y, Y_pred))

matrix = confusion_matrix(Y, Y_pred)
# the following code was generated with Copilot
fig, ax = plt.subplots(figsize=(max(7, len(labels) * 0.4), max(6, len(labels) * 0.3)))
display = ConfusionMatrixDisplay(matrix, display_labels=labels)
display.plot(ax=ax, values_format="d")
ax.set_xlabel("Etykieta przewidziana")
ax.set_ylabel("Etykieta rzeczywista")
fig.tight_layout()
fig.savefig("model-training/results/matrix-mlp-final.png")
plt.close(fig)