#!/bin/bash
# Single WSL client for the whole exercise. Never adopt or delete a pre-existing lab.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m unittest discover -s lab -p 'test_*.py'
python3 lab/og.py up "$@"
trap 'python3 lab/og.py down' EXIT
python3 lab/check.py
python3 lab/incident.py --name regression
