#!/usr/bin/env python3
"""unc: run OpenCode on your Kaggle-hosted uncensored model, sealed off from every other AI provider.

    unc                      interactive OpenCode on the Kaggle model
    unc run "prompt"         one-shot answer, printed to the terminal
    unc --model 27b          choose a model by name fragment (when the server has several)
    unc --list               show the server's models and which one is loaded on the GPUs
    unc --dry-run            check the endpoint and show what would be launched, without starting OpenCode

How it stays sealed:
  1. Refuses to start unless the Kaggle endpoint answers with your key.
  2. Runs OpenCode with its OWN data, state and config folders, so your saved keys for other providers,
     your normal OpenCode rules/plugins/MCP servers and your normal chat history are not visible to it
     (and uncensored chats stay out of your normal OpenCode).
  3. The Kaggle model is a fixed provider; OpenCode's free cloud models are switched off, so nothing can
     fall back to another provider. Common provider API-key variables are removed from the environment.
  4. Web search, web fetch, sub-agents and skills are denied, so prompts do not leave the Kaggle box.
  5. The key travels in a private, short-lived config file, not in an environment variable that every
     shell command the model runs could read.

Credentials come from ~/.config/opencode/kaggle.json, written by `kaggle-url`.
Works on Linux, macOS, WSL and (untested) native Windows. Needs Python 3.8+ and OpenCode 2.x on PATH.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

WINDOWS = os.name == "nt"
HOME = os.path.expanduser("~")


def _default(name, linux_path, windows_path):
    return os.environ.get(name) or (windows_path if WINDOWS else linux_path)


LOCALAPPDATA = os.environ.get("LOCALAPPDATA", os.path.join(HOME, "AppData", "Local"))
KAGGLE = _default("UNC_KAGGLE_FILE", os.path.join(HOME, ".config", "opencode", "kaggle.json"),
                  os.path.join(HOME, ".config", "opencode", "kaggle.json"))
DATA_HOME = _default("UNC_DATA_HOME", os.path.join(HOME, ".local", "share", "opencode-unc"),
                     os.path.join(LOCALAPPDATA, "opencode-unc", "data"))
STATE_HOME = _default("UNC_STATE_HOME", os.path.join(HOME, ".local", "state", "opencode-unc"),
                      os.path.join(LOCALAPPDATA, "opencode-unc", "state"))
CONFIG_DIR = _default("UNC_CONFIG_DIR", os.path.join(HOME, ".config", "opencode-unc"),
                      os.path.join(HOME, ".config", "opencode-unc"))   # unc's own rules (AGENTS.md) live here
MAIN_CONFIG = os.path.join(HOME, ".config", "opencode", "opencode.json")

# Provider keys that must never reach an unc session, even if they are set in your shell.
PROVIDER_ENV = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_GENERATIVE_AI_API_KEY",
                "GROQ_API_KEY", "MISTRAL_API_KEY", "OPENROUTER_API_KEY", "SILICONFLOW_API_KEY", "CEREBRAS_API_KEY",
                "NVIDIA_API_KEY", "OLLAMA_API_KEY", "DEEPSEEK_API_KEY", "XAI_API_KEY", "TOGETHER_API_KEY",
                "OPENCODE_API_KEY", "OPENCODE_CONFIG_CONTENT", "KAGGLE_LLM_KEY")


def die(msg):
    sys.exit("unc: " + msg + " NOT starting OpenCode.")


if any(a in ("-h", "--help") for a in sys.argv[1:2]):
    print(__doc__)
    sys.exit(0)

try:
    with open(KAGGLE) as f:
        k = json.load(f)
    base, key = k["baseURL"].rstrip("/"), k.get("apiKey")
except Exception:
    sys.exit("unc: no usable %s yet. Run notebook cell 4, copy its BASE URL / API KEY block, then run: kaggle-url" % KAGGLE)

args = sys.argv[1:]
pick = None
if "--model" in args:
    i = args.index("--model")
    if i + 1 >= len(args):
        sys.exit("unc: --model needs a name fragment, e.g. --model 27b")
    pick = args[i + 1].lower()
    del args[i:i + 2]
listing = "--list" in args
if listing:
    args.remove("--list")
dry_run = "--dry-run" in args
if dry_run:
    args.remove("--dry-run")


def get(url, timeout=30):
    h = {"User-Agent": "unc"}
    if key:
        h["Authorization"] = "Bearer " + key
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
        return json.load(r)


try:
    served = [m["id"] for m in get(base + "/models")["data"]]
except urllib.error.HTTPError as e:
    die("Kaggle endpoint answered HTTP %s (401 = key out of date: run kaggle-url; 530/5xx = tunnel gone or model "
        "not loaded: re-run the notebook, then kaggle-url)." % e.code)
except Exception as e:
    die("Kaggle endpoint unreachable (%s). Session stopped or URL changed: re-run the notebook, then kaggle-url."
        % type(e).__name__)
if not served:
    die("endpoint is up but lists no model.")

# The notebook proxy lets the key holder ask which model is on the GPUs and with what context size.
loaded, ctx = [], {}
try:
    root = base[:-3] if base.endswith("/v1") else base
    for m in get(root + "/api/ps", timeout=15).get("models", []):
        name = m.get("model") or m.get("name")
        loaded.append(name)
        if isinstance(m.get("context_length"), int) and m["context_length"] > 0:
            ctx[name] = m["context_length"]
except Exception:
    pass


def limit(model_id):
    # Without a declared limit OpenCode assumes a 200K context and never compacts the conversation before Ollama
    # silently cuts the oldest messages. 65536 = the notebook's OLLAMA_CONTEXT_LENGTH. The output share is sent as
    # max_completion_tokens, which the notebook proxy maps onto Ollama's max_tokens.
    c = ctx.get(model_id, 65536)
    return {"context": c, "output": min(16384, c // 4)}


if listing:
    for m in served:
        print(("* " if m in loaded else "  ") + m)
    print("(* = loaded on the GPUs)" if loaded else "(this notebook version cannot report which model is loaded)")
    sys.exit(0)

if pick:
    cands = [m for m in served if pick in m.lower()]
    if not cands:
        die("no served model matches %r. Served: %s." % (pick, ", ".join(served)))
    if len(cands) > 1:
        die("%r matches several models (%s); be more specific." % (pick, ", ".join(cands)))
    mid = cands[0]
else:
    live = [m for m in served if m in loaded]
    mid = live[0] if live else served[0]
    if len(served) > 1 and not live:
        print("unc: the server has several models (%s); using %s. Choose with --model <fragment>."
              % (", ".join(served), mid), file=sys.stderr)
ref = "kaggle/" + mid

# Safety permissions: start from the "permission" block of your normal opencode.json (if any), then lock down
# everything that could send a prompt somewhere other than your Kaggle box.
try:
    with open(MAIN_CONFIG) as f:
        PERMISSION = json.load(f).get("permission", {}) or {}
except Exception:
    PERMISSION = {"shell": {"*": "allow", "sudo *": "ask", "rm *": "ask", "rm -rf *": "ask", "git push*": "ask"}}
PERMISSION.update({"websearch": "deny", "webfetch": "deny", "skill": {"*": "deny"},
                   "subagent": "deny", "execute": "deny", "opencode_*": "deny"})

cfg = {
    "model": ref,
    "small_model": ref,          # session titles are made by the Kaggle model too
    "providers": {"kaggle": {
        "name": "Kaggle (uncensored)",
        "package": "@opencode/ai/providers/openai-compatible",
        "settings": {"baseURL": base, "apiKey": key or "none"},
        "models": {m: {"name": m, "limit": limit(m)} for m in served},
    }},
    "permission": PERMISSION,
}

rundir = os.environ.get("XDG_RUNTIME_DIR") or tempfile.gettempdir()
for old in glob.glob(os.path.join(rundir, "unc-*.json")):      # tidy configs from launches over a day old
    try:
        if time.time() - os.path.getmtime(old) > 86400:
            os.remove(old)
    except OSError:
        pass

if dry_run:
    shown = json.loads(json.dumps(cfg))
    shown["providers"]["kaggle"]["settings"]["apiKey"] = ("%s..." % key[:4]) if key else "none"
    print(json.dumps(shown, indent=2))
    print("\nunc --dry-run: endpoint OK -> %s" % ref)
    print("  data folder:   %s\n  state folder:  %s\n  config folder: %s" % (DATA_HOME, STATE_HOME, CONFIG_DIR))
    print("  opencode:      %s" % (shutil.which("opencode") or "NOT FOUND on PATH"))
    sys.exit(0)

fd, cfg_path = tempfile.mkstemp(prefix="unc-", suffix=".json", dir=rundir)  # created private to your user
with os.fdopen(fd, "w") as f:
    json.dump(cfg, f, indent=2)

for d in (DATA_HOME, STATE_HOME, CONFIG_DIR):
    os.makedirs(d, exist_ok=True)
env = {kk: v for kk, v in os.environ.items() if kk not in PROVIDER_ENV}
env.update(OPENCODE_CONFIG=cfg_path, XDG_DATA_HOME=DATA_HOME, XDG_STATE_HOME=STATE_HOME,
           OPENCODE_DISABLE_FREE_MODELS="1", OPENCODE_CONFIG_DIR=CONFIG_DIR,
           OPENCODE_DISABLE_CLAUDE_CODE="1", OPENCODE_DISABLE_CLAUDE_CODE_SKILLS="1")

opencode = shutil.which("opencode")
if not opencode:
    die("the `opencode` command was not found. Install OpenCode first (see the README), then open a new terminal.")
cmd = [opencode, "run", "--standalone", "-m", ref] + args[1:] if args and args[0] == "run" else [opencode, "--standalone"] + args
print("unc: endpoint OK -> %s  (sealed: only the Kaggle model, no fallback)" % ref, file=sys.stderr)
if WINDOWS:
    # Windows has no exec(): run OpenCode as a child process, pass its exit code back, then delete the config.
    try:
        code = subprocess.call(cmd, env=env)
    except KeyboardInterrupt:
        code = 130
    finally:
        try:
            os.remove(cfg_path)
        except OSError:
            pass
    sys.exit(code)
os.execve(cmd[0], cmd, env)
