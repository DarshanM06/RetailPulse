
from pathlib import Path
import subprocess

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).parent
DATA_FILE = ROOT / "data" / "retail_sales.csv"
RESULTS = ROOT / "results"

st.set_page_config(
    page_title="RetailPulse Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 RetailPulse")
st.caption("Distributed Retail Sales and Customer Behaviour Analytics")

# ---------------- HDFS STATUS ----------------

def check_hdfs():
    try:
        result = subprocess.run(
            ["hdfs", "dfs", "-test", "-e",
             "/retailpulse/input/retail_sales.csv"],
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


with st.sidebar:
    st.header("System Status")

    if check_hdfs():
        st.success("HDFS input file available")
    else:
        st.warning("HDFS unavailable or input file missing")

    st.write("Project: RetailPulse")
    st.write("Storage: Hadoop HDFS")
    st.write("Frontend: Streamlit")

# ---------------- LOAD DATA ----------------

if not DATA_FILE.exists():
    st.error("Dataset not found: data/retail_sales.csv")
    st.stop()

df = pd.read_csv(DATA_FILE)

required = {
    "InvoiceID", "CustomerID", "Product",
    "Category", "Quantity", "UnitPrice",
    "InvoiceDate", "Country"
}

if not required.issubset(df.columns):
    st.error("Dataset is missing required columns.")
    st.stop()

df["Revenue"] = df["Quantity"] * df["UnitPrice"]
df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"], errors="coerce"
)

# ---------------- FILTERS ----------------

st.sidebar.header("Filters")

categories = st.sidebar.multiselect(
    "Select Categories",
    sorted(df["Category"].dropna().unique()),
    default=sorted(df["Category"].dropna().unique())
)

countries = st.sidebar.multiselect(
    "Select Countries",
    sorted(df["Country"].dropna().unique()),
    default=sorted(df["Country"].dropna().unique())
)

filtered = df[
    df["Category"].isin(categories) &
    df["Country"].isin(countries)
].copy()

if filtered.empty:
    st.warning("No transactions match the selected filters.")
    st.stop()

# ---------------- OVERVIEW ----------------

st.header("Business Overview")

revenue = filtered["Revenue"].sum()
transactions = filtered["InvoiceID"].nunique()
customers = filtered["CustomerID"].nunique()
products = filtered["Product"].nunique()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Revenue", f"₹{revenue:,.2f}")
c2.metric("Transactions", f"{transactions:,}")
c3.metric("Customers", f"{customers:,}")
c4.metric("Products", f"{products:,}")

st.divider()

# ---------------- SALES ANALYTICS ----------------

st.header("Sales Analytics")

left, right = st.columns(2)

category_sales = (
    filtered.groupby("Category", as_index=False)["Revenue"]
    .sum()
)

with left:
    st.subheader("Category-wise Revenue")

    fig = px.bar(
        category_sales,
        x="Category",
        y="Revenue",
        color="Category",
        title="Revenue by Category"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Country-wise Transactions")

    country_sales = (
        filtered.groupby("Country", as_index=False)
        ["InvoiceID"].nunique()
    )

    fig = px.bar(
        country_sales,
        x="Country",
        y="InvoiceID",
        title="Transactions by Country"
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- MONTHLY SALES ----------------

st.subheader("Monthly Revenue Trend")

monthly = (
    filtered.dropna(subset=["InvoiceDate"])
    .set_index("InvoiceDate")
    .resample("MS")["Revenue"]
    .sum()
    .reset_index()
)

fig = px.line(
    monthly,
    x="InvoiceDate",
    y="Revenue",
    markers=True,
    title="Monthly Sales"
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- PRODUCT ANALYTICS ----------------

st.header("Product Analytics")

top_products = (
    filtered.groupby("Product", as_index=False)["Revenue"]
    .sum()
    .sort_values("Revenue", ascending=False)
    .head(10)
)

fig = px.bar(
    top_products,
    x="Revenue",
    y="Product",
    orientation="h",
    title="Top 10 Products"
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- CUSTOMER SEGMENTATION ----------------

st.header("Customer Analytics")

segment_file = RESULTS / "customer_segments.csv"

if segment_file.exists():
    segments = pd.read_csv(segment_file)

    st.subheader("Customer Segmentation")

    if "Cluster" in segments.columns:
        cluster_counts = (
            segments["Cluster"]
            .value_counts()
            .sort_index()
            .rename_axis("Cluster")
            .reset_index(name="Customers")
        )

        fig = px.bar(
            cluster_counts,
            x="Cluster",
            y="Customers",
            title="Customers in Each Cluster"
        )

        st.plotly_chart(fig, use_container_width=True)

    if {"Recency", "Frequency", "Monetary", "Cluster"}.issubset(
        segments.columns
    ):
        fig = px.scatter(
            segments,
            x="Frequency",
            y="Monetary",
            color="Cluster",
            hover_data=["Recency"],
            title="RFM Customer Segments"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(segments, use_container_width=True)

else:
    st.info(
        "Customer segmentation results are not available yet. "
        "Run customer_segmentation.py first."
    )

# ---------------- MAPREDUCE RESULTS ----------------

st.header("Hadoop MapReduce Results")

result_files = {
    "Category Revenue": "category_revenue.tsv",
    "Country Transactions": "country_transactions.tsv",
    "Product Revenue": "product_revenue.tsv"
}

for title, filename in result_files.items():
    path = RESULTS / filename

    with st.expander(title):
        if path.exists():
            result = pd.read_csv(
                path,
                sep="\t",
                header=None,
                names=["Key", "Value"]
            )
            st.dataframe(result, use_container_width=True)
        else:
            st.warning(f"{filename} has not been exported from HDFS.")

# ---------------- HDFS DIRECTORY ----------------

st.header("HDFS Storage Information")

try:
    listing = subprocess.run(
        ["hdfs", "dfs", "-ls", "-h", "/retailpulse/input"],
        capture_output=True,
        text=True,
        timeout=10
    )

    if listing.returncode == 0:
        st.code(listing.stdout or "Input directory is empty.")
    else:
        st.warning(listing.stderr)

except (FileNotFoundError, subprocess.TimeoutExpired):
    st.warning("Unable to connect to the HDFS command-line client.")

st.caption("RetailPulse | Hadoop HDFS + MapReduce + Python + Streamlit")
