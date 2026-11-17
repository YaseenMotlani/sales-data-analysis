# Smart Stock Intelligence & Expiry Risk Analyzer

An ongoing, hands-on data analytics project focused on analyzing retail sales and inventory data to identify business trends, data quality issues, and inventory-related risks using Python and Pandas.

The project aims to transform raw retail data into meaningful business insights that can support sales performance analysis, inventory monitoring, and data-driven decision-making.

## Current Progress

**Phase 1: Data Loading & Audit — Completed**

- Loaded and inspected retail sales and inventory datasets using Pandas.
- Analyzed dataset structure, column data types, missing values, and duplicate records.
- Investigated return transactions, negative sales quantities, and financial values.
- Identified negative inventory quantities and examined affected products, stores, and stock statuses.
- Validated date columns and documented initial data quality findings.
- Exported audit-stage datasets to Parquet for reuse across separate Jupyter notebooks.

### Initial Audit Findings

| Finding                               | Result | 
|---|---:|
| Sales dataset                         | 125,751 rows × 17 columns |
| Inventory dataset                     | 284,755 rows × 18 columns |
| Return-marked sales records           | 7,491 (5.96%) |
| Missing values in `Reason of Return`  | 125,751 (100%) |
| Negative inventory records            | 1,380 |
| Total negative inventory quantity     | -1,767 units |
| Negative `Cost of Stocks` records     | 8,022 |
| Negative stock selling amount records | 1,380 |
| Exact duplicate rows in sales         | 0 |
| Exact duplicate rows in inventory     | 0 |
| Invalid sales dates                   | 0 |
| Invalid inventory start dates         | 0 |
| Invalid inventory end dates           | 0 |

**Key observations:**

- All 7,491 return-marked records contain negative quantities, sales amounts, and COGS.
- `Full Price` has the highest number of negative-stock records (1,078).
- Product `PROD-161865` has 58 negative-stock records.
- Store `STR-1198` has 96 negative-stock records.
- The inventory dataset contains the end date `9999-12-31`, which requires further investigation.

*Note: These are initial audit findings. Negative values have not been automatically removed or modified.*

**Phase 2: Data Cleaning & Validation — Completed**

- Loaded the audit-stage sales and inventory datasets from Parquet files into Pandas.
- Created separate working copies to preserve the original audit-stage data.
- Investigated missing values and removed the `Reason of Return` column because all 125,751 values were missing.
- Verified date data types, missing values, and duplicate records.
- Investigated negative inventory quantities and negative stock costs to identify potential data quality issues.
- Preserved negative inventory and financial values instead of modifying or deleting them without verified business rules.
- Created quality flags for negative stock quantities, negative stock costs, and records containing both conditions.
- Validated the cleaned datasets and confirmed that all quality flag checks passed.
- Prepared and saved the cleaned datasets in Parquet format for reuse in subsequent analysis notebooks.

**Cleaning & Validation Results**

| Check | Result |
|---|---:|
| Cleaned sales dataset | 125,751 rows × 16 columns |
| Cleaned inventory dataset | 284,755 rows × 21 columns |
| Missing values in cleaned sales | 0 |
| Missing values in cleaned inventory | 0 |
| Duplicate rows in cleaned sales | 0 |
| Duplicate rows in cleaned inventory | 0 |
| Negative quantity flags | 1,380 |
| Negative cost flags | 8,022 |
| Records with both negative quantity and negative cost | 1,376 |
| Quality flag validation checks | All passed |

**Data Quality Note:** Negative inventory values and the inventory end date `9999-12-31` were preserved for further investigation. The quality flags identify records requiring review; they do not automatically classify every flagged record as an error.

**Output Files**
- `processed_data/sales_clean.parquet`
- `processed_data/inventory_clean.parquet`

## Phase 3: Exploratory Data Analysis (EDA) — Completed

### Objective
Analyze the cleaned sales and inventory datasets to identify business trends, product performance, category performance, return patterns, and inventory-related issues.

### Dataset Used
- `sales_clean.parquet`
- `inventory_clean.parquet`

### Analysis Performed

**1. Overall Sales Performance**
- Analyzed total sales records, revenue, quantity sold, and Cost of Goods Sold (COGS).
- Calculated estimated gross profit.
- Compared normal sales and return-marked transactions.

**2. Monthly Sales Analysis**
- Analyzed monthly revenue, quantity sold, COGS, and estimated gross profit.
- Identified the highest and lowest revenue months.
- Compared monthly sales performance.

**3. Category Performance Analysis**
- Compared product categories based on revenue, quantity sold, and estimated gross profit.
- Calculated gross profit margin for each category.
- Identified top-performing and low-performing categories.

**4. Product Performance Analysis**
- Identified top 10 products by revenue and estimated gross profit.
- Analyzed products based on quantity sold.
- Compared product-level sales performance.

**5. Returns Analysis**
- Analyzed return-marked transactions and returned quantities.
- Calculated the percentage of return-marked records.
- Compared normal sales with return transactions.

**6. Inventory Analysis**
- Analyzed inventory by stock status.
- Compared stock quantity, stock value, and stock cost.
- Identified negative stock and negative cost records.

### Key Findings

| Analysis | Finding |
|---|---|
| Monthly Sales | December 2025 recorded the highest revenue. |
| Category Performance | Scholar Footwear Trailblazer recorded the highest category revenue and estimated gross profit. |
| Profit Margin | Scholar Footwear Sandals recorded the highest gross profit margin at 55.80%. |
| Product Performance | PROD-140871 recorded the highest product revenue and estimated gross profit. |
| Quantity Sold | PROD-100805 recorded the highest quantity sold with 1,226 units. |
| Returns | Return-marked transactions accounted for 5.96% of total sales records. |
| Inventory | Full Price inventory had the highest stock quantity and stock value. |

### Important Observations
- April 2026 contains partial-month data, so it should not be directly compared with complete months.
- The `Reason of Return` column was completely empty in the original dataset.
- Negative inventory quantities and costs were preserved for further investigation.
- Actual expiry dates or batch-level expiry information were not available, so expiry risk cannot yet be confirmed.

### Phase 3 Status
**Completed**

EDA helped identify important sales, product, category, returns, and inventory patterns. These findings will be used in the next phase to create visual representations and understand business performance more clearly.

## Project Roadmap

- **Data Cleaning:** Investigate missing values, validate data types, and handle data quality issues using appropriate business rules.
- **Exploratory Data Analysis (EDA):** Analyze sales performance, product trends, returns, and inventory patterns.
- **Data Visualization:** Create meaningful charts and comparisons using Python.
- **Business Insights:** Identify important trends, risks, and opportunities for improvement.
- **Future Expansion:** Extend the analysis using Excel, SQL, and Power BI to develop interactive dashboards and performance metrics.
- **Expiry Risk Analysis:** Explore expiry-related analysis if reliable product expiry or batch-level data becomes available.

## Project Goal

Gradually develop this mini-project into a comprehensive, end-to-end data analytics portfolio project covering data loading, cleaning, exploratory analysis, visualization, and actionable business insights.

## Tech Stack

Python · Pandas · NumPy · Matplotlib · Jupyter Notebook · Parquet

**Planned:** Excel · SQL · Power BI

**Status:** In Progress — Data Loading & Audit and Data Cleaning & Validation completed; Exploratory Data Analysis (EDA) is the next phase.