import sqlite3
import pandas as pd
import random
from pathlib import Path

random.seed(42)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "retail_pos.db"
OUTPUT_PATH = BASE_DIR / "basket_analysis_data.csv"

# Read original database without modifying it
conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)

products = pd.read_sql_query("""
SELECT p.product_id, p.product_name, c.department
FROM products p
JOIN categories c ON p.category_id = c.category_id
""", conn)

conn.close()

names = {
    "Grocery": ["Rice", "Wheat Flour", "Sugar", "Tea", "Coffee",
                "Cooking Oil", "Salt", "Biscuits", "Bread", "Butter",
                "Milk", "Pasta", "Noodles", "Spices", "Juice"],
    "Personal Care": ["Shampoo", "Conditioner", "Soap", "Toothpaste",
                      "Toothbrush", "Face Wash", "Body Lotion",
                      "Hair Oil", "Deodorant", "Sunscreen"],
    "Home": ["Detergent", "Dishwash Liquid", "Floor Cleaner",
             "Storage Box", "Water Bottle", "Kitchen Towel",
             "Cookware", "LED Bulb", "Cleaning Brush", "Mop"],
    "Fashion": ["T-Shirt", "Jeans", "Shirt", "Dress", "Socks",
                "Shoes", "Belt", "Cap", "Jacket", "Handbag"],
    "Electronics": ["Earphones", "Headphones", "USB Cable",
                    "Power Bank", "Mouse", "Keyboard", "Charger",
                    "Speaker", "Smart Watch", "USB Drive"]
}

products["product_name"] = products.apply(
    lambda r: names[r["department"]][
        int(r["product_id"][-5:]) % len(names[r["department"]])
    ] + " " + r["product_id"],
    axis=1
)

patterns = [
    ["Rice", "Cooking Oil", "Salt"],
    ["Tea", "Sugar", "Milk"],
    ["Bread", "Butter", "Milk"],
    ["Shampoo", "Conditioner", "Hair Oil"],
    ["Soap", "Toothpaste", "Toothbrush"],
    ["Detergent", "Dishwash Liquid", "Floor Cleaner"],
    ["T-Shirt", "Jeans", "Socks"],
    ["Shoes", "Socks", "Belt"],
    ["Earphones", "Charger", "USB Cable"],
    ["Headphones", "Power Bank", "USB Cable"]
]

pattern_ids = []

for pattern in patterns:
    matched = []
    for keyword in pattern:
        found = products[
            products["product_name"].str.startswith(keyword)
        ]["product_id"].tolist()

        if found:
            matched.append(found[0])

    if len(matched) >= 2:
        pattern_ids.append(matched)

if not pattern_ids:
    raise RuntimeError("No product combinations found.")

rows = []

for i in range(1, 10001):
    if random.random() < 0.75:
        basket = random.choice(pattern_ids)
    else:
        basket = random.sample(
            products["product_id"].tolist(),
            random.randint(2, 4)
        )

    for product_id in set(basket):
        rows.append({
            "transaction_id": f"BASKET{i:06d}",
            "product_id": product_id
        })

basket_df = pd.DataFrame(rows)

basket_df = basket_df.merge(
    products[["product_id", "product_name", "department"]],
    on="product_id",
    how="left"
)

basket_df.to_csv(OUTPUT_PATH, index=False)

print("BASKET DATA CREATED SUCCESSFULLY!")
print("Transactions:", basket_df["transaction_id"].nunique())
print("Products:", basket_df["product_id"].nunique())
print("Rows:", len(basket_df))
print("File:", OUTPUT_PATH)