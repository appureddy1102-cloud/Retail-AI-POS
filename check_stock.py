
import sqlite3

connection = sqlite3.connect("retail_pos.db")

query = """
SELECT inventory_id, store_id, product_id,
       stock_quantity, reserved_quantity
FROM inventory
WHERE product_id = 'PROD00001'
AND store_id = 'ST001'
"""

result = connection.execute(query).fetchall()

print("CURRENT INVENTORY:")
print(result)

connection.close()
