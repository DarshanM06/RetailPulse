#!/usr/bin/env python3
"""
RetailPulse - Job 3: Product-wise Sales Analysis (Mapper)
Reads CSV transaction records from stdin, extracts Product, Quantity, UnitPrice,
calculates line revenue, and emits: Product\tRevenue
"""

import sys
import csv

def main():
    reader = csv.reader(sys.stdin)
    for row in reader:
        if not row or len(row) < 8:
            continue
        
        # Skip header record
        if row[0].strip().lower() in ("invoiceid", "invoice_id"):
            continue
        
        try:
            product = row[2].strip()
            quantity = float(row[4].strip())
            unit_price = float(row[5].strip())
            
            if quantity <= 0 or unit_price <= 0:
                continue
                
            sales = quantity * unit_price
            print(f"{product}\t{sales:.2f}")
        except (ValueError, IndexError):
            continue

if __name__ == "__main__":
    main()
