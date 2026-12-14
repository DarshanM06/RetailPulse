#!/usr/bin/env python3
"""
RetailPulse - Job 1: Category-wise Sales Analysis (Reducer)
Aggregates sales revenue by product category from sorted mapper outputs.
Emits: Category\tTotalRevenue
"""

import sys

def main():
    current_category = None
    total_sales = 0.0

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split('\t')
        if len(parts) != 2:
            continue
        
        category, sales_str = parts
        try:
            sales = float(sales_str)
        except ValueError:
            continue

        if current_category == category:
            total_sales += sales
        else:
            if current_category is not None:
                print(f"{current_category}\t{total_sales:.2f}")
            current_category = category
            total_sales = sales

    # Output final accumulated category
    if current_category is not None:
        print(f"{current_category}\t{total_sales:.2f}")

if __name__ == "__main__":
    main()
