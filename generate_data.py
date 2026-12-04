
import os
import numpy as np
import pandas as pd

# ==========================================
# AI-POWERED POS & RETAIL MANAGEMENT SYSTEM
# Dataset Generator
# ==========================================

rng = np.random.default_rng(42)

os.makedirs("data", exist_ok=True)

print("Starting retail dataset generation...")

# 1. CATEGORIES - 30 records
categories = pd.DataFrame({
    "category_id": [f"CAT{i:03}" for i in range(1, 31)],
    "category_name": [
        f"Category {i}" for i in range(1, 31)
    ],
    "department": rng.choice(
        ["Grocery", "Electronics", "Fashion", "Home", "Personal Care"],
        30
    )
})
categories.to_csv("data/categories.csv", index=False)

# 2. STORES - 10 records
stores = pd.DataFrame({
    "store_id": [f"ST{i:03}" for i in range(1, 11)],
    "store_name": [f"Retail Store {i}" for i in range(1, 11)],
    "city": rng.choice(
        ["Hyderabad", "Vijayawada", "Chennai", "Bengaluru", "Mumbai"],
        10
    ),
    "state": rng.choice(
        ["Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka", "Maharashtra"],
        10
    ),
    "store_type": rng.choice(["Urban", "Suburban", "Mall"], 10)
})
stores.to_csv("data/stores.csv", index=False)

# 3. SUPPLIERS - 30 records
suppliers = pd.DataFrame({
    "supplier_id": [f"SUP{i:03}" for i in range(1, 31)],
    "supplier_name": [f"Supplier {i}" for i in range(1, 31)],
    "city": rng.choice(["Hyderabad", "Delhi", "Mumbai", "Chennai"], 30),
    "lead_time_days": rng.integers(2, 20, 30),
    "supplier_rating": np.round(rng.uniform(2.5, 5, 30), 2)
})
suppliers.to_csv("data/suppliers.csv", index=False)

# 4. TERMINALS - 40 records
terminals = pd.DataFrame({
    "terminal_id": [f"TERM{i:03}" for i in range(1, 41)],
    "store_id": [f"ST{((i - 1) // 4) + 1:03}" for i in range(1, 41)],
    "terminal_status": rng.choice(["Active", "Inactive"], 40, p=[0.95, 0.05])
})
terminals.to_csv("data/terminals.csv", index=False)

# 5. PRODUCTS - 2,000 records
products = pd.DataFrame({
    "product_id": [f"PROD{i:05}" for i in range(1, 2001)],
    "product_name": [f"Retail Product {i}" for i in range(1, 2001)],
    "category_id": rng.choice(categories["category_id"], 2000),
    "supplier_id": rng.choice(suppliers["supplier_id"], 2000),
    "unit_cost": np.round(rng.uniform(20, 1500, 2000), 2),
    "selling_price": np.round(rng.uniform(30, 2500, 2000), 2),
    "reorder_level": rng.integers(5, 50, 2000),
    "product_status": rng.choice(["Active", "Discontinued"], 2000, p=[0.95, 0.05])
})
products.to_csv("data/products.csv", index=False)

print("Basic master datasets created.")

# 6. CUSTOMERS - 5,000 records
customers = pd.DataFrame({
    "customer_id": [f"CUST{i:05}" for i in range(1, 5001)],
    "customer_name": [f"Customer {i}" for i in range(1, 5001)],
    "age": rng.integers(18, 75, 5000),
    "gender": rng.choice(["Male", "Female", "Other"], 5000),
    "city": rng.choice(
        ["Hyderabad", "Vijayawada", "Chennai", "Bengaluru", "Mumbai"],
        5000
    ),
    "loyalty_tier": rng.choice(
        ["Bronze", "Silver", "Gold", "Platinum"],
        5000,
        p=[0.4, 0.3, 0.2, 0.1]
    ),
    "signup_date": pd.to_datetime(
        rng.integers(
            pd.Timestamp("2022-01-01").value // 10**9,
            pd.Timestamp("2026-01-01").value // 10**9,
            5000
        ),
        unit="s"
    ).date
})
customers.to_csv("data/customers.csv", index=False)

# 7. PROMOTIONS - 100 records
promotions = pd.DataFrame({
    "promotion_id": [f"PROMO{i:03}" for i in range(1, 101)],
    "promotion_name": [f"Retail Promotion {i}" for i in range(1, 101)],
    "discount_percent": rng.choice([5, 10, 15, 20, 25, 30], 100),
    "start_date": pd.date_range("2025-01-01", periods=100, freq="5D"),
    "end_date": pd.date_range("2025-01-08", periods=100, freq="5D"),
    "promotion_type": rng.choice(
        ["Seasonal", "Clearance", "Festival", "Loyalty"],
        100
    )
})
promotions.to_csv("data/promotions.csv", index=False)

# 8. TRANSACTIONS - 200,000 records
n = 200_000

transaction_ids = np.array([f"TXN{i:07}" for i in range(1, n + 1)])

start_time = pd.Timestamp("2024-01-01").value // 10**9
end_time = pd.Timestamp("2026-12-01").value // 10**9

transaction_dates = pd.to_datetime(
    rng.integers(start_time, end_time, n),
    unit="s"
)

