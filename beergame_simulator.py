import math
import numpy as np
import pandas as pd
import tkinter as tk
from tkinter import ttk
import os
from scipy.stats import norm

# ==============================================================================
def calculate_optimal_alpha_cost_form(q1, q2, tau, mu, sigma, c_o, c_u):
    h = c_o
    b = c_u
    I0 = tau
    q1_I0 = q1 + I0
    q2_I0 = q2 + I0
    sigma_sq = sigma ** 2
    mu_sq = mu ** 2 if mu != 0 else 1e-8
    
    def x1(alpha):
        return q1_I0 - alpha * (q2 - q1)
    
    def x2(alpha):
        return q1_I0 + alpha * (q2 - q1)
    
    def x3(alpha):
        return q2_I0 + (1 - alpha) * (q2 - q1)
    
    def x22(alpha):
        if alpha >= 1.0 - 1e-10:
            return 0.0
        sqrt_term = math.sqrt(alpha**2 * q1_I0**2 + alpha * (1 - alpha) * q1_I0 * q2_I0)
        numerator = -2 * alpha * q1_I0 + 2 * sqrt_term
        return numerator / (1 - alpha)
    
    def x33(alpha):
        if alpha >= 1.0 - 1e-10:
            return 0.0
        sqrt_term = math.sqrt(alpha**2 * q1_I0**2 + alpha * (1 - alpha) * q1_I0 * q2_I0)
        numerator = 2 * alpha * q1_I0 + 2 * (1 - alpha) * q2_I0 - 2 * sqrt_term
        return numerator / (1 - alpha)
    
    condition_1i = (q1_I0 <= q2_I0) and (q2_I0 <= 0)
    condition_1ii = False
    if (q1_I0 <= 0) and (0 <= q2_I0):
        threshold = (mu_sq + sigma_sq) / (2 * mu) if mu != 0 else float('inf')
        if q2_I0 >= threshold:
            term = (h + b) / 2 * (q2_I0 - mu + math.sqrt((q2_I0 - mu)**2 + sigma_sq))
            condition_1ii = term >= b * (q2 - q1)
    condition_1iii = False
    if (q1_I0 <= 0) and (0 <= q2_I0):
        threshold = (mu_sq + sigma_sq) / (2 * mu) if mu != 0 else float('inf')
        if q2_I0 <= threshold:
            right_term = (h + b) / h * ((q2_I0 * mu_sq) / (mu_sq + sigma_sq) - q1_I0)
            condition_1iii = (q2 - q1) >= right_term
    condition_1iv = False
    if (0 <= q1_I0) and (q1_I0 <= q2_I0):
        var_condition = sigma_sq < (2 * q2 - q1 + I0 - mu) * (mu - q1_I0)
        cost_term = (h + b) * (q2_I0 - mu + math.sqrt((q2_I0 - mu)**2 + sigma_sq))
        condition_1iv = var_condition and (cost_term >= 2 * b * (q2 - q1))
    condition_1v = False
    if (0 <= q1_I0) and (q1_I0 <= q2_I0):
        var_condition = sigma_sq >= (2 * q2_I0 - mu) * mu
        ratio_condition = (b / h) <= (sigma_sq / mu_sq) if h != 0 else False
        condition_1v = var_condition and ratio_condition
    if condition_1i or condition_1ii or condition_1iii or condition_1iv or condition_1v:
        return 0.0, f"Case1: α*=0 (i={condition_1i}, ii={condition_1ii}, iii={condition_1iii}, iv={condition_1iv}, v={condition_1v})"
    
    condition_2i = False
    if (q1_I0 <= 0) and (0 <= q2_I0):
        threshold = (mu_sq + sigma_sq) / (2 * mu) if mu != 0 else float('inf')
        if q2_I0 >= threshold:
            term = (h + b) / 2 * (q2_I0 - mu + math.sqrt((q2_I0 - mu)**2 + sigma_sq))
            condition_2i = term <= b * (q2 - q1)
    condition_2ii = False
    if (q1_I0 <= 0) and (0 <= q2_I0):
        threshold = (mu_sq + sigma_sq) / (2 * mu) if mu != 0 else float('inf')
        if q2_I0 <= threshold:
            right_term = (h + b) / h * ((q2_I0 * mu_sq) / (mu_sq + sigma_sq) - q1_I0)
            condition_2ii = (q2 - q1) <= right_term
    condition_2iii = False
    if (0 <= q1_I0) and (q1_I0 <= q2_I0):
        ratio_q = q1_I0 / (q2 - q1) if (q2 - q1) != 0 else float('inf')
        if ratio_q >= 1:
            var_condition = sigma_sq < (q2_I0 - mu) * (mu - 2 * q1 + q2 - I0)
            left_term = h * (q2 - q1) + (q1_I0 - mu) * (h + b) / 2
            right_term = (h + b) / 2 * math.sqrt((q1_I0 - mu)**2 + sigma_sq)
            condition_2iii = var_condition and (left_term <= right_term)
    condition_2iv = False
    if (0 <= q1_I0) and (q1_I0 <= q2_I0):
        ratio_q = q1_I0 / (q2 - q1) if (q2 - q1) != 0 else float('inf')
        if ratio_q < 1:
            var_condition = sigma_sq < (2 * q1_I0 - mu) * mu
            left_term = h * (q2 - q1) + (q1_I0 - mu) * (h + b) / 2
            right_term = (h + b) / 2 * math.sqrt((q1_I0 - mu)**2 + sigma_sq)
            condition_2iv = var_condition and (left_term <= right_term)
    condition_2v = False
    if (0 <= q1_I0) and (q1_I0 <= q2_I0):
        ratio_q = q1_I0 / (q2 - q1) if (q2 - q1) != 0 else float('inf')
        if ratio_q >= 1:
            var_condition = sigma_sq >= (2 * q1_I0 - mu) * mu
            ratio_condition = (b / h) >= (sigma_sq / mu_sq) if h != 0 else True
            condition_2v = var_condition and ratio_condition
    if condition_2i or condition_2ii or condition_2iii or condition_2iv or condition_2v:
        return 1.0, f"Case2: α*=1 (i={condition_2i}, ii={condition_2ii}, iii={condition_2iii}, iv={condition_2iv}, v={condition_2v})"
    
    if (0 <= q1_I0) and (q1_I0 <= q2_I0):
        den_q = q2 - q1 if (q2 - q1) != 0 else 1e-8
        alpha1 = (q2_I0 - mu) / den_q - (b - h) / (h + b) if (h + b) != 0 else 0.0
        alpha1_clipped = max(0.0, min(1.0, alpha1))
        min_ratio = min(q1_I0 / (q2 - q1) if (q2 - q1) != 0 else float('inf'), 1.0)
        if 0 <= alpha1_clipped <= min_ratio:
            x1_val = x1(alpha1_clipped)
            x2_val = x2(alpha1_clipped)
            x3_val = x3(alpha1_clipped)
            var1 = (x2_val - mu) * (mu - x1_val)
            var2 = (x3_val - mu) * (mu - x2_val)
            var3 = (x3_val - mu) * (mu - x1_val)
            max_var = max(var1, var2)
            if max_var <= sigma_sq <= var3:
                return alpha1_clipped, f"Case3: α*=α1={alpha1_clipped:.4f}"
    
    if (0 <= q1_I0) and (q1_I0 <= q2_I0):
        den_q = q2 - q1 if (q2 - q1) != 0 else 1e-8
        min_ratio = min(q1_I0 / den_q, 1.0)
        def equation_to_solve(alpha2):
            A1 = alpha2 * q1_I0 + (1 - alpha2) * q2_I0
            A2 = alpha2 * q1_I0
            A3 = 2 * (A1 - math.sqrt(A1 * A2)) - (1 - alpha2) * mu
            sqrt_A1A2 = math.sqrt(A1 * A2) if (A1 * A2) >= 0 else 1e-8
            A4 = 2 * A3 * (q1 - q2 - ((q1 - q2) * A2 + A1 * q1_I0) / (2 * sqrt_A1A2)) - (1 - alpha2) * sigma_sq
            numerator = A4 * (math.sqrt(A1) - math.sqrt(A2)) - (A3**2 + (1 - alpha2)**2 * sigma_sq) * ((q1 - q2) / (2 * math.sqrt(A1)) - q1_I0 / (2 * math.sqrt(A2)))
            denominator = (math.sqrt(A1) - math.sqrt(A2))**3
            return b * (q1 - q2) - (h + b) / 2 * (numerator / denominator) if denominator != 0 else float('inf')
        alpha2 = None
        try:
            left, right = min_ratio + 1e-10, 1.0
            f_left = equation_to_solve(left)
            f_right = equation_to_solve(right)
            if f_left * f_right <= 0:
                for _ in range(100):
                    mid = (left + right) / 2
                    f_mid = equation_to_solve(mid)
                    if f_mid * f_left <= 0:
                        right = mid
                        f_right = f_mid
                    else:
                        left = mid
                        f_left = f_mid
                    if abs(right - left) < 1e-8:
                        alpha2 = (left + right) / 2
                        break
        except:
            pass
        if alpha2 is not None and min_ratio < alpha2 <= 1.0:
            x22_val = x22(alpha2)
            x33_val = x33(alpha2)
            var1 = (x22_val - mu) * mu
            var2 = (x33_val - mu) * (mu - x22_val)
            var3 = (x33_val - mu) * mu
            max_var = max(var1, var2)
            if max_var <= sigma_sq <= var3:
                return alpha2, f"Case4: α*=α2={alpha2:.4f}"
    
    den_q = q2 - q1 if (q2 - q1) != 0 else 1e-8
    sqrt_hb = math.sqrt(h * b) if (h * b) >= 0 else 1e-8
    alpha3 = (1 / den_q) * (q2_I0 - mu - (sigma / 2) * (b - h) / sqrt_hb)
    alpha3_clipped = max(0.0, min(1.0, alpha3))
    return alpha3_clipped, f"Case5: α*=α3={alpha3_clipped:.4f}"
     

