#!/bin/bash
PLIST="$HOME/Library/LaunchAgents/com.tiktokstreaks.nightly.plist"
launchctl unload "$PLIST" 2>/dev/null
rm -f "$PLIST"
echo "Nightly schedule turned off."
echo ""; read -p "Press Enter to close"
