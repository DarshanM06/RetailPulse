#!/usr/bin/env python3
"""
RetailPulse - Job 2: Country-wise Transaction Analysis (Reducer)
Aggregates total transaction count by country from sorted mapper output.
Emits: Country\tTransactionCount
"""

import sys

def main():
    current_country = None
    total_count = 0

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split('\t')
        if len(parts) != 2:
            continue
        
        country, count_str = parts
        try:
            count = int(count_str)
        except ValueError:
            continue

        if current_country == country:
            total_count += count
        else:
            if current_country is not None:
                print(f"{current_country}\t{total_count}")
            current_country = country
            total_count = count

    if current_country is not None:
        print(f"{current_country}\t{total_count}")

if __name__ == "__main__":
    main()
