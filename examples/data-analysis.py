"""Small reproducible examples for chapters 43C–43H and 74A–74E.

Run: python examples/data-analysis.py
No third-party libraries needed. Each example asserts the numerical result.
"""
from math import cos, exp, isclose, log, pi, sqrt


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def matvec(A, x):
    return [dot(row, x) for row in A]


def gram(A):
    cols = list(zip(*A))
    return [[dot(x, y) for y in cols] for x in cols]


def solve2(A, b):
    (a, c), (d, e) = A
    det = a * e - c * d
    assert det != 0
    return [(e * b[0] - c * b[1]) / det,
            (a * b[1] - d * b[0]) / det]


def check(x, expected):
    if isinstance(expected, (list, tuple)):
        for a, b in zip(x, expected):
            check(a, b)
        assert len(x) == len(expected)
    else:
        assert isclose(x, expected, rel_tol=1e-8, abs_tol=1e-8), (x, expected)


def least_squares():
    A, y = [[1, 0], [1, 1], [1, 2]], [1, 2, 5]
    beta = solve2(gram(A), [dot(c, y) for c in zip(*A)])
    residual = [a-b for a, b in zip(y, matvec(A, beta))]
    check(beta, [2/3, 2])
    check(dot(residual, residual), 2/3)
    check([dot(c, residual) for c in zip(*A)], [0, 0])
    print("43C least squares:", beta, "residual:", residual)


def pca():
    X = [[2, 1], [-2, -1], [1, 2], [-1, -2]]
    G = gram(X)
    u = [1/sqrt(2), 1/sqrt(2)]
    check(G, [[10, 8], [8, 10]])
    check(dot(u, matvec(G, u)), 18)
    print("43D PCA fraction:", 18/20)


def lda_cca():
    d, S = [2, 2], [[4, 0], [0, 1]]
    u = solve2(S, d)
    check(u, [0.5, 2])
    check(dot(u, d)**2 / dot(u, matvec(S, u)), 5)
    canonical = [1.6/(2*1), 1.5/(1*3)]
    check(canonical, [0.8, 0.5])
    print("43E LDA direction:", u, "CCA correlations:", canonical)


def kmeans():
    x = [0, 2, 3, 10, 12]
    centers = [0, 3]
    losses = []
    for _ in range(10):
        groups = [[], []]
        for v in x:
            j = min(range(2), key=lambda j: (v-centers[j])**2)
            groups[j].append(v)
        new = [sum(g)/len(g) for g in groups]
        loss = sum((v-c)**2 for g, c in zip(groups, new) for v in g)
        if losses:
            assert loss <= losses[-1] + 1e-10
        losses.append(loss)
        if new == centers:
            break
        centers = new
    check(centers, [5/3, 11])
    check(losses[-1], 20/3)
    print("43F K-means centers:", centers, "losses:", losses)


def spectral():
    L = [[1,-1,0,0],[-1,2,-1,0],[0,-1,2,-1],[0,0,-1,1]]
    v = [cos(pi*(i+.5)/4)/sqrt(2) for i in range(4)]
    check(dot(v, v), 1)
    check(matvec(L, v), [(2-sqrt(2))*a for a in v])
    print("43G Fiedler vector:", v)


def factorization():
    z = 4*3/2
    check(z, 6)
    W = [[2,0],[0,3]]
    H = [[1,0,1],[0,1,1]]
    check([[dot(row, col) for col in zip(*H)] for row in W],
          [[2,0,2],[0,3,3]])
    print("43H missing entry:", z)


def svm():
    X = [[0,0],[0,2],[2,0],[2,2],[4,1]]
    y = [-1,-1,1,1,1]
    alpha = [.5,0,.5,0,0]
    w = [sum(a*t*row[j] for a,t,row in zip(alpha,y,X)) for j in range(2)]
    b = -1
    margin = [t*(dot(w,row)+b) for t,row in zip(y,X)]
    assert min(margin) >= 1
    check(dot(alpha,y), 0)
    check([a*(m-1) for a,m in zip(alpha,margin)], [0]*5)
    check(sum(alpha)-dot(w,w)/2, dot(w,w)/2)
    print("74A SVM:", w, b, "margin width:", 2/sqrt(dot(w,w)))


def logistic():
    x, y = [-1,0,1], [0,1,1]
    p = [.5]*3
    grad = dot(x, [a-b for a,b in zip(p,y)])
    hess = sum(a*a*b*(1-b) for a,b in zip(x,p))
    beta = -grad/hess
    loss = sum(log(1+exp(a*beta))-b*a*beta for a,b in zip(x,y))
    check(beta, 2)
    assert loss < 3*log(2)
    print("74B Newton:", beta, "loss:", loss)


def em():
    r1 = [1/(1+exp(-2)), exp(-2)/(1+exp(-2))]
    r2 = [1-a for a in r1]
    means = [dot(r,[0,2])/sum(r) for r in [r1,r2]]
    def ll(mu):
        return sum(log(sum(.5*exp(-.5*(x-m)**2)/sqrt(2*pi)
                           for m in mu)) for x in [0,2])
    assert ll(means) >= ll([0,2])
    print("74C EM:", means, "log likelihood:", ll([0,2]), ll(means))


def gp():
    C = [[1.5,.5],[.5,1.5]]
    k = [.5,.5]
    alpha = solve2(C,[1,2])
    mean = dot(k,alpha)
    var = 1-dot(k,solve2(C,k))
    check(mean,.75)
    check(var,.75)
    print("74D GP mean, variance:", mean,var)


def neural():
    x, W, v = [1,2], [[1,0],[0,1]], [2,1]
    z = matvec(W,x)
    h = [a*a for a in z]
    residual = dot(v,h)-5
    dz = [2*a*b*residual for a,b in zip(z,v)]
    dW = [[a*b for b in x] for a in dz]
    dv = [residual*a for a in h]
    check(dW,[[4,8],[4,8]])
    W = [[a-.01*b for a,b in zip(row,g)] for row,g in zip(W,dW)]
    v = [a-.01*b for a,b in zip(v,dv)]
    output = dot(v,[a*a for a in matvec(W,x)])
    check(output,4.384)
    check((output-5)**2/2,.189728)
    print("74E network output:", output, "new loss:", (output-5)**2/2)


if __name__ == "__main__":
    for example in [least_squares,pca,lda_cca,kmeans,spectral,
                    factorization,svm,logistic,em,gp,neural]:
        example()
