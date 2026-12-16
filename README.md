# Yooo dis my TikTok Streak Keeper 🔥

so like i kept losing my tt streaks and my friends kept crashing out on me and im lazy af so like this is a good investment. rn its mac only cus i use mac but later on i'll implement a windows version bc im nice

What it does: It runs in the background every night, checks the friends that you picked (you have to set that up) and sends a "streak" message to the people who need one (it checks who you've texted that day and sends to those you need to text to).

> READ BTW!! ⚠️⚠️⚠️ Automating TikTok is against TikTok's Terms of Service, and accounts can get restricted for automated activity. I built in guardrails to keep it lowk, but use it at your own risk.

How it decides who to message:
- you and they both messaged --> skips them
- your last message is already "streak" --> skips them (no double texting in my house)
- anything else --> sends "streak"

When it's done you get a Mac notification with who it sent to, and anyone it couldn't find so you can text them yourself 🔔

## Setup (For mac)
Run these in order:
1. setup.command --> installs everything (one time). If your Mac asks to install "Command Line Tools", click Install, then run setup.command again
2. login.command --> opens TikTok. Log in, then close the window cus it saves
3. pick-friends.command --> shows your chats, type the numbers of your streak friends
4. test-run.command --> previews who would get a message (sends nothing, js a test run)
5. schedule.command --> choose the time you want it to run and it runs around that time

Other buttons:
- run-now.command --> runs the bot
- unschedule.command --> turns off the nightly run

> If your Mac says the file is from an unidentified developer: right-click --> Open --> Open

## Guardrails
So you don't get flagged like a bot:
- only messages people you already have a chat with
- max 30 friends
- messages capped at 20 characters
- random start time and "human" speed typing
- refreshes and retries

## Your stuff stays on your computer
Your TikTok login (browser-profile/) and your friends list (friends.json) stay on YOUR Mac.
They're in .gitignore, so they can't get uploaded by accident :p

## FAQ
**When it says "Not Found" for someone?** TikTok sometimes loads the chat list blank, or it is just buggy from loading on the computer. I made it so it retries twice, so just run it again since its a TT thing since it won't double text the people it already sent to. Or just go in and do it yourself haha..

**What if I have a Business/Creator account?** It works, it uses the direct inbox link.

**Does my computer need to be on?** Yes, have it awake around the time that you set it up to be. Keeping it plugged in helps.

Questions or bugs, please [open an issue](../../issues) and I'll check it whenever I can

Best,
helen :3
