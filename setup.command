#!/bin/bash
cd "$(dirname "$0")"
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
./.venv/bin/python -m playwright install chromium
echo ""
echo "Setup done. Next, double-click login.command"
