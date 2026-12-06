#!/bin/bash
# Choose who you keep streaks with. Writes friends.json for you.
cd "$(dirname "$0")"
./.venv/bin/python streaks.py --pick
echo ""; read -p "Press Enter to close"
