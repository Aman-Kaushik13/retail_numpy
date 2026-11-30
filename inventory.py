import os
import numpy as np
import pandas as pd


class InventoryManager:
    def __init__(self, inventory_path):
        self.inventory_path = inventory_path
        self.df = self.load_inventory()

    def load_inventory(self):
        try:
            df = pd.read_csv(self.inventory_path)
            if "Current_Stock" not in df.columns and "Initial_Stock" in df.columns:
                df["Current_Stock"] = df["Initial_Stock"]
            return df
        except FileNotFoundError:
            print(f"File not found: {self.inventory_path}")
            return pd.DataFrame()

    def apply_sales(self, sales_df):
        if self.df.empty:
            return

        units_by_product = sales_df.groupby("Product")["Units_Sold"].sum().to_dict()

        sold_list = []
        remaining_list = []
        for idx in range(len(self.df)):
            product = self.df.loc[idx, "Product"]
            initial = int(self.df.loc[idx, "Initial_Stock"])
            sold = int(units_by_product.get(product, 0))
            remaining = initial - sold
            if remaining < 0:
                remaining = 0
            sold_list.append(sold)
            remaining_list.append(remaining)

        self.df["Total_Units_Sold"] = sold_list
        self.df["Current_Stock"] = remaining_list
        self._refresh_status()

    def _refresh_status(self):
        stock = self.df["Current_Stock"].to_numpy()
        reorder = self.df["Reorder_Level"].to_numpy()
        self.df["Stock_Status"] = np.where(
            stock <= reorder,
            "LOW",
            np.where(stock >= reorder * 3, "HIGH", "OK")
        )
        self.df["Suggested_Reorder"] = np.where(
            stock <= reorder,
            (reorder * 2) - stock,
            0
        )

    def restock_product(self, product_name, quantity):
        try:
            qty = int(quantity)
            if qty <= 0:
                raise ValueError("Quantity must be positive.")
        except ValueError as err:
            print(f"Invalid restock quantity for {product_name}: {err}")
            return False

        mask = self.df["Product"] == product_name
        if not mask.any():
            print(f"Product not found: {product_name}")
            return False

        self.df.loc[mask, "Current_Stock"] = self.df.loc[mask, "Current_Stock"] + qty
        self._refresh_status()
        return True

    def get_low_stock(self):
        low_df = self.df[self.df["Stock_Status"] == "LOW"]
        return low_df[["Product", "Category", "Current_Stock", "Reorder_Level", "Suggested_Reorder"]]

    def inventory_valuation(self):
        stock_arr = self.df["Current_Stock"].to_numpy()
        cost_arr = self.df["Unit_Cost"].to_numpy()
        price_arr = self.df["Unit_Price"].to_numpy()

        total_cost_value = float(np.dot(stock_arr, cost_arr))
        total_retail_value = float(np.dot(stock_arr, price_arr))
        total_units = int(np.sum(stock_arr))

        return {
            "total_units": total_units,
            "cost_value": total_cost_value,
            "retail_value": total_retail_value,
            "potential_margin": total_retail_value - total_cost_value
        }

    def save_inventory(self, output_path=None):
        target_path = output_path or self.inventory_path
        parent_dir = os.path.dirname(target_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        self.df.to_csv(target_path, index=False)
