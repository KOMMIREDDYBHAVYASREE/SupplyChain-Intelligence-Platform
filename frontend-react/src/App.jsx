
import { useState, useEffect } from 'react';
import './App.css';
const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
function App() {

  // Shipment prediction state
  const [shipment, setShipment] = useState({
    supplier_reliability: 85,
    distance_km: 1200,
    shipping_mode: 'Road',
    quantity: 100,
    shipping_cost: 5000,
    weather_condition: 'Rainy',
    season: 'Peak'
  });

  const [result, setResult] = useState(null);

  // Inventory states
  const [inventory, setInventory] = useState([]);
  const [lowStock, setLowStock] = useState([]);
  const [shortageRisk, setShortageRisk] = useState([]);
  const [demandForecast, setDemandForecast] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [activeSection, setActiveSection] = useState('Dashboard');
  // Dashboard statistics
  const [stats, setStats] = useState({
    total_shipments: 0,
    delayed_shipments: 0,
    total_suppliers: 0,
    total_inventory: 0
  });

  // Supplier state
  const [suppliers, setSuppliers] = useState([]);

  // RAG chatbot states
  const [ragQuestion, setRagQuestion] = useState('');
  const [ragAnswer, setRagAnswer] = useState('');
  const [ragLoading, setRagLoading] = useState(false);


  // --------------------------------
  // Fetch dashboard data
  // --------------------------------

  useEffect(() => {

    const fetchDashboardData = async () => {

      try {

        // Fetch inventory
        const response = await fetch(
          'http://127.0.0.1:8000/inventory'
        );
        if (!response.ok) throw new Error('Inventory fetch failed');
        const data = await response.json();
        setInventory(data);


        // Fetch low stock
        const lowResponse = await fetch(
          '${API_URL}/inventory/low-stock'
        );
        if (!lowResponse.ok) throw new Error('Low stock fetch failed');
        const lowData = await lowResponse.json();
        setLowStock(lowData.items);


        // Fetch inventory shortage risk
        const riskResponse = await fetch(
          'http://127.0.0.1:8000/inventory/shortage-risk'
        );
        if (!riskResponse.ok) throw new Error('Shortage risk fetch failed');
        const riskData = await riskResponse.json();
        setShortageRisk(riskData.items);


        // Fetch dashboard statistics
        const statsResponse = await fetch(
          'http://127.0.0.1:8000/dashboard/stats'
        );
        if (!statsResponse.ok) throw new Error('Stats fetch failed');
        const statsData = await statsResponse.json();
        setStats(statsData);


        // Fetch supplier performance
        const supplierResponse = await fetch(
          'http://127.0.0.1:8000/suppliers/performance'
        );
        if (!supplierResponse.ok) throw new Error('Supplier fetch failed');
        const supplierData = await supplierResponse.json();
        setSuppliers(supplierData);
        const forecastResponse = await fetch(
  'http://127.0.0.1:8000/forecast/demand'
);

if (!forecastResponse.ok) {
  throw new Error('Demand forecast fetch failed');
}

const forecastData = await forecastResponse.json();

setDemandForecast(forecastData.forecasts);
const recommendationResponse = await fetch(
  'http://127.0.0.1:8000/inventory/recommendations'
);

if (!recommendationResponse.ok) {
  throw new Error('Inventory recommendations fetch failed');
}

const recommendationData = await recommendationResponse.json();

setRecommendations(recommendationData.recommendations);

      } catch (error) {
        console.error('Dashboard fetching error:', error);
      }
    };

    fetchDashboardData();

  }, []);


  // --------------------------------
  // Shipment form handling
  // --------------------------------

  function handleChange(event) {

    const { name, value } = event.target;

    setShipment({
      ...shipment,
      [name]: value
    });
  }


  // --------------------------------
  // Shipment prediction
  // --------------------------------

  const handleSubmit = async (event) => {

    event.preventDefault();

    try {

      const response = await fetch(
        'http://127.0.0.1:8000/predict',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(shipment)
        }
      );

      if (!response.ok) {
        throw new Error('Prediction failed');
      }

      const data = await response.json();
      setResult(data);

    } catch (error) {

      console.error('Error:', error);
      alert('Could not connect to the prediction API.');

    }
  };


  // --------------------------------
  // RAG chatbot handling
  // --------------------------------

  const handleRagSubmit = async (event) => {

    event.preventDefault();

    if (!ragQuestion.trim()) {
      return;
    }

    setRagLoading(true);
    setRagAnswer('');

    try {

      const response = await fetch(
        'http://127.0.0.1:8000/rag/ask',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            question: ragQuestion
          })
        }
      );

      if (!response.ok) {
        throw new Error('Failed to get AI response');
      }

      const data = await response.json();
      setRagAnswer(data.answer);

    } catch (error) {

      console.error(error);
      setRagAnswer('Something went wrong. Please try again.');

    } finally {

      setRagLoading(false);

    }
  };


  // --------------------------------
  // Dashboard UI
  // --------------------------------

  return (

    <div className="app">

      {/* Sidebar */}

      <aside className="sidebar">
  <h2>SupplyChain AI</h2>

  <nav>
    {[
      'Dashboard',
      'Shipment Prediction',
      'Inventory',
      'Suppliers',
      'Reports'
    ].map((section) => (
      <p
        key={section}
        className={activeSection === section ? 'active' : ''}
        onClick={() => {
          setActiveSection(section);

          const sectionIds = {
            Dashboard: 'dashboard',
            'Shipment Prediction': 'shipment-prediction',
            Inventory: 'inventory',
            Suppliers: 'suppliers',
            Reports: 'reports'
          };

          document.getElementById(sectionIds[section])
            ?.scrollIntoView({ behavior: 'smooth' });
        }}
      >
        {section}
      </p>
    ))}
  </nav>
</aside>


      <main className="main-content">

        {/* Header */}

        <header className="header" id="dashboard">

          <h1>Supply Chain Dashboard</h1>

          <p>
            Monitor and predict supply chain disruptions
          </p>

        </header>


        {/* Dashboard Statistics */}

        <section className="stats">

          <div className="card">
            <h3>Total Shipments</h3>
            <h2>{stats.total_shipments}</h2>
          </div>

          <div className="card">
            <h3>Delayed Shipments</h3>
            <h2>{stats.delayed_shipments}</h2>
          </div>

          <div className="card">
            <h3>Suppliers</h3>
            <h2>{stats.total_suppliers}</h2>
          </div>

          <div className="card">
            <h3>Inventory Items</h3>
            <h2>{stats.total_inventory}</h2>
          </div>

        </section>


        {/* Shipment Prediction */}

        <section className="prediction-section" id="shipment-prediction">

          <h2>Shipment Delay Prediction</h2>

          <p>
            Enter shipment details to predict delivery delays.
          </p>

          <form onSubmit={handleSubmit} className="prediction-form">

            <label>Supplier Reliability</label>

            <input
              type="number"
              name="supplier_reliability"
              value={shipment.supplier_reliability}
              onChange={handleChange}
              min="0"
              max="100"
              required
            />


            <label>Distance (km)</label>

            <input
              type="number"
              name="distance_km"
              value={shipment.distance_km}
              onChange={handleChange}
              min="1"
              required
            />


            <label>Shipping Mode</label>

            <select
              name="shipping_mode"
              value={shipment.shipping_mode}
              onChange={handleChange}
            >
              <option>Air</option>
              <option>Road</option>
              <option>Sea</option>
              <option>Rail</option>
            </select>


            <label>Quantity</label>

            <input
              type="number"
              name="quantity"
              value={shipment.quantity}
              onChange={handleChange}
              min="1"
              required
            />


            <label>Shipping Cost</label>

            <input
              type="number"
              name="shipping_cost"
              value={shipment.shipping_cost}
              onChange={handleChange}
              min="0"
              required
            />


            <label>Weather Condition</label>

            <select
              name="weather_condition"
              value={shipment.weather_condition}
              onChange={handleChange}
            >
              <option>Clear</option>
              <option>Rainy</option>
              <option>Stormy</option>
            </select>


            <label>Season</label>

            <select
              name="season"
              value={shipment.season}
              onChange={handleChange}
            >
              <option>Normal</option>
              <option>Peak</option>
            </select>


            <button type="submit">
              Predict Shipment Delay
            </button>

          </form>


          {result && (

            <div className="result-card">

              <h3>Prediction Result</h3>

              <h2>{result.status}</h2>

              <p>
                Delay Probability: {
                  (result.delay_probability * 100).toFixed(2)
                }%
              </p>

            </div>

          )}

        </section>


        {/* Inventory Overview */}

        <div className="inventory-section" id="inventory">

          <h2>Inventory Overview</h2>

          <div className="inventory-grid">

            {inventory.map((item) => (

              <div
                className="inventory-card"
                key={item.inventory_id}
              >

                <h3>{item.product_name}</h3>

                <p>Warehouse: {item.warehouse_location}</p>

                <p>Available: {item.available_quantity}</p>

                <p>Reorder Level: {item.reorder_level}</p>

              </div>

            ))}

          </div>


          {/* Low Stock Alerts */}

          <h2>Low Stock Alerts</h2>

          <div className="inventory-grid">

            {lowStock.map((item, index) => (

              <div
                className="inventory-card low-stock-card"
                key={index}
              >

                <h3>{item.product_name}</h3>

                <p>Available: {item.available_quantity}</p>

                <p>Reorder Level: {item.reorder_level}</p>

                <strong>Restocking Required!</strong>

              </div>

            ))}

          </div>


          {/* Inventory Shortage Risk */}

          <h2>Inventory Shortage Risk Analysis</h2>

          <div className="inventory-grid">

            {shortageRisk.map((item, index) => (

              <div
                className="inventory-card"
                key={index}
              >

                <h3>{item.product_name}</h3>

                <p>Warehouse: {item.warehouse_location}</p>

                <p>Available Stock: {item.available_quantity}</p>

                <p>Reserved Stock: {item.reserved_quantity}</p>

                <p>
                  Usable Stock: <strong>{item.usable_stock}</strong>
                </p>

                <p>Reorder Level: {item.reorder_level}</p>
                     <p>
  Target Stock: {item.target_stock}
</p>

<p>
  Recommended Reorder Quantity: {
    item.recommended_reorder_quantity
  }
</p>
                <strong>
                  {item.inventory_status}
                </strong>

              </div>

            ))}

          </div>

        </div>

        <section className="inventory-section">
  <h2>Demand Forecasting</h2>

  <div className="inventory-grid">
    {demandForecast.map((item, index) => (
      <div className="inventory-card" key={index}>
        <h3>{item.product_name}</h3>

        <p>
          Forecast Date: {item.forecast_date}
        </p>

        <p>
          Predicted Demand: {item.predicted_demand} units
        </p>
      </div>
    ))}
  </div>
</section>
<section className="inventory-section">
  <h2>AI-Powered Inventory Recommendations</h2>

  <div className="inventory-grid">
    {recommendations.map((item, index) => (
      <div className="inventory-card" key={index}>
        <h3>{item.product_name}</h3>

        <p>Warehouse: {item.warehouse_location}</p>

        <p>Available Stock: {item.available_quantity}</p>

        <p>Reserved Stock: {item.reserved_quantity}</p>

        <p>Usable Stock: {item.usable_stock}</p>

        <p>
          Predicted Daily Demand: {
            item.predicted_daily_demand
          } units
        </p>

        <p>
          7-Day Target Stock: {
            item.target_stock_7_days
          } units
        </p>

        <p>
          Recommended Reorder: {
            item.recommended_reorder_quantity
          } units
        </p>

        <strong>{item.inventory_status}</strong>
      </div>
    ))}
  </div>
</section>
        {/* Supplier Performance */}

        <div className="supplier-section" id="suppliers">

          <h2>Supplier Performance</h2>

          <div className="supplier-grid">

            {suppliers.map((supplier) => (

              <div
                className="supplier-card"
                key={supplier.supplier_id}
              >

                <h3>{supplier.supplier_name}</h3>

                <p>
                  Reliability Score: {supplier.reliability_score}%
                </p>

                <p>
                  Total Shipments: {supplier.total_shipments}
                </p>

                <p>
                  Delayed Shipments: {supplier.delayed_shipments}
                </p>

                <p>
                  On-time Shipments: {
                    supplier.total_shipments -
                    supplier.delayed_shipments
                  }
                </p>

              </div>

            ))}

          </div>

        </div>


        {/* RAG Contract Assistant */}

        <div className="rag-section">

          <h2>AI Contract Assistant</h2>

          <p>
            Ask questions about your supplier contracts
            and get AI-powered answers.
          </p>

          <form onSubmit={handleRagSubmit}>

            <input
              type="text"
              placeholder="Ask about delivery penalties, payment terms..."
              value={ragQuestion}
              onChange={(e) => setRagQuestion(e.target.value)}
            />

            <button type="submit" disabled={ragLoading}>
              {ragLoading ? 'Thinking...' : 'Ask AI'}
            </button>

          </form>


          {ragAnswer && (

            <div className="rag-answer">

              <h3>AI Answer</h3>

              <p>{ragAnswer}</p>

            </div>

          )}

        </div>
<section className="reports-section" id="reports">
  <h2>Reports & Analytics</h2>
  <p className="reports-subtitle">
    Overview of supply chain performance and inventory insights.
  </p>

  {/* Demand Forecast Chart */}
  <div className="report-card">
    <h3>Predicted Demand by Product</h3>

    {demandForecast.map((item, index) => {
      const maxDemand = Math.max(
        ...demandForecast.map(x => x.predicted_demand),
        1
      );

      return (
        <div className="chart-row" key={index}>
          <span>{item.product_name}</span>

          <div className="chart-track">
            <div
              className="chart-bar"
              style={{
                width: `${(item.predicted_demand / maxDemand) * 100}%`
              }}
            />
          </div>

          <strong>{item.predicted_demand}</strong>
        </div>
      );
    })}
  </div>

  {/* Supplier Reliability Chart */}
  <div className="report-card">
    <h3>Supplier Reliability</h3>

    {suppliers.map((item) => (
      <div className="chart-row" key={item.supplier_id}>
        <span>{item.supplier_name}</span>

        <div className="chart-track">
          <div
            className="chart-bar supplier-bar"
            style={{
              width: `${item.reliability_score}%`
            }}
          />
        </div>

        <strong>{item.reliability_score}%</strong>
      </div>
    ))}
  </div>

  {/* Inventory Reorder Summary */}
  <div className="report-card">
    <h3>Inventory Reorder Summary</h3>

    <div className="report-summary">
      <div>
        <span>Total Products</span>
        <strong>{recommendations.length}</strong>
      </div>

      <div>
        <span>Products Requiring Reorder</span>
        <strong>
          {recommendations.filter(
            item => item.recommended_reorder_quantity > 0
          ).length}
        </strong>
      </div>

      <div>
        <span>Sufficient Stock</span>
        <strong>
          {recommendations.filter(
            item => item.recommended_reorder_quantity === 0
          ).length}
        </strong>
      </div>
    </div>
  </div>
</section>


      </main>

    </div>

  );
}

export default App;
