# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#   "numpy==2.4.4", "scipy==1.17.1", "scikit-learn==1.7.2",
#   "umap-learn==0.5.9.post2", "numba==0.65.1", "pynndescent==0.8.2",
#   "threadpoolctl==3.6.0"
# ]
# ///
"""43M장. uv run digits-maps.py [--output 폴더]"""
import argparse
import os
from pathlib import Path

for name in ("NUMBA_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
             "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
from scipy.spatial.distance import pdist, squareform
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.manifold import Isomap, TSNE
from sklearn.neural_network import MLPRegressor
from threadpoolctl import threadpool_limits
from umap import UMAP

SEED = 42
K = 10


def projections(x, y):
    pca = PCA(n_components=2, svd_solver="full")
    z = pca.fit_transform(x)
    print("PCA first component", pca.explained_variance_ratio_[0])
    yield "PCA", z, pca.inverse_transform(z)
    yield "LDA", LinearDiscriminantAnalysis(n_components=2).fit_transform(x, y), None
    iso = Isomap(n_neighbors=15, n_components=2, eigen_solver="dense")
    yield "Isomap", iso.fit_transform(x), None
    # 출력 목표는 입력 자체다. 가운데 폭 2인 층까지만 실행해 좌표를 읽는다.
    net = MLPRegressor(hidden_layer_sizes=(32, 2, 32), activation="tanh",
                       batch_size=128, learning_rate_init=.003, alpha=0,
                       max_iter=400, tol=1e-5, n_iter_no_change=15,
                       random_state=SEED).fit(x, x)
    z = x
    for w, b in zip(net.coefs_[:2], net.intercepts_[:2]):
        z = np.tanh(z @ w + b)
    rebuilt = np.tanh(z @ net.coefs_[2] + net.intercepts_[2]) @ net.coefs_[3] + net.intercepts_[3]
    np.testing.assert_allclose(rebuilt, net.predict(x), atol=1e-10)
    yield "Autoencoder", z, rebuilt
    tsne = TSNE(n_components=2, init="pca", perplexity=30, learning_rate="auto",
                max_iter=1000, random_state=SEED)
    yield "t-SNE", tsne.fit_transform(x), None
    umap = UMAP(n_components=2, n_neighbors=15, min_dist=.1, metric="euclidean",
                random_state=SEED, n_jobs=1)
    yield "UMAP", umap.fit_transform(x), None


def neighbors(z):
    dist = squareform(pdist(z, metric="sqeuclidean"))
    np.fill_diagonal(dist, np.inf)
    return np.argsort(dist, axis=1, kind="stable")[:, :K]


def compare(x, y):
    original = neighbors(x)
    print("64D label agreement", (y[original] == y[:, None]).mean())
    results = {}
    for name, z, rebuilt in projections(x, y):
        assert z.shape == (len(x), 2) and np.isfinite(z).all()
        near = neighbors(z)
        common = (near[:, :, None] == original[:, None, :]).any(axis=2).sum(axis=1)
        same = (y[near] == y[:, None]).sum(axis=1)
        mse = np.mean((x - rebuilt)**2) if rebuilt is not None else None
        print(name, int(common.sum()), int(same.sum()), common.mean(), same.mean(), mse, flush=True)
        results[name] = (z, near, common, same)
    return original, results


def draw(path, x, y, results, i=3):
    colors = ['#245bb1', '#cc4823', '#188459', '#912e86', '#b87a00',
              '#09869e', '#e94b7e', '#384038', '#7765da', '#816044']
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 1270">',
           '<title>같은 손글씨 1,797장으로 만든 여섯 지도</title>',
           '<desc>테두리로 표시한 3번 사진과 각 평면의 최근접 사진을 비교한다.</desc>',
           '<rect width="800" height="1270" fill="#fffef7"/>',
           '<g font-family="Noto Sans KR,sans-serif" font-size="26" fill="#213c36">']
    add = svg.append

    def stamp(j, left, top, size):
        for k, value in enumerate(x[j]):
            c = round(255 * (1 - value))
            add(f'<rect x="{left+k%8*size}" y="{top+k//8*size}" width="{size}" height="{size}" fill="#{c:02x}{c:02x}{c:02x}"/>')

    stamp(i, 16, 6, 8)
    add(f'<text x="92" y="46">기준 #{i}</text>')
    for k, color in enumerate(colors):
        pos = 226 + 58*k
        add(f'<circle cx="{pos}" cy="36" r="10" fill="{color}"/><text x="{pos+14}" y="45">{k}</text>')
    for n, (name, (z, near, common, _)) in enumerate(results.items()):
        add(f'<g transform="translate({400*(n%2)+5} {78+398*(n//2)})">')
        add('<rect width="390" height="386" rx="10" fill="#fafaf6" stroke="#c2d1cc"/>')
        add(f'<text x="16" y="35" font-weight="bold">{name}</text>')
        xy = (z - (z.max(0)+z.min(0))/2) * (248 / np.ptp(z, axis=0).max())
        xy = xy * [1, -1] + [195, 177]
        for (a, b), label in zip(xy, y):
            add(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="2.5" opacity=".73" fill="{colors[label]}"/>')
        a, b = xy[i]
        for width, color in [(6, 'white'), (3, '#101514')]:
            add(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="10" fill="none" stroke="{color}" stroke-width="{width}"/>')
        j = near[i, 0]
        stamp(j, 16, 321, 7)
        add(f'<text x="88" y="341">최근접 #{j} · 숫자 {y[j]}</text>')
        add(f'<text x="88" y="374">겹치는 이웃 {common[i]} / {K}</text></g>')
    path.write_text(''.join(svg) + '</g></svg>\n', encoding='utf-8')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("."))
    folder = parser.parse_args().output
    folder.mkdir(exist_ok=True, parents=True)
    data, labels = load_digits(return_X_y=True)
    data = data / 16
    with threadpool_limits(limits=1):
        original, maps = compare(data, labels)
    print("64D #3", original[3])
    for method, (_, near, _, _) in maps.items():
        print(method, "#3", near[3])
    draw(folder / "digits-maps.svg", data, labels, maps)