# ==============================================================================
class BeerGameRole:
    def __init__(self, role_name: str, c_o: float, c_u: float, simulator):
        self.role_name = role_name
        self.c_o = c_o
        self.c_u = c_u
        self.simulator = simulator
        self.c_order = getattr(simulator, f'{role_name.lower()}_c_order', 0)
        self.q1 = getattr(simulator, "q1", 3.0)
        self.q2 = getattr(simulator, "q2", 6.0)
        self.mu = getattr(simulator, "init_mu", 0)
        self.sigma = getattr(simulator, "init_sigma", np.sqrt(0))
        # self.demand_window = getattr(simulator, "demand_window", 10)
        
        if role_name == "Retailer":
            self.ship_lead_time = getattr(simulator, "retailer_ship_lead_time", 2)
            self.info_lead_time = getattr(simulator, "retailer_info_lead_time", 2)
        elif role_name == "Wholesaler":
            self.ship_lead_time = getattr(simulator, "wholesaler_ship_lead_time", 2)
            self.info_lead_time = getattr(simulator, "wholesaler_info_lead_time", 2)
        elif role_name == "Distributor":
            self.ship_lead_time = getattr(simulator, "distributor_ship_lead_time", 2)
            self.info_lead_time = getattr(simulator, "distributor_info_lead_time", 2)
        elif role_name == "Manufacturer":
            self.ship_lead_time = getattr(simulator, "manufacturer_ship_lead_time", 1)
            self.info_lead_time = getattr(simulator, "manufacturer_info_lead_time", 2)
        else:
            self.ship_lead_time = 2
            self.info_lead_time = 2
        
        self.lead_time = self.ship_lead_time
        self.current_stock = 12  
        self.demand_history = []
        self.order_history = []
        self.alpha_history = []
        self.scenario_history = []
        self.order_cost_history = []
        self.shortage_cost_history = []
        self.total_cost_history = []
        self.in_transit_history = []
        self.consecutive_same_orders = 0
        self.last_order_quantity = None
        self.switch_count = 0
        self.base_stock_history = []
        self.cached_base_stock = None
        self.tau_state = self.current_stock
        self.tau_used_history = []
    
    def make_order_decision(self, current_demand: float, week: int) -> float:
        self.demand_history.append(int(round(current_demand)))
        
        H = max(1, int(getattr(self, 'info_lead_time', 0))) + max(1, int(getattr(self, 'ship_lead_time', 1)))
        base_scale = H + 1
        raw_q1H = int(round(self.q1 * base_scale))
        raw_q2H = int(round(self.q2 * base_scale))
        bias_up = int(getattr(
            self.simulator,
            f"{self.role_name.lower()}_lead_balance_bias_up",
            getattr(
                self.simulator,
                'lead_balance_bias_up',
                getattr(
                    self.simulator,
                    f"{self.role_name.lower()}_lead_balance_bias",
                    getattr(self.simulator, 'lead_balance_bias', 3)
                )
            )
        ))
        bias_down = int(getattr(
            self.simulator,
            f"{self.role_name.lower()}_lead_balance_bias_down",
            getattr(
                self.simulator,
                'lead_balance_bias_down',
                getattr(
                    self.simulator,
                    f"{self.role_name.lower()}_lead_balance_bias",
                    getattr(self.simulator, 'lead_balance_bias', 3)
                )
            )
        ))
        q1H = max(0, raw_q1H + bias_up)
        q2H = max(q1H + 1, raw_q2H - bias_down)

        in_transit = 0
        if hasattr(self.simulator, f'{self.role_name.lower()}_in_transit_history'):
            arr_hist = getattr(self.simulator, f'{self.role_name.lower()}_in_transit_history')
            in_transit = arr_hist[-1] if len(arr_hist) > 0 else 0

        backlog_self = getattr(self.simulator, f'{self.role_name.lower()}_backlog', 0)
        upstream_backlog = 0
        if self.role_name == "Retailer":
            upstream_backlog = getattr(self.simulator, 'wholesaler_backlog', 0)
        elif self.role_name == "Wholesaler":
            upstream_backlog = getattr(self.simulator, 'distributor_backlog', 0)
        elif self.role_name == "Distributor":
            upstream_backlog = getattr(self.simulator, 'manufacturer_backlog', 0)
        else:
            upstream_backlog = 0

        supply_position = self.current_stock + in_transit + upstream_backlog - backlog_self

        mu_single = getattr(self, 'fixed_mu_single', float(self.mu))
        sigma_single = getattr(self, 'fixed_sigma_single', float(self.sigma))
        
        mu_H = mu_single * (H + 1)
        sigma_H = sigma_single * math.sqrt(H + 1)

        tau_used = int(round(self.tau_state))
        self.tau_used_history.append(tau_used)
        alpha_star, scenario = calculate_optimal_alpha_cost_form(
            q1=q1H, q2=q2H, tau=tau_used,
            mu=mu_H, sigma=sigma_H,
            c_o=self.c_o, c_u=self.c_u
        )
        target_total = q1H if np.random.random() < alpha_star else q2H
        remainder = max(0, int(round(target_total - supply_position)))
        selected_point = int(round(self.q1)) if remainder <= int(round(self.q1)) else int(round(self.q2))
        order_q = selected_point

        self.alpha_history.append(alpha_star)
        self.scenario_history.append("LeadTimeBalance")
        self.consecutive_same_orders = 0
        self.last_order_quantity = order_q
        self.lead_balance_debug = {
            "H": H,
            "q1": int(round(self.q1)),
            "q2": int(round(self.q2)),
            "q1H": q1H,
            "q2H": q2H,
            "tau_used": int(round(tau_used)),
            "mu_H": float(mu_H),
            "sigma_H": float(sigma_H),
            "alpha": float(alpha_star),
            "target_total": int(round(target_total)),
            "supply_position": int(round(supply_position)),
            "remainder": int(round(remainder)),
            "order": int(round(order_q)),
        }
        self.order_history.append(order_q)
        return order_q
    
    def calculate_periodic_cost(self, final_inventory: float, order_quantity: float = 0.0) -> float:
        final_inventory = int(round(final_inventory))
        order_quantity = int(round(order_quantity))
        ordering_cost = order_quantity * self.c_order
        
        if final_inventory >= 0:
            inventory_cost = final_inventory * self.c_o
        else:
            shortage = -final_inventory
            inventory_cost = shortage * self.c_u
        
        total_cost = ordering_cost + inventory_cost
        return total_cost
    
    def add_period_cost(self, period_cost: float):
        if self.total_cost_history:
            cumulative_cost = self.total_cost_history[-1] + period_cost
        else:
            cumulative_cost = period_cost
        self.total_cost_history.append(cumulative_cost)
    
    def receive_shipment(self, shipment: float):
        self.current_stock += shipment
        self.current_stock = int(round(self.current_stock))
    
    def calculate_total_cost(self) -> float:
        if self.total_cost_history:
            return self.total_cost_history[-1]
        else:
            return 0.0
    

