#!/bin/bash
set -e

# Add workspace and current directory to PYTHONPATH
export PYTHONPATH="/workspace:${PYTHONPATH}"

# If requirements.txt exists and is non-empty, install user-level dependencies if network is enabled (or skip gracefully if offline)
if [ -f "/workspace/requirements.txt" ]; then
    pip install --user --quiet -r /workspace/requirements.txt 2>/dev/null || true
fi

# If no arguments provided, default to pytest
if [ $# -eq 0 ]; then
    exec pytest -v
else
    exec "$@"
fi
