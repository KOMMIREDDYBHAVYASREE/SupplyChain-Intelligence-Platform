
from pathlib import Path
import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_DIR = BASE_DIR / "ml" / "models"
DATA_PATH = BASE_DIR / "ml" / "data" / "historical_demand.csv"

# Load the saved model
model = joblib.load(
    MODEL_DIR / "demand_forecasting_model.pkl"
)

# Load the feature columns
feature_columns = joblib.load(
    MODEL_DIR / "demand_feature_columns.pkl"
)

# Load historical demand
df = pd.read_csv(DATA_PATH)
df["date"] = pd.to_datetime(df["date"])

def predict_next_day_demand():

    predictions = []

    for product in df["product_name"].unique():

        product_data = df[
            df["product_name"] == product
        ].sort_values("date")

        # Get the latest 7 days of demand
        last_7_days = product_data.tail(7)

        if len(last_7_days) < 7:
            continue

        latest_date = product_data["date"].iloc[-1]
        next_date = latest_date + pd.Timedelta(days=1)

        # Prepare features for the next day
        input_data = pd.DataFrame([{
            "product_name": product,
            "day": next_date.day,
            "day_of_week": next_date.dayofweek,
            "month": next_date.month,
            "is_weekend": int(next_date.dayofweek >= 5),
            "demand_lag_1": last_7_days["daily_demand"].iloc[-1],
            "demand_lag_7": last_7_days["daily_demand"].iloc[0],
            "rolling_mean_7": last_7_days["daily_demand"].mean()
        }])

        # Encode product name
        input_encoded = pd.get_dummies(
            input_data,
            columns=["product_name"],
            dtype=int
        )

        # Match the training feature columns
        input_encoded = input_encoded.reindex(
            columns=feature_columns,
            fill_value=0
        )

        # Predict demand
        predicted_demand = model.predict(input_encoded)[0]

        predictions.append({
            "product_name": product,
            "forecast_date": next_date.date(),
            "predicted_demand": max(0, round(float(predicted_demand)))
        })

    return predictions


if __name__ == "__main__":

    results = predict_next_day_demand()

    print("\nNEXT DAY DEMAND FORECAST")
    print("-" * 40)

    for item in results:
        print(
            f"{item['product_name']}: "
            f"{item['predicted_demand']} units "
            f"on {item['forecast_date']}"
        )
