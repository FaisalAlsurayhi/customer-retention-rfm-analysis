from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
CLEAN_FILE = ROOT / "data" / "processed" / "transactions_clean.csv"
RFM_FILE = ROOT / "data" / "processed" / "rfm_table.csv"
SUMMARY_FILE = ROOT / "data" / "processed" / "segment_summary.csv"
SEGMENTS_PNG = ROOT / "outputs" / "rfm_segments.png"
HEATMAP_PNG = ROOT / "outputs" / "rfm_heatmap.png"


def label_segment(row: pd.Series) -> str:
    r = int(row["R_Score"])
    f = int(row["F_Score"])
    m = int(row["M_Score"])

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r <= 2 and f >= 4 and m >= 4:
        return "Can't Lose Them"
    if r >= 3 and f >= 3 and m >= 3:
        return "Loyal"
    if r <= 2 and f >= 3 and m >= 3:
        return "At Risk"
    if r >= 4 and f <= 2:
        return "New Customers"
    if r >= 3 and f <= 2 and m <= 2:
        return "Promising"
    if r <= 2 and f <= 2:
        return "Lost"
    return "Need Attention"


def main() -> None:
    if not CLEAN_FILE.exists():
        raise FileNotFoundError("Run scripts/02_cleaning.py before scripts/03_rfm.py.")

    sns.set_theme(style="whitegrid")
    df = pd.read_csv(CLEAN_FILE, parse_dates=["InvoiceDate"])
    snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

    rfm = (
        df.groupby("Customer ID")
        .agg(
            LastPurchase=("InvoiceDate", "max"),
            Recency=("InvoiceDate", lambda x: (snapshot_date - x.max()).days),
            Frequency=("Invoice", "nunique"),
            Monetary=("Revenue", "sum"),
        )
        .reset_index()
    )

    labels = [1, 2, 3, 4, 5]
    rfm["R_Score"] = pd.qcut(rfm["Recency"], q=5, labels=list(reversed(labels))).astype(int)
    rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), q=5, labels=labels).astype(int)
    rfm["M_Score"] = pd.qcut(rfm["Monetary"], q=5, labels=labels).astype(int)
    rfm["RFM_Score"] = (
        rfm["R_Score"].astype(str) + rfm["F_Score"].astype(str) + rfm["M_Score"].astype(str)
    )
    rfm["Segment"] = rfm.apply(label_segment, axis=1)

    segment_summary = (
        rfm.groupby("Segment")
        .agg(
            Customers=("Customer ID", "count"),
            Avg_Recency=("Recency", "mean"),
            Avg_Frequency=("Frequency", "mean"),
            Avg_Monetary=("Monetary", "mean"),
            Total_Revenue=("Monetary", "sum"),
        )
        .sort_values("Customers", ascending=False)
        .reset_index()
    )
    segment_summary["Customer_Pct"] = segment_summary["Customers"] / segment_summary["Customers"].sum()
    segment_summary["Revenue_Pct"] = segment_summary["Total_Revenue"] / segment_summary["Total_Revenue"].sum()

    RFM_FILE.parent.mkdir(parents=True, exist_ok=True)
    SEGMENTS_PNG.parent.mkdir(parents=True, exist_ok=True)
    rfm.to_csv(RFM_FILE, index=False)
    segment_summary.to_csv(SUMMARY_FILE, index=False)

    print("Segment summary:")
    print(segment_summary.to_string(index=False, formatters={
        "Avg_Recency": "{:.1f}".format,
        "Avg_Frequency": "{:.1f}".format,
        "Avg_Monetary": "{:.2f}".format,
        "Total_Revenue": "{:.2f}".format,
        "Customer_Pct": "{:.1%}".format,
        "Revenue_Pct": "{:.1%}".format,
    }))

    sorted_summary = segment_summary.sort_values("Customers", ascending=True)
    fig, axes = plt.subplots(1, 2, figsize=(14, 7))
    axes[0].barh(sorted_summary["Segment"], sorted_summary["Customers"], color="#2f6f73")
    axes[0].set_title("Customers by RFM Segment")
    axes[0].set_xlabel("Customers")
    axes[0].set_ylabel("")

    axes[1].barh(sorted_summary["Segment"], sorted_summary["Total_Revenue"], color="#b55d4c")
    axes[1].set_title("Revenue by RFM Segment")
    axes[1].set_xlabel("Revenue (GBP)")
    axes[1].set_ylabel("")
    fig.tight_layout()
    fig.savefig(SEGMENTS_PNG, dpi=180, bbox_inches="tight")
    plt.close(fig)

    heatmap_data = (
        rfm.pivot_table(
            index="R_Score",
            columns="F_Score",
            values="Customer ID",
            aggfunc="count",
            fill_value=0,
        )
        .sort_index(ascending=False)
    )
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.heatmap(heatmap_data, annot=True, fmt=".0f", cmap="YlGnBu", linewidths=0.5, ax=ax)
    ax.set_title("Customer Count by Recency and Frequency Score")
    ax.set_xlabel("Frequency Score")
    ax.set_ylabel("Recency Score")
    fig.tight_layout()
    fig.savefig(HEATMAP_PNG, dpi=180, bbox_inches="tight")
    plt.close(fig)

    print(f"Saved {RFM_FILE}")
    print(f"Saved {SUMMARY_FILE}")
    print(f"Saved {SEGMENTS_PNG}")
    print(f"Saved {HEATMAP_PNG}")


if __name__ == "__main__":
    main()
