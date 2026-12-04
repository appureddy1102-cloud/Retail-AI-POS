
from sqlalchemy import create_engine, text

engine = create_engine("sqlite:///retail_pos.db")

indexes = [
    "CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date)",
    "CREATE INDEX IF NOT EXISTS idx_transactions_store ON transactions(store_id)",
    "CREATE INDEX IF NOT EXISTS idx_transactions_customer ON transactions(customer_id)",
    "CREATE INDEX IF NOT EXISTS idx_items_transaction ON transaction_items(transaction_id)",
    "CREATE INDEX IF NOT EXISTS idx_items_product ON transaction_items(product_id)",
    "CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id)",
    "CREATE INDEX IF NOT EXISTS idx_inventory_store ON inventory(store_id)",
    "CREATE INDEX IF NOT EXISTS idx_inventory_product ON inventory(product_id)",
    "CREATE INDEX IF NOT EXISTS idx_returns_transaction ON returns(transaction_id)",
    "CREATE INDEX IF NOT EXISTS idx_loyalty_customer ON loyalty_events(customer_id)",
    "CREATE INDEX IF NOT EXISTS idx_terminals_store ON terminals(store_id)"
]

print("Optimizing retail database...")

with engine.begin() as connection:
    for query in indexes:
        connection.execute(text(query))
        print("Index created:", query.split(" ON ")[0].split()[-1])

print("\nDATABASE OPTIMIZATION COMPLETED!")
print("11 indexes created successfully.")
