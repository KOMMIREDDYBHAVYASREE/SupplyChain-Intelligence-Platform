
import numpy as np
import pandas as pd

# Reproducibility: same random data every time
np.random.seed(42)

n = 5000

# Generate shipment features
df = pd.DataFrame({
    "supplier_reliability": np.random.uniform(60, 100, n),
    "distance_km": np.random.uniform(50, 3000, n),
    "shipping_mode": np.random.choice(
        ["Air", "Road", "Sea", "Rail"], n
    ),
    "quantity": np.random.randint(1, 1000, n),
    "shipping_cost": np.random.uniform(500, 20000, n),
    "weather_condition": np.random.choice(
        ["Clear", "Rainy", "Stormy"], n
    ),
    "season": np.random.choice(
        ["Normal", "Peak"], n
    )
})

# Convert categories into delay-risk contributions
mode_risk = df["shipping_mode"].map({
    "Air": -2,
    "Road": 1,
    "Sea": 3,
    "Rail": 0
})

weather_risk = df["weather_condition"].map({
    "Clear": 0,
    "Rainy": 2,
    "Stormy": 5
})

season_risk = df["season"].map({
    "Normal": 0,
    "Peak": 2
})

# Simulate delivery delay in days
noise = np.random.normal(0, 2, n)

df["delay_days"] = (
    8
    + (df["distance_km"] / 500)
    - (df["supplier_reliability"] / 20)
    + mode_risk
    + weather_risk
    + season_risk
    + noise
).round().astype(int)

# Delay cannot be negative
df["delay_days"] = df["delay_days"].clip(lower=0)

# Target variable
df["is_delayed"] = (df["delay_days"] > 0).astype(int)

# Save dataset
output_path = "ml/data/synthetic_shipments.csv"
df.to_csv(output_path, index=False)

print("Synthetic dataset generated successfully!")
print("Dataset shape:", df.shape)
print(df.head())
