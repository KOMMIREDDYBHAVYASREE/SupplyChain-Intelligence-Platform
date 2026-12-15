
import joblib
import pandas as pd
from pathlib import Path

# Find the project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Locate the saved model
MODEL_DIR = BASE_DIR / "ml" / "models"

# Load model and feature columns
model = joblib.load(MODEL_DIR / "shipment_delay_model.pkl")

feature_columns = joblib.load(
    MODEL_DIR / "shipment_feature_columns.pkl"
)


def predict_shipment(shipment_data):

    # Convert input dictionary into a DataFrame
    input_df = pd.DataFrame([shipment_data])

    # Convert categorical values into numerical columns
    input_df = pd.get_dummies(
        input_df,
        columns=[
            "shipping_mode",
            "weather_condition",
            "season"
        ],
        dtype=int
    )

    # Ensure the columns match the training data
    input_df = input_df.reindex(
        columns=feature_columns,
        fill_value=0
    )

    # Generate prediction
    prediction = model.predict(input_df)[0]

    # Get probability of delay
    probability = model.predict_proba(input_df)[0][1]

    return {
        "prediction": int(prediction),
        "status": "Delayed" if prediction == 1 else "Not Delayed",
        "delay_probability": round(float(probability), 4)
    }


if __name__ == "__main__":

    sample_shipment = {
        "supplier_reliability": 85,
        "distance_km": 1200,
        "shipping_mode": "Road",
        "quantity": 100,
        "shipping_cost": 5000,
        "weather_condition": "Rainy",
        "season": "Peak"
    }

    result = predict_shipment(sample_shipment)

    print("Shipment Prediction:")
    print(result)
