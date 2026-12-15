
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "ml" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

np.random.seed(42)

products = ["Laptop", "Keyboard", "Mouse", "Monitor", "Processor"]

dates = pd.date_range(
    start="2025-01-01",
    end="2025-12-31",
    freq="D"
)

records = []

for product in products:
    base_demand = np.random.randint(10, 50)

    for date in dates:
        day_of_year = date.dayofyear

        seasonal_effect = 10 * np.sin(
            2 * np.pi * day_of_year / 365
        )

        weekend_effect = -5 if date.dayofweek >= 5 else 0

        noise = np.random.normal(0, 5)

        demand = (
            base_demand
            + seasonal_effect
            + weekend_effect
            + noise
        )

        demand = max(0, round(demand))

        records.append({
            "date": date,
            "product_name": product,
            "daily_demand": demand
        })

df = pd.DataFrame(records)

file_path = DATA_DIR / "historical_demand.csv"
df.to_csv(file_path, index=False)

print("Demand dataset generated successfully!")
print("Dataset shape:", df.shape)
print(df.head())
print("Saved to:", file_path)
