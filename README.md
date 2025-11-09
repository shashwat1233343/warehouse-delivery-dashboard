# Project: The Warehouse-Delay Risk Analyzer

This project analyzes the impact of warehouse inventory levels on delivery performance. It uses a Random Forest machine learning model to identify the true drivers of delays and presents these findings in an interactive 4-page Streamlit dashboard.

## 🚀 Key Insights

The core of this project was to test the hypothesis: "Does low inventory stock cause delivery delays?" Our analysis proved this hypothesis wrong and uncovered more significant issues.

1.  **Finding 1: The "Ghost Inventory" Problem**
    The single biggest predictor of a delivery delay is a data mismatch. Orders that originated from a location/product combination with **no matching warehouse inventory data** (which we call "Ghost Inventory") had a massive **57.1% delay rate**.

2.  **Finding 2: "Low Stock" Is Not the Culprit**
    For orders where we *did* have inventory data, items below their reorder level ("Low Stock") were **not** more likely to be delayed. This suggests the company is effective at compensating for known low stock, but fails completely when data is missing.

3.  **Finding 3: What *Actually* Predicts Delays?**
    The machine learning model identified the **true drivers of delays**. The most important features are:
    * `Reorder_Level` (the number itself, not just the flag)
    * `Current_Stock_Units`
    * `Total_Cost` (higher cost orders are managed differently)
    * `Carrier` (some carriers are consistently worse)

## 📊 Dashboard Features

The `app.py` file launches an interactive dashboard with four distinct pages:

### 1. KPI Dashboard
An at-a-glance view of overall performance, featuring four key charts:
* Delay Rate by Carrier
* Delay Rate by Origin
* Average Customer Rating by Delivery Status
* Delivery Cost vs. Delivery Time

### 2. Inventory-Delay Analysis
A deep dive into the project's core findings. This page:
* Shows a data table of all "Ghost Inventory" orders.
* Presents the bar chart comparing "Low Stock" vs. "Normal Stock" delay rates, proving our initial hypothesis wrong.

### 3. Delay Driver Analysis
Displays the "Top 10 Feature Importances" from the Random Forest model. This page explains *what* the business should *actually* focus on to reduce delays (e.g., total cost, specific carriers, and stock levels).

### 4. Risk Simulator
An interactive "What-If" tool for managers. A user can input the features for a new order (stock levels, carrier, cost, etc.) and get a real-time "Delay Risk Score" from the trained model.

## ⚙️ How to Run This Project

Follow these steps to set up and run the dashboard on your local machine.

### Prerequisites
* Python (3.8 or newer)
* All 7 original CSV files (`orders.csv`, `cost_breakdown.csv`, etc.)

### Step 1: Set Up the Environment
1.  Clone this repository or download and unzip the files into a single project folder.
2.  Place all 7 CSV files into the *same folder* as the Python scripts.
3.  Open a terminal (PowerShell, Command Prompt, or Terminal) and navigate to the project folder.
4.  Create and activate a virtual environment (recommended):
    ```bash
    # Create the environment
    python -m venv venv
    
    # Activate on Windows (PowerShell)
    .\venv\Scripts\activate
    
    # Activate on Mac/Linux
    source venv/bin/activate
    ```

### Step 2: Install Libraries
Install all required libraries using the `requirements.txt` file:
```bash
pip install -r requirements.txt