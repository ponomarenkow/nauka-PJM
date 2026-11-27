import numpy as np

dnn = np.loadtxt(fname="model-training/results/DNN-accuracies-final.csv", dtype="float")
cnn = np.loadtxt(fname="model-training/results/CNN-accuracies-final.csv", dtype="float")

print("DNN", np.average(dnn), np.std(dnn))
print("CNN", np.average(cnn), np.std(cnn))