transaction_customers = rng.choice(customers["customer_id"], n)
transaction_stores = rng.choice(stores["store_id"], n)

store_terminal_map = {
    store: terminals.loc[terminals["store_id"] == store, "terminal_id"].to_numpy()
    for store in stores["store_id"]
}

transaction_terminals = np.array([
    rng.choice(store_terminal_map[store])
    for store in transaction_stores
])

transaction_promotions = rng.choice(
    np.append(promotions["promotion_id"].to_numpy(), [None]),
    n,
    p=[0.003] * 100 + [0.7]
)

# 9. TRANSACTION ITEMS - 600,000 records
item_count = n * 3

item_transaction_ids = np.repeat(transaction_ids, 3)
item_products = rng.integers(0, len(products), item_count)

item_product_ids = products["product_id"].to_numpy()[item_products]
item_prices = products["selling_price"].to_numpy()[item_products]
item_quantities = rng.integers(1, 5, item_count)
item_discounts = rng.choice([0, 0.05, 0.10, 0.15, 0.20], item_count)

item_totals = np.round(
    item_prices * item_quantities * (1 - item_discounts),
    2
)

transaction_items = pd.DataFrame({
    "transaction_item_id": [f"ITEM{i:08}" for i in range(1, item_count + 1)],
    "transaction_id": item_transaction_ids,
    "product_id": item_product_ids,
    "quantity": item_quantities,
    "unit_price": item_prices,
    "discount_percent": np.round(item_discounts * 100, 2),
    "line_total": item_totals
})

transaction_items.to_csv("data/transaction_items.csv", index=False)

# Calculate transaction totals
totals = transaction_items.groupby("transaction_id")["line_total"].sum()

transactions = pd.DataFrame({
    "transaction_id": transaction_ids,
    "transaction_date": transaction_dates,
    "store_id": transaction_stores,
    "terminal_id": transaction_terminals,
    "customer_id": transaction_customers,
    "promotion_id": transaction_promotions,
    "total_amount": np.round(
        pd.Series(transaction_ids).map(totals).to_numpy(), 2
    ),
    "payment_method": rng.choice(
        ["Cash", "Card", "UPI", "Wallet"],
        n,
        p=[0.15, 0.25, 0.50, 0.10]
    ),
    "transaction_status": rng.choice(
        ["Completed", "Cancelled"],
        n,
        p=[0.98, 0.02]
    )
})

transactions.to_csv("data/transactions.csv", index=False)

# 10. RETURNS - 15,000 records
return_transactions = rng.choice(transaction_ids, 15000, replace=False)

returns = pd.DataFrame({
    "return_id": [f"RET{i:06}" for i in range(1, 15001)],
    "transaction_id": return_transactions,
    "return_date": pd.Timestamp("2024-01-01") + pd.to_timedelta(
        rng.integers(1, 900, 15000), unit="D"
    ),
    "return_reason": rng.choice(
        ["Damaged", "Wrong Product", "Defective", "Customer Changed Mind"],
        15000
    ),
    "refund_method": rng.choice(["Cash", "Card", "UPI"], 15000),
    "return_status": rng.choice(["Approved", "Pending"], 15000, p=[0.9, 0.1])
})
returns.to_csv("data/returns.csv", index=False)

# 11. LOYALTY EVENTS - 50,000 records
loyalty_events = pd.DataFrame({
    "event_id": [f"LOY{i:06}" for i in range(1, 50001)],
    "customer_id": rng.choice(customers["customer_id"], 50000),
    "event_date": pd.Timestamp("2024-01-01") + pd.to_timedelta(
        rng.integers(0, 900, 50000), unit="D"
    ),
    "event_type": rng.choice(
        ["Points Earned", "Points Redeemed", "Tier Upgrade", "Bonus"],
        50000
    ),
    "points": rng.integers(5, 500, 50000)
})
loyalty_events.to_csv("data/loyalty_events.csv", index=False)

# 12. INVENTORY - 100,000 records
inventory_rows = 100_000

inventory = pd.DataFrame({
    "inventory_id": [f"INV{i:07}" for i in range(1, inventory_rows + 1)],
    "store_id": rng.choice(stores["store_id"], inventory_rows),
    "product_id": rng.choice(products["product_id"], inventory_rows),
    "snapshot_date": pd.Timestamp("2026-01-01") + pd.to_timedelta(
        rng.integers(0, 300, inventory_rows), unit="D"
    ),
    "stock_quantity": rng.integers(0, 500, inventory_rows),
    "reserved_quantity": rng.integers(0, 30, inventory_rows),
    "reorder_status": rng.choice(
        ["Normal", "Low Stock", "Reorder Required"],
        inventory_rows,
        p=[0.65, 0.20, 0.15]
    )
})
inventory.to_csv("data/inventory.csv", index=False)

# Final summary
print("\n======================================")
print("ALL DATASETS GENERATED SUCCESSFULLY!")
print("======================================")

for filename in sorted(os.listdir("data")):
    if filename.endswith(".csv"):
        df = pd.read_csv(os.path.join("data", filename))
        print(f"{filename}: {len(df):,} rows")

print("\nTotal datasets: 12")
print("Dataset folder: data/")
print("Generation completed.")
