
import os
import psycopg
from psycopg import sql
from pathlib import Path
from dotenv import load_dotenv

# 1. Load database credentials
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found in .env")

# 2. Locate our CSV folder
DATA_FOLDER = Path(__file__).parent / "data"

# 3. Define loading order and CSV columns
tables = {
    "customers": [
        "customer_id", "first_name", "last_name", "email",
        "phone", "city", "province", "country",
        "created_timestamp", "updated_timestamp", "is_active"
    ],
    "stores": [
        "store_id", "store_name", "city", "province",
        "country", "created_timestamp", "updated_timestamp",
        "is_active"
    ],
    "products": [
        "product_id", "product_name", "category", "brand",
        "price", "created_timestamp", "updated_timestamp",
        "is_active"
    ],
    "employees": [
        "employee_id", "store_id", "first_name", "last_name",
        "email", "job_title", "salary", "created_timestamp",
        "updated_timestamp", "is_active"
    ],
    "orders": [
        "order_id", "customer_id", "store_id", "order_timestamp",
        "payment_method", "order_status", "total_amount",
        "created_timestamp", "updated_timestamp", "is_active"
    ],
    "order_items": [
        "order_item_id", "order_id", "product_id", "quantity",
        "unit_price", "line_amount", "created_timestamp",
        "updated_timestamp", "is_active"
    ]
}

# 4. Connect and load data
with psycopg.connect(DATABASE_URL) as conn:

    with conn.cursor() as cur:

        # Check that destination tables are empty
        for table in tables:
            cur.execute(
                sql.SQL("SELECT COUNT(*) FROM {}").format(
                    sql.Identifier(table)
                )
            )

            existing_count = cur.fetchone()[0]

            if existing_count > 0:
                raise RuntimeError(
                    f"{table} already contains {existing_count} rows. "
                    "Stopping to prevent duplicate loading."
                )

        print("All destination tables are empty.")
        print("\nStarting CSV ingestion...\n")

        # Load each CSV in foreign-key order
        for table, columns in tables.items():

            csv_file = DATA_FOLDER / f"{table}.csv"

            if not csv_file.exists():
                raise FileNotFoundError(csv_file)

            copy_query = sql.SQL(
                "COPY {} ({}) FROM STDIN WITH (FORMAT CSV, HEADER TRUE)"
            ).format(
                sql.Identifier(table),
                sql.SQL(", ").join(
                    sql.Identifier(col) for col in columns
                )
            )

            with open(csv_file, "r", encoding="utf-8", newline="") as file:
                with cur.copy(copy_query) as copy:
                    copy.write(file.read())

            # Verify inserted records
            cur.execute(
                sql.SQL("SELECT COUNT(*) FROM {}").format(
                    sql.Identifier(table)
                )
            )

            count = cur.fetchone()[0]

            print(f"{table}: {count} records loaded")

print("\nAll six CSV files loaded successfully!")
