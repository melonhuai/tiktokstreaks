#!/bin/bash
# Runs the streak keeper every night by itself.
# It starts at 10:00 PM, then waits a random 0-50 minutes so the time varies.
cd "$(dirname "$0")"
DIR="$(pwd)"
PLIST="$HOME/Library/LaunchAgents/com.tiktokstreaks.nightly.plist"
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<PLISTEOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.tiktokstreaks.nightly</string>
  <key>ProgramArguments</key>
  <array>
    <string>$DIR/.venv/bin/python</string>
    <string>$DIR/streaks.py</string>
    <string>--jitter</string><string>50</string>
  </array>
  <key>WorkingDirectory</key><string>$DIR</string>
  <key>StartCalendarInterval</key>
  <dict><key>Hour</key><integer>22</integer><key>Minute</key><integer>0</integer></dict>
  <key>StandardOutPath</key><string>$DIR/schedule-output.txt</string>
  <key>StandardErrorPath</key><string>$DIR/schedule-output.txt</string>
</dict>
</plist>
PLISTEOF
launchctl unload "$PLIST" 2>/dev/null
launchctl load "$PLIST"
echo "Scheduled! It will run every night starting around 10 PM."
echo "Your Mac needs to be awake (lid open or plugged in) at that time."
echo "To stop it, double-click unschedule.command"
echo ""; read -p "Press Enter to close"
