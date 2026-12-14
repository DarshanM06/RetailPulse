# RetailPulse – Quick Run‑Every‑Time Steps (WSL Ubuntu)

This file contains the minimal commands you need to execute **once** to set up the environment, and the **single‑line** commands you can run thereafter to repeat the whole pipeline.

---

## 1️⃣ One‑time setup (run only the first time)
```bash
# 1. Open Ubuntu (WSL) – from PowerShell or Windows Terminal
wsl -d Ubuntu

# 2. Update the package list
sudo apt-get update && sudo apt-get upgrade -y

# 3. Install core dependencies
sudo apt-get install -y openjdk-11-jdk openssh-server openssh-client \
    python3-pip python3-venv curl wget rsync net-tools

# 4. Verify Java
java -version   # should show OpenJDK 11

# 5. Download & extract Hadoop 3.4.3
cd $HOME
wget https://downloads.apache.org/hadoop/common/hadoop-3.4.3/hadoop-3.4.3.tar.gz -P /tmp
tar -xzf /tmp/hadoop-3.4.3.tar.gz -C $HOME
mv $HOME/hadoop-3.4.3 $HOME/hadoop

# 6. Configure Hadoop (adds env vars, creates XML files)









cd /mnt/c/Users/Darshan/OneDrive/Desktop/RetailPulse/scripts







sed -i 's/\r$//' setup_hadoop.sh   # strip Windows CRLF if needed
chmod +x setup_hadoop.sh
./setup_hadoop.sh
source ~/.bashrc   # load JAVA_HOME, HADOOP_HOME, PATH

# 7. Enable systemd in WSL (once‑off)
#   Edit /etc/wsl.conf → add [boot]\nsystemd=true\n then run from PowerShell: wsl --shutdown
#   (skip if already enabled)

# 8. Install Hadoop systemd services
./setup_services.sh   # creates hadoop-hdfs.service & hadoop-yarn.service
sudo systemctl daemon-reload
sudo systemctl enable hadoop-hdfs hadoop-yarn
sudo systemctl start hadoop-hdfs
sudo systemctl start hadoop-yarn

# 9. Verify daemons are up
jps   # expect NameNode, DataNode, SecondaryNameNode, ResourceManager, NodeManager
curl -I http://localhost:9870   # should return HTTP/1.1 302

# 10. Create Python virtual environment & install packages
python3 -m venv ~/retailpulse_env
source ~/retailpulse_env/bin/activate
pip install --upgrade pip
pip install -r $HOME/RetailPulse/requirements.txt
```

---

## 2️⃣ Commands to run the **full pipeline** (repeat as often as you like)
```bash
# Activate Python env
source ~/retailpulse_env/bin/activate

# 1. Regenerate synthetic data (overwrites previous file)
python3 $HOME/RetailPulse/scripts/generate_data.py

# 2. Upload (or re‑upload) to HDFS
hdfs dfs -rm -r -f /retailpulse/input 2>/dev/null || true
hdfs dfs -mkdir -p /retailpulse/input
hdfs dfs -put -f $HOME/RetailPulse/data/retail_sales.csv /retailpulse/input/

# 3. Run the three Hadoop Streaming jobs
bash $HOME/RetailPulse/scripts/run_mapreduce_jobs.sh

# 4. RFM + K‑Means segmentation
MPLBACKEND=Agg python3 $HOME/RetailPulse/scripts/customer_segmentation.py

# 5. Generate all visualisations
MPLBACKEND=Agg python3 $HOME/RetailPulse/scripts/visualizations.py
```

All final artefacts appear in:
```
$HOME/RetailPulse/results/
```
* `category_sales_summary.txt`
* `country_transactions_summary.txt`
* `product_sales_summary.txt`
* `customer_segments.csv`
* six PNG charts (`revenue_by_category.png`, `txn_by_country.png`, …)

---

## 3️⃣ Quick sanity‑check after a run
```bash
# Hadoop version
hadoop version

# HDFS input file exists?
 hdfs dfs -ls /retailpulse/input

# View one of the result files
cat $HOME/RetailPulse/results/category_sales_summary.txt | head -n 20
```
If the three `cat` commands from the previous step show data, the pipeline succeeded.

---

## 4️⃣ Clean shutdown (when you are finished)
```bash
sudo systemctl stop hadoop-yarn
sudo systemctl stop hadoop-hdfs
sudo service ssh stop   # optional
```
---

## 5️⃣ Optional: one‑liner to run everything (for scripts or cron)
```bash
source ~/retailpulse_env/bin/activate && \
python3 $HOME/RetailPulse/scripts/generate_data.py && \
hdfs dfs -rm -r -f /retailpulse/input && \
hdfs dfs -mkdir -p /retailpulse/input && \
hdfs dfs -put -f $HOME/RetailPulse/data/retail_sales.csv /retailpulse/input/ && \
bash $HOME/RetailPulse/scripts/run_mapreduce_jobs.sh && \
MPLBACKEND=Agg python3 $HOME/RetailPulse/scripts/customer_segmentation.py && \
MPLBACKEND=Agg python3 $HOME/RetailPulse/scripts/visualizations.py
```
You can paste this into a shell script (e.g., `run_all.sh`) and execute it whenever you need a fresh run.

---

streamlit run dashboard.py

## 6️⃣ Where to find this file
The original `FROM_SCRATCH_SETUP.md` has been renamed to **`STEPS.md`** for easier reference. The old file remains untouched in case you need the longer tutorial.

---

*If any command fails, copy the exact error message back here and I’ll help you troubleshoot.*











wsl -d Ubuntu
cd /mnt/c/Users/Darshan/OneDrive/Desktop/RetailPulse
source ~/retailpulse_env/bin/activate && \
python3 scripts/generate_data.py && \
hdfs dfs -rm -r -f /retailpulse/input 2>/dev/null || true && \
hdfs dfs -mkdir -p /retailpulse/input && \
hdfs dfs -put -f data/retail_sales.csv /retailpulse/input/ && \
bash scripts/run_mapreduce_jobs.sh && \
python3 scripts/export_results.py && \
MPLBACKEND=Agg python3 scripts/customer_segmentation.py && \
MPLBACKEND=Agg python3 scripts/visualizations.py && \
streamlit run dashboard.py