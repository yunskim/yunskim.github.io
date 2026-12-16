"""Three data examples for Cayley–Hamilton; NumPy, scikit-learn, SymPy."""
import numpy as np
from sklearn.datasets import load_iris
import sympy as sp

# R AirPassengers, monthly totals (thousands), January 1949–December 1954.
# https://search.r-project.org/R/refmans/datasets/html/AirPassengers.html
# https://github.com/zainiqbalsaputra-ux/airpassengers-dataset/blob/main/airline-passengers.csv
air = np.array([
    [112,118,132,129,121,135,148,148,136,119,104,118],
    [115,126,141,135,125,149,170,170,158,133,114,140],
    [145,150,178,163,172,178,199,199,184,162,146,166],
    [171,180,193,181,183,218,230,242,209,191,172,194],
    [196,196,236,235,229,243,264,272,237,211,180,201],
    [204,188,235,227,234,264,302,293,259,229,203,229],
], dtype=float).ravel()

def airline():
    train, test = air[:60], air[60:]
    design = np.column_stack((train[1:-1], train[:-2]))
    a, b = np.linalg.lstsq(design, train[2:], rcond=None)[0]
    A = np.array([[a,b],[1,0]])
    state = np.array([train[-1], train[-2]])
    pred = []
    for _ in test:
        state = A @ state
        pred.append(state[0])
    pred = np.array(pred)
    gain = train[12:] @ train[:-12] / (train[:-12] @ train[:-12])
    seasonal = gain * train[-12:]
    naive = train[-12:]
    print("AirPassengers AR2", a,b, "roots",np.linalg.eigvals(A))
    print("CH residual", np.linalg.norm(A @ A-a*A-b*np.eye(2)))
    print("seasonal gain",gain)
    print("month actual, AR2, seasonal, naive")
    print(np.column_stack((test, pred, seasonal, naive)).round(3))
    for name,p in [("AR2",pred),("seasonal",seasonal),("naive",naive)]:
        print(name,"MAE",np.mean(abs(test-p)),"RMSE",np.sqrt(np.mean((test-p)**2)))

def iris():
    # https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_iris.html
    X = load_iris().data
    X = X-X.mean(axis=0)
    C = X.T @ X/(len(X)-1)
    vals = np.linalg.eigvalsh(C)
    I = np.eye(C.shape[0])
    P = I.copy()
    for l in vals[:-1]:
        P = P @ ((C-l*I)/(vals[-1]-l))
    coef = np.poly(vals)
    residual = I*coef[0]
    for c in coef[1:]:
        residual = C @ residual+c*I
    v, U = np.linalg.eigh(C)
    ref = np.outer(U[:,-1], U[:,-1])
    print("\nIris covariance\n", C)
    print("eigenvalues", vals, "characteristic coeffs",coef)
    print("CH residual",np.linalg.norm(residual))
    print("P\n",P)
    print("projection error",np.linalg.norm(P-ref),
          "idempotence",np.linalg.norm(P@P-P),
          "retained variance",np.trace(P@C)/np.trace(C))
    print("first centered sample",X[0],"projected",P@X[0])

# Undirected Florentine families graph, 15 families and 20 recorded ties.
# Data as encoded in https://networkx.org/documentation/stable/_modules/networkx/generators/social.html#florentine_families_graph
ties = [
    ("Acciaiuoli", "Medici"), ("Castellani", "Peruzzi"),
    ("Castellani", "Strozzi"), ("Castellani", "Barbadori"),
    ("Medici", "Barbadori"), ("Medici", "Ridolfi"),
    ("Medici", "Tornabuoni"), ("Medici", "Albizzi"),
    ("Medici", "Salviati"), ("Salviati", "Pazzi"),
    ("Peruzzi", "Strozzi"), ("Peruzzi", "Bischeri"),
    ("Strozzi", "Ridolfi"), ("Strozzi", "Bischeri"),
    ("Ridolfi", "Tornabuoni"), ("Tornabuoni", "Guadagni"),
    ("Albizzi", "Ginori"), ("Albizzi", "Guadagni"),
    ("Bischeri", "Guadagni"), ("Guadagni", "Lamberteschi"),
]

def graph():
    names = sorted({v for e in ties for v in e})
    A = sp.zeros(len(names))
    for u,v in ties:
        i,j = names.index(u), names.index(v)
        A[i,j] = A[j,i] = 1
    coeff = A.charpoly().all_coeffs()
    d = len(names)
    exact = sp.eye(d)
    moments = []
    for k in range(d):
        moments.append(sp.trace(exact))
        exact = exact*A
    for k in range(d,21):
        moments.append(-sum(coeff[j]*moments[k-j] for j in range(1,d+1)))
    check = sp.trace(A**20)
    assert moments[20] == check
    print("\nFlorentine network", d, len(ties), "rank",A.rank())
    print("characteristic polynomial", A.charpoly().as_expr())
    print("closed walks k=0..20",moments)
    print("direct check k=20",check)

if __name__ == "__main__":
    np.set_printoptions(precision=6, suppress=True)
    airline()
    iris()
    graph()
