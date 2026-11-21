from sklearn.neural_network import MLPClassifier
from scipy.spatial.distance import cdist

class improvedMLP(MLPClassifier):

    def pred(self, X):
        preds = self.predict(X)
        for i, pred in enumerate(preds):
            if pred in ['o', 's']:
                x3 = X[i][3*3]
                y3 = X[i][3*3+1]
                x4 = X[i][4*3]
                y4 = X[i][4*3+1]
                x8 = X[i][8]
                y8 = X[i][8*3+1]
                if cdist([[x8, y8]], [[x4, y4]]) < cdist([[x8, y8]], [[x3, y3]]):
                    preds[i] = 'o'
                else:
                    preds[i] = 's'
        return preds