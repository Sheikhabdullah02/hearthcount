"""Clean a town census and work out what the town needs next."""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

TEAL, ORANGE = "#0e7490", "#d9682b"


def clean(path):
    df = pd.read_csv(path, keep_default_na=False, na_values=[""])
    df.columns = ["house", "street", "first", "last", "age", "relation", "marital", "gender", "job", "infirmity", "religion"]
    for column in df.columns.drop("age"):
        df[column] = df[column].astype("string").str.strip()
    df["age"] = pd.to_numeric(df["age"], errors="coerce")
    impossible = ~df["age"].between(0, 115)
    repeated = df.duplicated()
    print(f"{len(df):,} rows; {impossible.sum()} unusable ages; {repeated.sum()} repeated rows")
    df.loc[impossible, "age"] = np.nan
    return df[~repeated].copy()


def main(path):
    df = clean(path)
    age, job = df["age"], df["job"].str.lower()
    homes = df.groupby(["street", "house"]).size()
    print(f"{len(df):,} people, {len(homes):,} addresses, {len(homes) and homes.mean():.2f} per address, median age {age.median():.0f}")
    print("biggest addresses:", homes.nlargest(6).to_dict())
    print("living alone:", f"{(homes == 1).mean():.1%}", "five or more:", f"{(homes >= 5).mean():.1%}")

    # One year of age is one year of births. Ages 0 and 1 together would double the rate.
    births = [(age == y).sum() for y in range(5)]
    print("children by age 0 to 4:", births, f"births per 1,000: {1000 * np.mean(births) / len(df):.1f}")

    # Unemployment counts people in the workforce, so students and retired people are left out.
    adult = age.between(18, 64)
    outside = job.str.contains("student|retired|child", na=False)
    workforce = adult & ~outside
    out = job.eq("unemployed")
    print(f"unemployed: {out[workforce].mean():.1%} of the workforce, {out[adult].mean():.1%} of all adults 18 to 64")
    bands = pd.cut(age, [17, 24, 34, 49, 64], labels=["18-24", "25-34", "35-49", "50-64"])
    rates = pd.DataFrame({"all": out[adult].groupby(bands[adult], observed=True).mean(),
                          "workforce": out[workforce].groupby(bands[workforce], observed=True).mean(),
                          "people": workforce[workforce].groupby(bands[workforce], observed=True).size()})
    print(rates.round(3))
    print("university students:", job.str.contains("university student").sum(), "| school age 5 to 17:", age.between(5, 17).sum(),
          "| 65 and over:", (age >= 65).sum(), f"{(age >= 65).mean():.1%}")

    fig, ax = plt.subplots(figsize=(8, 6))
    steps = np.arange(0, 110, 5)
    for gender, sign, colour in (("Male", -1, TEAL), ("Female", 1, ORANGE)):
        counts, _ = np.histogram(age[df["gender"].str.title() == gender].dropna(), steps)
        ax.barh(steps[:-1], sign * counts, height=4.3, align="edge", color=colour, label=gender)
    ax.xaxis.set_major_formatter(lambda v, _: f"{abs(v):.0f}")
    ax.set(xlabel="People", ylabel="Age", title="The town by age")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("age-pyramid.png", dpi=140)

    fig, ax = plt.subplots(figsize=(7, 4))
    (100 * rates[["all", "workforce"]]).plot.bar(ax=ax, rot=0, color=["#94a3b8", TEAL])
    for bars in ax.containers:
        ax.bar_label(bars, fmt="%.1f%%", fontsize=9)
    ax.legend(["Share of everyone that age", "Share of those working or looking for work"], frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.32), ncol=2)
    ax.set(xlabel="Age", ylabel="Unemployed (%)", title="Students hide youth unemployment")
    for a in fig.axes:
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("unemployment.png", dpi=140)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "census.csv")
