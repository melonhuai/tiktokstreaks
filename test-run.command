#!/bin/bash
# Safe test: shows who would get a streak, sends nothing
cd "$(dirname "$0")"
./.venv/bin/python streaks.py --dry-run
echo ""; read -p "Press Enter to close"
