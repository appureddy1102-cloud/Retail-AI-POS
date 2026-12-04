
import os
import pandas as pd
from sqlalchemy import create_engine, text, inspect

# Database configuration
DATA_FOLDER = "data"
DATABASE_PATH = "retail_pos.db"

engine = create_engine(
    f"sqlite:///{DATABASE_PATH}",
    echo=False
)

print("Starting database creation...")

# Import all CSV files into SQLite
csv_files = sorted(
    file for file in os.listdir(DATA_FOLDER)
    if file.endswith(".csv")
)

for file in csv_files:
    table_name = os.path.splitext(file)[0]

    print(f"\nImporting {table_name}...")

    csv_path = os.path.join(DATA_FOLDER, file)

    # Read and import in chunks to manage memory
    first_chunk = True

    for chunk in pd.read_csv(csv_path, chunksize=25000):
        chunk.to_sql(
            table_name,
            con=engine,
            if_exists="replace" if first_chunk else "append",
            index=False
        )
        first_chunk = False

    print(f"Imported successfully: {table_name}")

# Verify database tables
inspector = inspect(engine)
tables = sorted(inspector.get_table_names())

print("\n===================================")
print("DATABASE CREATION COMPLETED")
print("===================================")

total_records = 0

with engine.connect() as connection:
    for table in tables:
        count = connection.execute(
            text(f'SELECT COUNT(*) FROM "{table}"')
        ).scalar_one()

        total_records += count
        print(f"{table}: {count:,} records")

print("-----------------------------------")
print("Total tables:", len(tables))
print("Total records:", f"{total_records:,}")
print("Database file:", DATABASE_PATH)
print("DATABASE READY!")
