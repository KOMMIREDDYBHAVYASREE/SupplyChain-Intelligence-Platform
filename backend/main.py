from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from pydantic import BaseModel, Field
import sys
from pathlib import Path

# Add ml/src to Python's import path
BASE_DIR = Path(__file__).resolve().parents[1]
ML_SRC = BASE_DIR / "ml" / "src"

sys.path.append(str(ML_SRC))
RAG_SRC = BASE_DIR / "rag" / "src"
sys.path.append(str(RAG_SRC))



from predict import predict_shipment
from demand_predict import predict_next_day_demand
from db_connection import engine
from sqlalchemy import text
app = FastAPI(
    title="Supply Chain Intelligence API",
    description="API for shipment delay prediction",
    version="1.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "https://supply-chain-intelligence-three.vercel.app"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Input structure for shipment details
from typing import Literal
from pydantic import BaseModel, Field

class ShipmentInput(BaseModel):
    supplier_reliability: float = Field(ge=0, le=100)
    distance_km: float = Field(gt=0)

    shipping_mode: Literal["Air", "Road", "Sea", "Rail"]

    quantity: int = Field(gt=0)
    shipping_cost: float = Field(ge=0)

    weather_condition: Literal["Clear", "Rainy", "Stormy"]

    season: Literal["Normal", "Peak"]

@app.get("/")
def home():
    return {
        "message": "Welcome to Supply Chain Intelligence Platform!",
        "status": "Running"
    }


# Shipment delay prediction endpoint
@app.post("/predict")
def predict(data: ShipmentInput):

    shipment_data = data.model_dump()

    result = predict_shipment(shipment_data)

    return result
@app.get("/inventory")
def get_inventory():

    query = text("""
        SELECT
            i.inventory_id,
            p.product_name,
            i.warehouse_location,
            i.available_quantity,
            i.reserved_quantity,
            i.reorder_level
        FROM inventory i
        JOIN products p
        ON i.product_id = p.product_id
        ORDER BY i.inventory_id
    """)

    with engine.connect() as connection:
        result = connection.execute(query)

        inventory_data = [
            dict(row._mapping) for row in result
        ]

    return inventory_data
@app.get("/inventory/low-stock")
def get_low_stock():

    query = text("""
        SELECT
            p.product_name,
            i.warehouse_location,
            i.available_quantity,
            i.reorder_level
        FROM inventory i
        JOIN products p
        ON i.product_id = p.product_id
        WHERE i.available_quantity <= i.reorder_level
        ORDER BY i.available_quantity ASC
    """)

    with engine.connect() as connection:
        result = connection.execute(query)

        low_stock_items = [
            dict(row._mapping) for row in result
        ]

    return {
        "total_low_stock_items": len(low_stock_items),
        "items": low_stock_items
    }


@app.get("/inventory/shortage-risk")
def get_inventory_shortage_risk():

    query = text("""
        SELECT
            p.product_name,
            i.warehouse_location,
            i.available_quantity,
            i.reserved_quantity,
            (i.available_quantity - i.reserved_quantity) AS usable_stock,
            i.reorder_level,
            (i.reorder_level * 2) AS target_stock,
            GREATEST(
                0,
                (i.reorder_level * 2) -
                (i.available_quantity - i.reserved_quantity)
            ) AS recommended_reorder_quantity,
            CASE
                WHEN (i.available_quantity - i.reserved_quantity) <= i.reorder_level
                THEN 'Stock Risk'
                ELSE 'Healthy'
            END AS inventory_status
        FROM inventory i
        JOIN products p
            ON i.product_id = p.product_id
        ORDER BY usable_stock ASC
    """)

    with engine.connect() as connection:
        result = connection.execute(query)
        inventory_data = [dict(row._mapping) for row in result]

    return {
        "total_products": len(inventory_data),
        "items": inventory_data
    }

@app.get("/dashboard/stats")
def get_dashboard_stats():

    query = text("""
        SELECT
            (SELECT COUNT(*) FROM shipments) AS total_shipments,

            (SELECT COUNT(*)
             FROM shipments
             WHERE status = 'Delayed') AS delayed_shipments,

            (SELECT COUNT(*) FROM suppliers) AS total_suppliers,

            (SELECT COUNT(*) FROM inventory) AS total_inventory
    """)

    with engine.connect() as connection:
        result = connection.execute(query).fetchone()

    return dict(result._mapping)
@app.get("/suppliers/performance")
def get_supplier_performance():

    query = text("""
        SELECT
            s.supplier_id,
            s.supplier_name,
            s.reliability_score,
            COUNT(sh.shipment_id) AS total_shipments,
            COUNT(
                CASE
                    WHEN sh.status = 'Delayed' THEN 1
                END
            ) AS delayed_shipments
        FROM suppliers s
        LEFT JOIN shipments sh
        ON s.supplier_id = sh.supplier_id
        GROUP BY
            s.supplier_id,
            s.supplier_name,
            s.reliability_score
        ORDER BY s.reliability_score DESC
    """)

    with engine.connect() as connection:
        result = connection.execute(query)

        supplier_data = [
            dict(row._mapping) for row in result
        ]

    
    return supplier_data


# RAG chatbot input
class QuestionInput(BaseModel):
    question: str


# RAG chatbot endpoint
@app.post("/rag/ask")
def ask_rag(data: QuestionInput):
    from rag_chat import ask_question
    answer = ask_question(data.question)

    return {
        "question": data.question,
        "answer": answer
    }

@app.get("/forecast/demand")
def forecast_demand():

    predictions = predict_next_day_demand()

    return {
        "message": "Demand forecast generated successfully",
        "total_products": len(predictions),
        "forecasts": predictions
    }

@app.get("/inventory/recommendations")
def get_inventory_recommendations():

    # Get next-day demand predictions
    predictions = predict_next_day_demand()

    # Create a lookup for predicted demand by product
    demand_lookup = {
        item["product_name"]: item["predicted_demand"]
        for item in predictions
    }

    # Fetch current inventory from PostgreSQL
    query = text("""
        SELECT
            p.product_name,
            i.warehouse_location,
            i.available_quantity,
            i.reserved_quantity,
            (i.available_quantity - i.reserved_quantity) AS usable_stock,
            i.reorder_level
        FROM inventory i
        JOIN products p ON i.product_id = p.product_id
        ORDER BY p.product_name
    """)

    with engine.connect() as connection:
        result = connection.execute(query)
        inventory_data = [
            dict(row._mapping) for row in result
        ]

    recommendations = []

    for item in inventory_data:

        product = item["product_name"]

        predicted_demand = demand_lookup.get(product, 0)

        # Plan inventory for the next 7 days
        target_stock = predicted_demand * 7

        usable_stock = item["usable_stock"]

        recommended_quantity = max(
            0,
            target_stock - usable_stock
        )

        recommendations.append({
            **item,
            "predicted_daily_demand": predicted_demand,
            "target_stock_7_days": target_stock,
            "recommended_reorder_quantity": recommended_quantity,
            "inventory_status": (
                "Reorder Required"
                if recommended_quantity > 0
                else "Sufficient Stock"
            )
        })

    return {
        "total_products": len(recommendations),
        "planning_horizon_days": 7,
        "recommendations": recommendations
    }
