#!/bin/sh
set -eu

LOG_DIR="${DABENCH_LOG_DIR:-/logs}"
mkdir -p "$LOG_DIR"

python /app/main.py 2>&1 | tee -a "$LOG_DIR/runtime.log"
