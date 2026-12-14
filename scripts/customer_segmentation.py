"""
RetailPulse - Customer Segmentation via RFM Analysis & K-Means Clustering
Extracts Recency, Frequency, Monetary (RFM) metrics from retail transactions,
scales features with StandardScaler, performs K-Means (k=4), and interprets segments.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from pathlib import Path

def perform_customer_segmentation(data_csv: str, output_dir: str):
    """
    Executes RFM feature engineering, standard scaling, K-Means clustering,
    cluster characterization, and exports CSV results and diagnostic plots.
    """
    print("=== Step 1: Loading Transaction Dataset ===")
    df = pd.read_csv(data_csv)
    print(f"Loaded {len(df):,} transactions from {data_csv}")

    # Calculate line item revenue and convert date
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    # Reference date for recency calculation (day after latest observed transaction)
    snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)
    print(f"Snapshot Reference Date for Recency: {snapshot_date.strftime('%Y-%m-%d %H:%M:%S')}")

    print("=== Step 2: Computing Customer-Level RFM Metrics ===")
    rfm = df.groupby("CustomerID").agg(
        Recency=("InvoiceDate", lambda d: (snapshot_date - d.max()).days),
        Frequency=("InvoiceID", "nunique"),
        Monetary=("Revenue", "sum")
    ).reset_index()

    # Round monetary value to 2 decimal places
    rfm["Monetary"] = rfm["Monetary"].round(2)
    print(f"Total Unique Customers Aggregated: {len(rfm):,}")
    print(rfm.describe().round(2))

    print("=== Step 3: Feature Scaling via StandardScaler ===")
    features = ["Recency", "Frequency", "Monetary"]
    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(rfm[features])

    print("=== Step 4: Fitting K-Means Clustering Model (k=4) ===")
    # Exact specification requested: KMeans(n_clusters=4, random_state=42, n_init=10)
    kmeans = KMeans(
        n_clusters=4,
        random_state=42,
        n_init=10
    )
    rfm["Cluster"] = kmeans.fit_predict(rfm_scaled)

    # Characterize clusters dynamically by calculating RFM cluster means
    cluster_profile = rfm.groupby("Cluster").agg(
        Mean_Recency=("Recency", "mean"),
        Mean_Frequency=("Frequency", "mean"),
        Mean_Monetary=("Monetary", "mean"),
        Count=("CustomerID", "count")
    ).round(2)
    print("\nCluster RFM Profile Summary:")
    print(cluster_profile)

    # Assign business-interpretable segment labels based on dynamic RFM centroid rank
    # Champions: Low Recency (recent), High Frequency, High Monetary
    # Loyal Spenders: Moderate Recency, Moderate/High Frequency, High Monetary
    # At-Risk / Lapsed: High Recency (haven't purchased recently), Moderate Monetary
    # Low-Frequency / Occasional: High Recency or Low Frequency, Low Monetary
    
    # Rank clusters by Monetary + Frequency - Recency (higher score = better customer)
    # Using normalized rank
    rfm_ranks = cluster_profile.copy()
    rfm_ranks["Score"] = (
        rfm_ranks["Mean_Monetary"].rank(ascending=True) +
        rfm_ranks["Mean_Frequency"].rank(ascending=True) -
        rfm_ranks["Mean_Recency"].rank(ascending=True)
    )
    sorted_clusters = rfm_ranks["Score"].sort_values(ascending=False).index.tolist()
    
    label_map = {
        sorted_clusters[0]: "Champions (High Value, Highly Active)",
        sorted_clusters[1]: "Loyal Customers (Consistent, Moderate Spend)",
        sorted_clusters[2]: "At-Risk / Lapsed (Inactive, Formerly Valuable)",
        sorted_clusters[3]: "Low-Frequency / Occasional (Infrequent, Low Spend)"
    }
    
    rfm["Segment_Label"] = rfm["Cluster"].map(label_map)
    print("\nSegment Distribution:")
    print(rfm["Segment_Label"].value_counts())

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Export customer segmentation CSV
    csv_out = os.path.join(output_dir, "customer_segments.csv")
    rfm.to_csv(csv_out, index=False)
    print(f"\nSaved segmentation results to: {csv_out}")

    print("=== Step 5: Generating Customer Segmentation Visualizations ===")
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # 1. Scatter Plot: Recency vs Monetary with Cluster Hue and Frequency Size
    palette = sns.color_palette("tab10", 4)
    sns.scatterplot(
        data=rfm,
        x="Recency",
        y="Monetary",
        hue="Cluster",
        size="Frequency",
        sizes=(30, 250),
        palette=palette,
        alpha=0.75,
        ax=axes[0]
    )
    axes[0].set_title("Customer Segmentation: Recency vs Monetary Spend", fontsize=13, fontweight="bold")
    axes[0].set_xlabel("Recency (Days Since Last Purchase)", fontsize=11)
    axes[0].set_ylabel("Monetary Value ($)", fontsize=11)
    axes[0].legend(title="Cluster / Freq", bbox_to_anchor=(1.02, 1), loc="upper left")

    # 2. Scatter Plot: Frequency vs Monetary
    sns.scatterplot(
        data=rfm,
        x="Frequency",
        y="Monetary",
        hue="Segment_Label",
        palette="viridis",
        alpha=0.8,
        s=70,
        ax=axes[1]
    )
    axes[1].set_title("Customer Segmentation: Frequency vs Monetary Spend", fontsize=13, fontweight="bold")
    axes[1].set_xlabel("Frequency (Unique Invoices)", fontsize=11)
    axes[1].set_ylabel("Monetary Value ($)", fontsize=11)
    axes[1].legend(title="Segment Category", bbox_to_anchor=(1.02, 1), loc="upper left")

    plt.tight_layout()
    img_out = os.path.join(output_dir, "customer_segmentation.png")
    plt.savefig(img_out, dpi=300)
    plt.close()
    print(f"Saved segmentation visualization to: {img_out}")

    return rfm

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    data_file = os.path.join(project_root, "data", "retail_sales.csv")
    results_dir = os.path.join(project_root, "results")
    perform_customer_segmentation(data_file, results_dir)


