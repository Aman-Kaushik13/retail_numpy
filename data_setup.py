import os
import numpy as np
import pandas as pd

CATALOG = {
    "Laptop": ("Computers", 55000, 44000, 5, 20),
    "Desktop": ("Computers", 42000, 33000, 5, 16),
    "Mouse": ("Accessories", 600, 320, 15, 85),
    "Keyboard": ("Accessories", 1500, 900, 15, 70),
    "Headset": ("Accessories", 2200, 1300, 12, 55),
    "Monitor": ("Displays", 12000, 8800, 6, 30),
    "Webcam": ("Accessories", 3200, 1900, 10, 74),
    "Tablet": ("Computers", 28000, 21500, 5, 22)
}

STORES = ("Mumbai", "Delhi", "Bengaluru")


def build_inventory_df():
    rows = []
    for product, info in CATALOG.items():
        category, unit_price, unit_cost, reorder_level, initial_stock = info
        rows.append({
            "Product": product,
            "Category": category,
            "Unit_Price": unit_price,
            "Unit_Cost": unit_cost,
            "Reorder_Level": reorder_level,
            "Initial_Stock": initial_stock
        })
    return pd.DataFrame(rows)


def build_sales_df(num_orders=60, seed=42, inventory_df=None):
    np.random.seed(seed)
    if inventory_df is not None and not inventory_df.empty:
        products = inventory_df["Product"].tolist()
        price_map = dict(zip(inventory_df["Product"], inventory_df["Unit_Price"]))
        category_map = dict(zip(inventory_df["Product"], inventory_df["Category"]))
    else:
        products = list(CATALOG.keys())
        price_map = {p: info[1] for p, info in CATALOG.items()}
        category_map = {p: info[0] for p, info in CATALOG.items()}

    order_ids = np.arange(1001, 1001 + num_orders)
    days = np.random.randint(1, 31, size=num_orders)

    rows = []
    for i in range(num_orders):
        product = products[np.random.randint(0, len(products))]
        category = category_map[product]
        unit_price = int(price_map[product])
        store = STORES[np.random.randint(0, len(STORES))]
        if category == "Computers":
            units = int(np.random.randint(1, 4))
        elif category == "Displays":
            units = int(np.random.randint(1, 5))
        else:
            units = int(np.random.randint(2, 12))

        rows.append({
            "Order_ID": int(order_ids[i]),
            "Day": int(days[i]),
            "Store": store,
            "Product": product,
            "Category": category,
            "Units_Sold": units,
            "Unit_Price": unit_price
        })

    return pd.DataFrame(rows)


def generate_datasets(data_dir="data", overwrite=False):
    """Ensure raw inventory and sales CSV files exist, seeding defaults only when missing or overwrite=True."""
    os.makedirs(data_dir, exist_ok=True)
    inventory_path = os.path.join(data_dir, "inventory_raw.csv")
    sales_path = os.path.join(data_dir, "sales_raw.csv")

    if overwrite or not os.path.exists(inventory_path):
        inventory_df = build_inventory_df()
        inventory_df.to_csv(inventory_path, index=False)
    else:
        inventory_df = pd.read_csv(inventory_path)

    if overwrite or not os.path.exists(sales_path):
        sales_df = build_sales_df(inventory_df=inventory_df)
        sales_df.to_csv(sales_path, index=False)

    return sales_path, inventory_path
