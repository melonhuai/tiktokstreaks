import argparse
import json
import random
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
PROFILE_DIR = HERE / "browser-profile"
FRIENDS_FILE = HERE / "friends.json"
LOG_FILE = HERE / "streaks.log"
INBOX_URL = "https://www.tiktok.com/messages?allow_label=true&lang=en&scene=business"
MAX_PER_DAY = 30
MAX_MESSAGE_LENGTH = 20
HIDDEN_WINDOW_ARGS = ["--window-position=-3000,-3000", "--window-size=1280,900"]


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def notify(title, text):
    if sys.platform == "win32":
        q = lambda t: t.replace("'", "''")
        ps = ("Add-Type -AssemblyName System.Windows.Forms; $n = New-Object System.Windows.Forms.NotifyIcon; "
              "$n.Icon = [System.Drawing.SystemIcons]::Information; $n.Visible = $true; "
              f"$n.ShowBalloonTip(10000, '{q(title)}', '{q(text)}', 'Info'); Start-Sleep 8; $n.Dispose()")
        try:
            subprocess.run(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                           timeout=20, check=False, creationflags=0x08000000)
        except Exception:
            pass
        return
    if sys.platform != "darwin":
        return
    safe = lambda t: t.replace("\\", "").replace('"', "'")
    try:
        subprocess.run(["osascript", "-e", f'display notification "{safe(text)}" with title "{safe(title)}" sound name "Glass"'],
                       timeout=10, check=False)
    except Exception:
        pass


def human_pause(lo=1.5, hi=4.0):
    time.sleep(random.uniform(lo, hi))


def load_friends():
    if not FRIENDS_FILE.exists():
        sys.exit("No friends.json yet. Copy friends.example.json to friends.json and edit it.")
    data = json.loads(FRIENDS_FILE.read_text(encoding="utf-8"))
    message = data.get("message", "streak")
    if len(message) > MAX_MESSAGE_LENGTH:
        sys.exit(f"Streak message must be {MAX_MESSAGE_LENGTH} characters or fewer.")
    friends = data["friends"]
    if len(friends) > MAX_PER_DAY:
        sys.exit(f"Too many friends ({len(friends)}). The limit is {MAX_PER_DAY}.")
    return message, friends, data.get("my_username", "").lstrip("@")


LIST_CHATS_JS = """
() => [...document.querySelectorAll('[data-e2e="dm-new-conversation-item"]')].map((el, i) => ({
  index: i,
  key: el.innerText,
  name: (el.querySelector('[data-e2e="dm-new-conversation-nickname"]')?.textContent || '')
          .replace(/[\\u2068\\u2069]/g, '').trim()
}))
"""

TODAY_JS = """
(me) => {
  const list = document.querySelector('[data-e2e="dm-new-message-list"]');
  if (!list) return null;
  let today = false, mine = false, theirs = false, lastMine = '';
  for (const n of list.querySelectorAll('[data-e2e="dm-new-time-separator"],[data-e2e="dm-new-chat-item"]')) {
    if (n.getAttribute('data-e2e') === 'dm-new-time-separator') {
      today = !/[A-Za-z]/.test(n.innerText);
      continue;
    }
    if (!today) continue;
    const href = [...n.querySelectorAll('a')].map(a => a.getAttribute('href')).find(h => h && h.startsWith('/@')) || '';
    if (href === '/@' + me) { mine = true; lastMine = n.innerText.trim(); } else if (href) theirs = true;
  }
  return { mine, theirs, lastMine };
}
"""


def my_username(page):
    href = page.evaluate("""() => {
      const a = [...document.querySelectorAll('a[href^="/@"]')]
        .find(a => a.querySelector('img') && a.closest('header, [data-e2e="profile-icon"], nav'));
      return a ? a.getAttribute('href') : null;
    }""")
    return href[2:].split("?")[0] if href else None


def scroll_list(page, px=400):
    page.evaluate("""(px) => {
      let s = document.querySelector('[data-e2e="dm-new-conversation-item"]');
      while (s && !(s.scrollHeight > s.clientHeight + 10 && getComputedStyle(s).overflowY !== 'visible')) s = s.parentElement;
      if (s) s.scrollTop += px;
    }""", px)


