# ==
# olist_scale_check.py
# Author: Sunday Emmanuel Azeez
# ==
# Runs the catalogue-against-sales question from stage 9 on the Olist
# data set (99,441 orders) instead of Seamark's 7, two ways:
#   1. pandas, following 09_catalog_vs_sales_mix.py step by step
#   2. SQL, following dbt_seamark's mart_category_sales_mix.sql
# and checks that both give the same answer for every category.
#
# The SQL runs on DuckDB if it's installed, otherwise on SQLite from
# the standard library. The query is the same either way.
#
# Usage (from the project root):
#   python scale_check/olist_scale_check.py
# ==

import sys
import time
from pathlib import Path

import pandas as pd

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("raw_data/external_olist")
RUNS = 5

orders = pd.read_csv(DATA / "olist_orders_dataset.csv")
items = pd.read_csv(DATA / "olist_order_items_dataset.csv")
products = pd.read_csv(DATA / "olist_products_dataset.csv")
translation = pd.read_csv(DATA / "product_category_name_translation.csv")

products = products.merge(translation, on="product_category_name", how="left")
products["category"] = products["product_category_name_english"].fillna("unknown")

print(f"Orders      : {len(orders):,}")
print(f"Order lines : {len(items):,}")
print(f"Products    : {len(products):,}")
print(f"Categories  : {products['category'].nunique()}")

# --
# The same rule as stage 1's voided/expired filter: only orders that
# completed count as revenue.
# --
status_counts = orders["order_status"].value_counts()
print("\nOrder status counts:")
print(status_counts.to_string())

delivered_ids = set(orders.loc[orders["order_status"] == "delivered", "order_id"])
not_delivered_items = items[~items["order_id"].isin(delivered_ids)]
print(
    f"\nOrder lines on orders not delivered: {len(not_delivered_items):,} "
    f"(price total {not_delivered_items['price'].sum():,.2f} BRL)"
)


def pandas_mix():
    delivered = items[items["order_id"].isin(delivered_ids)]
    lines = delivered.merge(products[["product_id", "category"]], on="product_id", how="left")
    catalog = products["category"].value_counts()
    revenue = lines.groupby("category")["price"].sum()
    out = pd.DataFrame({"catalog_product_count": catalog, "revenue": revenue}).fillna(0.0)
    out["catalog_pct"] = out["catalog_product_count"] / out["catalog_product_count"].sum() * 100
    out["sales_pct"] = out["revenue"] / out["revenue"].sum() * 100
    return out


SQL = """
with delivered_lines as (
    select i.product_id, i.price
    from items i
    join orders o on o.order_id = i.order_id
    where o.order_status = 'delivered'
),
catalog as (
    select category, count(*) as catalog_product_count
    from products
    group by category
),
sales as (
    select p.category, sum(d.price) as revenue
    from delivered_lines d
    left join products p on d.product_id = p.product_id
    group by p.category
)
select
    catalog.category,
    catalog.catalog_product_count,
    coalesce(sales.revenue, 0) as revenue
from catalog
left join sales on catalog.category = sales.category
"""

try:
    import duckdb

    engine = f"DuckDB {duckdb.__version__}"
    con = duckdb.connect()
    for name, df in {"orders": orders, "items": items,
                     "products": products[["product_id", "category"]]}.items():
        con.register(name, df)

    def sql_mix():
        return con.execute(SQL).df()
except ImportError:
    import sqlite3

    engine = f"SQLite {sqlite3.sqlite_version}"
    con = sqlite3.connect(":memory:")
    orders[["order_id", "order_status"]].to_sql("orders", con, index=False)
    items[["order_id", "product_id", "price"]].to_sql("items", con, index=False)
    products[["product_id", "category"]].to_sql("products", con, index=False)
    con.execute("create index ix_orders on orders(order_id)")
    con.execute("create index ix_products on products(product_id)")

    def sql_mix():
        return pd.read_sql_query(SQL, con)


def timed(fn):
    times = []
    for _ in range(RUNS):
        start = time.perf_counter()
        result = fn()
        times.append(time.perf_counter() - start)
    return result, sorted(times)[RUNS // 2]


py, py_time = timed(pandas_mix)
sq, sq_time = timed(sql_mix)
sq = sq.set_index("category")

both = py.join(sq, rsuffix="_sql", how="outer").fillna(0.0)
count_diff = (both["catalog_product_count"] - both["catalog_product_count_sql"]).abs().max()
revenue_diff = (both["revenue"] - both["revenue_sql"]).abs().max()

print(f"\nSQL engine : {engine}")
print(f"pandas median of {RUNS} runs : {py_time * 1000:.0f} ms")
print(f"SQL median of {RUNS} runs    : {sq_time * 1000:.0f} ms")
print(f"Categories compared            : {len(both)}")
print(f"Largest product-count difference : {count_diff}")
print(f"Largest revenue difference       : {revenue_diff:.6f} BRL")
print(f"Revenue total (pandas) : {both['revenue'].sum():,.2f} BRL")

both["gap"] = both["sales_pct"] - both["catalog_pct"]
print("\nBiggest gaps between share of catalogue and share of revenue:")
print(both.sort_values("gap")[["catalog_pct", "sales_pct", "gap"]].round(1).iloc[[0, 1, 2, -3, -2, -1]].to_string())

assert count_diff == 0, "pandas and SQL disagree on product counts"
assert revenue_diff < 0.01, "pandas and SQL disagree on revenue"
print("\nPASS: pandas and SQL agree on every category.")
