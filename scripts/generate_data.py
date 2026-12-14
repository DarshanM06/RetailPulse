"""
RetailPulse - Synthetic Retail Sales Dataset Generator
Generates realistic, reproducible retail transaction data for Hadoop HDFS ingestion,
MapReduce analytics, and Customer Behaviour Segmentation (RFM + K-Means).
"""

import os
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

def generate_retail_dataset(output_path: str, num_records: int = 6000, seed: int = 42):
    """
    Generates a synthetic retail transaction dataset.
    
    Parameters:
        output_path (str): Destination file path for retail_sales.csv.
        num_records (int): Total transaction records (>= 5,000).
        seed (int): Fixed random seed for complete reproducibility.
    """
    np.random.seed(seed)
    random.seed(seed)
    
    # 1. Product Catalog by Category with Realistic Price Ranges (USD)
    catalog = {
        "Electronics": [
            ("Wireless Headphones", 45.0, 180.0),
            ("Smartphone", 299.0, 999.0),
            ("4K Ultra HD TV", 350.0, 1200.0),
            ("Bluetooth Speaker", 25.0, 120.0),
            ("Laptop Pro 15", 650.0, 1850.0),
            ("USB-C Fast Charger", 15.0, 45.0),
            ("Mechanical Keyboard", 50.0, 160.0),
            ("Gaming Mouse", 30.0, 95.0),
        ],
        "Clothing": [
            ("Denim Jacket", 40.0, 110.0),
            ("Cotton T-Shirt", 12.0, 35.0),
            ("Slim Fit Jeans", 30.0, 85.0),
            ("Running Shoes", 55.0, 160.0),
            ("Winter Parka", 90.0, 250.0),
            ("Formal Oxford Shirt", 28.0, 75.0),
            ("Athletic Hoodie", 35.0, 90.0),
            ("Woolen Scarf", 15.0, 45.0),
        ],
        "Grocery": [
            ("Organic Whole Milk 1L", 2.5, 4.5),
            ("Artisan Sourdough Bread", 3.0, 6.0),
            ("Arabica Coffee Beans 500g", 12.0, 24.0),
            ("Greek Extra Virgin Olive Oil 750ml", 14.0, 28.0),
            ("Almond Butter 350g", 6.5, 12.0),
            ("Organic Brown Eggs 12pk", 4.0, 7.5),
            ("Wild Basmati Rice 2kg", 7.0, 15.0),
            ("Dark Chocolate Bar 85%", 2.8, 6.5),
        ],
        "Furniture": [
            ("Ergonomic Mesh Office Chair", 120.0, 380.0),
            ("Solid Oak Coffee Table", 95.0, 320.0),
            ("Adjustable Standing Desk", 250.0, 650.0),
            ("Floor Reading Lamp", 35.0, 110.0),
            ("Bookshelf 5-Tier", 65.0, 220.0),
            ("Memory Foam Mattress Queen", 280.0, 750.0),
            ("Dining Table Set 4-Seater", 220.0, 580.0),
            ("Storage Ottoman", 45.0, 130.0),
        ]
    }
    
    categories = list(catalog.keys())
    # Category weights reflect common retail distribution
    category_weights = [0.28, 0.32, 0.25, 0.15]
    
    # 2. Customer Base (>= 500 unique customers)
    num_customers = 650
    customer_pool = [f"CUST-{1000 + i}" for i in range(num_customers)]
    
    # Customer frequency tiers (Pareto distribution: small segment buys frequently)
    cust_weights = np.random.pareto(a=2.5, size=num_customers)
    cust_weights /= cust_weights.sum()
    
    # 3. Geographic Markets
    countries = ["United States", "United Kingdom", "Germany", "France", "Canada", "Australia", "India"]
    country_weights = [0.42, 0.18, 0.12, 0.09, 0.08, 0.06, 0.05]
    
    # Assign persistent home country to each customer
    customer_country_map = {
        c: np.random.choice(countries, p=country_weights) for c in customer_pool
    }
    
    # 4. Temporal Distribution (Jan 01, 2025 to Dec 31, 2025)
    start_date = datetime(2025, 1, 1, 8, 0, 0)
    end_date = datetime(2025, 12, 31, 21, 0, 0)
    date_delta_seconds = int((end_date - start_date).total_seconds())
    
    # Generate records
    rows = []
    invoice_seq = 100000
    
    for i in range(num_records):
        cust_id = np.random.choice(customer_pool, p=cust_weights)
        country = customer_country_map[cust_id]
        
        # Pick category & product
        cat = np.random.choice(categories, p=category_weights)
        product_info = random.choice(catalog[cat])
        prod_name, min_price, max_price = product_info
        
        # Realistic quantity: Grocery (1-8), Clothing (1-4), Electronics (1-2), Furniture (1-2)
        if cat == "Grocery":
            qty = int(np.random.choice([1, 2, 3, 4, 5, 6, 8], p=[0.25, 0.30, 0.20, 0.12, 0.08, 0.03, 0.02]))
        elif cat == "Clothing":
            qty = int(np.random.choice([1, 2, 3, 4], p=[0.55, 0.28, 0.12, 0.05]))
        else:
            qty = int(np.random.choice([1, 2, 3], p=[0.75, 0.20, 0.05]))
            
        unit_price = round(random.uniform(min_price, max_price), 2)
        
        # Random timestamp
        random_seconds = random.randint(0, date_delta_seconds)
        invoice_dt = start_date + timedelta(seconds=random_seconds)
        invoice_date_str = invoice_dt.strftime("%Y-%m-%d %H:%M:%S")
        
        # Invoices can bundle items or be distinct
        inv_id = f"INV-{invoice_seq + (i // 2)}"
        
        rows.append({
            "InvoiceID": inv_id,
            "CustomerID": cust_id,
            "Product": prod_name,
            "Category": cat,
            "Quantity": qty,
            "UnitPrice": unit_price,
            "InvoiceDate": invoice_date_str,
            "Country": country
        })
        
    df = pd.DataFrame(rows)
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    
    # Print dataset verification metrics
    print(f"=== RetailPulse Dataset Generation Complete ===")
    print(f"Destination: {output_path}")
    print(f"Total Transactions: {len(df):,}")
    print(f"Unique Customers: {df['CustomerID'].nunique()}")
    print(f"Unique Invoices: {df['InvoiceID'].nunique()}")
    print(f"Categories: {df['Category'].unique().tolist()}")
    print(f"Unique Products: {df['Product'].nunique()}")
    print(f"Countries: {df['Country'].unique().tolist()}")
    print(f"Date Range: {df['InvoiceDate'].min()} to {df['InvoiceDate'].max()}")
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    print(f"Total Gross Revenue: ${df['Revenue'].sum():,.2f}")
    print(f"Average Order Value: ${df['Revenue'].mean():.2f}")
    print("Sample Rows:")
    print(df.head(3).to_string(index=False))

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    target_csv = os.path.join(project_root, "data", "retail_sales.csv")
    generate_retail_dataset(target_csv, num_records=6000, seed=42)
