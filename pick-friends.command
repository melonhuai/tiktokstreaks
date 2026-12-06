#!/bin/bash
cd "$(dirname "$0")"
./.venv/bin/python streaks.py --pick
echo ""; read -p "Press Enter to close"
