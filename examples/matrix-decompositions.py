"""Small real matrix examples. Run with NumPy installed."""
from pathlib import Path

import numpy as np

np.set_printoptions(precision=6, suppress=True)
I = np.eye(2)


def check(label, actual, expected):
    np.testing.assert_allclose(actual, expected, atol=1e-10)
    print(f"{label} reconstruction: OK")


# Fisher's Iris (UCI, CC BY 4.0), iris.data rows 1, 2, 51, 52, 101, 102.
data = np.loadtxt(Path(__file__).with_name("iris-two-columns.csv"),
                  delimiter=",", skiprows=1)
X = data - data.mean(axis=0)
C = X.T @ X / (len(X) - 1)

# LU: swap rows to choose the larger pivot, then eliminate one entry.
A = np.array([[2., 1.], [4., 3.]])
P = I[::-1]
PA = P @ A
multiplier = PA[1, 0] / PA[0, 0]
L = np.array([[1., 0.], [multiplier, 1.]])
U = PA.copy()
U[1] -= multiplier * U[0]
check("LU", L @ U, PA)
b = np.array([5., 11.])
y = np.array([b[1], b[0] - multiplier*b[1]])
x2 = y[1] / U[1, 1]
solution = np.array([(y[0] - U[0, 1]*x2)/U[0, 0], x2])
np.testing.assert_allclose(A @ solution, b)
print("LU solution:", solution)

# QR: a tall matrix factored into orthonormal columns and a triangle.
Q, R = np.linalg.qr(X, mode="reduced")
check("QR", Q @ R, X)
np.testing.assert_allclose(Q.T @ Q, I, atol=1e-10)

# Cholesky: the sample covariance is symmetric positive definite.
L = np.linalg.cholesky(C)
check("Cholesky", L @ L.T, C)

# LDL^T: a separate indefinite example, with a nonzero first pivot.
A = np.array([[2., 1.], [1., 0.]])
d1 = A[0, 0]
m = A[1, 0] / d1
d2 = A[1, 1] - m*m*d1
L = np.array([[1., 0.], [m, 1.]])
check("LDL", L @ np.diag([d1, d2]) @ L.T, A)
print("LDL diagonal:", np.array([d1, d2]))

# Spectral decomposition: read variances along orthogonal directions.
lam, V = np.linalg.eigh(C)
lam, V = lam[::-1], V[:, ::-1]
check("Spectral", V @ np.diag(lam) @ V.T, C)
print("Covariance eigenvalues:", lam)

# Jordan: N = A - 2I maps v2 to v1; N maps v1 to zero.
A = np.array([[3., 1.], [-1., 1.]])
N = A - 2*I
v2 = I[:, 0]
v1 = N @ v2
P = np.column_stack([v1, v2])
J = np.linalg.solve(P, A @ P)
check("Jordan", P @ J @ np.linalg.inv(P), A)
np.testing.assert_allclose(J, [[2, 1], [0, 2]], atol=1e-10)
print("Jordan form:", J.tolist())

# Schur: the Markov matrix preserves the all-ones direction.
A = np.array([[.75, .25], [.5, .5]])
Q = np.array([[1., -1.], [1., 1.]]) / np.sqrt(2)
T = Q.T @ A @ Q
check("Schur", Q @ T @ Q.T, A)
np.testing.assert_allclose(T[1, 0], 0, atol=1e-10)
print("Schur diagonal:", np.diag(T))

# SVD: retain the first direction of the centered measurements.
U, sigma, Vt = np.linalg.svd(X, full_matrices=False)
check("SVD", (U*sigma) @ Vt, X)
rank_one = sigma[0] * np.outer(U[:, 0], Vt[0])
rank_one_error = np.linalg.norm(X - rank_one, ord="fro")
np.testing.assert_allclose(rank_one_error, sigma[1])
print("Singular values:", sigma)
print("Rank-one Frobenius error:", rank_one_error)

# Polar: stretch first with H, then apply the orthogonal factor Q.
A = np.array([[2., 1.], [0., 1.]])
lam, V = np.linalg.eigh(A.T @ A)
H = (V*np.sqrt(lam)) @ V.T
Q = np.linalg.solve(H, A.T).T
check("Polar", Q @ H, A)
np.testing.assert_allclose(Q.T @ Q, I, atol=1e-10)
