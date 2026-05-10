# Beer Game Simulator with Two-Point Randomization Strategy

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![Streamlit](https://img.shields.io/badge/streamlit-1.28%2B-red.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

A comprehensive simulation platform for the classic **Beer Distribution Game**, featuring a novel **Two-Point Randomization Strategy** for inventory management under demand uncertainty. 

---

## 📋 Table of Contents

- [Introduction](#introduction)
- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Two-Point Randomization Strategy](#two-point-randomization-strategy)
- [Bullwhip Effect Analysis](#bullwhip-effect-analysis)
- [Citation](#citation)
- [References](#references)
- [License](#license)

---

## 🔬 Introduction

The Beer Distribution Game (Beer Game) is a classic supply chain simulation game that demonstrates the **bullwhip effect** - the phenomenon where small fluctuations in consumer demand can cause progressively larger fluctuations in orders as one moves up the supply chain.

This simulator implements a **Two-Point Randomization Strategy** that provides a robust approach to inventory management under demand uncertainty. The strategy leverages two order quantities (q1, q2) and dynamically selects between them based on cost-optimal probability calculations.

---

## ✨ Features

### Core Functionality
- **Multi-Role Supply Chain Simulation**: Retailer → Wholesaler → Distributor → Manufacturer
- **Two-Point Randomization Strategy**: Dynamic order decision based on cost optimization
- **Bullwhip Effect Metrics**: Comprehensive variance analysis across the supply chain
- **Multi-Simulation Support**: Run multiple simulations with statistical aggregation

### Demand Distributions
- Uniform Distribution U(low, high)
- Normal Distribution N(μ, σ)
- Poisson Distribution Poi(λ)
- Exponential Distribution Exp(λ)

### Cost Parameters
- Inventory holding cost (c_o)
- Shortage penalty cost (c_u)

### Lead Time Configuration
- Shipment lead time (for goods delivery)
- Information lead time (for demand information transmission)
- Support for unified or role-specific lead times

### Visualization
- Interactive Streamlit web interface
- Real-time charts for orders, inventory, and costs
- Confidence interval visualization for multi-simulation results

---

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Install Dependencies
```bash
pip install -r requirements.txt
```

**Required Packages:**
- `streamlit>=1.28.0` - Web application framework
- `matplotlib>=3.7.0` - Plotting library
- `pandas>=2.0.0` - Data analysis
- `numpy>=1.24.0` - Numerical computations
- `plotly>=5.15.0` - Interactive visualization
- `scipy>=1.10.0` - Scientific computing

---

## 🚀 Quick Start

### Running the Web Application
```bash
streamlit run beergame_app.py
```

### Running the Simulator Directly
```python
from beergame_simulator import BeerGameSimulator

# Initialize simulator
simulator = BeerGameSimulator(
    total_weeks=200,
    c_o=0.5,      # Inventory holding cost
    c_u=1.0,      # Shortage penalty cost
    q1=3.0,       # Lower order quantity
    q2=6.0,       # Upper order quantity
    demand_dist="uniform",
    demand_params={"low": 0.0, "high": 8.0}
)

# Set strategy
simulator.strategy = "lead_time_balance"

# Run simulation
summary = simulator.run_simulation()

# Access results
print("Total Costs:", summary["total_costs"])
print("Bullwhip Effect:\n", summary["bullwhip_df"])
```

---

## 📖 Usage

### Simulation Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `total_weeks` | Number of simulation weeks | 200 |
| `c_o` | Inventory holding cost per unit | 0.5 |
| `c_u` | Shortage penalty cost per unit | 1.0 |
| `q1` | Lower order quantity | 3.0 |
| `q2` | Upper order quantity | 6.0 |
| `demand_dist` | Demand distribution type | "uniform" |
| `demand_params` | Distribution parameters | {"low": 0, "high": 8} |
| `verbose` | Enable verbose output | True |

### Web Interface Guide

1. **Set Simulation Parameters** in the sidebar:
   - Simulation duration (weeks)
   - Lead time settings (unified or role-specific)
   - Cost parameters (c_o, c_u, c_order)
   - Strategy parameters (q1, q2 for each role)
   - Demand distribution and parameters
   - Initial inventory and in-transit settings
   - Number of simulations for statistical analysis

2. **Click "Run Simulation"** to execute

3. **View Results**:
   - Average cost per role with confidence intervals
   - Total average cost metrics
   - Order statistics for each role
   - Bullwhip effect ratios
   - Interactive charts for order decisions, periodic costs, and cumulative costs

---

## 📁 Project Structure

```
.
├── beergame_simulator.py    # Core simulation logic
├── beergame_app.py          # Streamlit web application
├── requirements.txt         # Project dependencies
└── README.md                # This file
```

### beergame_simulator.py

**Key Classes:**
- `BeerGameRole`: Represents a supply chain participant (Retailer, Wholesaler, Distributor, Manufacturer)
- `BeerGameSimulator`: Main simulation controller

**Key Functions:**
- `calculate_optimal_alpha_cost_form()`: Computes optimal probability for two-point selection
- `run_week()`: Executes one week of simulation
- `run_simulation()`: Runs complete simulation and returns summary
- `calculate_bullwhip_effect()`: Computes bullwhip effect metrics

### beergame_app.py

Streamlit web application featuring:
- Interactive parameter configuration panel
- Multi-simulation execution with progress tracking
- Real-time statistical analysis with confidence intervals
- Plotly-based interactive visualizations

---

## 🎯 Two-Point Randomization Strategy

The Two-Point Randomization Strategy is a novel inventory management approach that:

1. **Defines two order quantities**: q1 (lower) and q2 (upper)
2. **Calculates optimal probability α***: Based on cost parameters, lead time, and demand statistics
3. **Dynamically selects order quantity**

The optimal probability is derived by solving a cost minimization problem that considers:
- Inventory holding costs
- Shortage penalty costs  
- Demand uncertainty (mean μ and variance σ²)
- Lead time (H)

---

## 📊 Bullwhip Effect Analysis

The simulator calculates the bullwhip effect ratio for each role:

```
Bullwhip Ratio = Order Variance / Demand Variance
```

A ratio > 1 indicates the bullwhip effect is present, with larger values indicating more severe amplification.

