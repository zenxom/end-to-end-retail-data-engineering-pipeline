
import pandas as pd
from pathlib import Path

data_folder = Path("data")

primary_keys = {
    "customers.csv": "customer_id",
    "employees.csv": "employee_id",
    "orders.csv": "order_id",
    "order_items.csv": "order_item_id",
    "products.csv": "product_id",
    "stores.csv": "store_id"
}

for file in data_folder.glob("*.csv"):

    df = pd.read_csv(file)
    pk = primary_keys[file.name]

    print("\n==============================")
    print("FILE:", file.name)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate primary keys:")
    print(df[pk].duplicated().sum())

    print("\nColumn data types:")
    print(df.dtypes)
