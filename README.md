# Retail Sales & Inventory Analysis

A small Python project using NumPy and pandas to manage product inventory and analyze store sales from CSV files.

## Project Structure

- `main.py` - Runs the sales analysis and inventory update pipeline.
- `data_setup.py` - Seeds default `inventory_raw.csv` and `sales_raw.csv` files if they are missing.
- `inventory.py` - `InventoryManager` class for loading inventory, applying sales, restocking, checking low-stock alerts, and computing inventory valuation.
- `sales_analysis.py` - Loads sales data, calculates discounts, revenue, and profit, builds store/category summaries and a store-category revenue matrix, and exports CSV reports.
- `data/` - Input and output files (`inventory_raw.csv`, `sales_raw.csv`, `sales_processed.csv`, `inventory_updated.csv`, `category_summary.csv`, `store_summary.csv`, `store_category_matrix.csv`, `summary_report.csv`, and `summary_report.txt`).

## Requirements

- Python 3
- `numpy`
- `pandas`

## Usage

```bash
python main.py
```

If `data/inventory_raw.csv` or `data/sales_raw.csv` do not exist yet, they are generated with sample data on the first run. Subsequent runs read from the existing CSV files and write the processed outputs and reports to `data/`.
