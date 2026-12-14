#!/usr/bin/env python3
"""
RetailPulse - Job 2: Country-wise Transaction Analysis (Mapper)
Reads CSV transaction records from stdin, extracts Country, and emits: Country\t1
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
            country = row[7].strip()
            if country:
                print(f"{country}\t1")
        except IndexError:
            continue

if __name__ == "__main__":
    main()
