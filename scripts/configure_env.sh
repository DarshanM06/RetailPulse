#!/usr/bin/env bash
set -e

# Write /etc/profile.d/hadoop.sh
cat << 'EOF' > /etc/profile.d/hadoop.sh
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export HADOOP_HOME=/home/darshan/hadoop
export HADOOP_INSTALL=/home/darshan/hadoop
export HADOOP_MAPRED_HOME=/home/darshan/hadoop
export HADOOP_COMMON_HOME=/home/darshan/hadoop
export HADOOP_HDFS_HOME=/home/darshan/hadoop
export YARN_HOME=/home/darshan/hadoop
export HADOOP_COMMON_LIB_NATIVE_DIR=/home/darshan/hadoop/lib/native
export PATH=/home/darshan/hadoop/sbin:/home/darshan/hadoop/bin:/usr/lib/jvm/java-11-openjdk-amd64/bin:$PATH
export HADOOP_OPTS="-Djava.library.path=/home/darshan/hadoop/lib/native"
EOF

chmod 755 /etc/profile.d/hadoop.sh

# Also prepend to /home/darshan/.bashrc before any early return checks
sed -i '1i source /etc/profile.d/hadoop.sh' /home/darshan/.bashrc 2>/dev/null || true

# Also add to /home/darshan/.profile
if ! grep -q "source /etc/profile.d/hadoop.sh" /home/darshan/.profile; then
    echo "source /etc/profile.d/hadoop.sh" >> /home/darshan/.profile
fi

echo "ENV_CONFIG_SUCCESS"
