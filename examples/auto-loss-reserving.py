"""Reproduce the USAA paid chain-ladder example using the CAS Schedule P data."""

import csv
from io import TextIOWrapper
from math import prod
from urllib.request import urlopen

DATA = (
    "https://raw.githubusercontent.com/richterrw/"
    "P-C-loss-reserving-engine-on-CAS-Schedule-P-data/"
    "ca80d22be1d1d2dab9b28ac8aa094c63a839c456/data/raw/ppauto_pos.csv"
)
YEARS = range(1988, 1998)
LAST_AGE = 10
VALUATION = 1997


def main():
    with urlopen(DATA, timeout=30) as response:
        paid = {
            (int(row["AccidentYear"]), int(row["DevelopmentLag"])): int(row["CumPaidLoss_B"])
            for row in csv.DictReader(TextIOWrapper(response, encoding="utf-8-sig"))
            if row["GRCODE"] == "2003"
        }

    observed = {
        (year, age): paid[year, age]
        for year in YEARS
        for age in range(1, LAST_AGE + 1)
        if year + age - 1 <= VALUATION
    }
    factors = []
    for age in range(1, LAST_AGE):
        paired_years = [year for year in YEARS if (year, age + 1) in observed]
        start = sum(observed[year, age] for year in paired_years)
        end = sum(observed[year, age + 1] for year in paired_years)
        factors.append(end / start)
        print(f"{age} → {age + 1}: {end:,} / {start:,} = {end / start:.6f}")

    total_forecast = total_actual = 0
    print("연도 | 1997년까지 관측된 누적액 | 10년차 예측 | 예측 추가 지급 | 관측 추가 지급")
    for year in YEARS:
        age = VALUATION - year + 1
        latest = observed[year, age]
        forecast = latest * prod(factors[age - 1:])
        actual = paid[year, LAST_AGE]
        total_forecast += forecast - latest
        total_actual += actual - latest
        print(f"{year} | {latest:,} | {forecast:,.0f} | {forecast-latest:,.0f} | {actual-latest:,}")
        if year >= 1995:
            print("관측 행:", [observed[year, k] for k in range(1, age + 1)])

    print(f"합계 | {total_forecast:,.0f} | {total_actual:,.0f}")
    print(f"상대 오차: {total_forecast / total_actual - 1:.1%}")


if __name__ == "__main__":
    main()
