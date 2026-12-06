#!/bin/bash
cd "$(dirname "$0")"
DIR="$(pwd)"
PLIST="$HOME/Library/LaunchAgents/com.tiktokstreaks.nightly.plist"

echo "What time should it run every night?"
echo "Examples: 10pm, 9:30pm, 11:15pm, 21:30  (just press Enter for 10pm)"
read -p "> " WHEN
WHEN="$(echo "${WHEN:-10pm}" | tr '[:upper:]' '[:lower:]' | tr -d ' ')"

if [[ "$WHEN" =~ ^([0-9]{1,2})(:([0-9]{2}))?(am|pm)?$ ]]; then
  HOUR=$((10#${BASH_REMATCH[1]}))
  MIN=$((10#${BASH_REMATCH[3]:-0}))
  AMPM="${BASH_REMATCH[4]}"
else
  echo "Couldn't read \"$WHEN\". Try something like 10pm or 9:30pm."
  read -p "Press Enter to close"; exit 1
fi
if [ "$AMPM" = "pm" ] && [ $HOUR -lt 12 ]; then HOUR=$((HOUR + 12)); fi
if [ "$AMPM" = "am" ] && [ $HOUR -eq 12 ]; then HOUR=0; fi
if [ $HOUR -gt 23 ] || [ $MIN -gt 59 ]; then
  echo "That's not a real time. Try again."
  read -p "Press Enter to close"; exit 1
fi

if [ $((HOUR * 60 + MIN + 50)) -ge 1440 ]; then
  echo "Heads up: that's close to midnight, so it might send after 12 and miss the day."
  echo "Something before 11:10pm is safer."
fi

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
  <dict><key>Hour</key><integer>$HOUR</integer><key>Minute</key><integer>$MIN</integer></dict>
  <key>StandardOutPath</key><string>$DIR/schedule-output.txt</string>
  <key>StandardErrorPath</key><string>$DIR/schedule-output.txt</string>
</dict>
</plist>
PLISTEOF
launchctl unload "$PLIST" 2>/dev/null
launchctl load "$PLIST"
printf "Scheduled! It will run every night starting around %d:%02d %s (24h: %02d:%02d).\n" \
  $(( (HOUR + 11) % 12 + 1 )) $MIN $([ $HOUR -ge 12 ] && echo PM || echo AM) $HOUR $MIN
echo "Your Mac needs to be awake (lid open or plugged in) at that time."
echo "To change the time, just double-click this file again."
echo "To stop it, double-click unschedule.command"
echo ""; read -p "Press Enter to close"
