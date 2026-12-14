#!/usr/bin/env bash
set -e

cat << 'EOF' > /etc/systemd/system/hadoop-hdfs.service
[Unit]
Description=Apache Hadoop HDFS Daemons (NameNode, DataNode, SecondaryNameNode)
After=network.target ssh.service

[Service]
Type=forking
User=darshan
Group=darshan
Environment="JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64"
Environment="HADOOP_HOME=/home/darshan/hadoop"
Environment="PATH=/home/darshan/hadoop/bin:/home/darshan/hadoop/sbin:/usr/lib/jvm/java-11-openjdk-amd64/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
ExecStart=/home/darshan/hadoop/sbin/start-dfs.sh
ExecStop=/home/darshan/hadoop/sbin/stop-dfs.sh
TimeoutSec=120
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF

cat << 'EOF' > /etc/systemd/system/hadoop-yarn.service
[Unit]
Description=Apache Hadoop YARN Daemons (ResourceManager, NodeManager)
After=network.target hadoop-hdfs.service

[Service]
Type=forking
User=darshan
Group=darshan
Environment="JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64"
Environment="HADOOP_HOME=/home/darshan/hadoop"
Environment="PATH=/home/darshan/hadoop/bin:/home/darshan/hadoop/sbin:/usr/lib/jvm/java-11-openjdk-amd64/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
ExecStart=/home/darshan/hadoop/sbin/start-yarn.sh
ExecStop=/home/darshan/hadoop/sbin/stop-yarn.sh
TimeoutSec=120
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable hadoop-hdfs hadoop-yarn
systemctl start hadoop-hdfs
systemctl start hadoop-yarn

echo "SYSTEMD_HADOOP_SETUP_COMPLETE"
