#!/usr/bin/env python3
"""
RetailPulse - Job 1: Category-wise Sales Analysis (Mapper)
Reads CSV transaction records from stdin, parses Category, Quantity, UnitPrice,
calculates line revenue, and emits: Category\tRevenue
"""

import sys
import csv

def main():
    reader = csv.reader(sys.stdin)
    for row in reader:
        # Validate row length and skip malformed records
        if not row or len(row) < 8:
            continue
        
        # Skip header record
        if row[0].strip().lower() in ("invoiceid", "invoice_id"):
            continue
        
        try:
            category = row[3].strip()
            quantity = float(row[4].strip())
            unit_price = float(row[5].strip())
            
            # Filter non-positive values
            if quantity <= 0 or unit_price <= 0:
                continue
                
            sales = quantity * unit_price
            # Emit key \t value
            print(f"{category}\t{sales:.2f}")
        except (ValueError, IndexError):
            # Gracefully ignore parsing errors
            continue

if __name__ == "__main__":
    main()
