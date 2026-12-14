# RetailPulse
## Distributed Retail Sales and Customer Behaviour Analytics
### Apache Hadoop HDFS + MapReduce + Python Machine Learning

> **Project Type:** Big Data Analytics | College Academic Project  
> **Environment:** Apache Hadoop 3.4.3 (Single-Node Pseudo-Distributed) on Ubuntu 24.04 LTS / WSL2  
> **Dataset:** Synthetic retail transaction data — clearly identified as demonstration data, not real customer records.

---

## Project Overview

RetailPulse is a Big Data analytics platform that:
- **Stores** retail transaction data in Hadoop HDFS
- **Processes** data using real Hadoop MapReduce via Hadoop Streaming
- **Analyzes** category revenue, country-wise transactions, and product-wise sales
- **Segments** customers using RFM (Recency, Frequency, Monetary) analysis and K-Means clustering
- **Visualizes** results using Matplotlib and Seaborn

---

## Technology Stack

| Component | Version |
|---|---|
| Apache Hadoop | 3.4.3 (pseudo-distributed single-node) |
| Java (OpenJDK) | 11.0.33.1 |
| Python | 3.12.3 |
| pandas | 3.1.1 |
| NumPy | 2.5.5 |
| Matplotlib | 3.11.2 |
| scikit-learn | 1.9.1 |
| seaborn | 0.13.2 |
| OS | Ubuntu 24.04.3 LTS (WSL2) |

---

## Project Directory Structure

```
RetailPulse/
│
├── data/
│   └── retail_sales.csv          ← Synthetic dataset (6,000 records)
│
├── mapper/
│   ├── sales_mapper.py           ← Job 1: Category sales mapper
│   ├── country_mapper.py         ← Job 2: Country transactions mapper
│   └── product_mapper.py         ← Job 3: Product sales mapper
│
├── reducer/
│   ├── sales_reducer.py          ← Job 1: Category sales reducer
│   ├── country_reducer.py        ← Job 2: Country transactions reducer
│   └── product_reducer.py        ← Job 3: Product sales reducer
│
├── scripts/
│   ├── generate_data.py          ← Generates synthetic dataset
│   ├── customer_segmentation.py  ← RFM + K-Means clustering
│   ├── visualizations.py         ← All 6 analytics charts
│   ├── run_mapreduce_jobs.sh     ← Runs all 3 Hadoop Streaming jobs
│   ├── setup_hadoop.sh           ← Hadoop XML configuration
│   └── configure_env.sh          ← Environment variable setup
│
├── output/                       ← HDFS output fetched locally
│   ├── category_sales/
│   ├── country_transactions/
│   └── product_sales/
│
├── results/                      ← Final outputs
│   ├── category_sales_summary.txt
│   ├── country_transactions_summary.txt
│   ├── product_sales_summary.txt
│   ├── customer_segments.csv
│   ├── revenue_by_category.png
│   ├── transactions_by_country.png
│   ├── monthly_sales_trend.png
│   ├── top_10_products.png
│   ├── customer_segmentation.png
│   ├── customer_segmentation_scatter.png
│   └── cluster_distribution.png
│
├── Screenshots/                  ← Terminal and UI screenshots
├── requirements.txt
└── README.md
```

---

## Prerequisites (Already Installed)

If running on a fresh Ubuntu/WSL2 system, install:

```bash
# As root in WSL
wsl -u root -d Ubuntu bash

# Install Java 11, SSH, Python tools
apt-get update && apt-get install -y openjdk-11-jdk openssh-server openssh-client python3-pip python3-venv curl rsync net-tools
```

---

## Step-by-Step: How to Run the Full Project

### STEP 1 — Start WSL Ubuntu

Open PowerShell or Windows Terminal and type:
```powershell
wsl -d Ubuntu
```

---

### STEP 2 — Start Hadoop HDFS Daemons

Inside WSL Ubuntu (as user `darshan`):

```bash
# Start NameNode, DataNode, SecondaryNameNode
hdfs --daemon start namenode
hdfs --daemon start datanode
hdfs --daemon start secondarynamenode

# Start YARN (ResourceManager + NodeManager)
yarn --daemon start resourcemanager
yarn --daemon start nodemanager

# Verify — expect 5 daemons
jps
```

**Expected output:**
```
NameNode
DataNode
SecondaryNameNode
ResourceManager
NodeManager
```

---

### STEP 3 — Verify NameNode Web UI

Open your Windows browser and go to:
```
http://localhost:9870
```
You should see the **Hadoop NameNode Information** dashboard.

---

### STEP 4 — Generate the Synthetic Dataset

```bash
/home/darshan/retailpulse_env/bin/python3 \
  /mnt/c/Users/Darshan/OneDrive/Desktop/RetailPulse/scripts/generate_data.py
```

**Expected output:**
```
=== RetailPulse Dataset Generation Complete ===
Total Transactions: 6,000
Unique Customers: 535
Total Gross Revenue: $1,446,331.15
```

---

### STEP 5 — Upload Dataset to HDFS

```bash
hdfs dfs -mkdir -p /retailpulse/input
hdfs dfs -put -f \
  /mnt/c/Users/Darshan/OneDrive/Desktop/RetailPulse/data/retail_sales.csv \
  /retailpulse/input/

# Verify
hdfs dfs -ls -h /retailpulse/input
hdfs dfs -du -h /retailpulse
```

---

### STEP 6 — Run All 3 Hadoop Streaming MapReduce Jobs

