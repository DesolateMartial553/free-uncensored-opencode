#!/usr/bin/env python3
"""kaggle-url: save the current Kaggle endpoint for `unc`.

In the Kaggle notebook, cell 4 prints a block like:

    BASE URL: https://something-random.trycloudflare.com/v1
    API KEY: AbCd...
    MODEL: hf.co/...

Copy that block, then run ONE of:

    kaggle-url                         reads the text from your clipboard
    kaggle-url "<pasted text>"         text as an argument
    echo "<text>" | kaggle-url         text on standard input  (Linux/macOS/WSL)

It tests the endpoint first and only saves it if
    * the key works (HTTP 200), and
    * a request WITHOUT the key is refused (HTTP 401), which proves the endpoint is locked.
Use --force to save anyway.

The result goes to ~/.config/opencode/kaggle.json (on Windows: %USERPROFILE%\\.config\\opencode\\kaggle.json),
created private to your user from the first byte. Your normal opencode.json is never touched.
Set KAGGLE_URL_OUT to save somewhere else.

Works on Linux, macOS, Windows and WSL. Needs Python 3.8+ and nothing else.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

OUT = os.environ.get("KAGGLE_URL_OUT", os.path.join(os.path.expanduser("~"), ".config", "opencode", "kaggle.json"))
WINDOWS = os.name == "nt"

force = "--force" in sys.argv
args = [a for a in sys.argv[1:] if a != "--force"]
if any(a in ("-h", "--help") for a in args):
    print(__doc__)
    sys.exit(0)


def in_wsl():
    """True inside WSL (Windows Subsystem for Linux), whose kernel name mentions Microsoft."""
    return hasattr(os, "uname") and "microsoft" in os.uname().release.lower()


def read_clipboard():
    """Return clipboard text, or '' if there is none (or it holds an image)."""
    if WINDOWS or in_wsl():
        # Windows or WSL: ask PowerShell for the Windows clipboard.
        ps = shutil.which("powershell.exe") or shutil.which("powershell") or shutil.which("pwsh")
        if ps:
            r = subprocess.run([ps, "-NoProfile", "-Command", "Get-Clipboard -Raw"], capture_output=True)
            return r.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n")
    candidates = [
        ["wl-paste", "--no-newline", "--type", "text"],     # Linux, Wayland
        ["xclip", "-selection", "clipboard", "-o"],         # Linux, X11
        ["xsel", "--clipboard", "--output"],                # Linux, X11
        ["pbpaste"],                                        # macOS
    ]
    for cmd in candidates:
        if shutil.which(cmd[0]):
            r = subprocess.run(cmd, capture_output=True)
            if r.returncode == 0:
                return r.stdout.decode("utf-8", errors="replace")
    return ""


def read_stdin():
    """Read piped text without hanging forever on an empty pipe (where the OS lets us check)."""
    if sys.stdin is None or sys.stdin.isatty():
        return ""
    if not WINDOWS:
        import select
        ready, _, _ = select.select([sys.stdin], [], [], 0.3)
        if not ready:
            return ""
    return sys.stdin.read()


text = " ".join(args) if args else read_stdin()
if not text.strip():
    text = read_clipboard()
    if not text.strip():
        sys.exit("kaggle-url: no text found (your clipboard may hold an image, or no clipboard tool is installed).\n"
                 "In the Kaggle notebook, select the BASE URL / API KEY / MODEL lines printed by cell 4, press Ctrl+C,\n"
                 "then run kaggle-url again, or paste the text in quotes:  kaggle-url \"BASE URL: ... API KEY: ...\"")

u = re.search(r"BASE URL:\s*(https://(?!api\.)[a-z0-9-]+\.trycloudflare\.com/v1)", text)   # never Cloudflare's API host
k = re.search(r"API KEY:\s*([A-Za-z0-9_\-]+)", text)
if not u:
    sys.exit("kaggle-url: no 'BASE URL: https://....trycloudflare.com/v1' found. Copy the block printed by notebook cell 4 first.")
base, key = u.group(1), (k.group(1) if k else None)


def probe(token):
    h = {"User-Agent": "kaggle-url"}
    if token:
        h["Authorization"] = "Bearer " + token
    try:
        with urllib.request.urlopen(urllib.request.Request(base + "/models", headers=h), timeout=30) as r:
            return r.status, [m.get("id") for m in json.load(r).get("data", [])]
    except urllib.error.HTTPError as e:
        return e.code, []
    except Exception as e:
        return "error:" + type(e).__name__, []


with_key, models = probe(key)
without_key = probe(None)[0] if key else with_key
print("endpoint:", base)
print("with key    ->", with_key, "(want 200)")
print("without key ->", without_key, "(want 401: proves the endpoint is locked)")
if models:
    print("models      ->", ", ".join(models))
if with_key != 200 and not force:
    sys.exit("kaggle-url: the endpoint did not answer 200, nothing saved. Wait 15 seconds and retry (a new tunnel "
             "can take a moment), or use --force.")
if without_key != 401 and not force:
    sys.exit("kaggle-url: the endpoint did not refuse a request without the key (%s), so it may be open to anyone with "
             "the URL. Nothing saved. Retry in 15 seconds; if it repeats, re-run notebook cell 4." % without_key)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
tmp = OUT + ".tmp"
try:
    os.unlink(tmp)
except FileNotFoundError:
    pass
fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)   # private from the first byte (Linux/macOS)
with os.fdopen(fd, "w") as f:
    json.dump({"baseURL": base, "apiKey": key}, f, indent=2)
os.replace(tmp, OUT)
print("saved to", OUT, "(key %s)" % (("starts " + key[:4] + "...") if key else "not set"))
print("Now run:  unc")
