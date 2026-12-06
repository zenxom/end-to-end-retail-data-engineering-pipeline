
import pandas as pd
from pathlib import Path

data = Path("data")

customers = pd.read_csv(data / "customers.csv")
employees = pd.read_csv(data / "employees.csv")
orders = pd.read_csv(data / "orders.csv")
order_items = pd.read_csv(data / "order_items.csv")
products = pd.read_csv(data / "products.csv")
stores = pd.read_csv(data / "stores.csv")


def check_foreign_key(child_df, child_col, parent_df, parent_col):
    missing = child_df[
        ~child_df[child_col].isin(parent_df[parent_col])
    ]

    print(
        f"{child_col}: {len(missing)} invalid references"
    )


print("\n--- FOREIGN KEY VALIDATION ---")

check_foreign_key(
    employees, "store_id", stores, "store_id"
)

check_foreign_key(
    orders, "customer_id", customers, "customer_id"
)

check_foreign_key(
    orders, "store_id", stores, "store_id"
)

check_foreign_key(
    order_items, "order_id", orders, "order_id"
)

check_foreign_key(
    order_items, "product_id", products, "product_id"
)
