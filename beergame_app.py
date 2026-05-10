import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from beergame_simulator import BeerGameSimulator

np.random.seed(5)

# Page setup
st.set_page_config(page_title="The Beer Game", layout="wide")

plt.rcParams['font.family'] = ['SimHei', 'WenQuanYi Micro Hei', 'Heiti TC', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

st.title("Bullwhip Effect? Random Strategy Simulation Platform")

with st.sidebar:
    st.header("Simulation Parameter Settings")
    total_weeks = st.number_input("Simulation Weeks", min_value=1, value=200, step=1)
    st.subheader("Lead Time Settings for Each Role")
    use_unified_lead_time = st.checkbox(
        "Use Unified Lead Times",
        value=False,
        help="When checked, all roles use the same lead time values; when unchecked, each role can have different lead times."
    )
    
    if use_unified_lead_time:
        ship_lead_time = st.number_input("Unified Shipment Lead Time (Weeks)", min_value=0, max_value=20, value=2, step=1)
        prod_lead_time = st.number_input("Unified Production Lead Time (Weeks)", min_value=0, max_value=20, value=2, step=1)
        info_lead_time = st.number_input("Unified Information Lead Time (Weeks)", min_value=0, max_value=20, value=1, step=1)
        
        retailer_ship_lead_time = wholesaler_ship_lead_time = distributor_ship_lead_time = ship_lead_time
        manufacturer_ship_lead_time = prod_lead_time
        
        retailer_info_lead_time = wholesaler_info_lead_time = distributor_info_lead_time = manufacturer_info_lead_time = info_lead_time
        
        retailer_lead_time = wholesaler_lead_time = distributor_lead_time = ship_lead_time
        manufacturer_lead_time = prod_lead_time
    else:
        st.markdown("### Shipment Lead Times (for goods delivery):")
        retailer_ship_lead_time = st.number_input("Retailer Shipment Lead Time (Weeks)", min_value=0, max_value=20, value=2, step=1, key="retailer_ship_lead_time")
        wholesaler_ship_lead_time = st.number_input("Wholesaler Shipment Lead Time (Weeks)", min_value=0, max_value=20, value=2, step=1, key="wholesaler_ship_lead_time")
        distributor_ship_lead_time = st.number_input("Distributor Shipment Lead Time (Weeks)", min_value=0, max_value=20, value=2, step=1, key="distributor_ship_lead_time")
        manufacturer_ship_lead_time = st.number_input("Manufacturer Production Lead Time (Weeks)", min_value=0, max_value=20, value=1, step=1, key="manufacturer_ship_lead_time")
        
        st.markdown("### Information Lead Times (for demand information transmission):")
        retailer_info_lead_time = st.number_input("Retailer Information Lead Time (Weeks)", min_value=0, max_value=20, value=2, step=1, key="retailer_info_lead_time")
        wholesaler_info_lead_time = st.number_input("Wholesaler Information Lead Time (Weeks)", min_value=0, max_value=20, value=2, step=1, key="wholesaler_info_lead_time")
        distributor_info_lead_time = st.number_input("Distributor Information Lead Time (Weeks)", min_value=0, max_value=20, value=2, step=1, key="distributor_info_lead_time")
        manufacturer_info_lead_time = st.number_input("Manufacturer Information Lead Time (Weeks)", min_value=0, max_value=20, value=2, step=1, key="manufacturer_info_lead_time")
        
        retailer_lead_time = retailer_ship_lead_time
        wholesaler_lead_time = wholesaler_ship_lead_time
        distributor_lead_time = distributor_ship_lead_time
        manufacturer_lead_time = manufacturer_ship_lead_time
        
        ship_lead_time = retailer_ship_lead_time
        prod_lead_time = manufacturer_ship_lead_time

    st.subheader("Cost Parameters")
    use_per_role_cost = st.checkbox(
        "Set Cost Parameters Separately for Each Participant",
        value=False,
        help="When checked, set c_o/c_u/c_order separately for retailer, wholesaler, distributor, and manufacturer; when unchecked, use unified parameters."
    )
    if not use_per_role_cost:
        c_o = st.number_input("Inventory Cost c_o (Unified)", min_value=0.0, value=0.5, step=0.01, format="%.4f")
        c_u = st.number_input("Shortage Penalty Cost c_u (Unified)", min_value=0.0, value=1.0, step=0.1, format="%.4f")
        c_order = 0
        r_c_o, w_c_o, d_c_o, m_c_o = c_o, c_o, c_o, c_o
        r_c_u, w_c_u, d_c_u, m_c_u = c_u, c_u, c_u, c_u
        r_c_order, w_c_order, d_c_order, m_c_order = c_order, c_order, c_order, c_order
    else:
        st.markdown("Each Participant's Cost Parameters:")
        col_r1, col_r2, col_r3 = st.columns(3)
        with col_r1:
            r_c_o = st.number_input("Retailer c_o", min_value=0.0, value=0.5, step=0.01, format="%.4f")
        with col_r2:
            r_c_u = st.number_input("Retailer c_u", min_value=0.0, value=1.0, step=0.1, format="%.4f")
        with col_r3:
            r_c_order = st.number_input("Retailer c_order", min_value=0.0, value=0, step=0.01, format="%.4f")

        col_w1, col_w2, col_w3 = st.columns(3)
        with col_w1:
            w_c_o = st.number_input("Wholesaler c_o", min_value=0.0, value=0.5, step=0.01, format="%.4f")
        with col_w2:
            w_c_u = st.number_input("Wholesaler c_u", min_value=0.0, value=1.0, step=0.1, format="%.4f")
        with col_w3:
            w_c_order = st.number_input("Wholesaler c_order", min_value=0.0, value=0, step=0.01, format="%.4f")

        col_d1, col_d2, col_d3 = st.columns(3)
        with col_d1:
            d_c_o = st.number_input("Distributor c_o", min_value=0.0, value=0.5, step=0.01, format="%.4f")
        with col_d2:
            d_c_u = st.number_input("Distributor c_u", min_value=0.0, value=1.0, step=0.1, format="%.4f")
        with col_d3:
            d_c_order = st.number_input("Distributor c_order", min_value=0.0, value=0, step=0.01, format="%.4f")

        col_m1, col_m2, col_m3 = st.columns(3)
        with col_m1:
            m_c_o = st.number_input("Manufacturer c_o", min_value=0.0, value=0.5, step=0.01, format="%.4f")
        with col_m2:
            m_c_u = st.number_input("Manufacturer c_u", min_value=0.0, value=1.0, step=0.1, format="%.4f")
        with col_m3:
            m_c_order = st.number_input("Manufacturer c_order", min_value=0.0, value=0, step=0.01, format="%.4f")

    st.subheader("Strategy Parameters")
    strategy_options = [
                                "Two-Point Randomization Strategy"
                                ]
    strategy = st.radio("Strategy Selection", 
                       options=strategy_options,
                       index=0)
    
    st.subheader("Two-Point Randomization Strategy Parameters")
    use_per_role_q = st.checkbox(
        "Set q1/q2 Separately for Each Participant",
        value=True,
        help="When checked, set q1/q2 separately for retailer, wholesaler, distributor, and manufacturer; when unchecked, use unified parameters."
    )

    if not use_per_role_q:
        q1_default = st.number_input("Unified q1", min_value=0.0, value=3.0, step=1.0, format="%.0f", key="global_q1")
        q2_default = st.number_input("Unified q2", min_value=0.0, value=6.0, step=1.0, format="%.0f", key="global_q2")
        if q2_default <= q1_default:
            st.warning("Constraint: Unified parameters must satisfy q2 > q1 ≥ 0")
        r_q1, r_q2 = q1_default, q2_default
        w_q1, w_q2 = q1_default, q2_default
        d_q1, d_q2 = q1_default, q2_default
        m_q1, m_q2 = q1_default, q2_default
    else:
        st.markdown("Each Participant's q1/q2 Settings:")
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            r_q1 = st.number_input("Retailer q1", min_value=0.0, value=3.0, step=1.0, format="%.0f", key="retailer_q1")
        with col_r2:
            r_q2 = st.number_input("Retailer q2", min_value=0.0, value=6.0, step=1.0, format="%.0f", key="retailer_q2")
        if r_q2 <= r_q1:
            st.warning("Retailer: Constraint must satisfy q2 > q1 ≥ 0")

        col_w1, col_w2 = st.columns(2)
        with col_w1:
            w_q1 = st.number_input("Wholesaler q1", min_value=0.0, value=3.0, step=1.0, format="%.0f", key="wholesaler_q1")
        with col_w2:
            w_q2 = st.number_input("Wholesaler q2", min_value=0.0, value=6.0, step=1.0, format="%.0f", key="wholesaler_q2")
        if w_q2 <= w_q1:
            st.warning("Wholesaler: Constraint must satisfy q2 > q1 ≥ 0")

        col_d1, col_d2 = st.columns(2)
        with col_d1:
            d_q1 = st.number_input("Distributor q1", min_value=0.0, value=3.0, step=1.0, format="%.0f", key="distributor_q1")
        with col_d2:
            d_q2 = st.number_input("Distributor q2", min_value=0.0, value=6.0, step=1.0, format="%.0f", key="distributor_q2")
        if d_q2 <= d_q1:
            st.warning("Distributor: Constraint must satisfy q2 > q1 ≥ 0")

        col_m1, col_m2 = st.columns(2)
        with col_m1:
            m_q1 = st.number_input("Manufacturer q1", min_value=0.0, value=3.0, step=1.0, format="%.0f", key="manufacturer_q1")
        with col_m2:
            m_q2 = st.number_input("Manufacturer q2", min_value=0.0, value=6.0, step=1.0, format="%.0f", key="manufacturer_q2")
        if m_q2 <= m_q1:
            st.warning("Manufacturer: Constraint must satisfy q2 > q1 ≥ 0")

        q1_default, q2_default = r_q1, r_q2

    
    st.subheader("Demand Distribution and Parameters")
    dist_label_to_key = {
        "Uniform Distribution U(low, high)": "uniform",
        "Normal Distribution N(μ, σ)": "normal",
        "Exponential Distribution Exp(λ)": "exponential",
        "Poisson Distribution Poi(λ)": "poisson",
    }
    chosen_label = st.selectbox("Distribution Type", list(dist_label_to_key.keys()), index=0)
    demand_dist = dist_label_to_key[chosen_label]

    demand_params = {}
    if demand_dist == "uniform":
        low = st.number_input("low", value=0.0, step=0.5)
        high = st.number_input("high", value=8.0, step=0.5)
        if high <= low:
            st.warning("Parameter constraint: high must be greater than low")
        demand_params = {"low": low, "high": high}
    elif demand_dist == "normal":
        mu = st.number_input("μ (Mean)", value=4.0, step=0.5)
        sigma = st.number_input("σ (Standard Deviation)", value=2.0, step=0.1)
        demand_params = {"mu": mu, "sigma": max(sigma, 1e-6)}
    elif demand_dist == "poisson":
        lam = st.number_input("λ (Intensity)", value=4.0, step=0.5)
        demand_params = {"lam": max(lam, 1e-6)}
    elif demand_dist == "exponential":
        lam = st.number_input("λ (Intensity)", value=0.25, step=0.1)
        demand_params = {"lam": max(lam, 1e-6)}
    
    st.subheader("Initial State Settings")
    initial_inventory = st.number_input("Initial Inventory", min_value=-1000, value=12, step=1)
    initial_in_transit = st.number_input("Initial In-Transit Inventory", min_value=0, value=0, step=1)

    st.subheader("Multiple Simulations Settings")
    num_simulations = st.slider("Number of Simulations to Run", min_value=1, max_value=50, value=10)
    set_random_seed = st.checkbox("Set Fixed Random Seed", value=True)
    random_seed = st.number_input("Random Seed", min_value=0, max_value=10000, value=5)
    
    confidence_level = 0.95

    use_per_role_bias = st.checkbox("Set Lead-Time Balance Bias Δ per participant", value=False)
    if not use_per_role_bias:
        lead_balance_bias_up = st.number_input("Unified Bias Δ1 for q1H (q1H+=Δ1)", min_value=0, max_value=100, value=3, step=1)
        lead_balance_bias_down = st.number_input("Unified Bias Δ2 for q2H (q2H-=Δ2)", min_value=0, max_value=100, value=3, step=1)
        r_bias_up = w_bias_up = d_bias_up = m_bias_up = int(lead_balance_bias_up)
        r_bias_down = w_bias_down = d_bias_down = m_bias_down = int(lead_balance_bias_down)
    else:
        col_br1, col_br2 = st.columns(2)
        with col_br1:
            r_bias_up = st.number_input("Retailer Bias Δ1 (q1H)", min_value=0, max_value=100, value=3, step=1)
            r_bias_down = st.number_input("Retailer Bias Δ2 (q2H)", min_value=0, max_value=100, value=3, step=1)
            d_bias_up = st.number_input("Distributor Bias Δ1 (q1H)", min_value=0, max_value=100, value=3, step=1)
            d_bias_down = st.number_input("Distributor Bias Δ2 (q2H)", min_value=0, max_value=100, value=3, step=1)
        with col_br2: 
            w_bias_up = st.number_input("Wholesaler Bias Δ1 (q1H)", min_value=0, max_value=100, value=3, step=1)
            w_bias_down = st.number_input("Wholesaler Bias Δ2 (q2H)", min_value=0, max_value=100, value=3, step=1)
            m_bias_up = st.number_input("Manufacturer Bias Δ1 (q1H)", min_value=0, max_value=100, value=3, step=1)
            m_bias_down = st.number_input("Manufacturer Bias Δ2 (q2H)", min_value=0, max_value=100, value=3, step=1)

    # st.subheader("Retail Options")
    # lost_sale = st.checkbox("Retailer Lost Sale", value=False)

run = st.button("Run Simulation")

if run:
    strategy_code = "lead_time_balance"
    
    invalid_roles = []
    role_params = [
        ("Retailer", r_q1, r_q2),
        ("Wholesaler", w_q1, w_q2),
        ("Distributor", d_q1, d_q2),
        ("Manufacturer", m_q1, m_q2),
    ]
    for role_name, q1v, q2v in role_params:
        if q1v < 0 or q2v <= q1v:
            invalid_roles.append(role_name)

    if len(invalid_roles) > 0:
        st.error(f"The following participants have invalid parameters (must satisfy q2 > q1 ≥ 0): {', '.join(invalid_roles)}. Please correct and run again.")
    else:
        all_simulators = []
        all_summaries = []
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for sim_idx in range(num_simulations):
            status_text.text(f"Running simulation {sim_idx + 1}/{num_simulations}...")
            
            pass
            
            simulator = BeerGameSimulator(
                total_weeks=total_weeks,
                c_o=r_c_o if use_per_role_cost else c_o,
                c_u=r_c_u if use_per_role_cost else c_u,
                
                retailer_c_order=r_c_order if use_per_role_cost else c_order,
                wholesaler_c_order=w_c_order if use_per_role_cost else c_order,
                distributor_c_order=d_c_order if use_per_role_cost else c_order,
                manufacturer_c_order=m_c_order if use_per_role_cost else c_order,
                
                retailer_ship_lead_time=retailer_ship_lead_time,
                wholesaler_ship_lead_time=wholesaler_ship_lead_time,
                distributor_ship_lead_time=distributor_ship_lead_time,
                manufacturer_ship_lead_time=manufacturer_ship_lead_time,
                
                retailer_info_lead_time=retailer_info_lead_time,
                wholesaler_info_lead_time=wholesaler_info_lead_time,
                distributor_info_lead_time=distributor_info_lead_time,
                manufacturer_info_lead_time=manufacturer_info_lead_time,
                
                q1=q1_default,
                q2=q2_default,
                retailer_capacity=float("inf"),
                wholesaler_capacity=float("inf"),
                distributor_capacity=float("inf"),
                manufacturer_capacity=float("inf"),
                demand_dist=demand_dist,
                demand_params=demand_params,
                verbose=False if num_simulations > 1 else True
            )
            
            simulator.strategy = strategy_code

            if not use_per_role_bias:
                simulator.lead_balance_bias_up = int(lead_balance_bias_up)
                simulator.lead_balance_bias_down = int(lead_balance_bias_down)
            simulator.retailer_lead_balance_bias_up = int(r_bias_up)
            simulator.retailer_lead_balance_bias_down = int(r_bias_down)
            simulator.wholesaler_lead_balance_bias_up = int(w_bias_up)
            simulator.wholesaler_lead_balance_bias_down = int(w_bias_down)
            simulator.distributor_lead_balance_bias_up = int(d_bias_up)
            simulator.distributor_lead_balance_bias_down = int(d_bias_down)
            simulator.manufacturer_lead_balance_bias_up = int(m_bias_up)
            simulator.manufacturer_lead_balance_bias_down = int(m_bias_down)
            # simulator.lost_sale = bool(lost_sale)

            simulator.retailer.c_o, simulator.retailer.c_u = float(r_c_o), float(r_c_u)
            simulator.wholesaler.c_o, simulator.wholesaler.c_u = float(w_c_o), float(w_c_u)
            simulator.distributor.c_o, simulator.distributor.c_u = float(d_c_o), float(d_c_u)
            simulator.manufacturer.c_o, simulator.manufacturer.c_u = float(m_c_o), float(m_c_u)
            
            simulator.retailer.current_stock = initial_inventory
            simulator.wholesaler.current_stock = initial_inventory
            simulator.distributor.current_stock = initial_inventory
            simulator.manufacturer.current_stock = initial_inventory
            
            if initial_in_transit > 0:
                if hasattr(simulator, 'retailer_lead_time') and simulator.retailer_lead_time > 0:
                    avg_per_position = max(1, initial_in_transit // simulator.retailer_lead_time)
                    for i in range(simulator.retailer_lead_time):
                        remaining = initial_in_transit - sum(simulator.retailer_ship_queue)
                        if remaining > 0:
                            simulator.retailer_ship_queue.append(min(avg_per_position, remaining))
                elif simulator.ship_lead_time > 0:  
                    avg_per_position = max(1, initial_in_transit // simulator.ship_lead_time)
                    for i in range(simulator.ship_lead_time):
                        remaining = initial_in_transit - sum(simulator.retailer_ship_queue)
                        if remaining > 0:
                            simulator.retailer_ship_queue.append(min(avg_per_position, remaining))
                
                if hasattr(simulator, 'wholesaler_lead_time') and simulator.wholesaler_lead_time > 0:
                    avg_per_position = max(1, initial_in_transit // simulator.wholesaler_lead_time)
                    for i in range(simulator.wholesaler_lead_time):
                        remaining = initial_in_transit - sum(simulator.wholesaler_ship_queue)
                        if remaining > 0:
                            simulator.wholesaler_ship_queue.append(min(avg_per_position, remaining))
                elif simulator.ship_lead_time > 0:  
                    avg_per_position = max(1, initial_in_transit // simulator.ship_lead_time)
                    for i in range(simulator.ship_lead_time):
                        remaining = initial_in_transit - sum(simulator.wholesaler_ship_queue)
                        if remaining > 0:
                            simulator.wholesaler_ship_queue.append(min(avg_per_position, remaining))
                
                if hasattr(simulator, 'distributor_lead_time') and simulator.distributor_lead_time > 0:
                    avg_per_position = max(1, initial_in_transit // simulator.distributor_lead_time)
                    for i in range(simulator.distributor_lead_time):
                        remaining = initial_in_transit - sum(simulator.distributor_ship_queue)
                        if remaining > 0:
                            simulator.distributor_ship_queue.append(min(avg_per_position, remaining))
                elif simulator.ship_lead_time > 0:  
                    avg_per_position = max(1, initial_in_transit // simulator.ship_lead_time)
                    for i in range(simulator.ship_lead_time):
                        remaining = initial_in_transit - sum(simulator.distributor_ship_queue)
                        if remaining > 0:
                            simulator.distributor_ship_queue.append(min(avg_per_position, remaining))
                
                if hasattr(simulator, 'manufacturer_lead_time') and simulator.manufacturer_lead_time > 0:
                    avg_per_position = max(1, initial_in_transit // simulator.manufacturer_lead_time)
                    for i in range(simulator.manufacturer_lead_time):
                        remaining = initial_in_transit - sum(simulator.manufacturer_prod_queue)
                        if remaining > 0:
                            simulator.manufacturer_prod_queue.append(min(avg_per_position, remaining))
                elif simulator.prod_lead_time > 0:  
                    avg_per_position = max(1, initial_in_transit // simulator.prod_lead_time)
                    for i in range(simulator.prod_lead_time):
                        remaining = initial_in_transit - sum(simulator.manufacturer_prod_queue)
                        if remaining > 0:
                            simulator.manufacturer_prod_queue.append(min(avg_per_position, remaining))
            
            simulator.retailer.q1, simulator.retailer.q2 = r_q1, r_q2
            simulator.wholesaler.q1, simulator.wholesaler.q2 = w_q1, w_q2
            simulator.distributor.q1, simulator.distributor.q2 = d_q1, d_q2
            simulator.manufacturer.q1, simulator.manufacturer.q2 = m_q1, m_q2
            
            summary = simulator.run_simulation()
            
            all_simulators.append(simulator)
            all_summaries.append(summary)
            
            progress_bar.progress((sim_idx + 1) / num_simulations)
        
        status_text.text("Simulations completed successfully!")

    st.success("Simulation completed! Results and charts are shown below.")
    
   
    def calculate_statistics(simulators, metric_name):
        all_values = []
        for sim in simulators:
            values = [data[metric_name] for data in sim.weekly_data]
            all_values.append(values)
        
        all_values_array = np.array(all_values)
        mean_values = np.mean(all_values_array, axis=0)
        std_values = np.std(all_values_array, axis=0)
        
        z_score = {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}[confidence_level]
        confidence_interval = z_score * std_values / np.sqrt(len(simulators))
        
        return mean_values, std_values, confidence_interval
    
    def calculate_cost_statistics(summaries):
        role_costs = {}
        
        for summary in summaries:
            for role, cost in summary["total_costs"].items():
                if role not in role_costs:
                    role_costs[role] = []
                role_costs[role].append(cost)
        
        cost_stats = {}
        for role, costs in role_costs.items():
            cost_stats[role] = {
                "mean": np.mean(costs),
                "std": np.std(costs),
                "min": np.min(costs),
                "max": np.max(costs)
            }
        
        return cost_stats
    
    def calculate_period_cost_statistics(simulators, role_name):
        all_period_costs = []
        
        for sim in simulators:
            role = getattr(sim, role_name.lower())
            period_costs = [0] + [role.total_cost_history[i] - role.total_cost_history[i-1] 
                                for i in range(1, len(role.total_cost_history))]
            if len(period_costs) > 1:
                period_costs = period_costs[1:]
            all_period_costs.append(period_costs)
        
        all_period_costs_array = np.array(all_period_costs)
        
        mean_values = np.mean(all_period_costs_array, axis=0)
        std_values = np.std(all_period_costs_array, axis=0)
        
        z_score = {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}[confidence_level]
        confidence_interval = z_score * std_values / np.sqrt(len(simulators))
        
        return mean_values, std_values, confidence_interval
    
    def calculate_cumulative_cost_statistics(simulators, role_name):
        all_cumulative_costs = []
        
        for sim in simulators:
            role = getattr(sim, role_name.lower())
            all_cumulative_costs.append(role.total_cost_history)
        
        all_cumulative_costs_array = np.array(all_cumulative_costs)
        
        mean_values = np.mean(all_cumulative_costs_array, axis=0)
        std_values = np.std(all_cumulative_costs_array, axis=0)
        
        z_score = {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}[confidence_level]
        confidence_interval = z_score * std_values / np.sqrt(len(simulators))
        
        return mean_values, std_values, confidence_interval
    
    cost_stats = calculate_cost_statistics(all_summaries)
    
    z_score = {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}[confidence_level]
    
    
    st.subheader(f"1. Average Cost for Each Role")
    avg_cost_items = []
    for role, stats in cost_stats.items():
        mean_avg_cost = stats['mean'] / total_weeks
        std_avg_cost = stats['std'] / total_weeks
        avg_cost_items.append([
            role,
            f"{mean_avg_cost:.2f} ± {std_avg_cost:.2f}"
        ])
    avg_cost_df = pd.DataFrame(avg_cost_items, columns=["Role", f"Mean ± {int(confidence_level*100)}% CI"])  # type: ignore
    st.table(avg_cost_df)
    st.download_button("Download Average Cost", avg_cost_df.to_csv(index=False), "average_cost_stats.csv", "text/csv")
    
    total_mean_cost = sum(stats['mean'] for stats in cost_stats.values())
    total_std_cost = np.sqrt(sum(stats['std']**2 for stats in cost_stats.values()))  # 方差相加
    overall_mean_avg_cost = total_mean_cost / total_weeks
    overall_std_avg_cost = total_std_cost / total_weeks
    
    st.subheader(f"Total Average Cost")
    st.metric(
        label="Total Average Cost", 
        value=f"{overall_mean_avg_cost:.2f}",
        delta=f"±{overall_std_avg_cost:.2f} ({int(confidence_level*100)}% CI)"
    )
    
    st.subheader(f"2. Average Order for Each Role")

    role_key_map = {
        "Retailer": "retail_order",
        "Wholesaler": "wholesale_order",
        "Distributor": "distributor_order",
        "Manufacturer": "manufacturer_order"
    }

    role_order_stats = {}
    for role_name in ["Retailer", "Wholesaler", "Distributor", "Manufacturer"]:
        key_name = role_key_map[role_name]
        all_order_values = []
        for sim in all_simulators:
            order_values = [data.get(key_name, 0) for data in sim.weekly_data if key_name in data]
            all_order_values.append(order_values)

        all_order_array = np.array([arr for arr in all_order_values if len(arr) > 0])
        if all_order_array.size > 0:
            mean_per_sim = np.mean(all_order_array, axis=1)
            role_order_stats[role_name] = {
                'mean': np.mean(mean_per_sim),
                'std': np.std(mean_per_sim),
                'ci': 1.96 * np.std(mean_per_sim) / np.sqrt(len(mean_per_sim))
            }
        else:
            role_order_stats[role_name] = {'mean': 0, 'std': 0, 'ci': 0}

    order_stats_items = []
    for role, stats in role_order_stats.items():
        order_stats_items.append([
            role,
            f"{stats['mean']:.2f} ± {stats['ci']:.2f}"
        ])

    order_stats_df = pd.DataFrame(order_stats_items, columns=["Role", f"Order Mean ± 95% CI"])
    st.table(order_stats_df)
    st.download_button("Download Order Statistics", order_stats_df.to_csv(index=False), "order_stats.csv", "text/csv")

    st.subheader(f"Total Average Order")
    demand_mean_values = []
    for sim in all_simulators:
        demand_values = [data["retail_demand"] for data in sim.weekly_data]
        demand_mean_values.append(np.mean(demand_values))

    overall_demand_mean = np.mean(demand_mean_values)
    overall_demand_std = np.std(demand_mean_values)

    avg_order_mean = np.mean([stats['mean'] for stats in role_order_stats.values()])
    avg_order_ci = np.mean([stats['ci'] for stats in role_order_stats.values()])
    total_order_mean = sum([stats['mean'] for stats in role_order_stats.values()])

    col1, col2 = st.columns(2)
    col1.metric("Demand Mean", f"{overall_demand_mean:.2f}", f"±{overall_demand_std:.2f}")
    col2.metric("Avg Order Mean", f"{avg_order_mean:.2f}", f"±{avg_order_ci:.2f}")
    
    
    st.subheader("3. Bullwhip Effect")
    
    bullwhip_ratios_all = []
    for summary in all_summaries:
        ratios = summary["bullwhip_df"]["Bullwhip Effect Ratio"].tolist()
        bullwhip_ratios_all.append(ratios)
    
    bullwhip_array = np.array(bullwhip_ratios_all)
    bullwhip_mean = np.mean(bullwhip_array, axis=0)
    bullwhip_std = np.std(bullwhip_array, axis=0)
    
    bullwhip_data = {
        "Role": ["Retailer", "Wholesaler", "Distributor", "Manufacturer"],
        "Mean Bullwhip Ratio": [f"{ratio:.2f}" for ratio in bullwhip_mean]
    }
    bullwhip_df = pd.DataFrame(bullwhip_data)
    st.table(bullwhip_df)
    st.download_button("Download Bullwhip Statistics", bullwhip_df.to_csv(index=False), "bullwhip_stats.csv", "text/csv")

    weeks = [data["week"] for data in all_simulators[0].weekly_data]  
    roles = [all_simulators[0].retailer, all_simulators[0].wholesaler, all_simulators[0].distributor, all_simulators[0].manufacturer]
    role_names = ["Retailer", "Wholesaler", "Distributor", "Manufacturer"]
    
    metrics_to_calculate = [
        "retail_demand", "retail_order", "wholesale_order", 
        "distributor_order", "manufacturer_order",
        "retail_stock", "wholesale_stock", "distributor_stock", "manufacturer_stock",
        "retailer_backlog", "wholesaler_backlog", "distributor_backlog", "manufacturer_backlog"
    ]
    
    metric_stats = {}
    for metric in metrics_to_calculate:
        mean_values, std_values, ci = calculate_statistics(all_simulators, metric)
        metric_stats[metric] = {"mean": mean_values, "std": std_values, "ci": ci}
    
    # 1
    st.subheader(f"4. Chart: Order Decisions for Each Role")
    order_fig = go.Figure()
    
    demand_mean = metric_stats["retail_demand"]["mean"]
    demand_ci = metric_stats["retail_demand"]["ci"]
    order_fig.add_trace(go.Scatter(
        x=weeks, 
        y=demand_mean,
        mode='lines+markers', 
        name='Demand', 
        line=dict(width=3)
    ))
    
    order_fig.add_trace(go.Scatter(
        x=weeks + weeks[::-1],  
        y=[demand_mean[i] + demand_ci[i] for i in range(len(weeks))] + 
          [demand_mean[i] - demand_ci[i] for i in range(len(weeks)-1, -1, -1)],
        fill='toself',
        fillcolor='rgba(0, 119, 182, 0.2)',
        line=dict(color='rgba(0, 0, 0, 0)'),
        showlegend=False
    ))
    
    role_colors = ['#ff7f0e', '#2ca02c', '#d62728', '#9467bd'] 
    role_metrics = ['retail_order', 'wholesale_order', 'distributor_order', 'manufacturer_order']
    
    for i, (role_name, metric_name, color) in enumerate(zip(role_names, role_metrics, role_colors)):
        mean_values = metric_stats[metric_name]["mean"]
        ci = metric_stats[metric_name]["ci"]
        
        order_fig.add_trace(go.Scatter(
            x=weeks,
            y=mean_values,
            mode='lines+markers',
            name=f'{role_name} Order',
            line=dict(width=2, color=color)
        ))
        
        order_fig.add_trace(go.Scatter(
            x=weeks + weeks[::-1],
            y=[mean_values[j] + ci[j] for j in range(len(weeks))] + 
              [mean_values[j] - ci[j] for j in range(len(weeks)-1, -1, -1)],
            fill='toself',
            fillcolor=f'rgba({int(color[1:3], 16)}, {int(color[3:5], 16)}, {int(color[5:7], 16)}, 0.2)',
            line=dict(color='rgba(0, 0, 0, 0)'),
            name=f'{role_name} {int(confidence_level*100)}% CI',
            showlegend=False  
        ))
    
    order_fig.update_layout(
        title=f'Order Decisions for Each Role', 
        xaxis_title='Week', 
        yaxis_title='Order Quantity',
        hovermode='x unified',
    )
    st.plotly_chart(order_fig, use_container_width=True)
    
    
    # 2. Cost analysis chart with confidence intervals
    st.subheader(f"5. Chart: Cost Analysis for Each Role")
    
    retail_period_mean, retail_period_std, retail_period_ci = calculate_period_cost_statistics(all_simulators, "Retailer")
    wholesale_period_mean, wholesale_period_std, wholesale_period_ci = calculate_period_cost_statistics(all_simulators, "Wholesaler")
    distributor_period_mean, distributor_period_std, distributor_period_ci = calculate_period_cost_statistics(all_simulators, "Distributor")
    manufacturer_period_mean, manufacturer_period_std, manufacturer_period_ci = calculate_period_cost_statistics(all_simulators, "Manufacturer")
    
    plot_weeks = weeks[1:] if len(weeks) > 1 else weeks
    
    period_cost_fig = go.Figure()
    
    period_cost_fig.add_trace(go.Scatter(
        x=plot_weeks,
        y=retail_period_mean,
        mode='lines+markers',
        name='Retailer',
        line=dict(width=2, color='#ff7f0e')
    ))
    period_cost_fig.add_trace(go.Scatter(
        x=plot_weeks + plot_weeks[::-1],
        y=[retail_period_mean[i] + retail_period_ci[i] for i in range(len(plot_weeks))] +
          [retail_period_mean[i] - retail_period_ci[i] for i in range(len(plot_weeks)-1, -1, -1)],
        fill='toself',
        fillcolor='rgba(255, 127, 14, 0.2)',
        line=dict(color='rgba(0, 0, 0, 0)'),
        name=f'Retailer {int(confidence_level*100)}% CI',
        showlegend=False
    ))

    period_cost_fig.add_trace(go.Scatter(
        x=plot_weeks,
        y=wholesale_period_mean,
        mode='lines+markers',
        name='Wholesaler',
        line=dict(width=2, color='#2ca02c')
    ))
    period_cost_fig.add_trace(go.Scatter(
        x=plot_weeks + plot_weeks[::-1],
        y=[wholesale_period_mean[i] + wholesale_period_ci[i] for i in range(len(plot_weeks))] +
          [wholesale_period_mean[i] - wholesale_period_ci[i] for i in range(len(plot_weeks)-1, -1, -1)],
        fill='toself',
        fillcolor='rgba(44, 160, 44, 0.2)',
        line=dict(color='rgba(0, 0, 0, 0)'),
        name=f'Wholesaler {int(confidence_level*100)}% CI',
        showlegend=False
    ))

    period_cost_fig.add_trace(go.Scatter(
        x=plot_weeks,
        y=distributor_period_mean,
        mode='lines+markers',
        name='Distributor',
        line=dict(width=2, color='#d62728')
    ))
    period_cost_fig.add_trace(go.Scatter(
        x=plot_weeks + plot_weeks[::-1],
        y=[distributor_period_mean[i] + distributor_period_ci[i] for i in range(len(plot_weeks))] +
          [distributor_period_mean[i] - distributor_period_ci[i] for i in range(len(plot_weeks)-1, -1, -1)],
        fill='toself',
        fillcolor='rgba(214, 39, 33, 0.2)',
        line=dict(color='rgba(0, 0, 0, 0)'),
        name=f'Distributor {int(confidence_level*100)}% CI',
        showlegend=False
    ))

    period_cost_fig.add_trace(go.Scatter(
        x=plot_weeks,
        y=manufacturer_period_mean,
        mode='lines+markers',
        name='Manufacturer',
        line=dict(width=2, color='#9467bd')
    ))
    period_cost_fig.add_trace(go.Scatter(
        x=plot_weeks + plot_weeks[::-1],
        y=[manufacturer_period_mean[i] + manufacturer_period_ci[i] for i in range(len(plot_weeks))] +
          [manufacturer_period_mean[i] - manufacturer_period_ci[i] for i in range(len(plot_weeks)-1, -1, -1)],
        fill='toself',
        fillcolor='rgba(148, 103, 189, 0.2)',
        line=dict(color='rgba(0, 0, 0, 0)'),
        name=f'Manufacturer {int(confidence_level*100)}% CI',
        showlegend=False
    ))
    
    period_cost_fig.update_layout(
        title=f'Periodic Cost for Each Role', 
        xaxis_title='Week', 
        yaxis_title='Cost',
        hovermode='x unified'
    )
    st.plotly_chart(period_cost_fig, use_container_width=True)


    cumulative_cost_fig = go.Figure()
    
    retail_cum_mean, retail_cum_std, retail_cum_ci = calculate_cumulative_cost_statistics(all_simulators, "Retailer")
    wholesale_cum_mean, wholesale_cum_std, wholesale_cum_ci = calculate_cumulative_cost_statistics(all_simulators, "Wholesaler")
    distributor_cum_mean, distributor_cum_std, distributor_cum_ci = calculate_cumulative_cost_statistics(all_simulators, "Distributor")
    manufacturer_cum_mean, manufacturer_cum_std, manufacturer_cum_ci = calculate_cumulative_cost_statistics(all_simulators, "Manufacturer")
    
    cumulative_cost_fig.add_trace(go.Scatter(
        x=weeks,
        y=retail_cum_mean,
        mode='lines+markers',
        name='Retailer',
        line=dict(width=2, color='#ff7f0e')
    ))
    cumulative_cost_fig.add_trace(go.Scatter(
        x=weeks + weeks[::-1],
        y=[retail_cum_mean[i] + retail_cum_ci[i] for i in range(len(weeks))] +
          [retail_cum_mean[i] - retail_cum_ci[i] for i in range(len(weeks)-1, -1, -1)],
        fill='toself',
        fillcolor='rgba(255, 127, 14, 0.2)',
        line=dict(color='rgba(0, 0, 0, 0)'),
        name=f'Retailer {int(confidence_level*100)}% CI',
        showlegend=False
    ))

    cumulative_cost_fig.add_trace(go.Scatter(
        x=weeks,
        y=wholesale_cum_mean,
        mode='lines+markers',
        name='Wholesaler',
        line=dict(width=2, color='#2ca02c')
    ))
    cumulative_cost_fig.add_trace(go.Scatter(
        x=weeks + weeks[::-1],
        y=[wholesale_cum_mean[i] + wholesale_cum_ci[i] for i in range(len(weeks))] +
          [wholesale_cum_mean[i] - wholesale_cum_ci[i] for i in range(len(weeks)-1, -1, -1)],
        fill='toself',
        fillcolor='rgba(44, 160, 44, 0.2)',
        line=dict(color='rgba(0, 0, 0, 0)'),
        name=f'Wholesaler {int(confidence_level*100)}% CI',
        showlegend=False
    ))

    cumulative_cost_fig.add_trace(go.Scatter(
        x=weeks,
        y=distributor_cum_mean,
        mode='lines+markers',
        name='Distributor',
        line=dict(width=2, color='#d62728')
    ))
    cumulative_cost_fig.add_trace(go.Scatter(
        x=weeks + weeks[::-1],
        y=[distributor_cum_mean[i] + distributor_cum_ci[i] for i in range(len(weeks))] +
          [distributor_cum_mean[i] - distributor_cum_ci[i] for i in range(len(weeks)-1, -1, -1)],
        fill='toself',
        fillcolor='rgba(214, 39, 33, 0.2)',
        line=dict(color='rgba(0, 0, 0, 0)'),
        name=f'Distributor {int(confidence_level*100)}% CI',
        showlegend=False
    ))

    cumulative_cost_fig.add_trace(go.Scatter(
        x=weeks,
        y=manufacturer_cum_mean,
        mode='lines+markers',
        name='Manufacturer',
        line=dict(width=2, color='#9467bd')
    ))
    cumulative_cost_fig.add_trace(go.Scatter(
        x=weeks + weeks[::-1],
        y=[manufacturer_cum_mean[i] + manufacturer_cum_ci[i] for i in range(len(weeks))] +
          [manufacturer_cum_mean[i] - manufacturer_cum_ci[i] for i in range(len(weeks)-1, -1, -1)],
        fill='toself',
        fillcolor='rgba(148, 103, 189, 0.2)',
        line=dict(color='rgba(0, 0, 0, 0)'),
        name=f'Manufacturer {int(confidence_level*100)}% CI',
        showlegend=False
    ))
    
    cumulative_cost_fig.update_layout(
        title=f'Cumulative Cost for Each Role', 
        xaxis_title='Week', 
        yaxis_title='Cumulative Cost',
        hovermode='x unified'
    )
    st.plotly_chart(cumulative_cost_fig, use_container_width=True)
    

else:
    st.info("Please set parameters in the sidebar and click 'Run Simulation'.")
    
    if __name__ == "__main__":
        import os
        import sys
        try:
            import streamlit.web.cli as stcli
            port = os.environ.get("PORT", "8505")
            headless = os.environ.get("HEADLESS", "")
            args = [
                "streamlit", "run", os.path.abspath(__file__),
                "--server.port", str(port),
            ]
            if headless.strip():
                args.extend(["--server.headless", "true"])
            sys.argv = args
            stcli.main()
        except Exception:
            import subprocess
            subprocess.run([
                sys.executable, "-m", "streamlit", "run", os.path.abspath(__file__),
                "--server.port", os.environ.get("PORT", "8501"),
            ])
    
