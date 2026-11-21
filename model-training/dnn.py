""" Implements and trains a DNN model based on Barańczyk and Duch. """

import numpy as np
import pandas as pd
import torch
from torch import nn, cuda, optim
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.metrics import balanced_accuracy_score

device = "cuda" if cuda.is_available() else "cpu"

labels = ["a", "b", "c", "e", "i", "l", "m", "n", "o", "p", "r", "s", "t", "u", "w", "y", "1", "2", "3", "4", "5"]
encodings = {}
for i in range(0, len(labels)):
    encodings[labels[i]] = i

save_file = "src/static/models/DNN.pth"

data = np.loadtxt(fname="data/final_dataset.csv", dtype="object", delimiter=",")
# data = pd.read_csv("data/PJM_combined.csv", delimiter=",")
# data = data[data["label"].isin(labels)]
# data = data.to_numpy()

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
            nn.Linear(64, 21)
            )

    def forward(self, x):
        x = self.flatten(x)
        logits = self.stack(x)
        return logits



n = 5
k = 2
kfold = RepeatedStratifiedKFold(n_splits=n, n_repeats=k, random_state=20)

acc = np.zeros((n*k))

learning_rate = 1e-4
epochs = 1000
batch = 100

def test_model():
    for z, (train, test) in enumerate(kfold.split(X, Y)):

        print("Kfold " + str(z))

        X_train = X[train]
        Y_train = Y[train]
        X_test = X[test]
        Y_test = Y[test]

        model = Network().to(device)
        loss_fn = nn.CrossEntropyLoss() # changed - no built-in function for categorical cross entropy
        optimizer = optim.Adamax(model.parameters(), learning_rate)

        for i in range(0, epochs):
            for j in range(0, len(X_train), batch):
                X_batch = X_train[j:j+batch]
                Y_pred = model(X_batch)
                Y_batch = Y_train[j:j+batch]
                loss = loss_fn(Y_pred, Y_batch.squeeze())
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()

        correct = 0
        preds = []

        with torch.no_grad():
            for j in range(0, len(X_test), batch):
                X_batch = X_test[j:j+batch]
                Y_pred = model(X_batch)
                _, predicted = torch.max(Y_pred, 1)
                preds.extend(predicted)
                Y_batch = Y_test[j:j+batch]
                correct += (predicted == Y_batch.squeeze()).sum().item()

        acc[z] = balanced_accuracy_score(Y_test.squeeze(), preds)
        print(acc[z])

    print("Average balanced accuracy")
    print(np.average(acc))
    np.savetxt("model-training/results/DNN-accuracies-final.csv", acc, delimiter=",")

def train_model():
    global model
    model = Network().to(device)

    learning_rate = 1e-4
    epochs = 1000
    batch = 100
    loss_fn = nn.CrossEntropyLoss() # changed - no built-in function for categorical cross entropy
    optimizer = optim.Adamax(model.parameters(), learning_rate)

    for i in range(0, epochs):
        for j in range(0, len(X), batch):
            X_train = X[j:j+batch]
            Y_pred = model(X_train)
            Y_train = Y[j:j+batch]
            loss = loss_fn(Y_pred, Y_train.squeeze())
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        print("epoch " + str(i) + ", latest loss: " + str(loss.item()))

    torch.save(model.state_dict(), save_file)

    

test_model()
# train_model()