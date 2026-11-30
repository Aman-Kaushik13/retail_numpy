import os
import numpy as np
import pandas as pd


def load_sales_data(sales_path):
    try:
        df = pd.read_csv(sales_path)
        for col in ("Store", "Product", "Category"):
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip().str.title()
        return df
    except FileNotFoundError:
        print(f"Sales file not found: {sales_path}")
        return pd.DataFrame()


def process_sales(sales_df, inventory_df):
    df = sales_df.copy()
    cost_map = dict(zip(inventory_df["Product"], inventory_df["Unit_Cost"]))
    df["Unit_Cost"] = df["Product"].map(cost_map)

    df["Gross_Revenue"] = df["Units_Sold"] * df["Unit_Price"]
    df["Discount_Rate"] = np.where(df["Gross_Revenue"] >= 50000, 0.12,
                          np.where(df["Gross_Revenue"] >= 20000, 0.08, 0.0))
    df["Net_Revenue"] = df["Gross_Revenue"] * (1 - df["Discount_Rate"])
    df["Total_Cost"] = df["Units_Sold"] * df["Unit_Cost"]
    df["Profit"] = df["Net_Revenue"] - df["Total_Cost"]

    return df


def compute_numpy_metrics(sales_df):
    revenues = sales_df["Net_Revenue"].to_numpy()
    units = sales_df["Units_Sold"].to_numpy()
    profits = sales_df["Profit"].to_numpy()

    return {
        "order_count": int(revenues.size),
        "total_units": int(np.sum(units)),
        "total_revenue": float(np.sum(revenues)),
        "total_profit": float(np.sum(profits)),
        "mean_order": float(np.mean(revenues)),
        "median_order": float(np.median(revenues)),
        "std_order": float(np.std(revenues)),
        "min_order": float(np.min(revenues)),
        "max_order": float(np.max(revenues))
    }


def build_store_category_matrix(sales_df):
    stores = sorted(list(sales_df["Store"].unique()))
    categories = sorted(list(sales_df["Category"].unique()))

    matrix = np.zeros((len(stores), len(categories)), dtype=float)

    for i, store in enumerate(stores):
        for j, category in enumerate(categories):
            subset = sales_df[(sales_df["Store"] == store) & (sales_df["Category"] == category)]
            matrix[i, j] = float(subset["Net_Revenue"].sum())

    matrix_df = pd.DataFrame(matrix, index=stores, columns=categories)
    matrix_df["Store_Total"] = np.sum(matrix, axis=1)

    return matrix, stores, categories, matrix_df


def summarize_sales(sales_df):
    category_summary = sales_df.groupby("Category").agg(
        Orders=("Order_ID", "count"),
        Total_Units=("Units_Sold", "sum"),
        Gross_Revenue=("Gross_Revenue", "sum"),
        Net_Revenue=("Net_Revenue", "sum"),
        Total_Profit=("Profit", "sum"),
        Avg_Order_Value=("Net_Revenue", "mean")
    ).reset_index().sort_values(by="Net_Revenue", ascending=False)

    store_summary = sales_df.groupby("Store").agg(
        Orders=("Order_ID", "count"),
        Total_Units=("Units_Sold", "sum"),
        Net_Revenue=("Net_Revenue", "sum"),
        Total_Profit=("Profit", "sum"),
        Avg_Order_Value=("Net_Revenue", "mean")
    ).reset_index().sort_values(by="Net_Revenue", ascending=False)

    return category_summary, store_summary


def export_analysis(sales_df, category_summary, store_summary, matrix_df, data_dir="data"):
    os.makedirs(data_dir, exist_ok=True)
    sales_df.to_csv(os.path.join(data_dir, "sales_processed.csv"), index=False)
    category_summary.to_csv(os.path.join(data_dir, "category_summary.csv"), index=False)
    store_summary.to_csv(os.path.join(data_dir, "store_summary.csv"), index=False)
    matrix_df.to_csv(os.path.join(data_dir, "store_category_matrix.csv"))