def load_inbox(page, tries=4):
    for attempt in range(1, tries + 1):
        page.goto(INBOX_URL)
        try:
            page.wait_for_selector('[data-e2e="dm-new-conversation-item"]', timeout=20000)
            page.wait_for_function(
                """() => [...document.querySelectorAll('[data-e2e="dm-new-conversation-nickname"]')]
                        .filter(e => e.textContent.trim()).length >= 3""",
                timeout=15000,
            )
            return True
        except Exception:
            log(f"Inbox looked blank (try {attempt}/{tries}), refreshing...")
            page.wait_for_timeout(3000)
    return False


def wait_chat_ready(page):
    try:
        page.wait_for_function(
            """() => { const l = document.querySelector('[data-e2e="dm-new-message-list"]');
                       return l && l.querySelector('[data-e2e="dm-new-chat-item"],[data-e2e="dm-new-time-separator"]'); }""",
            timeout=4000)
    except Exception:
        pass
    page.wait_for_timeout(300)


def read_open_username(page):
    got = page.evaluate("""() => (document.querySelector('[data-e2e="chat-uniqueid"]')?.textContent || '')""")
    return got.lstrip("@").strip()


def check_and_send(page, friend, me, message, dry_run, results):
    label = friend["name"] + (f" (@{friend['username']})" if friend.get("username") else "")
    status = page.evaluate(TODAY_JS, me) or {"mine": False, "theirs": False}
    if status["mine"] and status["theirs"]:
        results["skipped"].append(label)
        log(f"skip       {label} (you both talked today)")
    elif status.get("lastMine", "").lower() == message.lower():
        results["skipped"].append(label)
        log(f"skip       {label} (already sent today's streak)")
    else:
        if dry_run:
            log(f"WOULD SEND {label}")
        else:
            send(page, message)
            log(f"sent       {label}")
        results["sent"].append(label)
    human_pause()


def sweep(page, pending, me, message, dry_run, results):
    tried = set()
    last_top, stuck = -1, 0
    for _ in range(400):
        if not pending:
            return
        names_left = {f["name"] for f in pending}
        progress = False
        for chat in page.evaluate(LIST_CHATS_JS):
            if chat["key"] in tried or not any(chat["name"].startswith(n) for n in names_left):
                continue
            tried.add(chat["key"])
            try:
                page.locator('[data-e2e="dm-new-conversation-item"]').nth(chat["index"]).click()
                page.wait_for_selector('[data-e2e="dm-new-message-list"]', timeout=8000)
            except Exception:
                continue
            wait_chat_ready(page)
            got = read_open_username(page)
            match = None
            for f in pending:
                want = f.get("username", "").lstrip("@")
                if chat["name"].startswith(f["name"]) and (not want or got == want):
                    match = f
                    break
            if not match:
                continue
            pending.remove(match)
            try:
                check_and_send(page, match, me, message, dry_run, results)
            except Exception as e:
                log(f"ERROR      {match['name']}: {e.__class__.__name__}")
                results["missing"].append(match["name"])
            progress = True
            break
        if progress:
            continue
        scroll_list(page, 450)
        page.wait_for_timeout(700)
        top = list_top(page)
        if top == last_top:
            stuck += 1
            if stuck >= 4:
                return
            page.wait_for_timeout(1500)
        else:
            stuck = 0
        last_top = top


SCAN_JS = """
() => [...document.querySelectorAll('[data-e2e="dm-new-conversation-item"]')].map(el => {
  const lines = el.innerText.split('\\n').map(x => x.trim()).filter(Boolean);
  return {
    key: el.innerText,
    name: (el.querySelector('[data-e2e="dm-new-conversation-nickname"]')?.textContent || '')
            .replace(/[\\u2068\\u2069]/g, '').trim(),
    preview: lines.slice(1, 3).join(' · '),
  };
})
"""


def list_top(page):
    return page.evaluate("""() => {
      let s = document.querySelector('[data-e2e="dm-new-conversation-item"]');
      while (s && !(s.scrollHeight > s.clientHeight + 10 && getComputedStyle(s).overflowY !== 'visible')) s = s.parentElement;
      return s ? s.scrollTop : 0;
    }""")


