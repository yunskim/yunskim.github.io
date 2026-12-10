"""Simulate an exponential Hawkes process and fit the USGS Ridgecrest catalog."""

import argparse
import csv
from datetime import datetime
from io import StringIO
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
from scipy.optimize import minimize
from scipy.stats import kstest

START = datetime.fromisoformat("2019-07-01T00:00:00+00:00")
END = 62.0  # 2019-09-01 00:00 UTC
SPLIT = 31.0  # 2019-08-01 00:00 UTC


def thinning(mu, n, beta, end, rng):
    """Simulate on [0, end) with no excitation at time zero."""
    time = excitation = 0.0
    events = []
    while True:
        bound = mu + excitation
        wait = rng.exponential(1 / bound)
        time += wait
        if time >= end:
            return np.array(events)
        excitation *= np.exp(-beta * wait)
        if rng.random() * bound < mu + excitation:
            events.append(time)
            excitation += n * beta


def clusters(mu, n, beta, end, rng):
    """Simulate background events, then their descendants in birth order by generation."""
    events = list(rng.uniform(0, end, rng.poisson(mu * end)))
    for parent in events:
        children = parent + rng.exponential(1 / beta, rng.poisson(n))
        events.extend(children[children < end])
    return np.sort(events)


def components(events, end, beta):
    """Return prior-event sums at arrivals and integrated kernel mass at endpoints."""
    prior = np.zeros(len(events))
    for i, decay in enumerate(np.exp(-beta * np.diff(events)), start=1):
        prior[i] = decay * (1 + prior[i - 1])
    mass = -np.expm1(-beta * (end - events)).sum()
    return prior, mass


def loglik(times, start, end, mu, n, beta):
    """Score [start, end), conditional on earlier times supplied in times."""
    events = times[times < end]
    earlier = events[events < start]
    prior, end_mass = components(events, end, beta)
    start_mass = -np.expm1(-beta * (start - earlier)).sum()
    return (
        np.log(mu + n * beta * prior[len(earlier):]).sum()
        - mu * (end - start)
        - n * (end_mass - start_mass)
    )


def fit(times, end):
    rate = len(times[times < end]) / end
    bounds = [(-16, 16), (0, 0.999), (-12, 12)]

    def objective(x):
        log_mu, n, log_beta = x
        return -loglik(times, 0, end, np.exp(log_mu), n, np.exp(log_beta))

    fits = [
        minimize(objective, [np.log(rate / 2), 0.5, np.log(beta)],
                 method="L-BFGS-B", bounds=bounds, options={"ftol": 1e-12})
        for beta in (0.1, 1.0, 10.0)
    ]
    successful = [result for result in fits if result.success]
    if not successful:
        raise RuntimeError("Hawkes optimization did not converge")
    log_mu, n, log_beta = min(successful, key=lambda result: result.fun).x
    return np.exp(log_mu), n, np.exp(log_beta)


def rescaled_gaps(times, start, mu, n, beta):
    prior, _ = components(times, times[-1], beta)
    intervals = np.diff(times)
    gaps = mu * intervals - n * (1 + prior[:-1]) * np.expm1(-beta * intervals)
    return gaps[times[:-1] >= start]


def usgs_csv():
    query = urlencode(dict(
        format="csv", starttime="2019-07-01", endtime="2019-09-01",
        latitude=35.77, longitude=-117.60, maxradiuskm=50,
        minmagnitude=2.5, eventtype="earthquake", orderby="time-asc",
    ))
    with urlopen(f"https://earthquake.usgs.gov/fdsnws/event/1/query?{query}", timeout=45) as response:
        return response.read().decode("utf-8-sig")


def read_catalog(csv_text):
    catalog = []
    for row in csv.DictReader(StringIO(csv_text)):
        time = datetime.fromisoformat(row["time"].replace("Z", "+00:00"))
        day = (time - START).total_seconds() / 86400
        if 0 <= day < END:
            catalog.append((day, float(row["mag"])))
    return np.array(sorted(catalog))


def plot_catalog(times, poisson, hawkes, target):
    import matplotlib.pyplot as plt

    fig, (counts, qq) = plt.subplots(1, 2, figsize=(10, 3.5), layout="constrained")
    daily, edges = np.histogram(times, bins=np.arange(END + 1))
    counts.stairs(daily, edges, fill=True, color="#356d5b", alpha=0.82)
    counts.axvline(SPLIT, color="#a04936", ls="--", label="Holdout starts")
    counts.set(xlabel="Days since July 1, 2019 (UTC)", ylabel="Events per day",
               title="Ridgecrest catalog, M ≥ 2.5")
    counts.legend(frameon=False)

    for label, params, color in (("Poisson", poisson, "#a04936"), ("Hawkes", hawkes, "#356d5b")):
        observed = np.sort(rescaled_gaps(times, SPLIT, *params))
        probabilities = (np.arange(len(observed)) + 0.5) / len(observed)
        expected = -np.log1p(-probabilities)
        qq.plot(expected, observed, ".", ms=3, color=color, label=label)
    qq.plot([0, 4], [0, 4], color="#555555", ls="--", lw=1)
    qq.set(xlim=(0, 4), ylim=(0, 4), xlabel="Exp(1) quantiles",
           ylabel="Rescaled gap quantiles", title="August holdout (central quantiles)")
    qq.legend(frameon=False)
    fig.savefig(target, dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Read a previously saved USGS CSV")
    parser.add_argument("--save-csv", type=Path, help="Save the downloaded USGS CSV")
    parser.add_argument("--plot", type=Path, help="Write a PNG with counts and holdout diagnostics")
    args = parser.parse_args()
    rng = np.random.default_rng(132)
    for simulator in (thinning, clusters):
        rate = np.mean([len(simulator(1.0, 0.6, 2.0, 500, rng)) / 500 for _ in range(100)])
        print(f"{simulator.__name__}: mean rate {rate:.3f} (stationary target 2.500)")

    csv_text = args.csv.read_text(encoding="utf-8-sig") if args.csv else usgs_csv()
    if args.save_csv:
        args.save_csv.write_text(csv_text, encoding="utf-8")
    catalog = read_catalog(csv_text)
    for threshold in (2.5, 3.0):
        times = catalog[catalog[:, 1] >= threshold, 0]
        train_count = np.count_nonzero(times < SPLIT)
        poisson = (train_count / SPLIT, 0.0, 1.0)
        hawkes = fit(times, SPLIT)
        print(f"M >= {threshold}: train {train_count}, holdout {len(times) - train_count}")
        print(f"Hawkes mu={hawkes[0]:.4f}, n={hawkes[1]:.4f}, beta={hawkes[2]:.4f}")
        for label, params in (("Poisson", poisson), ("Hawkes", hawkes)):
            train_ll = loglik(times, 0, SPLIT, *params)
            test_ll = loglik(times, SPLIT, END, *params)
            distance = kstest(rescaled_gaps(times, SPLIT, *params), "expon").statistic
            print(f"{label}: loglik train={train_ll:.2f}, holdout={test_ll:.2f}, KS D={distance:.3f}")
        if args.plot and threshold == 2.5:
            plot_catalog(times, poisson, hawkes, args.plot)


if __name__ == "__main__":
    main()