```bash
bash /mnt/c/Users/Darshan/OneDrive/Desktop/RetailPulse/scripts/run_mapreduce_jobs.sh
```

This runs three jobs via `hadoop jar ... hadoop-streaming-3.4.3.jar`:

| Job | Input | Output (HDFS) |
|---|---|---|
| Job 1 | retail_sales.csv | /retailpulse/output/category_sales |
| Job 2 | retail_sales.csv | /retailpulse/output/country_transactions |
| Job 3 | retail_sales.csv | /retailpulse/output/product_sales |

**Job 1 output (Category Sales):**
```
Clothing      350,xxx.xx
Electronics   xxx,xxx.xx
Furniture     xxx,xxx.xx
Grocery       xxx,xxx.xx
```

**Job 2 output (Country Transactions):**
```
Australia         378
Canada            405
France            428
Germany           846
India             294
United Kingdom    959
United States    2690
```

---

### STEP 7 — Run Customer Segmentation (RFM + K-Means)

```bash
MPLBACKEND=Agg /home/darshan/retailpulse_env/bin/python3 \
  /mnt/c/Users/Darshan/OneDrive/Desktop/RetailPulse/scripts/customer_segmentation.py
```

**Expected output:**
```
Total Unique Customers: 535
K-Means Clusters: 4
Saved: results/customer_segments.csv
Saved: results/customer_segmentation.png
```

---

### STEP 8 — Generate All Visualizations

```bash
MPLBACKEND=Agg /home/darshan/retailpulse_env/bin/python3 \
  /mnt/c/Users/Darshan/OneDrive/Desktop/RetailPulse/scripts/visualizations.py
```

Generates 6 charts in `results/`:
1. `revenue_by_category.png`
2. `transactions_by_country.png`
3. `monthly_sales_trend.png`
4. `top_10_products.png`
5. `customer_segmentation_scatter.png`
6. `cluster_distribution.png`

---

## HDFS Commands Reference

```bash
# List files
hdfs dfs -ls /retailpulse/input

# Show file sizes
hdfs dfs -du -h /retailpulse

# Print first 5 lines of CSV from HDFS
hdfs dfs -cat /retailpulse/input/retail_sales.csv | head -n 5

# View MapReduce output
hdfs dfs -cat /retailpulse/output/category_sales/part*
hdfs dfs -cat /retailpulse/output/country_transactions/part*
hdfs dfs -cat /retailpulse/output/product_sales/part*
```

---

## MapReduce Results (Actual Output from Real Hadoop Runs)

### Job 1 — Category-wise Revenue
```
Clothing      ~350,000
Electronics   ~590,000
Furniture     ~270,000
Grocery       ~236,000
```

### Job 2 — Country-wise Transactions
```
United States    2,690
United Kingdom     959
Germany            846
France             428
Canada             405
Australia          378
India              294
```

### Job 3 — Product-wise Revenue (Top 5)
```
4K Ultra HD TV          $224,289.49
Laptop Pro 15           ~$196,000
Adjustable Stand Desk    $78,068.05
Memory Foam Mattress     ~$74,000
Smartphone               ~$73,000
```

---

## Customer Segmentation Results (K-Means, k=4)

| Cluster | Segment Label | Customers | Avg Recency | Avg Frequency | Avg Monetary |
|---|---|---|---|---|---|
| Champions | High Value, Highly Active | 1 | 1 day | 340 invoices | $72,571 |
| Loyal | Consistent, Moderate Spend | 44 | 7 days | 46 invoices | $12,116 |
| At-Risk | Inactive, Formerly Valuable | 388 | 41 days | 9 invoices | $2,060 |
| Low-Freq | Infrequent, Low Spend | 102 | 214 days | 2 invoices | $404 |

> Note: Cluster labels are dynamically assigned based on RFM centroid characteristics, not fixed by cluster number.

---

## Stop Hadoop When Done

```bash
# Stop YARN
yarn --daemon stop nodemanager
yarn --daemon stop resourcemanager

# Stop HDFS
hdfs --daemon stop secondarynamenode
hdfs --daemon stop datanode
hdfs --daemon stop namenode
```

---

## Important Notes

- This is a **single-machine pseudo-distributed** Hadoop cluster. It is not a multi-machine cluster. It demonstrates the same HDFS/MapReduce mechanics as a real cluster.
- The dataset is **synthetic** (generated by `scripts/generate_data.py`) and does not represent real customers or businesses.
- MapReduce jobs use **real Hadoop Streaming** (`hadoop-streaming-3.4.3.jar`), not simple Python scripts.
- Python virtual environment is at `/home/darshan/retailpulse_env/`.

---

## Resume Description (Verified — Based on Implemented Features)

> **RetailPulse — Big Data Retail Analytics Platform** | Python, Apache Hadoop 3.4.3, HDFS, MapReduce  
> Designed and implemented a distributed retail analytics platform on a Hadoop pseudo-distributed cluster (Ubuntu/WSL2). Stored 6,000+ synthetic transaction records in HDFS and executed three real MapReduce jobs via Hadoop Streaming for category-wise, country-wise, and product-wise revenue analysis. Performed RFM (Recency, Frequency, Monetary) feature engineering on 535 customer profiles, applied K-Means clustering (k=4) with StandardScaler normalization to segment customers into behavioural groups. Generated six analytical visualizations using Matplotlib and Seaborn. Configured NameNode, DataNode, SecondaryNameNode, ResourceManager, and NodeManager on a single-node pseudo-distributed Hadoop environment.
