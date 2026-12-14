#!/usr/bin/env bash
set -e

STREAMING_JAR="/home/darshan/hadoop/share/hadoop/tools/lib/hadoop-streaming-3.4.3.jar"
BASE_DIR="/mnt/c/Users/Darshan/OneDrive/Desktop/RetailPulse"
MAPPER_DIR="$BASE_DIR/mapper"
REDUCER_DIR="$BASE_DIR/reducer"
LOCAL_OUT="$BASE_DIR/output"
RESULTS_DIR="$BASE_DIR/results"

mkdir -p "$LOCAL_OUT" "$RESULTS_DIR"

echo "================================================================="
echo "RetailPulse - Running Hadoop Streaming MapReduce Job 1: Category Sales"
echo "================================================================="
hdfs dfs -rm -r -f /retailpulse/output/category_sales 2>/dev/null || true

hadoop jar "$STREAMING_JAR" \
    -D mapreduce.job.name="RetailPulse_Category_Sales" \
    -files "$MAPPER_DIR/sales_mapper.py,$REDUCER_DIR/sales_reducer.py" \
    -mapper "python3 sales_mapper.py" \
    -reducer "python3 sales_reducer.py" \
    -input /retailpulse/input/retail_sales.csv \
    -output /retailpulse/output/category_sales

echo ">>> Job 1 Complete. HDFS Output:"
hdfs dfs -cat /retailpulse/output/category_sales/part*
rm -rf "$LOCAL_OUT/category_sales"
hdfs dfs -get /retailpulse/output/category_sales "$LOCAL_OUT/"
hdfs dfs -cat /retailpulse/output/category_sales/part* > "$RESULTS_DIR/category_sales_summary.txt"

echo ""
echo "================================================================="
echo "RetailPulse - Running Hadoop Streaming MapReduce Job 2: Country Transactions"
echo "================================================================="
hdfs dfs -rm -r -f /retailpulse/output/country_transactions 2>/dev/null || true

hadoop jar "$STREAMING_JAR" \
    -D mapreduce.job.name="RetailPulse_Country_Transactions" \
    -files "$MAPPER_DIR/country_mapper.py,$REDUCER_DIR/country_reducer.py" \
    -mapper "python3 country_mapper.py" \
    -reducer "python3 country_reducer.py" \
    -input /retailpulse/input/retail_sales.csv \
    -output /retailpulse/output/country_transactions

echo ">>> Job 2 Complete. HDFS Output:"
hdfs dfs -cat /retailpulse/output/country_transactions/part*
rm -rf "$LOCAL_OUT/country_transactions"
hdfs dfs -get /retailpulse/output/country_transactions "$LOCAL_OUT/"
hdfs dfs -cat /retailpulse/output/country_transactions/part* > "$RESULTS_DIR/country_transactions_summary.txt"

echo ""
echo "================================================================="
echo "RetailPulse - Running Hadoop Streaming MapReduce Job 3: Product Sales"
echo "================================================================="
hdfs dfs -rm -r -f /retailpulse/output/product_sales 2>/dev/null || true

hadoop jar "$STREAMING_JAR" \
    -D mapreduce.job.name="RetailPulse_Product_Sales" \
    -files "$MAPPER_DIR/product_mapper.py,$REDUCER_DIR/product_reducer.py" \
    -mapper "python3 product_mapper.py" \
    -reducer "python3 product_reducer.py" \
    -input /retailpulse/input/retail_sales.csv \
    -output /retailpulse/output/product_sales

echo ">>> Job 3 Complete. HDFS Output:"
hdfs dfs -cat /retailpulse/output/product_sales/part* | head -n 10
rm -rf "$LOCAL_OUT/product_sales"
hdfs dfs -get /retailpulse/output/product_sales "$LOCAL_OUT/"
hdfs dfs -cat /retailpulse/output/product_sales/part* > "$RESULTS_DIR/product_sales_summary.txt"

echo ""
echo "=== All 3 Hadoop MapReduce Streaming Jobs Successfully Finished ==="