def scan_chats(page, limit=80):
    chats, seen = [], set()
    last_top = -1
    blanks_left, stuck = 0, 0
    for _ in range(200):
        visible = page.evaluate(SCAN_JS)
        for _ in range(6):
            if all(c["name"] for c in visible):
                break
            page.wait_for_timeout(600)
            visible = page.evaluate(SCAN_JS)
        blanks_left = sum(1 for c in visible if not c["name"])
        for c in visible:
            if c["name"] and c["key"] not in seen:
                seen.add(c["key"])
                chats.append(c)
        if len(chats) >= limit:
            break
        scroll_list(page, 450)
        page.wait_for_timeout(600)
        top = list_top(page)
        if top == last_top:
            stuck += 1
            if stuck >= 4:
                break
            page.wait_for_timeout(1500)
            continue
        stuck = 0
        last_top = top
    if blanks_left:
        print(f"(TikTok left {blanks_left} chat(s) blank. If someone's missing, run pick-friends again.)")
    return chats[:limit]


def pick_friends(page):
    print("Scanning your TikTok chats (about a minute)...")
    if not load_inbox(page):
        print("Couldn't load your inbox. Try login.command first.")
        return
    chats = scan_chats(page)
    print()
    for n, c in enumerate(chats, 1):
        print(f"{n:>3}. {c['name']:<28} {c['preview'][:45]}")
    print()
    raw = input("Type the numbers of your streak friends, separated by commas (e.g. 1, 4, 7): ")
    picks = []
    for part in raw.replace(" ", "").split(","):
        if part.isdigit() and 1 <= int(part) <= len(chats):
            picks.append(chats[int(part) - 1])
    if not picks:
        print("No valid numbers picked. Nothing changed.")
        return
    if len(picks) > MAX_PER_DAY:
        print(f"That's {len(picks)} people. The limit is {MAX_PER_DAY}. Nothing changed.")
        return

    print(f"Getting @usernames for {len(picks)} friends...")
    wanted = {c["key"]: c for c in picks}
    found, me = {}, ""
    for attempt in range(3):
        if len(found) == len(wanted) or not load_inbox(page):
            break
        if attempt:
            print(f"   still missing {len(wanted) - len(found)}, refreshing and looking again ({attempt}/2)")
        last_top, stuck, tried = -1, 0, set()
        for _ in range(300):
            if len(found) == len(wanted):
                break
            hit = False
            visible = page.evaluate(SCAN_JS)
            for _ in range(6):
                if all(v["name"] for v in visible):
                    break
                page.wait_for_timeout(600)
                visible = page.evaluate(SCAN_JS)
            for i, c in enumerate(visible):
                if c["key"] not in wanted or c["key"] in found or c["key"] in tried:
                    continue
                tried.add(c["key"])
                try:
                    page.locator('[data-e2e="dm-new-conversation-item"]').nth(i).click()
                    page.wait_for_selector('[data-e2e="dm-new-message-list"]', timeout=8000)
                except Exception:
                    continue
                wait_chat_ready(page)
                username = read_open_username(page)
                found[c["key"]] = username
                if not me and username:
                    hrefs = page.evaluate("""() => [...document.querySelectorAll('[data-e2e="dm-new-chat-item"] a[href^="/@"]')].map(a => a.getAttribute('href'))""")
                    others = {h[2:].split("?")[0] for h in hrefs} - {username}
                    if len(others) == 1:
                        me = others.pop()
                hit = True
                break
            if hit:
                continue
            scroll_list(page, 450)
            page.wait_for_timeout(600)
            top = list_top(page)
            if top == last_top:
                stuck += 1
                if stuck >= 4:
                    break
                page.wait_for_timeout(1500)
            else:
                stuck = 0
            last_top = top

    prev = []
    if FRIENDS_FILE.exists():
        prev = json.loads(FRIENDS_FILE.read_text(encoding="utf-8")).get("friends", [])
    friends = []
    for c in picks:
        username = found.get(c["key"], "") or next((f.get("username", "") for f in prev if f["name"] == c["name"]), "")
        entry = {"name": c["name"]}
        if username:
            entry["username"] = username
        friends.append(entry)
        print(f"   ✓ {c['name']}" + (f" (@{username})" if username else " (no @ found, will match by name)"))
    missed = [c["name"] for c in picks if c["key"] not in found]
    if missed:
        print(f"\n(Couldn't reach {len(missed)} chat(s): {', '.join(missed)}. Run pick-friends again to grab their @.)")

    old = {}
    if FRIENDS_FILE.exists():
        old = json.loads(FRIENDS_FILE.read_text(encoding="utf-8"))
        (HERE / "friends.backup.json").write_text(json.dumps(old, indent=2, ensure_ascii=False), encoding="utf-8")
    data = {
        "my_username": me or old.get("my_username", ""),
        "message": old.get("message", "streak"),
        "friends": friends,
    }
    FRIENDS_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {len(friends)} friends to friends.json" + (" (old list saved as friends.backup.json)" if old else ""))
    if not data["my_username"]:
        print('Couldn\'t detect your @username. Open friends.json and fill in "my_username".')


