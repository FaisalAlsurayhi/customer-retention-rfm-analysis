from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "online_retail_II.xlsx"
OUTPUT_FILE = ROOT / "data" / "processed" / "transactions_clean.csv"
SHEETS = ["Year 2009-2010", "Year 2010-2011"]


def log_shape(label: str, df: pd.DataFrame) -> None:
    print(f"{label}: {df.shape}")


def main() -> None:
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"Missing source file: {RAW_FILE}\n"
            "Download the UCI Online Retail II workbook and place it at data/raw/online_retail_II.xlsx."
        )

    frames = [pd.read_excel(RAW_FILE, sheet_name=sheet) for sheet in SHEETS]
    df = pd.concat(frames, ignore_index=True)
    log_shape("Loaded combined data", df)

    df = df.dropna(subset=["Customer ID"]).copy()
    log_shape("After dropping null Customer ID", df)

    df["Customer ID"] = df["Customer ID"].astype(int)
    log_shape("After casting Customer ID to int", df)

    df = df[~df["Invoice"].astype(str).str.startswith("C", na=False)].copy()
    log_shape("After dropping cancelled invoices", df)

    df = df[df["Quantity"] > 0].copy()
    log_shape("After dropping Quantity <= 0", df)

    df = df[df["Price"] > 0].copy()
    log_shape("After dropping Price <= 0", df)

    df["Revenue"] = df["Quantity"] * df["Price"]
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved clean transactions to {OUTPUT_FILE}")
    print(f"Unique customers: {df['Customer ID'].nunique():,}")
    print(f"Total revenue: GBP {df['Revenue'].sum():,.2f}")


if __name__ == "__main__":
    main()
