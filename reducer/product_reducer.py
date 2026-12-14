#!/usr/bin/env python3
"""
RetailPulse - Job 3: Product-wise Sales Analysis (Reducer)
Aggregates total sales revenue by product name from sorted mapper output.
Emits: Product\tTotalRevenue
"""

import sys

def main():
    current_product = None
    total_sales = 0.0

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split('\t')
        if len(parts) != 2:
            continue
        
        product, sales_str = parts
        try:
            sales = float(sales_str)
        except ValueError:
            continue

        if current_product == product:
            total_sales += sales
        else:
            if current_product is not None:
                print(f"{current_product}\t{total_sales:.2f}")
            current_product = product
            total_sales = sales

    if current_product is not None:
        print(f"{current_product}\t{total_sales:.2f}")

if __name__ == "__main__":
    main()
