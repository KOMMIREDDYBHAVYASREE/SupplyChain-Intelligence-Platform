
import pandas as pd
from sqlalchemy import text
from db_connection import engine

# Fetch shipment records from PostgreSQL
query = """
SELECT *
FROM shipments;
"""

with engine.connect() as connection:
    df = pd.read_sql(text(query), connection)

# Display the data
print("\nShipment Dataset:")
print(df)

# Display dataset information
print("\nDataset Shape:")
print(df.shape)

print("\nDataset Information:")
print(df.info())

print("\nFirst 5 Records:")
print(df.head())

