> Which customer groups retain better, spend more, and deserve targeted campaigns?

# Customer Retention RFM Analysis

## TL;DR

805,549 clean transactions resolve into 5,878 known customers and GBP 17.7M in revenue. The business is highly concentrated: Champions are only 22.1% of customers, but they generate 68.4% of revenue, while the largest segment by count, Lost, contributes just 3.8%.

## Results Preview

![RFM segment bars](outputs/rfm_segments.png)

![RFM heatmap](outputs/rfm_heatmap.png)

![Cohort retention heatmap](outputs/cohort_retention.png)

## Dataset

The analysis uses the UCI Online Retail II dataset: two years of transactions from a UK-based online gift retailer, covering December 1, 2009 through December 9, 2011. The raw workbook has two sheets, `Year 2009-2010` and `Year 2010-2011`, with 1,067,371 rows before cleaning.

The biggest limitation is identity coverage: 243,007 rows, or 22.77%, are missing `Customer ID`, so they cannot be used for customer-level retention or RFM analysis. Cancellations are marked by invoice IDs that start with `C`; there are 19,494 cancellation rows in the raw data. I also drop rows with non-positive `Quantity` or `Price`, which leaves 805,549 transactions and 5,878 unique customers.

The market is overwhelmingly UK-led. The United Kingdom accounts for 981,330 raw rows, followed by EIRE, Germany, and France at much smaller volumes.

## Approach

- Load both Excel sheets and profile the raw transaction quality.
- Drop rows that cannot support customer-level analysis: missing IDs, cancellations, non-positive quantities, and non-positive prices.
- Build RFM features from each customer's most recent purchase date, unique invoice count, and total revenue.
- Score customers into quintiles and assign campaign-friendly segment labels.
- Build monthly acquisition cohorts and measure repeat purchase retention over time.

## Key Findings

- Champions are the core of the business: 1,300 customers, 22.1% of the customer base, generate GBP 12.1M, or 68.4% of total revenue.
- Loyal customers add another GBP 2.6M in revenue, with 1,134 customers averaging 5.9 invoices and GBP 2,295.58 in spend.
- Can't Lose Them is small but important: 227 customers produce GBP 1.0M, with high frequency and high spend but an average recency of 340.7 days.
- Average retention is steady but modest after the first purchase: 21.2% at month 1, 21.6% at month 3, 17.8% at month 6, and 18.2% at month 12.

## Recommendations

I would start with the customers who combine high frequency and high monetary value, then split the message based on recency. Champions should get early access, bundled recommendations, and loyalty reinforcement because they are already proving the model works. They do not need a blunt discount first; they need a reason to keep choosing this shop.

Can't Lose Them and At Risk customers need a different tone. They have already shown value, but the relationship has gone quiet. I would use specific win-back offers, reminders of product categories they have already bought, and time-boxed incentives that make the next order feel personal rather than generic.

New Customers and Promising customers are where onboarding matters most. I would avoid treating them like discounted revenue right away. The better first move is a second-purchase campaign that uses their first basket as context and makes the next purchase feel obvious.

## Limitations

I can measure purchase behavior, but I cannot see campaign exposure, margin, inventory constraints, or whether a customer interacted with email or ads. Revenue is gross transaction value, not profit. I also drop anonymous rows, so the analysis is intentionally about known customers rather than total store demand.

## Reproducibility

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Download the dataset from [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) and place the Excel workbook at:

```text
data/raw/online_retail_II.xlsx
```

Run the scripts in order:

```powershell
python scripts/01_eda.py
python scripts/02_cleaning.py
python scripts/03_rfm.py
python scripts/04_cohort_retention.py
```
