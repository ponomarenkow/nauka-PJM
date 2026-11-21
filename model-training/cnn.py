""" Implements and trains a CNN model inspired by Moustafa et al. """
import os
import numpy as np
import pandas as pd
import torch
from torch import nn, cuda, optim
from torch.utils.data import Dataset, DataLoader
from torchvision.io import read_image
from torchvision.transforms import Grayscale
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.metrics import balanced_accuracy_score

device = "cuda" if cuda.is_available() else "cpu"

labels = ["a", "b", "c", "e", "i", "l", "m", "n", "o", "p", "r", "s", "t", "u", "w", "y", "1", "2", "3", "4", "5"]
encodings = {}
for i in range(0, len(labels)):
    encodings[labels[i]] = i

save_file = "src/static/models/CNN.pth"
img_dir = "data/point_images/"

data = np.loadtxt(fname="data/final_dataset.csv", dtype="object", delimiter=",")

X = data[1:,1:]
Y_str = data[1:,0]
Y_str = Y_str.astype(str)
Y_str = np.char.lower(Y_str)
Y = np.array(list(map(lambda k: encodings[k], Y_str)))

X = X.astype(np.float32)
Y = Y.astype(np.int64).flatten()


class imgDataset(Dataset):
    def __init__(self, labels, dir):
        self.labels = labels
        self.img_dir = dir

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        img_path = os.path.join(self.img_dir, "sign_" + str(idx) + ".png")
        img = read_image(img_path)
        img = Grayscale()(img)
        img = img / 255 # converts the input to float, expected by the model
        label = self.labels[idx]
        return img, label


dataset = imgDataset(Y, img_dir)

# class generated with ChatGPT
class Network(nn.Module):
    def __init__(self, num_classes=len(labels), in_channels=1):
        super().__init__()

        # First convolutional block
        self.conv1 = nn.Conv2d(
            in_channels, 16, kernel_size=3, padding=1
        )
        self.pool1 = nn.MaxPool2d(kernel_size=3, stride=3)

        # Second convolutional block
        self.conv2 = nn.Conv2d(
            16, 32, kernel_size=3, padding=1
        )
        self.pool2 = nn.MaxPool2d(kernel_size=3, stride=3)

        # Third convolutional block
        self.conv3 = nn.Conv2d(
            32, 64, kernel_size=3, padding=1
        )
        self.pool3 = nn.MaxPool2d(kernel_size=3, stride=3)

        # Normalisation and regularisation
        self.bn = nn.BatchNorm2d(64)
        self.dropout = nn.Dropout(0.25)

        # Fully connected layers
        self.fc1 = nn.Linear(64 * 2 * 2, 256)
        self.fc2 = nn.Linear(256, num_classes)

        self.relu = nn.ReLU()

    def forward(self, x):

        # Convolutional block 1
        x = self.relu(self.conv1(x))
        x = self.pool1(x)

        # Convolutional block 2
        x = self.relu(self.conv2(x))
        x = self.pool2(x)

        # Convolutional block 3
        x = self.relu(self.conv3(x))
        x = self.pool3(x)

        # Batch normalisation
        x = self.bn(x)

        # Flatten feature maps
        x = torch.flatten(x, start_dim=1)

        # Dropout
        x = self.dropout(x)

        # Fully connected layers
        x = self.relu(self.fc1(x))
        x = self.fc2(x)

        return x


n = 5
k = 2
kfold = RepeatedStratifiedKFold(n_splits=n, n_repeats=k, random_state=20)

acc = np.zeros((n*k))

learning_rate = 1e-4
epochs = 1000
batch = 32

def test_model():
    for z, (train, test) in enumerate(kfold.split(X, Y)):

        print("Kfold " + str(z))

        model = Network().to(device)
        loss_fn = nn.CrossEntropyLoss()
        optimizer = optim.Adamax(model.parameters(), learning_rate)

        train_set = torch.utils.data.Subset(dataset, train)
        test_set = torch.utils.data.Subset(dataset, test)

        train_loader = DataLoader(train_set, batch_size=batch, shuffle=False)
        test_loader = DataLoader(test_set, batch_size=batch, shuffle=False)

        for i in range(0, epochs):
            for X_train, Y_train in train_loader:
                Y_pred = model(X_train)
                loss = loss_fn(Y_pred, Y_train)
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()

        preds = []
        tests = []

        with torch.no_grad():
            for X_test, Y_test in test_loader:
                tests.extend(Y_test)
                Y_pred = model(X_test)
                _, predicted = torch.max(Y_pred, 1)
                preds.extend(predicted)

        acc[z] = balanced_accuracy_score(tests, preds)
        print(acc[z])

    print("Average balanced accuracy")
    print(np.average(acc))
    np.savetxt("model-training/results/CNN-accuracies-final.csv", acc, delimiter=",")

def train_model():
    global model
    model = Network().to(device)

    loss_fn = nn.CrossEntropyLoss()
    optimizer = optim.Adamax(model.parameters(), learning_rate)

    data_loader = DataLoader(dataset, batch_size=batch, shuffle=True)

    for i in range(0, epochs):
        for X_train, Y_train in data_loader:
            Y_pred = model(X_train)
            loss = loss_fn(Y_pred, Y_train)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        print("epoch " + str(i) + ", latest loss: " + str(loss.item()))

    torch.save(model.state_dict(), save_file)

    

test_model()
# train_model()