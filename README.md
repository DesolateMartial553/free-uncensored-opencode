# free-uncensored-opencode

Run a **free, uncensored open-weights AI model** on Kaggle's free GPUs and use it from **[OpenCode](https://opencode.ai)** on your own computer, on **Linux, Windows, macOS or WSL**, even if your computer has no graphics card.

> **New to all this? Start with [START-HERE.md](START-HERE.md)**: a step-by-step guide with every command to copy, for Windows and Linux.

```
 Your PC (no GPU needed)                         Kaggle notebook (free 2x NVIDIA T4)
┌──────────────────────────┐                     ┌──────────────────────────────────────┐
│ unc  ──► OpenCode        │  HTTPS + secret key │ Cloudflare tunnel ─► auth proxy ─►   │
│ (sealed: only this model)│ ──────────────────► │ Ollama ─► uncensored model on 2 GPUs │
│ kaggle-url (saves key)   │                     │ (new key every session)              │
└──────────────────────────┘                     └──────────────────────────────────────┘
```

- **Free.** Kaggle gives every verified account about 30 GPU hours a week. Nothing here costs money.
- **Uncensored.** It uses "abliterated" Qwen3 models, with the refusal behaviour removed, from Hugging Face / Ollama.
- **Private-ish.** Your prompts go only to your own Kaggle session. They are never sent to OpenAI, Google, Anthropic or other hosted AI providers. See [Privacy and security](#privacy-and-security) for what Kaggle and Cloudflare can still see.
- **Locked endpoint.** A random key is made every session, and requests without it are refused.
- **Sealed client.** `unc` starts OpenCode with its own folders and config, so it **cannot** fall back to another provider. It can't search the web, and it never mixes uncensored chats into your normal OpenCode history.

## What's in this repo

| Path | What it is |
|---|---|
| [`notebook/kaggle-uncensored-endpoint.ipynb`](notebook/kaggle-uncensored-endpoint.ipynb) | The Kaggle notebook. It installs Ollama, downloads the model, and starts the locked proxy and tunnel. |
| [`scripts/kaggle-url.py`](scripts/kaggle-url.py) | `kaggle-url` checks the URL and key the notebook prints, then saves them. |
| [`scripts/unc.py`](scripts/unc.py) | `unc` starts OpenCode sealed to your Kaggle model. |
| [`config/AGENTS.md`](config/AGENTS.md) | Default rules the model follows inside `unc`. Edit them freely. |
| [`install/install.sh`](install/install.sh) | Installer for Linux, macOS and WSL. |
| [`install/install.ps1`](install/install.ps1) | Installer for native Windows (PowerShell). |
| [`docs/`](docs/) | Detailed guides (links below). |

## How to use it (step by step)

> Never used a terminal before? [START-HERE.md](START-HERE.md) explains every step in more detail, with examples of what you should see.

### A. One-time setup on Kaggle

1. Make a free account at <https://www.kaggle.com>, then go to **Settings → Phone verification** and verify your phone. Without it, the free GPUs stay locked.
2. Download this repo: click the green **Code** button → **Download ZIP**, then extract it.
3. On Kaggle, click **+ Create → New Notebook**. In the notebook, click **File → Import Notebook**, upload `notebook/kaggle-uncensored-endpoint.ipynb`, and click **Import**. Leave the notebook **private**.

### B. One-time setup on your computer

**Windows** (in **Terminal** or **PowerShell**; open a **new** terminal after each install):

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id OpenJS.NodeJS.LTS
```
```powershell
npm install -g opencode-ai
cd $HOME\Downloads\free-uncensored-opencode-main
powershell -ExecutionPolicy Bypass -File install\install.ps1
```

Then open a new terminal and check that it worked: `unc --help`

**Linux** (Ubuntu/Mint/Debian shown; Fedora uses `dnf`, Arch uses `pacman`):

```sh
sudo apt update && sudo apt install -y python3 git curl wl-clipboard xclip
curl -fsSL https://opencode.ai/install | bash
```
```sh
git clone https://github.com/DesolateMartial553/free-uncensored-opencode.git
cd free-uncensored-opencode
sh install/install.sh
```

Then open a new terminal and check that it worked: `unc --help`. If the installer said `~/.local/bin` isn't on your PATH, first run `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc`, then open a new terminal.

### C. Every time you want to use it

1. **Open your notebook on Kaggle** (**Your Work → Code →** your notebook → **Edit**).
2. **Settings menu → Accelerator → GPU T4 x2** (confirm with **Turn on GPU T4 x2**). Internet must be on: if the Settings menu says **Turn on internet**, click it.
3. **Run cells 1, 2, 3 and 4 one at a time.** Click a cell and press **Shift + Enter**, then wait until it finishes before running the next one. Don't use Run All.

   | Cell | Takes | You should see |
   |---|---|---|
   | 1 | ~1 min | `GPUs found: 2` and `CELL 1 OK` |
   | 2 | ~3 min | the 18 GB model download reach 100% |
   | 3 | ~3 min | `100% GPU` and `65536` |
   | 4 | ~30 s | a block with **BASE URL**, **API KEY** and **MODEL**. If its self-test line says `err:URLError`, that's normal for a brand-new link. |

4. **Select the BASE URL / API KEY / MODEL lines and press Ctrl + C.**
5. **On your computer**, in a terminal:
   ```sh
   kaggle-url
   ```
   You want `with key -> 200` and `without key -> 401`, then `saved`. If you see another number, wait 15 seconds and run it again.
6. **Start the AI** in the folder you want it to work in:
   ```sh
   mkdir ai-work
   cd ai-work
   unc
   ```
   Type your message and press **Enter**. Leave with `/exit` or **Ctrl + C**.
   You can also get a one-shot answer without the chat window: `unc run "your question"`
7. *(Optional)* In Kaggle, click ▶ on the **last cell** (the heartbeat). It shows `tunnel: 200` every minute while everything is working.

### D. When you're finished (don't skip it: GPU hours keep counting)

1. Leave `unc` with `/exit`.
2. In Kaggle, click **Cancel Run** to stop the heartbeat. A red `KeyboardInterrupt` is normal.
3. **Run → Stop session.** You should see "Session stopped."
4. Never click **Save Version**: it would save your key into the notebook.

Next time, start again at **C**. The link and key are new each session, which is why you run `kaggle-url` every time.

### Useful commands

| Command | What it does |
|---|---|
| `kaggle-url` | Saves the link and key you copied from cell 4 (reads the clipboard) |
| `kaggle-url "BASE URL: … API KEY: …"` | Same, but with the text pasted in quotes |
| `unc` | Opens the chat (OpenCode) on your Kaggle model |
| `unc run "question"` | One answer, printed in the terminal |
| `unc --list` | Shows which model is loaded on the GPUs |
| `unc --dry-run` | Checks everything without opening OpenCode |
| `unc --help` | Shows help |

Problems? See [docs/troubleshooting.md](docs/troubleshooting.md).

## Guides

- **[START-HERE.md](START-HERE.md): complete beginner walkthrough (start here).**
- [Kaggle setup](docs/kaggle-setup.md): account, phone verification, running the notebook, quotas, switching models.
- [Linux, macOS and WSL](docs/linux.md): install, everyday use, updating, uninstalling.
- [Windows](docs/windows.md): WSL (recommended) or native PowerShell.
- [How it works](docs/how-it-works.md): the proxy, the tunnel, how `unc` seals OpenCode, and where files live.
- [Models](docs/models.md): the two built-in profiles, speed, memory, and how to use another model.
- [Troubleshooting](docs/troubleshooting.md): what each error means and how to fix it.

## Requirements

| Where | What |
|---|---|
| Kaggle | A free account with **phone verification** (needed for GPUs and internet). |
| Your PC | **Python 3.8+** and **OpenCode 2.x**. Tested with OpenCode 2.4.6 on Arch Linux. No GPU or big RAM needed. |
| Clipboard (optional) | Linux: `wl-clipboard` (Wayland) or `xclip`/`xsel` (X11). Windows and macOS work out of the box. You can always pass the text as an argument instead. |

**Tested:** a full live run on Linux (Arch, OpenCode 2.4.6) on 2026-12-10. It followed [START-HERE.md](START-HERE.md) from importing the notebook to stopping the session: model download ~3 min, warm-up ~3 min, replies in ~12 s, and file creation plus shell commands worked. **Not yet tested on real hardware:** native Windows and macOS. The code handles them, but please open an issue if something breaks.

## Privacy and security

- The endpoint needs the per-session key, and `kaggle-url` refuses to save an endpoint that answers **without** the key.
- The proxy only exposes the OpenAI-style `/v1/*` API plus a read-only model-status call. Ollama's admin API (pull, delete, etc.) is not reachable from outside.
- The notebook keeps a small `proxy.log` with request sizes and timings. It **never** records prompt or reply text.
- **What others can see:** Kaggle runs the machine and Cloudflare carries the tunnel, so either could technically see your traffic. Don't send anything you would never want a third party to see.
- Keep your Kaggle notebook **private**. Never "Save Version" with outputs that show the key. Stop the session when you're done.
- The key is saved in `~/.config/opencode/kaggle.json`, readable only by you on Linux and macOS, and passed to OpenCode in a short-lived private file, never in an environment variable.

## Responsible use

Uncensored models answer things that filtered models refuse. You are responsible for how you use them and for following the law where you live, [Kaggle's terms](https://www.kaggle.com/terms) and the model licences. The default rules in `config/AGENTS.md` tell the model to flag clearly illegal or seriously harmful requests. Kaggle can limit or suspend accounts that misuse its free GPUs.

## Credits

- Models: [huihui-ai](https://huggingface.co/huihui-ai) abliterated Qwen3 models. GGUF quantisations by [mradermacher](https://huggingface.co/mradermacher).
- Built on [Ollama](https://ollama.com), [Cloudflare quick tunnels](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/do-more-with-tunnels/trycloudflare/), [aiohttp](https://docs.aiohttp.org) and [OpenCode](https://opencode.ai).

## License

[MIT](LICENSE). The models have their own licences; check them on their Hugging Face / Ollama pages.
