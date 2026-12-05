
#!/usr/bin/env bash

# Support both macOS Zsh and Bash
if [ -n "${ZSH_VERSION:-}" ]; then
    SCRIPT_PATH="${(%):-%x}"
else
    SCRIPT_PATH="${BASH_SOURCE[0]}"
fi

# Project root
BANKFLOW_ROOT="$(cd "$(dirname "$SCRIPT_PATH")/../.." && pwd)"

export BANKFLOW_ROOT

# Explicitly select Java 17
export JAVA_HOME="$(brew --prefix openjdk@17)/libexec/openjdk.jdk/Contents/Home"

# Verify Java installation
if [ ! -x "$JAVA_HOME/bin/java" ]; then
    echo "ERROR: Java 17 not found."
    return 1
fi

# Verify Spark virtual environment
if [ ! -f "$BANKFLOW_ROOT/.spark-venv/bin/activate" ]; then
    echo "ERROR: Spark virtual environment not found."
    return 1
fi

# Activate Spark virtual environment
source "$BANKFLOW_ROOT/.spark-venv/bin/activate" || return 1

# Prioritize Java 17
export PATH="$JAVA_HOME/bin:$PATH"

# Verify Java version
JAVA_VERSION="$("$JAVA_HOME/bin/java" -version 2>&1)"

if ! echo "$JAVA_VERSION" | grep -q 'version "17\.'; then
    echo "ERROR: Java 17 is required."
    echo "$JAVA_VERSION"
    return 1
fi

# Spark Python configuration
export PYSPARK_PYTHON="$BANKFLOW_ROOT/.spark-venv/bin/python"

export PYSPARK_DRIVER_PYTHON="$BANKFLOW_ROOT/.spark-venv/bin/python"

# Spark local configuration
export SPARK_LOCAL_IP=127.0.0.1

export PYSPARK_SUBMIT_ARGS="--driver-memory 1g pyspark-shell"

# Display environment information
echo "BankFlow root: $BANKFLOW_ROOT"
echo "JAVA_HOME: $JAVA_HOME"
echo "Python: $(which python)"

java -version

echo "Spark environment activated successfully."

