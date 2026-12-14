#!/usr/bin/env bash
set -e

echo "=== Step 1: Setting up HDFS Directories ==="
mkdir -p /home/darshan/hadoop_data/hdfs/namenode
mkdir -p /home/darshan/hadoop_data/hdfs/datanode
mkdir -p /home/darshan/hadoop_data/tmp
chmod -R 755 /home/darshan/hadoop_data

echo "=== Step 2: Configuring ~/.bashrc ==="
sed -i '/RetailPulse Hadoop Environment/,$d' /home/darshan/.bashrc 2>/dev/null || true

cat << 'EOF' >> /home/darshan/.bashrc

# --- RetailPulse Hadoop Environment Variables ---
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export HADOOP_HOME=/home/darshan/hadoop
export HADOOP_INSTALL=$HADOOP_HOME
export HADOOP_MAPRED_HOME=$HADOOP_HOME
export HADOOP_COMMON_HOME=$HADOOP_HOME
export HADOOP_HDFS_HOME=$HADOOP_HOME
export YARN_HOME=$HADOOP_HOME
export HADOOP_COMMON_LIB_NATIVE_DIR=$HADOOP_HOME/lib/native
export PATH=$PATH:$HADOOP_HOME/sbin:$HADOOP_HOME/bin:$JAVA_HOME/bin
export HADOOP_OPTS="-Djava.library.path=$HADOOP_HOME/lib/native"
EOF

echo "=== Step 3: Configuring hadoop-env.sh ==="
HADOOP_CONF_DIR=/home/darshan/hadoop/etc/hadoop

if grep -q "JAVA_HOME" $HADOOP_CONF_DIR/hadoop-env.sh; then
    sed -i 's|^#\? \?export JAVA_HOME=.*|export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64|g' $HADOOP_CONF_DIR/hadoop-env.sh
else
    echo 'export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64' >> $HADOOP_CONF_DIR/hadoop-env.sh
fi

if ! grep -q "HADOOP_HOME=" $HADOOP_CONF_DIR/hadoop-env.sh; then
    echo 'export HADOOP_HOME=/home/darshan/hadoop' >> $HADOOP_CONF_DIR/hadoop-env.sh
fi

echo "=== Step 4: Configuring core-site.xml ==="
cat << 'EOF' > $HADOOP_CONF_DIR/core-site.xml
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="configuration.xsl"?>
<configuration>
    <property>
        <name>fs.defaultFS</name>
        <value>hdfs://localhost:9000</value>
        <description>The name of the default file system URI</description>
    </property>
    <property>
        <name>hadoop.tmp.dir</name>
        <value>/home/darshan/hadoop_data/tmp</value>
        <description>Base temporary directory for HDFS buffers</description>
    </property>
</configuration>
EOF

echo "=== Step 5: Configuring hdfs-site.xml ==="
cat << 'EOF' > $HADOOP_CONF_DIR/hdfs-site.xml
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="configuration.xsl"?>
<configuration>
    <property>
        <name>dfs.replication</name>
        <value>1</value>
        <description>Replication factor for single node pseudo-distributed cluster</description>
    </property>
    <property>
        <name>dfs.namenode.name.dir</name>
        <value>file:///home/darshan/hadoop_data/hdfs/namenode</value>
        <description>Local filesystem path for NameNode metadata storage</description>
    </property>
    <property>
        <name>dfs.datanode.data.dir</name>
        <value>file:///home/darshan/hadoop_data/hdfs/datanode</value>
        <description>Local filesystem path for DataNode block storage</description>
    </property>
    <property>
        <name>dfs.http.address</name>
        <value>0.0.0.0:9870</value>
        <description>NameNode Web UI HTTP listening address</description>
    </property>
</configuration>
EOF

echo "=== Step 6: Configuring mapred-site.xml ==="
cat << 'EOF' > $HADOOP_CONF_DIR/mapred-site.xml
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="configuration.xsl"?>
<configuration>
    <property>
        <name>mapreduce.framework.name</name>
        <value>yarn</value>
        <description>Execution framework set to Hadoop YARN</description>
    </property>
    <property>
        <name>yarn.app.mapreduce.am.env</name>
        <value>HADOOP_MAPRED_HOME=/home/darshan/hadoop</value>
    </property>
    <property>
        <name>mapreduce.map.env</name>
        <value>HADOOP_MAPRED_HOME=/home/darshan/hadoop</value>
    </property>
    <property>
        <name>mapreduce.reduce.env</name>
        <value>HADOOP_MAPRED_HOME=/home/darshan/hadoop</value>
    </property>
</configuration>
EOF

echo "=== Step 7: Configuring yarn-site.xml ==="
cat << 'EOF' > $HADOOP_CONF_DIR/yarn-site.xml
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="configuration.xsl"?>
<configuration>
    <property>
        <name>yarn.nodemanager.aux-services</name>
        <value>mapreduce_shuffle</value>
    </property>
    <property>
        <name>yarn.nodemanager.env-whitelist</name>
        <value>JAVA_HOME,HADOOP_COMMON_HOME,HADOOP_HDFS_HOME,HADOOP_CONF_DIR,CLASSPATH_PREPEND_DISTCACHE,HADOOP_YARN_HOME,HADOOP_HOME,PATH,LANG,TZ,HADOOP_MAPRED_HOME</value>
    </property>
</configuration>
EOF

echo "=== Hadoop Configuration Successfully Finished ==="