def send(page, message):
    box = page.locator(".public-DraftEditor-content")
    box.click()
    page.keyboard.type(message, delay=random.randint(60, 140))
    human_pause(0.5, 1.2)
    page.keyboard.press("Enter")


def run(dry_run=False, login=False, pick=False, jitter=0):
    if jitter:
        wait = random.randint(0, jitter * 60)
        log(f"Scheduled run: waiting {wait // 60} min before starting")
        time.sleep(wait)
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            str(PROFILE_DIR),
            headless=False,
            args=[] if login else HIDDEN_WINDOW_ARGS,
            viewport={"width": 1280, "height": 900},
        )
        page = browser.pages[0] if browser.pages else browser.new_page()

        if login:
            page.goto("https://www.tiktok.com/login")
            print("Log into TikTok in the window that opened.")
            print("When you can see your feed, just CLOSE that window. Your login is saved.")
            page.wait_for_event("close", timeout=0)
            try:
                browser.close()
            except Exception:
                pass
            print("Login saved. Next: python3 streaks.py --dry-run")
            return

        if pick:
            pick_friends(page)
            browser.close()
            return

        message, friends, me = load_friends()
        try:
            if not load_inbox(page):
                raise RuntimeError("blank inbox")
        except Exception:
            page.screenshot(path=str(HERE / "debug.png"))
            log(f"Couldn't load your inbox (page was {page.url}). Saved debug.png. "
                "If it's a login page, double-click login.command.")
            browser.close()
            return
        me = me or my_username(page)
        if not me:
            log("Couldn't figure out your @username. Add \"my_username\" to friends.json.")
            browser.close()
            return

        results = {"sent": [], "skipped": [], "missing": []}
        pending = list(friends)
        for attempt in range(3):
            if attempt:
                log(f"Still looking for {len(pending)}, refreshing and sweeping again ({attempt}/2)")
                if not load_inbox(page):
                    continue
            sweep(page, pending, me, message, dry_run, results)
            if not pending:
                break
        for f in pending:
            label = f["name"] + (f" (@{f['username']})" if f.get("username") else "")
            results["missing"].append(label)
            log(f"NOT FOUND  {label}")
        sent, skipped, missing = results["sent"], results["skipped"], results["missing"]

        browser.close()
        log(f"Done. {'Would send' if dry_run else 'Sent'}: {len(sent)} | skipped: {len(skipped)} | not found: {len(missing)}")
        summary = f"{'would send' if dry_run else 'sent'} {len(sent)} · skipped {len(skipped)}"
        if missing:
            names = ", ".join(m.split(" (@")[0] for m in missing)
            notify("TikTok streaks ⚠️", f"{summary} · text these yourself: {names}")
        else:
            notify("TikTok streaks 🔥", f"{summary} · everyone's covered")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Keep TikTok streaks alive.")
    ap.add_argument("--login", action="store_true", help="open a window to log into TikTok")
    ap.add_argument("--dry-run", action="store_true", help="don't send, just show what would happen")
    ap.add_argument("--pick", action="store_true", help="choose your streak friends from your chats")
    ap.add_argument("--jitter", type=int, default=0, help="wait a random 0..N minutes before starting")
    args = ap.parse_args()
    run(dry_run=args.dry_run, login=args.login, pick=args.pick, jitter=args.jitter)
