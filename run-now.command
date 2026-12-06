#!/bin/bash
cd "$(dirname "$0")"
./.venv/bin/python streaks.py
echo ""; read -p "Press Enter to close"
