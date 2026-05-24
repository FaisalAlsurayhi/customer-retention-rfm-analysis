from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "online_retail_II.xlsx"
SHEETS = ["Year 2009-2010", "Year 2010-2011"]


def load_data() -> pd.DataFrame:
    frames = []
    for sheet in SHEETS:
        df = pd.read_excel(RAW_FILE, sheet_name=sheet)
        print(f"{sheet} shape: {df.shape}")
        frames.append(df)
    combined = pd.concat(frames, ignore_index=True)
    print(f"Combined shape: {combined.shape}")
    return combined


def signed_counts(series: pd.Series) -> pd.Series:
    return pd.Series(
        {
            "negative": int((series < 0).sum()),
            "zero": int((series == 0).sum()),
            "positive": int((series > 0).sum()),
        }
    )


def main() -> None:
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"Missing source file: {RAW_FILE}\n"
            "Download the UCI Online Retail II workbook and place it at data/raw/online_retail_II.xlsx."
        )

    df = load_data()
    invoice = df["Invoice"].astype(str)

    print("\nDate range:")
    print(f"Min InvoiceDate: {df['InvoiceDate'].min()}")
    print(f"Max InvoiceDate: {df['InvoiceDate'].max()}")

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nDtypes:")
    print(df.dtypes)

    print("\nNull counts:")
    null_counts = df.isna().sum().sort_values(ascending=False)
    print(null_counts)
    customer_null_share = df["Customer ID"].isna().mean()
    print(f"\nCustomer ID null share: {customer_null_share:.2%}")

    print("\nQuantity sign counts:")
    print(signed_counts(df["Quantity"]))

    print("\nPrice sign counts:")
    print(signed_counts(df["Price"]))

    print("\nCancelled invoices:")
    print(int(invoice.str.startswith("C", na=False).sum()))

    print("\nTop 10 countries by row count:")
    print(df["Country"].value_counts().head(10))

    print("\nUnique counts:")
    print(f"Customers: {df['Customer ID'].nunique(dropna=True):,}")
    print(f"Invoices: {df['Invoice'].nunique(dropna=True):,}")
    print(f"Stock codes: {df['StockCode'].nunique(dropna=True):,}")


if __name__ == "__main__":
    main()
