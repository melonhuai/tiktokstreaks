# TikTok Streak Keeper 🔥

![platform](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20(beta)-black) ![python](https://img.shields.io/badge/python-3.9%2B-blue) ![release](https://img.shields.io/github/v/release/melonhuai/tiktokstreaks) ![license](https://img.shields.io/badge/use-at%20your%20own%20risk-orange)

> i kept losing my tt streaks, my friends kept crashing out on me, and im lazy af. so i built a bot that keeps them alive for me.

TikTok Streak Keeper runs quietly in the background on your Mac every night. It checks the friends you picked, figures out who actually needs a streak today, sends them one, and pings you when it's done. You never have to open TikTok.

> [!WARNING]
> Automating TikTok is against TikTok's Terms of Service, and accounts can get restricted for automated activity. I built in guardrails to keep it lowkey, but use it at your own risk.

---

## ✨ Features

- **Only texts people who need it.** Skips anyone you both already messaged today, and never double texts.
- **Pick friends from your real chats.** It lists your inbox, you type the numbers. Works with group chats too.
- **Runs on its own** every night at a time you choose, with a random delay so it's never robot-exact.
- **Finds everyone in one pass.** It scrolls your inbox once and handles whoever's on screen instead of searching one by one.
- **Mac notification when it's done**, including anyone it couldn't find so you can text them yourself 🔔
- **No terminal needed.** Everything is a double-click button.

## 🧠 How it decides

| Today... | It does |
|---|---|
| you **and** they both messaged | skip |
| your last message is already "streak" | skip (no double texting in my house) |
| anything else | sends "streak" |

## 🚀 Setup (Mac)

1. **Download** the latest release from [Releases](../../releases) and unzip it.
2. Double-click these in order:

| Button | What it does |
|---|---|
| `setup.command` | installs everything (one time). If your Mac asks to install "Command Line Tools", click Install, then run it again |
| `login.command` | opens TikTok. Log in, then close the window. Your login is saved |
| `pick-friends.command` | shows your chats. Type the numbers of your streak friends |
| `test-run.command` | shows who *would* get a streak. Sends nothing |
| `schedule.command` | asks what time to run every night. Double-click again to change it |

**Other buttons:** `run-now.command` runs it right now · `unschedule.command` turns off the nightly run

> If your Mac says the file is from an unidentified developer: right-click → Open → Open

## 🪟 Setup (Windows, beta)

1. Install [Python](https://www.python.org/downloads/windows/) and **check "Add python.exe to PATH"** during install.
2. Download the latest release and unzip it.
3. Double-click these in order: `setup.bat` → `login.bat` → `pick-friends.bat` → `test-run.bat` → `schedule.bat` (use 24-hour time, like `17:00`)

**Other buttons:** `run-now.bat` · `unschedule.bat`

> If Windows says "Windows protected your PC": More info → Run anyway

## 🛡️ Guardrails

So you don't get flagged as a bot:
- only messages people you already have a chat with
- max 30 friends
- messages capped at 20 characters
- random start time and human-speed typing
- waits for TikTok to load instead of spamming refreshes

## 🔒 Privacy

Your TikTok login (`browser-profile/`) and your friends list (`friends.json`) stay on **your** Mac. They're in `.gitignore`, so they can't get uploaded by accident :p

No API keys, no servers, nothing leaves your computer except the streaks themselves.

## ❓ FAQ

**Someone says "Not Found"?** TikTok sometimes loads chats blank. It retries automatically, and the notification tells you who to text yourself. Running it again is safe since it won't double text.

**Business/Creator account?** Works. It uses the direct inbox link.

**Does my computer need to be on?** Yes, awake around your scheduled time. Plugged in is best.

**Windows?** Yes!! It's in beta, see the Windows setup above (bc im nice).

## 📜 Changelog

- **v1.2.1** fix for chats deep in your inbox + pick-friends keeps usernames
- **v1.2** Mac notifications when it's done
- **v1.1** single-pass search, way fewer "not found"
- **v1.0.1** readme cleanup
- **v1.0** first version!!

## 🗺️ Coming soon

- [ ] random messages (your own list, my list, or one per friend)
- [ ] a real app window instead of buttons

---

Questions or bugs? [Open an issue](../../issues) and I'll check it whenever I can.

Best,
helen :3
