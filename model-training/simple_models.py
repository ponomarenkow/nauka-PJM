from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier

KNN = KNeighborsClassifier(n_neighbors=5)
GNB = GaussianNB()
DT = DecisionTreeClassifier(random_state=20)
RF = RandomForestClassifier(n_estimators=100, random_state=20)
SVM = SVC(random_state=20)
MLP = MLPClassifier(random_state=20)