# ==============================================================================
class BeerGameSimulator:
    def __init__(self, total_weeks=200, c_o=0.5, c_u=1.0,
                 retailer_c_order=0.5, wholesaler_c_order=0.5,
                 distributor_c_order=0.5, manufacturer_c_order=0.5,
                 retailer_ship_lead_time=2, wholesaler_ship_lead_time=2,
                 distributor_ship_lead_time=2, manufacturer_ship_lead_time=1,
                 retailer_info_lead_time=2, wholesaler_info_lead_time=2,
                 distributor_info_lead_time=2, manufacturer_info_lead_time=2,
                 q1=3.0, q2=6.0,
                 init_mu=0.0, init_sigma=0,
                 retailer_capacity=math.inf,
                 wholesaler_capacity=math.inf,
                 distributor_capacity=math.inf,
                 manufacturer_capacity=math.inf,
                 demand_dist="uniform",
                 demand_params=None,
                 verbose=True,
                 strategy="all_random_with_switch",
                 use_global_bs=False,
                 lead_balance_blocks=1,
                 unified_service=False,
                 lead_balance_bias=3):
        self.total_weeks = total_weeks
        
        self.retailer_ship_lead_time = retailer_ship_lead_time
        self.wholesaler_ship_lead_time = wholesaler_ship_lead_time
        self.distributor_ship_lead_time = distributor_ship_lead_time
        self.manufacturer_ship_lead_time = manufacturer_ship_lead_time
        
        self.retailer_info_lead_time = retailer_info_lead_time
        self.wholesaler_info_lead_time = wholesaler_info_lead_time
        self.distributor_info_lead_time = distributor_info_lead_time
        self.manufacturer_info_lead_time = manufacturer_info_lead_time
        
        self.retailer_lead_time = retailer_ship_lead_time 
        self.wholesaler_lead_time = wholesaler_ship_lead_time 
        self.distributor_lead_time = distributor_ship_lead_time  
        self.manufacturer_lead_time = manufacturer_ship_lead_time 
        self.ship_lead_time = retailer_ship_lead_time  
        self.prod_lead_time = manufacturer_ship_lead_time  
        self.c_o = c_o
        self.c_u = c_u
        self.retailer_c_order = retailer_c_order
        self.wholesaler_c_order = wholesaler_c_order
        self.distributor_c_order = distributor_c_order
        self.manufacturer_c_order = manufacturer_c_order
        self.q1 = q1
        self.q2 = q2
        self.init_mu = init_mu
        self.init_sigma = init_sigma
        # self.demand_window = demand_window
        self.strategy = "all_random" 
        # self.switch_threshold = switch_threshold
        self.retailer_capacity = retailer_capacity
        self.wholesaler_capacity = wholesaler_capacity
        self.distributor_capacity = distributor_capacity
        self.manufacturer_capacity = manufacturer_capacity
        
        self.demand_dist = (demand_dist or "uniform").lower()
        self.demand_params = demand_params or {"low": 0.0, "high": 8.0}
        self.verbose = verbose
        
        self.strategy = strategy
        self.global_demand_history = []  
        self.lead_balance_blocks = int(lead_balance_blocks) if lead_balance_blocks is not None else 1
        self.unified_service = bool(unified_service)
        self.lead_balance_bias = int(lead_balance_bias) if lead_balance_bias is not None else 5
        
        self.retailer = BeerGameRole(role_name="Retailer", c_o=c_o, c_u=c_u, simulator=self)
        self.wholesaler = BeerGameRole(role_name="Wholesaler", c_o=c_o, c_u=c_u, simulator=self)
        self.distributor = BeerGameRole(role_name="Distributor", c_o=c_o, c_u=c_u, simulator=self)
        self.manufacturer = BeerGameRole(role_name="Manufacturer", c_o=c_o, c_u=c_u, simulator=self)
        
        self.retailer_ship_queue = []
        self.wholesaler_ship_queue = []
        self.distributor_ship_queue = []
        self.manufacturer_prod_queue = []
        
        self.weekly_data = []
        
        self.retailer_in_transit_history = []
        self.wholesaler_in_transit_history = []
        self.distributor_in_transit_history = []
        self.manufacturer_in_transit_history = []
        
        self.shipment_history = {
            'retailer': [],  
            'wholesaler': [],  
            'distributor': [], 
            'manufacturer': []  
        }
        
        self.shipment_pipeline = {
            'retailer': [],  
            'wholesaler': [],  
            'distributor': [], 
            'manufacturer': [] 
        }
        
        self.retailer_backlog = 0
        self.wholesaler_backlog = 0
        self.distributor_backlog = 0
        self.manufacturer_backlog = 0
    
    def run_week(self, week: int):
        retail_arrival = 0
        wholesale_arrival = 0
        distributor_arrival = 0
        manufacturer_arrival = 0
        if week > self.manufacturer_ship_lead_time and len(self.manufacturer_prod_queue) > 0:
            prod_complete = self.manufacturer_prod_queue.pop(0)
            self.manufacturer.receive_shipment(prod_complete)
            manufacturer_arrival = int(prod_complete)
        if week > self.distributor_ship_lead_time and len(self.distributor_ship_queue) > 0:
            distributor_ship = self.distributor_ship_queue.pop(0)
            self.distributor.receive_shipment(distributor_ship)
            distributor_arrival = int(distributor_ship)
        if week > self.wholesaler_ship_lead_time and len(self.wholesaler_ship_queue) > 0:
            wholesale_ship = self.wholesaler_ship_queue.pop(0)
            self.wholesaler.receive_shipment(wholesale_ship)
            wholesale_arrival = int(wholesale_ship)
        if week > self.retailer_ship_lead_time and len(self.retailer_ship_queue) > 0:
            retail_ship = self.retailer_ship_queue.pop(0)
            self.retailer.receive_shipment(retail_ship)
            retail_arrival = int(retail_ship)

        if self.strategy == 'lead_time_balance':
            retailer_tau_state = int(self.retailer.current_stock) if int(self.retailer_backlog) == 0 else -int(self.retailer_backlog)
            wholesaler_tau_state = int(self.wholesaler.current_stock) if int(self.wholesaler_backlog) == 0 else -int(self.wholesaler_backlog)
            distributor_tau_state = int(self.distributor.current_stock) if int(self.distributor_backlog) == 0 else -int(self.distributor_backlog)
            manufacturer_tau_state = int(self.manufacturer.current_stock) if int(self.manufacturer_backlog) == 0 else -int(self.manufacturer_backlog)
            self.retailer.tau_state = retailer_tau_state
            self.wholesaler.tau_state = wholesaler_tau_state
            self.distributor.tau_state = distributor_tau_state
            self.manufacturer.tau_state = manufacturer_tau_state
        
        retail_demand = self.generate_retailer_demand(week)
        share_global = (self.strategy == 'share_retail_demand')
        share_wholesale = (getattr(self, 'share_to_wholesaler', False) and self.strategy != 'propagate_orders') or share_global
        share_distributor = (getattr(self, 'share_to_distributor', False) and self.strategy != 'propagate_orders') or share_global
        share_manufacturer = (getattr(self, 'share_to_manufacturer', False) and self.strategy != 'propagate_orders') or share_global

        if share_wholesale:
            wholesale_demand = retail_demand
        else:
            idx_w = (self.retailer_info_lead_time if self.retailer_info_lead_time > 0 else 1)
            wholesale_demand = 0 if week == 1 else (self.retailer.order_history[-idx_w] if len(self.retailer.order_history) >= idx_w else 0)

        if share_distributor:
            distributor_demand = retail_demand
        else:
            idx_d = (self.wholesaler_info_lead_time if self.wholesaler_info_lead_time > 0 else 1)
            distributor_demand = 0 if week == 1 else (self.wholesaler.order_history[-idx_d] if len(self.wholesaler.order_history) >= idx_d else 0)

        if share_manufacturer:
            manufacturer_demand = retail_demand
        else:
            idx_m = (self.distributor_info_lead_time if self.distributor_info_lead_time > 0 else 1)
            manufacturer_demand = 0 if week == 1 else (self.distributor.order_history[-idx_m] if len(self.distributor.order_history) >= idx_m else 0)
        
        tau_retailer = int(self.retailer.tau_used_history[-1]) if self.retailer.tau_used_history else int(round(self.retailer.current_stock))
        tau_wholesaler = int(self.wholesaler.tau_used_history[-1]) if self.wholesaler.tau_used_history else int(round(self.wholesaler.current_stock))
        tau_distributor = int(self.distributor.tau_used_history[-1]) if self.distributor.tau_used_history else int(round(self.distributor.current_stock))
        tau_manufacturer = int(self.manufacturer.tau_used_history[-1]) if self.manufacturer.tau_used_history else int(round(self.manufacturer.current_stock))

        prev_wholesaler_backlog = int(self.wholesaler_backlog)
        prev_distributor_backlog = int(self.distributor_backlog)
        prev_manufacturer_backlog = int(self.manufacturer_backlog)
        prev_retailer_backlog = int(self.retailer_backlog)
        
        total_required = int(round(prev_retailer_backlog + retail_demand))
        served = min(self.retailer.current_stock, total_required)
        served_to_backlog = min(prev_retailer_backlog, served)
        served_to_demand = max(0, served - served_to_backlog)
        
        if getattr(self, 'lost_sale', False):
            retailer_observed_demand = served_to_demand
        else:
            retailer_observed_demand = retail_demand
        
        retail_order = self.retailer.make_order_decision(retailer_observed_demand, week)
        wholesale_order = self.wholesaler.make_order_decision(wholesale_demand, week)
        distributor_order = self.distributor.make_order_decision(distributor_demand, week)
        manufacturer_order = self.manufacturer.make_order_decision(manufacturer_demand, week)
        self.manufacturer_prod_queue.append(int(round(manufacturer_order)))
        
        if self.strategy == 'lead_time_balance':
            tau_manufacturer_now = int(round(self.manufacturer.current_stock - self.manufacturer_backlog))
            tau_distributor_now = int(round(self.distributor.current_stock - self.distributor_backlog))
            tau_wholesaler_now = int(round(self.wholesaler.current_stock - self.wholesaler_backlog))
            tau_retailer_now = int(round(self.retailer.current_stock - self.retailer_backlog))
        else:
            tau_manufacturer_now = int(round(self.manufacturer.current_stock - prev_manufacturer_backlog))
            tau_distributor_now = int(round(self.distributor.current_stock - prev_distributor_backlog))
            tau_wholesaler_now = int(round(self.wholesaler.current_stock - prev_wholesaler_backlog))
            tau_retailer_now = int(round(self.retailer.current_stock - prev_retailer_backlog))
        
        required_m_to_d = int(round(max(0, prev_manufacturer_backlog + int(round(manufacturer_demand)))))
        m_to_d = int(round(min(self.manufacturer.current_stock, required_m_to_d)))
        self.manufacturer.current_stock -= m_to_d
        if self.strategy == 'lead_time_balance':
            self.manufacturer_backlog = int(round(max(0, self.manufacturer_backlog + int(round(manufacturer_demand)) - m_to_d)))
        else:
            self.manufacturer_backlog = int(round(max(0, prev_manufacturer_backlog + int(round(manufacturer_demand)) - m_to_d)))
        self.distributor_ship_queue.append(m_to_d)
        required_d_to_w = int(round(max(0, prev_distributor_backlog + int(round(distributor_demand)))))
        d_to_w = int(round(min(self.distributor.current_stock, required_d_to_w)))
        self.distributor.current_stock -= d_to_w
        if self.strategy == 'lead_time_balance':
            self.distributor_backlog = int(round(max(0, self.distributor_backlog + int(round(distributor_demand)) - d_to_w)))
        else:
            self.distributor_backlog = int(round(max(0, prev_distributor_backlog + int(round(distributor_demand)) - d_to_w)))
        self.wholesaler_ship_queue.append(d_to_w)
        required_w_to_r = int(round(max(0, prev_wholesaler_backlog + int(round(wholesale_demand)))))
        w_to_r = int(round(min(self.wholesaler.current_stock, required_w_to_r)))
        self.wholesaler.current_stock -= w_to_r
        if self.strategy == 'lead_time_balance':
            self.wholesaler_backlog = int(round(max(0, self.wholesaler_backlog + int(round(wholesale_demand)) - w_to_r)))
        else:
            self.wholesaler_backlog = int(round(max(0, prev_wholesaler_backlog + int(round(wholesale_demand)) - w_to_r)))
        self.retailer_ship_queue.append(w_to_r)
        self.retailer.current_stock -= served
        shortage_current = int(round(max(0, retail_demand - served_to_demand)))
        remaining_total = int(round(max(0, total_required - served)))
        
        if getattr(self, 'lost_sale', False):
            self.retailer_backlog = 0
            retail_lost_sale = shortage_current
        else:
            self.retailer_backlog = remaining_total
            retail_lost_sale = 0
        retailer_ship = int(served)
        retail_in_transit = int(round(sum(self.retailer_ship_queue)))
        wholesale_in_transit = int(round(sum(self.wholesaler_ship_queue)))
        distributor_in_transit = int(round(sum(self.distributor_ship_queue)))
        manufacturer_in_transit = int(round(sum(self.manufacturer_prod_queue)))
        self.retailer_in_transit_history.append(retail_in_transit)
        self.wholesaler_in_transit_history.append(wholesale_in_transit)
        self.distributor_in_transit_history.append(distributor_in_transit)
        self.manufacturer_in_transit_history.append(manufacturer_in_transit)
        
        next_shipment = {
            'retailer': self.retailer_ship_queue[0] if self.retailer_ship_queue else 0,
            'wholesaler': self.wholesaler_ship_queue[0] if self.wholesaler_ship_queue else 0,
            'distributor': self.distributor_ship_queue[0] if self.distributor_ship_queue else 0,
            'manufacturer': self.manufacturer_prod_queue[0] if self.manufacturer_prod_queue else 0
        }
        
        self.shipment_history['retailer'].append(w_to_r)
        self.shipment_history['wholesaler'].append(d_to_w)
        self.shipment_history['distributor'].append(m_to_d)
        self.shipment_history['manufacturer'].append(int(round(manufacturer_order)))
        
        self.shipment_pipeline['retailer'] = self.retailer_ship_queue.copy()
        self.shipment_pipeline['wholesaler'] = self.wholesaler_ship_queue.copy()
        self.shipment_pipeline['distributor'] = self.distributor_ship_queue.copy()
        self.shipment_pipeline['manufacturer'] = self.manufacturer_prod_queue.copy()
        retailer_net_inventory = self.retailer.current_stock - self.retailer_backlog
        wholesale_net_inventory = self.wholesaler.current_stock - self.wholesaler_backlog
        distributor_net_inventory = self.distributor.current_stock - self.distributor_backlog
        manufacturer_net_inventory = self.manufacturer.current_stock - self.manufacturer_backlog
        retailer_tau_state = int(self.retailer.current_stock) if int(self.retailer_backlog) == 0 else -int(self.retailer_backlog)
        wholesaler_tau_state = int(self.wholesaler.current_stock) if int(self.wholesaler_backlog) == 0 else -int(self.wholesaler_backlog)
        distributor_tau_state = int(self.distributor.current_stock) if int(self.distributor_backlog) == 0 else -int(self.distributor_backlog)
        manufacturer_tau_state = int(self.manufacturer.current_stock) if int(self.manufacturer_backlog) == 0 else -int(self.manufacturer_backlog)
        recent_shipment_history = {
            'retailer': self.shipment_history['retailer'][-10:],
            'wholesaler': self.shipment_history['wholesaler'][-10:],
            'distributor': self.shipment_history['distributor'][-10:],
            'manufacturer': self.shipment_history['manufacturer'][-10:]
        }
        
        self.weekly_data.append({
            "week": week,
            "retail_demand": retail_demand,
            "wholesale_demand": int(wholesale_demand),
            "distributor_demand": int(distributor_demand),
            "manufacturer_demand": int(manufacturer_demand),
            "retail_order": int(round(retail_order)),
            "wholesale_order": int(round(wholesale_order)),
            "distributor_order": int(round(distributor_order)),
            "manufacturer_order": int(round(manufacturer_order)),
            "retailer_tau": tau_retailer,
            "wholesaler_tau": tau_wholesaler,
            "distributor_tau": tau_distributor,
            "manufacturer_tau": tau_manufacturer,
            "retailer_tau_now": int(tau_retailer_now),
            "wholesaler_tau_now": int(tau_wholesaler_now),
            "distributor_tau_now": int(tau_distributor_now),
            "manufacturer_tau_now": int(self.manufacturer.current_stock - prev_manufacturer_backlog),
            "w_to_r": int(w_to_r),
            "d_to_w": int(d_to_w),
            "m_to_d": int(m_to_d),
            "required_w_to_r": int(required_w_to_r),
            "required_d_to_w": int(required_d_to_w),
            "required_m_to_d": int(required_m_to_d),
            "retailer_ship": int(retailer_ship),
            "retail_lost_sale": int(retail_lost_sale),
            "retail_shortage": int(shortage_current),
            "retailer_received": int(retail_arrival),
            "wholesaler_received": int(wholesale_arrival),
            "distributor_received": int(distributor_arrival),
            "manufacturer_received": int(manufacturer_arrival),
            "retail_stock": self.retailer.current_stock,
            "wholesale_stock": self.wholesaler.current_stock,
            "distributor_stock": self.distributor.current_stock,
            "manufacturer_stock": self.manufacturer.current_stock,
            "retail_in_transit": retail_in_transit,
            "wholesale_in_transit": wholesale_in_transit,
            "distributor_in_transit": distributor_in_transit,
            "manufacturer_in_transit": manufacturer_in_transit,
            "retailer_backlog": self.retailer_backlog,
            "wholesaler_backlog": self.wholesaler_backlog,
            "distributor_backlog": self.distributor_backlog,
            "manufacturer_backlog": self.manufacturer_backlog,
            "shipment_history": recent_shipment_history,
            "shipment_pipeline": self.shipment_pipeline,
            "next_shipment": next_shipment,
            "retailer_net_inventory": retailer_net_inventory,
            "wholesale_net_inventory": wholesale_net_inventory,
            "distributor_net_inventory": distributor_net_inventory,
            "manufacturer_net_inventory": manufacturer_net_inventory,
            "retailer_tau_state": int(retailer_tau_state),
            "wholesaler_tau_state": int(wholesaler_tau_state),
            "distributor_tau_state": int(distributor_tau_state),
            "manufacturer_tau_state": int(manufacturer_tau_state),
            "retailer_alpha": (self.retailer.alpha_history[-1] if self.retailer.alpha_history else None),
            "wholesaler_alpha": (self.wholesaler.alpha_history[-1] if self.wholesaler.alpha_history else None),
            "distributor_alpha": (self.distributor.alpha_history[-1] if self.distributor.alpha_history else None),
            "manufacturer_alpha": (self.manufacturer.alpha_history[-1] if self.manufacturer.alpha_history else None),
            "retailer_H": (getattr(self.retailer, "lead_balance_debug", {}).get("H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "retailer_q1H": (getattr(self.retailer, "lead_balance_debug", {}).get("q1H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "retailer_q2H": (getattr(self.retailer, "lead_balance_debug", {}).get("q2H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "retailer_tau_used": (getattr(self.retailer, "lead_balance_debug", {}).get("tau_used") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "retailer_mu_H": (getattr(self.retailer, "lead_balance_debug", {}).get("mu_H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "retailer_sigma_H": (getattr(self.retailer, "lead_balance_debug", {}).get("sigma_H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "retailer_alpha_dbg": (getattr(self.retailer, "lead_balance_debug", {}).get("alpha") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "retailer_target_total": (getattr(self.retailer, "lead_balance_debug", {}).get("target_total") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "retailer_supply_position": (getattr(self.retailer, "lead_balance_debug", {}).get("supply_position") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "retailer_remainder": (getattr(self.retailer, "lead_balance_debug", {}).get("remainder") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "retailer_order_dbg": (getattr(self.retailer, "lead_balance_debug", {}).get("order") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "wholesaler_H": (getattr(self.wholesaler, "lead_balance_debug", {}).get("H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "wholesaler_q1H": (getattr(self.wholesaler, "lead_balance_debug", {}).get("q1H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "wholesaler_q2H": (getattr(self.wholesaler, "lead_balance_debug", {}).get("q2H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "wholesaler_tau_used": (getattr(self.wholesaler, "lead_balance_debug", {}).get("tau_used") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "wholesaler_mu_H": (getattr(self.wholesaler, "lead_balance_debug", {}).get("mu_H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "wholesaler_sigma_H": (getattr(self.wholesaler, "lead_balance_debug", {}).get("sigma_H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "wholesaler_alpha_dbg": (getattr(self.wholesaler, "lead_balance_debug", {}).get("alpha") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "wholesaler_target_total": (getattr(self.wholesaler, "lead_balance_debug", {}).get("target_total") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "wholesaler_supply_position": (getattr(self.wholesaler, "lead_balance_debug", {}).get("supply_position") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "wholesaler_remainder": (getattr(self.wholesaler, "lead_balance_debug", {}).get("remainder") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "wholesaler_order_dbg": (getattr(self.wholesaler, "lead_balance_debug", {}).get("order") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "distributor_H": (getattr(self.distributor, "lead_balance_debug", {}).get("H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "distributor_q1H": (getattr(self.distributor, "lead_balance_debug", {}).get("q1H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "distributor_q2H": (getattr(self.distributor, "lead_balance_debug", {}).get("q2H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "distributor_tau_used": (getattr(self.distributor, "lead_balance_debug", {}).get("tau_used") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "distributor_mu_H": (getattr(self.distributor, "lead_balance_debug", {}).get("mu_H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "distributor_sigma_H": (getattr(self.distributor, "lead_balance_debug", {}).get("sigma_H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "distributor_alpha_dbg": (getattr(self.distributor, "lead_balance_debug", {}).get("alpha") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "distributor_target_total": (getattr(self.distributor, "lead_balance_debug", {}).get("target_total") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "distributor_supply_position": (getattr(self.distributor, "lead_balance_debug", {}).get("supply_position") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "distributor_remainder": (getattr(self.distributor, "lead_balance_debug", {}).get("remainder") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "distributor_order_dbg": (getattr(self.distributor, "lead_balance_debug", {}).get("order") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "manufacturer_H": (getattr(self.manufacturer, "lead_balance_debug", {}).get("H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "manufacturer_q1H": (getattr(self.manufacturer, "lead_balance_debug", {}).get("q1H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "manufacturer_q2H": (getattr(self.manufacturer, "lead_balance_debug", {}).get("q2H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "manufacturer_tau_used": (getattr(self.manufacturer, "lead_balance_debug", {}).get("tau_used") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "manufacturer_mu_H": (getattr(self.manufacturer, "lead_balance_debug", {}).get("mu_H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "manufacturer_sigma_H": (getattr(self.manufacturer, "lead_balance_debug", {}).get("sigma_H") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "manufacturer_alpha_dbg": (getattr(self.manufacturer, "lead_balance_debug", {}).get("alpha") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "manufacturer_target_total": (getattr(self.manufacturer, "lead_balance_debug", {}).get("target_total") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "manufacturer_supply_position": (getattr(self.manufacturer, "lead_balance_debug", {}).get("supply_position") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "manufacturer_remainder": (getattr(self.manufacturer, "lead_balance_debug", {}).get("remainder") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
            "manufacturer_order_dbg": (getattr(self.manufacturer, "lead_balance_debug", {}).get("order") if hasattr(self, 'strategy') and self.strategy=='lead_time_balance' else None),
        })
        retail_order_q = self.retailer.order_history[-1] if len(self.retailer.order_history) > 0 else 0
        wholesale_order_q = self.wholesaler.order_history[-1] if len(self.wholesaler.order_history) > 0 else 0
        distributor_order_q = self.distributor.order_history[-1] if len(self.distributor.order_history) > 0 else 0
        manufacturer_order_q = self.manufacturer.order_history[-1] if len(self.manufacturer.order_history) > 0 else 0
        
        retail_cost = self.retailer.calculate_periodic_cost(retailer_net_inventory, retail_order_q)
        if getattr(self, 'lost_sale', False):
            retail_cost += float(self.retailer.c_u) * float(retail_lost_sale)
        self.retailer.add_period_cost(retail_cost)
        wholesale_cost = self.wholesaler.calculate_periodic_cost(wholesale_net_inventory, wholesale_order_q)
        self.wholesaler.add_period_cost(wholesale_cost)
        distributor_cost = self.distributor.calculate_periodic_cost(distributor_net_inventory, distributor_order_q)
        self.distributor.add_period_cost(distributor_cost)
        manufacturer_cost = self.manufacturer.calculate_periodic_cost(manufacturer_net_inventory, manufacturer_order_q)
        self.manufacturer.add_period_cost(manufacturer_cost)
        self.weekly_data[-1].update({
            "retail_period_cost": retail_cost,
            "wholesale_period_cost": wholesale_cost,
            "distributor_period_cost": distributor_cost,
            "manufacturer_period_cost": manufacturer_cost,
            "retail_shortage": int(shortage_current),
        })
        self.retailer.tau_state = retailer_tau_state
        self.wholesaler.tau_state = wholesaler_tau_state
        self.distributor.tau_state = distributor_tau_state
        self.manufacturer.tau_state = manufacturer_tau_state
        print(f"Wek {week:2d} | Retailer Demand: {int(round(retail_demand)):6d} | Retailer Order: {int(round(retail_order)):6d} | Retailer Inventory: {int(round(self.retailer.current_stock)):6d}")

    def generate_offline_demand_sample(self, sample_size: int = 20) -> list:
        """Generate offline demand sample for mean/variance estimation."""
        samples = []
        for _ in range(sample_size):
            dist = self.demand_dist
            prm = self.demand_params or {}
            x = 0.0
            if dist == "uniform":
                low = float(prm.get("low", 0.0))
                high = float(prm.get("high", 8.0))
                x = np.random.uniform(low, high)
            elif dist == "normal":
                mu = float(prm.get("mu", 4.0))
                sigma = float(prm.get("sigma", 2.0))
                x = np.random.normal(mu, max(sigma, 1e-6))
            elif dist == "poisson":
                lam = float(prm.get("lam", 4.0))
                x = np.random.poisson(max(lam, 1e-6))
            elif dist == "exponential":
                lam = float(prm.get("lam", 0.25))
                scale = 1.0 / max(lam, 1e-6)
                x = np.random.exponential(scale)
            else:
                x = np.random.uniform(0.0, 8.0)
            demand = int(round(max(0.0, float(x))))
            samples.append(demand)
        return samples

    def generate_retailer_demand(self, week: int) -> int:
        dist = self.demand_dist
        prm = self.demand_params or {}
        x = 0.0
        if dist == "uniform":
            low = float(prm.get("low", 0.0))
            high = float(prm.get("high", 8.0))
            x = np.random.uniform(low, high)
        elif dist == "normal":
            mu = float(prm.get("mu", 4.0))
            sigma = float(prm.get("sigma", 2.0))
            x = np.random.normal(mu, max(sigma, 1e-6))
        elif dist == "poisson":
            lam = float(prm.get("lam", 4.0))
            x = np.random.poisson(max(lam, 1e-6))
        elif dist == "exponential":
            lam = float(prm.get("lam", 0.25))
            scale = 1.0 / max(lam, 1e-6)
            x = np.random.exponential(scale)
        else:
            x = np.random.uniform(0.0, 8.0)
        demand = int(round(max(0.0, float(x))))
        
        if hasattr(self, 'global_demand_history'):
            self.global_demand_history.append(demand)
        
        return demand
    
    def calculate_bullwhip_effect(self) -> pd.DataFrame:
        roles = [self.retailer, self.wholesaler, self.distributor, self.manufacturer]
        metrics = []
        
        demand_variance = np.var(self.retailer.demand_history)
        
        for role in roles:
            order_variance = np.var(role.order_history)
            bullwhip_ratio = order_variance / demand_variance if demand_variance > 0 else np.nan
            metrics.append({
                "Role": role.role_name,
                "Demand Variance": round(np.var(role.demand_history), 2),
                "Order Variance": round(order_variance, 2),
                "Bullwhip Effect Ratio": round(bullwhip_ratio, 2) if not np.isnan(bullwhip_ratio) else "No Data"
            })
        
        return pd.DataFrame(metrics)
    
    def run_simulation(self):
        for role in [self.retailer, self.wholesaler, self.distributor, self.manufacturer]:
            offline_samples = self.generate_offline_demand_sample(sample_size=20)
            role.fixed_mu_single = float(np.mean(offline_samples))
            role.fixed_sigma_single = float(np.std(offline_samples, ddof=1)) if len(offline_samples) > 1 else 0.0
            if self.verbose:
                print(f"{role.role_name}: Generated 20 offline demand samples: {offline_samples}")
                print(f"{role.role_name}: Fixed mean (μ): {role.fixed_mu_single:.4f}, Fixed std (σ): {role.fixed_sigma_single:.4f}")
        
        if self.verbose:
            print("="*80)
            print("Beer Game Simulation")
            print(f"Simulation Weeks: {self.total_weeks} weeks | Shipment Lead Time: {self.ship_lead_time} weeks | Manufacturer Production Lead Time: {self.prod_lead_time} weeks")
            print(f"Cost Parameters: c_o={self.c_o}, c_u={self.c_u} | Demand Distribution: Uniform U(0,8) | q1={self.q1}, q2={self.q2}")
            print(f"Strategy: {self.strategy}")
            try:
                print(
                    "Each Role q Parameters: "
                    f"Retailer(q1={getattr(self.retailer,'q1',None)}, q2={getattr(self.retailer,'q2',None)}) | "
                    f"Wholesaler(q1={getattr(self.wholesaler,'q1',None)}, q2={getattr(self.wholesaler,'q2',None)}) | "
                    f"Distributor(q1={getattr(self.distributor,'q1',None)}, q2={getattr(self.distributor,'q2',None)}) | "
                    f"Manufacturer(q1={getattr(self.manufacturer,'q1',None)}, q2={getattr(self.manufacturer,'q2',None)})"
                )
            except Exception as e:
                print(f"Note: Problem occurred when printing each role's q parameters: {e}")
            print("="*80)
        
        for week in range(1, self.total_weeks + 1):
            self.run_week(week)
        
        total_costs = {
            "Retailer": self.retailer.calculate_total_cost(),
            "Wholesaler": self.wholesaler.calculate_total_cost(),
            "Distributor": self.distributor.calculate_total_cost(),
            "Manufacturer": self.manufacturer.calculate_total_cost()
        }
        
        if self.verbose:
            print("\n" + "="*80)
            print("Total Cost Statistics for Each Role")
            print("="*80)
            for role, cost in total_costs.items():
                print(f"{role}: {cost:.2f}")
        
        bullwhip_df = self.calculate_bullwhip_effect()
        if self.verbose:
            print("\n" + "="*80)
            print("Bullwhip Effect Metrics")
            print("="*80)
            print(bullwhip_df.to_string(index=False))
        
        summary = {
            "params": {
                "total_weeks": self.total_weeks,
                "retailer_lead_time": self.retailer_lead_time,
                "wholesaler_lead_time": self.wholesaler_lead_time,
                "distributor_lead_time": self.distributor_lead_time,
                "manufacturer_lead_time": self.manufacturer_lead_time,
                "c_o": self.c_o,
                "c_u": self.c_u,
                "q1": self.retailer.q1,
                "q2": self.retailer.q2,
                "roles_q": {
                    "Retailer": {"q1": getattr(self.retailer, "q1", None), "q2": getattr(self.retailer, "q2", None)},
                    "Wholesaler": {"q1": getattr(self.wholesaler, "q1", None), "q2": getattr(self.wholesaler, "q2", None)},
                    "Distributor": {"q1": getattr(self.distributor, "q1", None), "q2": getattr(self.distributor, "q2", None)},
                    "Manufacturer": {"q1": getattr(self.manufacturer, "q1", None), "q2": getattr(self.manufacturer, "q2", None)},
                },
                "mu": self.retailer.mu,
                "sigma": self.retailer.sigma,
                # "demand_window": self.demand_window,
                "retailer_capacity": self.retailer_capacity,
                "wholesaler_capacity": self.wholesaler_capacity,
                "distributor_capacity": self.distributor_capacity,
                "manufacturer_capacity": self.manufacturer_capacity,
                "demand_dist": self.demand_dist,
                "demand_params": self.demand_params,
            },
            "total_costs": total_costs,
            "bullwhip_df": bullwhip_df,
        }
        return summary
    
# ==============================================================================
def launch_ui():
    retailer_lead_time = 2
    wholesaler_lead_time = 2
    distributor_lead_time = 2
    manufacturer_lead_time = 1
    
    simulator = BeerGameSimulator(
        total_weeks=200, 
        c_o=0.5, 
        c_u=1.0,
        retailer_lead_time=retailer_lead_time,
        wholesaler_lead_time=wholesaler_lead_time,
        distributor_lead_time=distributor_lead_time,
        manufacturer_lead_time=manufacturer_lead_time
    )
    summary = simulator.run_simulation()

    root = tk.Tk()
    
    frame_params = ttk.LabelFrame(root, text="Parameter Information", padding=10)
    frame_params.pack(fill="x", padx=10, pady=10)

    p = summary["params"]
    params_text = (
        f"Simulation Weeks: {p['total_weeks']}\n"
        f"Lead Times: Retailer={p['retailer_lead_time']}, Wholesaler={p['wholesaler_lead_time']}, "
        f"Distributor={p['distributor_lead_time']}, Manufacturer={p['manufacturer_lead_time']}\n"
        f"Cost Parameters: c_o={p['c_o']}, c_u={p['c_u']}\n"
        f"Strategy Parameters: q1={p['q1']}, q2={p['q2']}, mu={p['mu']:.2f}, sigma={p['sigma']:.2f}"
    )
    ttk.Label(frame_params, text=params_text, anchor="w").pack(fill="x")

    frame_costs = ttk.LabelFrame(root, text="Total Cost for Each Role", padding=10)
    frame_costs.pack(fill="x", padx=10, pady=10)

    tree_costs = ttk.Treeview(frame_costs, columns=("role", "cost"), show="headings", height=5)
    tree_costs.heading("role", text="Role")
    tree_costs.heading("cost", text="Total Cost")
    tree_costs.column("role", width=120)
    tree_costs.column("cost", width=120)
    tree_costs.pack(fill="x")

    for role, cost in summary["total_costs"].items():
        tree_costs.insert("", "end", values=(role, f"{cost:.2f}"))

    # Bullwhip effect
    frame_bw = ttk.LabelFrame(root, text="Bullwhip Effect (Order Variance/Demand Variance)", padding=10)
    frame_bw.pack(fill="both", expand=True, padx=10, pady=10)

    tree_bw = ttk.Treeview(frame_bw, columns=("Role", "Demand Variance", "Order Variance", "Bullwhip Effect Ratio"), show="headings", height=8)
    for col in ("Role", "Demand Variance", "Order Variance", "Bullwhip Effect Ratio"):
        tree_bw.heading(col, text=col)
        tree_bw.column(col, width=140)
    tree_bw.pack(fill="both", expand=True)

    for _, row in summary["bullwhip_df"].iterrows():
        tree_bw.insert("", "end", values=(row["Role"], row["Demand Variance"], row["Order Variance"], row["Bullwhip Effect Ratio"]))

    # Chart file prompt
    frame_fig = ttk.LabelFrame(root, text="Generated Charts", padding=10)
    frame_fig.pack(fill="x", padx=10, pady=10)
    ttk.Label(frame_fig, text="\n".join(summary["figures"])) .pack(fill="x")

    # Refresh button: re-run simulation and update tables
    def refresh():
        new_sim = BeerGameSimulator(
            total_weeks=50, 
            c_o=0.5, 
            c_u=1.0,
            retailer_lead_time=retailer_lead_time,
            wholesaler_lead_time=wholesaler_lead_time,
            distributor_lead_time=distributor_lead_time,
            manufacturer_lead_time=manufacturer_lead_time
        )
        new_sum = new_sim.run_simulation()
        # Update parameters
        p2 = new_sum["params"]
        new_params_text = (
            f"Simulation Weeks: {p2['total_weeks']}\n"
            f"Lead Times: Retailer={p2['retailer_lead_time']}, Wholesaler={p2['wholesaler_lead_time']}, "
            f"Distributor={p2['distributor_lead_time']}, Manufacturer={p2['manufacturer_lead_time']}\n"
            f"Cost Parameters: c_o={p2['c_o']}, c_u={p2['c_u']}\n"
            f"Strategy Parameters: q1={p2['q1']}, q2={p2['q2']}, mu={p2['mu']:.2f}, sigma={p2['sigma']:.2f}"
        )
        for child in frame_params.winfo_children():
            if isinstance(child, ttk.Label):
                child.config(text=new_params_text)
        # Update cost table
        for item in tree_costs.get_children():
            tree_costs.delete(item)
        for role, cost in new_sum["total_costs"].items():
            tree_costs.insert("", "end", values=(role, f"{cost:.2f}"))
        # Update bullwhip effect table
        for item in tree_bw.get_children():
            tree_bw.delete(item)
        for _, row in new_sum["bullwhip_df"].iterrows():
            tree_bw.insert("", "end", values=(row["Role"], row["Demand Variance"], row["Order Variance"], row["Bullwhip Effect Ratio"]))
        # Update chart list
        for child in frame_fig.winfo_children():
            if isinstance(child, ttk.Label):
                child.config(text="\n".join(new_sum["figures"]))

    ttk.Button(root, text="Refresh Simulation", command=refresh).pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    launch_ui()
