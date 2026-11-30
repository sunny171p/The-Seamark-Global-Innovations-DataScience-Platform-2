# ==
# olist_stage1_stage4_check.py
# Author: Sunday Emmanuel Azeez
# ==
# Runs two more pipeline stages on the Olist data set (99,441 orders):
#
#   Stage 1 (cleaning): the data-quality questions stage 1 asks of the
#   Shopify exports, asked of Olist: duplicate keys, order lines with
#   no matching order or product, orders with no lines, completed
#   orders missing the dates a completed order should have, prices
#   that are zero or negative.
#
#   Stage 4 (forecast against actual): the same comparison as
#   04_forecast_vs_actual.py. Prophet is trained on daily delivered
#   revenue from 1 January 2017 to 30 June 2018, forecasts the next
#   41 days (1 July to 10 August 2018, the same window length as the
#   Seamark test), and the forecast is compared with what was actually
#   sold. Late 2016 is left out because Olist had very few orders then;
#   the data set thins out after mid-August 2018, so the window stops
#   on 10 August.
#
# Usage (from the project root):
#   python scale_check/olist_stage1_stage4_check.py
# ==

import sys
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("raw_data/external_olist")

orders = pd.read_csv(DATA / "olist_orders_dataset.csv")
items = pd.read_csv(DATA / "olist_order_items_dataset.csv")
products = pd.read_csv(DATA / "olist_products_dataset.csv")

# --
# STAGE 1 — DATA QUALITY
# --
print("=== STAGE 1: DATA QUALITY ON OLIST ===")
delivered = orders[orders["order_status"] == "delivered"]
checks = {
    "Duplicate order IDs": int(orders["order_id"].duplicated().sum()),
    "Duplicate order lines (order_id + line number)": int(items.duplicated(["order_id", "order_item_id"]).sum()),
    "Duplicate product IDs": int(products["product_id"].duplicated().sum()),
    "Order lines with no matching order": int((~items["order_id"].isin(orders["order_id"])).sum()),
    "Order lines with no matching product": int((~items["product_id"].isin(products["product_id"])).sum()),
    "Order lines with zero or negative price": int((items["price"] <= 0).sum()),
    "Orders with no order lines": int((~orders["order_id"].isin(items["order_id"])).sum()),
    "Delivered orders with no delivery date": int(delivered["order_delivered_customer_date"].isna().sum()),
    "Delivered orders with no approval date": int(delivered["order_approved_at"].isna().sum()),
}
for name, count in checks.items():
    print(f"{name:<50}: {count:,}")

no_lines = orders[~orders["order_id"].isin(items["order_id"])]
print("\nOrders with no order lines, by status:")
print(no_lines["order_status"].value_counts().to_string())

# --
# STAGE 4 — FORECAST AGAINST ACTUAL
# --
print("\n=== STAGE 4: FORECAST AGAINST ACTUAL ON OLIST ===")
try:
    from prophet import Prophet
except ImportError:
    sys.exit("Prophet is not installed. Run: python -m pip install prophet")

TRAIN_START, TRAIN_END = "2017-01-01", "2018-06-30"
TEST_START, TEST_END = "2018-07-01", "2018-08-10"

order_revenue = items.groupby("order_id")["price"].sum().rename("revenue").reset_index()
daily = (
    delivered.merge(order_revenue, on="order_id")
    .assign(ds=lambda d: pd.to_datetime(d["order_purchase_timestamp"]).dt.normalize())
    .groupby("ds")["revenue"].sum()
    .asfreq("D", fill_value=0.0)
    .rename("y")
    .reset_index()
)

train = daily[(daily["ds"] >= TRAIN_START) & (daily["ds"] <= TRAIN_END)]
actual = daily[(daily["ds"] >= TEST_START) & (daily["ds"] <= TEST_END)]
print(f"Training days : {len(train)} ({TRAIN_START} to {TRAIN_END})")
print(f"Forecast days : {len(actual)} ({TEST_START} to {TEST_END})")

np.random.seed(42)
model = Prophet()
model.fit(train)
future = model.make_future_dataframe(periods=len(actual), freq="D")
forecast = model.predict(future)

overlap = forecast.merge(actual, on="ds")
predicted_total = round(overlap["yhat"].sum(), 2)
predicted_lower = round(overlap["yhat_lower"].sum(), 2)
predicted_upper = round(overlap["yhat_upper"].sum(), 2)
actual_total = round(overlap["y"].sum(), 2)
error = round(predicted_total - actual_total, 2)
error_pct = round(error / actual_total * 100, 1)
inside = ((overlap["y"] >= overlap["yhat_lower"]) & (overlap["y"] <= overlap["yhat_upper"])).sum()
daily_ape = ((overlap["yhat"] - overlap["y"]).abs() / overlap["y"]).mean() * 100

print(f"\nPredicted total : {predicted_total:,.2f} BRL (range {predicted_lower:,.2f} to {predicted_upper:,.2f})")
print(f"Actual total    : {actual_total:,.2f} BRL")
print(f"Error           : {error:,.2f} BRL ({error_pct:+.1f}%)")
print(f"Days where actual fell inside Prophet's daily range : {inside} of {len(overlap)}")
print(f"Mean absolute daily error : {daily_ape:.1f}%")
