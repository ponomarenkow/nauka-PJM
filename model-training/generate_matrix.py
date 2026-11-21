import torch
from torch import nn
import pandas as pd
import numpy as np
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay

labels = ["a", "b", "c", "e", "i", "l", "m", "n", "o", "p", "r", "s", "t", "u", "w", "y", "1", "2", "3", "4", "5"]
encodings = {}
for i in range(0, len(labels)):
    encodings[labels[i]] = i

data = pd.read_csv("data/PJM_combined.csv", delimiter=",")
data = data[data["label"].isin(labels)]
data = data.to_numpy()

X = data[1:,1:]
Y_str = data[1:,0]
Y_str = Y_str.astype(str)
Y_str = np.char.lower(Y_str)
Y = np.array(list(map(lambda k: encodings[k], Y_str)))

X = torch.tensor(X.astype(np.float32))
Y = torch.tensor(Y.astype(np.int64)).reshape(-1, 1)

class Network(nn.Module):

    def __init__(self):
        super(Network, self).__init__()
        self.flatten = nn.Flatten()
        self.stack = nn.Sequential(
            nn.Linear(3*21, 1035),
            nn.LeakyReLU(),
            nn.Linear(1035, 512),
            nn.LeakyReLU(),
            nn.Linear(512, 256),
            nn.LeakyReLU(),
            nn.Linear(256, 128),
            nn.LeakyReLU(),
            nn.Linear(128, 64),
            nn.LeakyReLU(),
            nn.Linear(64, 23)
            )

    def forward(self, x):
        x = self.flatten(x)
        logits = self.stack(x)
        return logits

DNN = Network()
DNN.load_state_dict(torch.load("src/static/models/DNN.pth", weights_only=True))
DNN.eval()

Y_pred = DNN(X)
_, preds = torch.max(Y_pred, 1)

matrix = confusion_matrix(Y.squeeze(), preds)
ConfusionMatrixDisplay(matrix, display_labels=labels).plot().figure_.savefig("model-training/imgs/matrix-dnn.png")