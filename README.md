# SupplyChain Intelligence Platform

An AI-powered supply chain analytics platform that combines machine learning, predictive analytics, inventory management and Retrieval-Augmented Generation (RAG) to support smarter supply chain decisions.

## Overview

The SupplyChain Intelligence Platform helps businesses monitor shipments, predict delivery delays, forecast product demand, identify inventory shortages and retrieve information from supplier contracts using an AI-powered assistant.

## Key Features

### 1. Shipment Delay Prediction
- Predicts whether a shipment is likely to be delayed.
- Uses an XGBoost classification model.
- Considers supplier reliability, distance, shipping mode, quantity, shipping cost, weather and season.

### 2. Demand Forecasting
- Forecasts product demand using historical demand data.
- Uses an XGBoost regression model.
- Includes time-based features, lag features and rolling averages.

### 3. Inventory Management
- Displays inventory availability and reserved stock.
- Identifies low-stock products.
- Calculates usable stock and reorder quantities.
- Generates inventory recommendations using demand forecasts.

### 4. Supplier Performance Analysis
- Displays supplier reliability scores.
- Tracks shipment performance and delayed shipments.

### 5. AI-Powered Contract Assistant
- Extracts information from supplier contract documents.
- Splits documents into text chunks.
- Generates embeddings and stores them in FAISS.
- Retrieves relevant contract information using semantic search.
- Uses a Groq-hosted LLM to answer questions using retrieved context.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python, JavaScript, SQL |
| Machine Learning | XGBoost, Scikit-learn |
| Data Processing | Pandas, NumPy |
| Generative AI | Groq API, RAG |
| Vector Database | FAISS |
| Embeddings | Sentence Transformers |
| Backend | FastAPI |
| Frontend | React, Vite |
| Database | PostgreSQL |
| Visualization | Matplotlib, Seaborn |
| Version Control | Git, GitHub |

## Project Architecture

```text
SupplyChainIntelligence/
│
├── backend/
│   └── main.py
│
├── frontend-react/
│   └── src/
│
├── ml/
│   ├── data/
│   ├── models/
│   ├── notebooks/
│   └── src/
│
├── rag/
│   ├── documents/
│   ├── src/
│   └── vector_store/
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Machine Learning Models

**Shipment Delay Prediction**
- Algorithm: XGBoost Classifier
- Task: Binary classification
- Output: Delay prediction and delay probability.

**Demand Forecasting**
- Algorithm: XGBoost Regressor
- Task: Regression
- Output: Predicted product demand.

Note: The initial training datasets are synthetically generated for development and experimentation. Model performance should not be interpreted as validated real-world performance.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/KOMMIREDDYBHAVYASREE/SupplyChain-Intelligence-Platform.git
cd SupplyChain-Intelligence-Platform
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Configure your PostgreSQL connection and Groq API key:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=supply_chain_db
DB_USER=postgres
DB_PASSWORD=your_database_password
GROQ_API_KEY=your_groq_api_key
```

Never commit your `.env` file or expose your API keys.

### 5. Start the backend

```bash
uvicorn backend.main:app --reload
```

Backend:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### 6. Start the React frontend

Open another terminal:

```bash
cd frontend-react
npm install
npm run dev
```

Frontend:

http://localhost:5173

## Future Improvements

- Integration with real-time shipment tracking data.
- Improved demand forecasting with real-world datasets.
- Automated inventory replenishment.
- More comprehensive supplier risk analysis.
- Cloud deployment and Docker containerization.
- Authentication and role-based access control.

## Author

Developed as an AI/ML and full-stack software engineering project.