# Linux, macOS and WSL guide

## 1. Install the requirements

**Python 3.8+** is already installed on almost every Linux distribution and on macOS. Check it with:

```sh
python3 --version
```

**OpenCode 2.x:**

```sh
curl -fsSL https://opencode.ai/install | bash
# or:  npm install -g opencode-ai        (needs Node.js 18+)
# Arch:  check the AUR / your package manager for "opencode"
opencode --version
```

**Clipboard tool (optional, Linux only):**

| Desktop | Install |
|---|---|
| Wayland (GNOME, KDE Plasma 6, Hyprland, Sway…) | `wl-clipboard`: `sudo apt install wl-clipboard` / `sudo pacman -S wl-clipboard` / `sudo dnf install wl-clipboard` |
| X11 | `xclip` or `xsel` |
| WSL | Nothing: `kaggle-url` reads the Windows clipboard through PowerShell |
| macOS | Nothing: uses `pbpaste` |

Without a clipboard tool, paste the block as an argument instead (see step 4).

## 2. Get the repo

```sh
git clone https://github.com/DesolateMartial553/free-uncensored-opencode.git
cd free-uncensored-opencode
```

(Or download the ZIP from GitHub and unzip it.)

## 3. Run the installer

```sh
sh install/install.sh
```

The installer:
- copies `unc` and `kaggle-url` into `~/.local/bin` (any existing files with those names are backed up as `.bak` first);
- copies the default model rules to `~/.config/opencode-unc/AGENTS.md`, but never overwrites one you already have;
- tells you if `~/.local/bin` isn't on your `PATH` yet. In that case add `export PATH="$HOME/.local/bin:$PATH"` to `~/.bashrc` or `~/.zshrc` and open a new terminal.

## 4. Connect to your Kaggle session

After cell 4 prints the **BASE URL / API KEY / MODEL** block (see [kaggle-setup.md](kaggle-setup.md)), copy it and run:

```sh
kaggle-url
```

If you have no clipboard tool, or the clipboard holds an image:

```sh
kaggle-url "BASE URL: https://xxxx.trycloudflare.com/v1 API KEY: yourkey"
```

What you should see:

```
endpoint: https://xxxx.trycloudflare.com/v1
with key    -> 200 (want 200)
without key -> 401 (want 401: proves the endpoint is locked)
models      -> hf.co/mradermacher/...
saved to /home/you/.config/opencode/kaggle.json (key starts q1W2...)
Now run:  unc
```

If the first line says anything other than `200`, wait 15 seconds and try again: a brand-new tunnel can take a moment to start answering.

## 5. Use it

```sh
unc                         # interactive OpenCode on the uncensored model
unc run "explain how X works"   # one-shot answer in the terminal
unc --list                  # models on the server (* = loaded on the GPUs)
unc --model 27b             # pick a model by part of its name
unc --dry-run               # check everything and show the config, without starting OpenCode
unc --help
```

Inside `unc`, OpenCode works as usual: it can read and edit files and run shell commands in the folder you started it from. It **cannot** search the web, fetch pages, use skills or sub-agents, or switch to another provider. That's what keeps your prompts on your Kaggle box.

## Where things are stored

| What | Where |
|---|---|
| Endpoint URL + key | `~/.config/opencode/kaggle.json` (mode 600) |
| Model rules (edit me) | `~/.config/opencode-unc/AGENTS.md` |
| unc chat history and sessions | `~/.local/share/opencode-unc`, `~/.local/state/opencode-unc` |
| Short-lived launch config | `$XDG_RUNTIME_DIR/unc-*.json` (or your temp folder); old ones are cleaned up after a day |

Your normal OpenCode (`~/.config/opencode/opencode.json`, its history, keys and MCP servers) is never changed. `unc` only copies the `permission` block from it, so your usual "ask before rm/sudo" rules still apply.

You can override any folder with the environment variables `UNC_KAGGLE_FILE`, `UNC_DATA_HOME`, `UNC_STATE_HOME`, `UNC_CONFIG_DIR` or `KAGGLE_URL_OUT`.

## Updating

```sh
cd free-uncensored-opencode
git pull
sh install/install.sh
```

Also re-import the notebook on Kaggle if `notebook/` changed.

## Uninstalling

```sh
rm ~/.local/bin/unc ~/.local/bin/kaggle-url
rm -r ~/.config/opencode-unc ~/.local/share/opencode-unc ~/.local/state/opencode-unc   # deletes unc chat history
rm ~/.config/opencode/kaggle.json
```
