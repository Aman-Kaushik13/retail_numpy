import os
import numpy as np
import pandas as pd
from data_setup import generate_datasets
from inventory import InventoryManager
from sales_analysis import (
    load_sales_data,
    process_sales,
    compute_numpy_metrics,
    build_store_category_matrix,
    summarize_sales,
    export_analysis
)


def write_summary_report(metrics, valuation, low_stock_df, output_path, csv_output_path=None):
    lines = [
        "Retail Sales & Inventory Report",
        f"Total Orders: {metrics['order_count']}",
        f"Total Units Sold: {metrics['total_units']}",
        f"Total Net Revenue: INR {metrics['total_revenue']:,.2f}",
        f"Total Profit: INR {metrics['total_profit']:,.2f}",
        f"Mean Order Value: INR {metrics['mean_order']:,.2f}",
        f"Median Order Value: INR {metrics['median_order']:,.2f}",
        f"Order Value Std Dev: INR {metrics['std_order']:,.2f}",
        f"Remaining Stock Units: {valuation['total_units']}",
        f"Inventory Cost Value: INR {valuation['cost_value']:,.2f}",
        f"Inventory Retail Value: INR {valuation['retail_value']:,.2f}",
        f"Low Stock Products Count: {len(low_stock_df)}"
    ]

    with open(output_path, "w") as f:
        for line in lines:
            f.write(line + "\n")

    if csv_output_path:
        report_df = pd.DataFrame([
            {"Metric": "Total Orders", "Value": metrics["order_count"]},
            {"Metric": "Total Units Sold", "Value": metrics["total_units"]},
            {"Metric": "Total Net Revenue (INR)", "Value": round(metrics["total_revenue"], 2)},
            {"Metric": "Total Profit (INR)", "Value": round(metrics["total_profit"], 2)},
            {"Metric": "Mean Order Value (INR)", "Value": round(metrics["mean_order"], 2)},
            {"Metric": "Median Order Value (INR)", "Value": round(metrics["median_order"], 2)},
            {"Metric": "Order Value Std Dev (INR)", "Value": round(metrics["std_order"], 2)},
            {"Metric": "Remaining Stock Units", "Value": valuation["total_units"]},
            {"Metric": "Inventory Cost Value (INR)", "Value": round(valuation["cost_value"], 2)},
            {"Metric": "Inventory Retail Value (INR)", "Value": round(valuation["retail_value"], 2)},
            {"Metric": "Low Stock Products Count", "Value": len(low_stock_df)},
        ])
        report_df.to_csv(csv_output_path, index=False)


def main():
    data_dir = "data"
    sales_path, inventory_path = generate_datasets(data_dir)

    manager = InventoryManager(inventory_path)
    raw_sales_df = load_sales_data(sales_path)

    if manager.df.empty or raw_sales_df.empty:
        return

    processed_sales_df = process_sales(raw_sales_df, manager.df)
    metrics = compute_numpy_metrics(processed_sales_df)
    matrix, stores, categories, matrix_df = build_store_category_matrix(processed_sales_df)
    category_summary, store_summary = summarize_sales(processed_sales_df)

    export_analysis(processed_sales_df, category_summary, store_summary, matrix_df, data_dir)

    manager.apply_sales(processed_sales_df)
    low_stock_df = manager.get_low_stock()
    valuation = manager.inventory_valuation()
    manager.save_inventory(os.path.join(data_dir, "inventory_updated.csv"))

    report_path = os.path.join(data_dir, "summary_report.txt")
    report_csv_path = os.path.join(data_dir, "summary_report.csv")
    write_summary_report(metrics, valuation, low_stock_df, report_path, report_csv_path)

    print("Retail Sales & Inventory Analysis")
    print(f"Orders Processed : {metrics['order_count']}")
    print(f"Total Units Sold : {metrics['total_units']}")
    print(f"Total Net Revenue: INR {metrics['total_revenue']:,.2f}")
    print(f"Total Profit     : INR {metrics['total_profit']:,.2f}")
    print(f"Mean Order Value : INR {metrics['mean_order']:,.2f}")
    print(f"Median Order Val : INR {metrics['median_order']:,.2f}")
    print(f"Revenue Std Dev  : INR {metrics['std_order']:,.2f}")
    print(f"Min / Max Order  : INR {metrics['min_order']:,.2f} / INR {metrics['max_order']:,.2f}")

    print("\nCategory Summary")
    print(category_summary.to_string(index=False))

    print("\nStore Summary")
    print(store_summary.to_string(index=False))

    print("\nStore x Category Net Revenue Matrix")
    print(matrix_df.to_string())
    print(f"Category Totals (NumPy axis=0): {np.round(np.sum(matrix, axis=0), 2)}")

    print("\nInventory Valuation")
    print(f"Remaining Units : {valuation['total_units']}")
    print(f"Cost Value      : INR {valuation['cost_value']:,.2f}")
    print(f"Retail Value    : INR {valuation['retail_value']:,.2f}")
    print(f"Potential Margin: INR {valuation['potential_margin']:,.2f}")

    print("\nLow Stock Alerts")
    if low_stock_df.empty:
        print("None")
    else:
        print(low_stock_df.to_string(index=False))


if __name__ == "__main__":
    main()
