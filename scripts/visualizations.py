"""
RetailPulse - Visual Analytics & Reporting Suite
Generates 6 production-grade analytical charts:
1. Total revenue by category
2. Total transactions by country
3. Monthly sales trends
4. Top 10 products by revenue
5. Customer segmentation scatter plot
6. Customer distribution across clusters
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def generate_visualizations(data_csv: str, segments_csv: str, results_dir: str):
    """
    Reads sales and segmentation data, produces 6 high-resolution charts,
    and saves them in the results directory.
    """
    os.makedirs(results_dir, exist_ok=True)
    
    # Load dataset
    print(f"Loading transaction dataset from {data_csv}...")
    df = pd.read_csv(data_csv)
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["YearMonth"] = df["InvoiceDate"].dt.to_period("M").astype(str)

    # Plot styling configuration
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
    palette = sns.color_palette("deep")

    # ----------------------------------------------------
    # Chart 1: Total Revenue by Category
    # ----------------------------------------------------
    print("Generating Chart 1: Total Revenue by Category...")
    cat_revenue = df.groupby("Category")["Revenue"].sum().sort_values(ascending=False).reset_index()
    
    plt.figure(figsize=(9, 5))
    bar_plot = sns.barplot(
        data=cat_revenue,
        x="Category",
        y="Revenue",
        palette="viridis",
        hue="Category",
        legend=False
    )
    plt.title("RetailPulse: Total Revenue by Product Category", fontsize=14, fontweight="bold", pad=12)
    plt.xlabel("Product Category", fontsize=11, fontweight="bold")
    plt.ylabel("Gross Revenue ($ USD)", fontsize=11, fontweight="bold")
    
    # Annotate values on top of bars
    for p in bar_plot.patches:
        height = p.get_height()
        bar_plot.annotate(
            f"${height:,.0f}",
            (p.get_x() + p.get_width() / 2., height),
            ha="center", va="bottom",
            fontsize=10, fontweight="bold",
            xytext=(0, 4), textcoords="offset points"
        )
    plt.tight_layout()
    chart1_path = os.path.join(results_dir, "revenue_by_category.png")
    plt.savefig(chart1_path, dpi=300)
    plt.close()

    # ----------------------------------------------------
    # Chart 2: Total Transactions by Country
    # ----------------------------------------------------
    print("Generating Chart 2: Total Transactions by Country...")
    country_counts = df.groupby("Country")["InvoiceID"].count().sort_values(ascending=False).reset_index()
    country_counts.rename(columns={"InvoiceID": "TransactionCount"}, inplace=True)
    
    plt.figure(figsize=(10, 5.5))
    bar_plot2 = sns.barplot(
        data=country_counts,
        x="Country",
        y="TransactionCount",
        palette="magma",
        hue="Country",
        legend=False
    )
    plt.title("RetailPulse: Total Transaction Volume by Country", fontsize=14, fontweight="bold", pad=12)
    plt.xlabel("Geographic Market / Country", fontsize=11, fontweight="bold")
    plt.ylabel("Number of Transactions", fontsize=11, fontweight="bold")
    plt.xticks(rotation=25)
    
    for p in bar_plot2.patches:
        height = p.get_height()
        bar_plot2.annotate(
            f"{int(height):,}",
            (p.get_x() + p.get_width() / 2., height),
            ha="center", va="bottom",
            fontsize=10, fontweight="bold",
            xytext=(0, 4), textcoords="offset points"
        )
    plt.tight_layout()
    chart2_path = os.path.join(results_dir, "transactions_by_country.png")
    plt.savefig(chart2_path, dpi=300)
    plt.close()

    # ----------------------------------------------------
    # Chart 3: Monthly Sales Trends
    # ----------------------------------------------------
    print("Generating Chart 3: Monthly Sales Trends...")
    monthly_sales = df.groupby("YearMonth")["Revenue"].sum().reset_index()
    
    plt.figure(figsize=(11, 5))
    plt.plot(monthly_sales["YearMonth"], monthly_sales["Revenue"], marker="o", color="#1f77b4", linewidth=2.5, markersize=7)
    plt.title("RetailPulse: Monthly Revenue Trend (2025)", fontsize=14, fontweight="bold", pad=12)
    plt.xlabel("Month", fontsize=11, fontweight="bold")
    plt.ylabel("Total Revenue ($ USD)", fontsize=11, fontweight="bold")
    plt.xticks(rotation=45)
    
    for i, txt in enumerate(monthly_sales["Revenue"]):
        plt.annotate(
            f"${txt:,.0f}",
            (monthly_sales["YearMonth"][i], monthly_sales["Revenue"][i]),
            textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9, fontweight="semibold"
        )
    plt.tight_layout()
    chart3_path = os.path.join(results_dir, "monthly_sales_trend.png")
    plt.savefig(chart3_path, dpi=300)
    plt.close()

    # ----------------------------------------------------
    # Chart 4: Top 10 Products by Revenue
    # ----------------------------------------------------
    print("Generating Chart 4: Top 10 Products by Revenue...")
    top_products = df.groupby("Product")["Revenue"].sum().sort_values(ascending=False).head(10).reset_index()
    
    plt.figure(figsize=(10, 6))
    bar_plot4 = sns.barplot(
        data=top_products,
        y="Product",
        x="Revenue",
        palette="crest",
        hue="Product",
        legend=False
    )
    plt.title("RetailPulse: Top 10 Revenue-Generating Products", fontsize=14, fontweight="bold", pad=12)
    plt.xlabel("Total Revenue ($ USD)", fontsize=11, fontweight="bold")
    plt.ylabel("Product", fontsize=11, fontweight="bold")
    
    for p in bar_plot4.patches:
        width = p.get_width()
        bar_plot4.annotate(
            f" ${width:,.0f}",
            (width, p.get_y() + p.get_height() / 2.),
            ha="left", va="center",
            fontsize=9.5, fontweight="bold",
            xytext=(4, 0), textcoords="offset points"
        )
    plt.tight_layout()
    chart4_path = os.path.join(results_dir, "top_10_products.png")
    plt.savefig(chart4_path, dpi=300)
    plt.close()

    # ----------------------------------------------------
    # Chart 5 & 6: Customer Segmentation Visualizations
    # ----------------------------------------------------
    if os.path.exists(segments_csv):
        print(f"Loading customer segments from {segments_csv}...")
        seg_df = pd.read_csv(segments_csv)
        
        # Chart 5: Customer Segmentation Scatter Plot (Recency vs Monetary)
        print("Generating Chart 5: Customer Segmentation Scatter Plot...")
        plt.figure(figsize=(10, 6))
        sns.scatterplot(
            data=seg_df,
            x="Recency",
            y="Monetary",
            hue="Segment_Label" if "Segment_Label" in seg_df.columns else "Cluster",
            palette="tab10",
            s=75,
            alpha=0.85
        )
        plt.title("RetailPulse: Customer Segments (Recency vs Monetary Spend)", fontsize=14, fontweight="bold", pad=12)
        plt.xlabel("Recency (Days Since Last Order)", fontsize=11, fontweight="bold")
        plt.ylabel("Monetary Value ($ USD)", fontsize=11, fontweight="bold")
        plt.legend(title="Customer Segment", bbox_to_anchor=(1.02, 1), loc="upper left")
        plt.tight_layout()
        chart5_path = os.path.join(results_dir, "customer_segmentation_scatter.png")
        plt.savefig(chart5_path, dpi=300)
        plt.close()

        # Chart 6: Customer Distribution Across Clusters
        print("Generating Chart 6: Customer Distribution Across Clusters...")
        cluster_counts = seg_df["Segment_Label"].value_counts().reset_index() if "Segment_Label" in seg_df.columns else seg_df["Cluster"].value_counts().reset_index()
        cluster_counts.columns = ["Segment", "Count"]

        plt.figure(figsize=(9, 5))
        bar_plot6 = sns.barplot(
            data=cluster_counts,
            x="Segment",
            y="Count",
            palette="Set2",
            hue="Segment",
            legend=False
        )
        plt.title("RetailPulse: Customer Distribution Across K-Means Clusters", fontsize=14, fontweight="bold", pad=12)
        plt.xlabel("Cluster Segment", fontsize=11, fontweight="bold")
        plt.ylabel("Customer Count", fontsize=11, fontweight="bold")
        plt.xticks(rotation=20, ha="right")
        
        for p in bar_plot6.patches:
            height = p.get_height()
            percentage = (height / len(seg_df)) * 100
            bar_plot6.annotate(
                f"{int(height)} ({percentage:.1f}%)",
                (p.get_x() + p.get_width() / 2., height),
                ha="center", va="bottom",
                fontsize=10, fontweight="bold",
                xytext=(0, 4), textcoords="offset points"
            )
        plt.tight_layout()
        chart6_path = os.path.join(results_dir, "cluster_distribution.png")
        plt.savefig(chart6_path, dpi=300)
        plt.close()
    else:
        print(f"Warning: {segments_csv} not found. Charts 5 & 6 skipped.")

    print(f"=== Visualizations Completed. All plots saved to: {results_dir} ===")

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    data_path = os.path.join(project_root, "data", "retail_sales.csv")
    segments_path = os.path.join(project_root, "results", "customer_segments.csv")
    out_dir = os.path.join(project_root, "results")
    generate_visualizations(data_path, segments_path, out_dir)
