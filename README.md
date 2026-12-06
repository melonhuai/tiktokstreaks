# TikTok Streak Keeper 🔥

I kept losing TikTok streaks because I'd forget to message people, and every time I opened the
app to send one "streak" I'd end up scrolling for an hour. So I built this.

It runs in the background on your Mac every night, checks the friends you picked, and sends a
quick "streak" message **only to the people who actually need one**. You never have to open TikTok.

> ⚠️ **Unofficial.** Automating TikTok is against TikTok's Terms of Service, and accounts can get
> restricted for automated activity. I built in guardrails to keep it low-key, but use it at your own risk.

## How it decides who to message
For each friend you pick:
| Today… | It does |
|---|---|
| you **and** they both messaged | skips them |
| your last message is already "streak" | skips them (no double texting) |
| anything else | sends "streak" |

## Setup (Mac, ~10 minutes)
Double-click these in order:
1. **`setup.command`** installs everything (one time)
2. **`login.command`** opens TikTok. Log in, then close the window
3. **`pick-friends.command`** shows your chats; type the numbers of your streak friends
4. **`test-run.command`** previews who would get a message (sends nothing)
5. **`schedule.command`** makes it run every night around 10–11 PM

Other buttons:
- **`run-now.command`** runs it immediately
- **`unschedule.command`** turns off the nightly run

> If your Mac says the file is from an unidentified developer: right-click → **Open** → **Open**.

## Guardrails
So this can't turn into a spam bot:
- only messages people you **already have a chat with**
- max **30** friends
- messages capped at **20 characters**
- random start time and human-speed typing
- refreshes and retries instead of guessing when TikTok loads weird

## Your stuff stays on your computer
Your TikTok login (`browser-profile/`) and your friends list (`friends.json`) never leave your Mac.
They're in `.gitignore`, so they can't get uploaded by accident. Don't share them.

## FAQ
**It says "not found" for someone.** TikTok sometimes loads the chat list blank. It already retries
twice; just run it again, and it won't double-text the people it already got.

**Business / creator account?** Works. It uses the direct inbox link.

**Does my Mac need to be on?** Yes, awake around 10–11 PM.

## Built with
Python · [Playwright](https://playwright.dev/python/) (browser automation) · macOS launchd (scheduling)

Built by me with help from Claude (AI). I designed how it should work; we debugged it together.
