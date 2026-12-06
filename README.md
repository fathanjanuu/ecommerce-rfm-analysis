# E-Commerce Customer Segmentation & Retention Analysis

An end-to-end e-commerce customer analytics project using **SQL (DuckDB), Python, Pandas, and Streamlit** to uncover purchasing behavior through **RFM (Recency, Frequency, Monetary)** segmentation and measure customer retention via **Cohort Analysis**.

Using the Brazilian E-Commerce Public Dataset by Olist, the analytical findings are delivered through an interactive Streamlit dashboard featuring dynamic segment filters, executive KPIs, revenue contribution charts, a monthly cohort retention heatmap, top-performing product categories, and prioritized high-value customers.

## Business Objectives & Key Questions

This project addresses five core business questions:

1. How can customers be segmented based on transaction recency, purchase frequency, and monetary spend?
2. Which customer segments account for the largest user base and highest revenue contribution?
3. What proportion of first-time buyers return for repeat purchases, and when does drop-off occur?
4. Which product categories generate the highest item-level sales revenue?
5. Which customer cohorts should be prioritized for loyalty programs or targeted re-engagement campaigns?

## Dataset Overview

**Source:** [Brazilian E-Commerce Public Dataset by Olist — Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

The dataset contains real commercial order records from Brazil. During SQL extraction, only completed orders with status `delivered` and non-null item prices are retained to ensure revenue accuracy.

### Extracted Dataset Scope

| Metric                 | Value              |
| ---------------------- | ------------------ |
| Unique Customers       | 93,358             |
| Unique Orders          | 96,478             |
| Transaction Line Items | 110,197            |
| Product Categories     | 72                 |
| Customer Cities        | 4,085              |
| Customer States        | 27                 |
| First Transaction Date | September 15, 2016 |
| Last Transaction Date  | August 29, 2018    |

Raw CSV files are stored locally in `data/raw/`. The five relational tables queried in the pipeline are:

- `olist_orders_dataset.csv`
- `olist_customers_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_products_dataset.csv`
- `product_category_name_translation.csv`

Processed outputs are saved in `data/processed/`.

## Analytical Workflow

### 1. Relational Data Extraction with DuckDB SQL

`notebooks/01_sql_data_extraction.ipynb` joins the orders, customers, order items, products, and category translation tables directly using DuckDB:

- Joins five relational tables via `LEFT JOIN`.
- Filters strictly for `delivered` orders with valid (`NOT NULL`) item prices.
- Standardizes untranslated product categories to `'other'` using `COALESCE`.
- Exports the clean transaction table to `data/processed/olist_clean_transactions.csv`.

### 2. RFM Customer Segmentation with Pandas

`notebooks/02_rfm_and_cohort_analysis.ipynb` aggregates transaction records to the unique customer level (`customer_unique_id`) across three behavioral metrics:

| Metric        | Project Definition                                                                                                           |
| ------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| **Recency**   | Days elapsed from a customer's last purchase to the snapshot date (set to 1 day after the maximum timestamp in the dataset). |
| **Frequency** | Count of distinct orders (`order_id`) placed by the customer.                                                                |
| **Monetary**  | Total item price (`price`) spent by the customer.                                                                            |

> **Note:** Monetary values represent total item revenue (`price`) and exclude shipping fees (`freight_value`) or payment installments.

#### Scoring Methodology

- **Recency (`r_score`):** Divided into quartiles (`1–4`); more recent buyers receive higher scores.
- **Monetary (`m_score`):** Divided into quartiles (`1–4`); higher spenders receive higher scores.
- **Frequency (`f_score`):** Rule-based scoring (`1` for 1 order, `2` for 2 orders, `3` for 3+ orders) to account for the heavily right-skewed purchase distribution (>96% single-order buyers).

#### Segmentation Rules

| Segment                    | Code Logic                                                  |
| -------------------------- | ----------------------------------------------------------- |
| **Champions**              | `r_score >= 3`, `f_score >= 2`, and `m_score >= 3`          |
| **Loyal / Repeat Buyer**   | `f_score >= 2` (excluding `Champions`)                      |
| **New / Promising Buyers** | `r_score >= 3` and `f_score == 1`                           |
| **Hibernating / Lost**     | All remaining customers (`r_score <= 2` and `f_score == 1`) |

The resulting table is exported to `data/processed/olist_rfm_segments.csv`.

### 3. Monthly Cohort Retention Analysis

Customers are grouped into monthly acquisition cohorts (`cohort_month`) based on their first purchase date, and subsequent transactions are indexed by months elapsed (`cohort_index`):

- `cohort_index = 0` represents the customer's acquisition month (`100.0%` baseline).
- Retention rate is calculated as the percentage of active unique customers in month $n$ divided by the initial cohort size in month $0$.
- The retention matrix is saved to `data/processed/olist_cohort_retention.csv` and visualized as a heatmap covering `Month 1` through `Month 11` for 2017 cohorts.

### 4. Interactive Dashboard & Data Validation

- **Streamlit Application (`src/app.py`):** Provides segment filtering, executive KPI cards, segment distribution & revenue bar charts, a 2017 cohort retention heatmap, top 10 product categories, top 10 customers by spend, and strategic business recommendations.
- **Automated Validation (`tests/test_data_pipeline.py`):** Verifies processed file availability, row count integrity (`110,197` items / `93,358` customers), revenue reconciliation across tables, and retention rate bounds (`0%–100%`).

## Key Findings & Business Recommendations

### RFM Segment Distribution

| Segment                    | Customer Count | Customer Share | Avg. Monetary (R\$) | Revenue Share |
| -------------------------- | -------------- | -------------- | ------------------- | ------------- |
| **New / Promising Buyers** | 45,298         | 48.52%         | 138.14              | 47.33%        |
| **Hibernating / Lost**     | 45,259         | 48.48%         | 137.77              | 47.16%        |
| **Champions**              | 1,316          | 1.41%          | 299.87              | 2.98%         |
| **Loyal / Repeat Buyer**   | 1,485          | 1.59%          | 224.76              | 2.52%         |

### Strategic Insights

1. **First-Time Buyers Dominate the User Base:** Exactly **97.0%** of customers (`90,557` users) made only a single purchase, split nearly evenly between `New / Promising Buyers` (**48.52%**) and `Hibernating / Lost` (**48.48%**).
2. **Low Overall Repeat Purchase Rate:** Only **2,801 customers** (**3.00%**) placed more than one order, generating **5.51%** of total item revenue.
3. **Repeat Buyers Spend 1.88x More per Customer:** Combining `Champions` and `Loyal / Repeat Buyers` yields an average spend of **R\$ 260.05 per customer**, compared to **R\$ 137.96** among single-purchase customers.
4. **Sharp Month-1 Retention Drop-Off:** Across all 2017 cohorts, retention drops below **1%** immediately after the acquisition month, ranging between **0.18% and 0.72%** in `Month 1` (averaging **0.49%** across the 12 cohorts). Triggering automated second-purchase incentives within 30 days of delivery is the highest-leverage growth opportunity.
5. **Top Revenue-Generating Categories:** Item sales are led by `health_beauty` (**\~R\$ 1.23M**), `watches_gifts` (**\~R\$ 1.17M**), and `bed_bath_table` (**\~R\$ 1.02M**).

## Project Structure

```
ecommerce-rfm-analysis/
├── data/
│   ├── raw/                  # Raw Olist CSV files (ignored in Git)
│   └── processed/
│       ├── olist_clean_transactions.csv
│       ├── olist_rfm_segments.csv
│       └── olist_cohort_retention.csv
├── notebooks/
│   ├── 01_sql_data_extraction.ipynb
│   └── 02_rfm_and_cohort_analysis.ipynb
├── src/
│   └── app.py                # Interactive Streamlit dashboard
├── tests/
│   └── test_data_pipeline.py # Automated data integrity tests
├── requirements.txt
├── .gitignore
└── README.md

```

## How to Run Locally

### 1. Clone the Repository

```
git clone https://github.com/fathanjanuu/ecommerce-rfm-analysis.git
cd ecommerce-rfm-analysis

```

### 2. Create a Virtual Environment & Install Dependencies

**Windows (PowerShell):**

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

```

**macOS / Linux:**

```
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

```

### 3. Prepare the Raw Dataset _(Optional — Processed Files Included)_

To reproduce the pipeline from scratch, download the [Olist dataset from Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place the raw CSV files inside `data/raw/`. Then run the notebooks in order from the `notebooks/` directory:

1. `01_sql_data_extraction.ipynb`
2. `02_rfm_and_cohort_analysis.ipynb`

### 4. Run Data Validation Tests

```
python -c "import tests.test_data_pipeline as t; t.test_processed_files_exist(); t.test_clean_transactions_integrity(); t.test_rfm_segments_integrity(); t.test_cohort_retention_bounds(); print('All data validation tests passed!')"

```

### 5. Launch the Streamlit Dashboard

```
streamlit run src/app.py

```

## Tech Stack & Skills

`SQL` · `DuckDB` · `Python` · `Pandas` · `Data Cleaning` · `RFM Analysis` · `Cohort Analysis` · `Data Validation` · `Data Visualization` · `Plotly` · `Streamlit`
