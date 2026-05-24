from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
CLEAN_FILE = ROOT / "data" / "processed" / "transactions_clean.csv"
RETENTION_FILE = ROOT / "data" / "processed" / "cohort_retention.csv"
HEATMAP_PNG = ROOT / "outputs" / "cohort_retention.png"


def main() -> None:
    if not CLEAN_FILE.exists():
        raise FileNotFoundError("Run scripts/02_cleaning.py before scripts/04_cohort_retention.py.")

    sns.set_theme(style="white")
    df = pd.read_csv(CLEAN_FILE, parse_dates=["InvoiceDate"])
    df["OrderMonth"] = df["InvoiceDate"].dt.to_period("M")
    first_purchase = df.groupby("Customer ID")["InvoiceDate"].transform("min")
    df["CohortMonth"] = first_purchase.dt.to_period("M")
    df["CohortIndex"] = (df["OrderMonth"] - df["CohortMonth"]).apply(lambda x: x.n)

    cohort_counts = (
        df.groupby(["CohortMonth", "CohortIndex"])["Customer ID"]
        .nunique()
        .reset_index(name="Customers")
    )
    cohort_matrix = cohort_counts.pivot(
        index="CohortMonth", columns="CohortIndex", values="Customers"
    )
    retention = cohort_matrix.divide(cohort_matrix[0], axis=0)
    retention.index = retention.index.astype(str)

    RETENTION_FILE.parent.mkdir(parents=True, exist_ok=True)
    HEATMAP_PNG.parent.mkdir(parents=True, exist_ok=True)
    retention.to_csv(RETENTION_FILE)

    fig, ax = plt.subplots(figsize=(15, 9))
    sns.heatmap(
        retention * 100,
        annot=True,
        fmt=".0f",
        cmap="BuGn",
        linewidths=0.5,
        vmax=50,
        cbar_kws={"label": "Retention Rate (%)"},
        ax=ax,
    )
    ax.set_title("Monthly Cohort Retention")
    ax.set_xlabel("Months Since First Purchase")
    ax.set_ylabel("Cohort Month")
    fig.tight_layout()
    fig.savefig(HEATMAP_PNG, dpi=180, bbox_inches="tight")
    plt.close(fig)

    print("Average retention:")
    for month in [1, 3, 6, 12]:
        if month in retention.columns:
            print(f"Month {month}: {retention[month].mean():.1%}")
        else:
            print(f"Month {month}: unavailable")

    print(f"Saved {RETENTION_FILE}")
    print(f"Saved {HEATMAP_PNG}")


if __name__ == "__main__":
    main()
