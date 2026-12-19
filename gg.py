from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Retail Data Dashboard",
    page_icon=":shopping_trolley:",
    layout="wide",
)


@st.cache_data
def load_csv(name):
    return pd.read_csv(Path(__file__).resolve().parent / "data" / name)


orders = load_csv("orders.csv")
customers = load_csv("customers.csv")
order_items = load_csv("order_items.csv")
products = load_csv("products.csv")
stores = load_csv("stores.csv")
employees = load_csv("employees.csv")

orders["order_timestamp"] = pd.to_datetime(orders["order_timestamp"])
order_items["line_amount"] = pd.to_numeric(order_items["line_amount"], errors="coerce")
orders["total_amount"] = pd.to_numeric(orders["total_amount"], errors="coerce")

st.title("Retail Data Dashboard")
st.caption("Interactive overview of orders, customers, products, stores, and employees")

min_date = orders["order_timestamp"].min().date()
max_date = orders["order_timestamp"].max().date()
with st.sidebar:
    st.header("Filters")
    date_range = st.date_input(
        "Order date",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    selected_statuses = st.multiselect(
        "Order status",
        sorted(orders["order_status"].dropna().unique()),
        default=sorted(orders["order_status"].dropna().unique()),
    )

if len(date_range) != 2:
    st.stop()

start_date, end_date = date_range
filtered_orders = orders[
    (orders["order_timestamp"].dt.date >= start_date)
    & (orders["order_timestamp"].dt.date <= end_date)
    & (orders["order_status"].isin(selected_statuses))
].copy()

filtered_items = order_items[
    order_items["order_id"].isin(filtered_orders["order_id"])
].merge(products, on="product_id", how="left")

store_summary = (
    filtered_orders.merge(
        stores[["store_id", "store_name", "city", "province"]],
        on="store_id",
        how="left",
    )
    .groupby(["store_id", "store_name", "city", "province"], as_index=False)
    .agg(revenue=("total_amount", "sum"), orders=("order_id", "count"))
)

category_summary = (
    filtered_items.groupby("category", as_index=False)
    .agg(revenue=("line_amount", "sum"), units=("quantity", "sum"))
    .sort_values("revenue", ascending=False)
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Revenue", f"${filtered_orders['total_amount'].sum():,.2f}")
col2.metric("Orders", f"{filtered_orders['order_id'].nunique():,}")
col3.metric("Customers", f"{filtered_orders['customer_id'].nunique():,}")
col4.metric("Stores", f"{filtered_orders['store_id'].nunique():,}")

overview, details = st.tabs(["Overview", "Data Explorer"])

with overview:
    left, right = st.columns(2)
    with left:
        st.subheader("Revenue by Store")
        if not store_summary.empty:
            st.bar_chart(
                store_summary.set_index("store_name")[["revenue"]],
                use_container_width=True,
            )
        else:
            st.info("No store data matches the selected filters.")

    with right:
        st.subheader("Revenue by Category")
        if not category_summary.empty:
            st.bar_chart(
                category_summary.set_index("category")[["revenue"]],
                use_container_width=True,
            )
        else:
            st.info("No category data matches the selected filters.")

    daily_orders = (
        filtered_orders.set_index("order_timestamp")
        .resample("D")["total_amount"]
        .sum()
        .rename("Revenue")
    )
    st.subheader("Daily Revenue")
    st.line_chart(daily_orders, use_container_width=True)

with details:
    dataset_name = st.selectbox(
        "Dataset",
        ["Orders", "Customers", "Order Items", "Products", "Stores", "Employees"],
    )
    datasets = {
        "Orders": filtered_orders,
        "Customers": customers,
        "Order Items": filtered_items,
        "Products": products,
        "Stores": stores,
        "Employees": employees,
    }
    st.dataframe(datasets[dataset_name], use_container_width=True, hide_index=True)