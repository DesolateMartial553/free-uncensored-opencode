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

## Quick start

1. **Kaggle:** import the notebook, set **GPU T4 x2** and **Internet ON**, then run cells 1 to 4 one at a time. See [docs/kaggle-setup.md](docs/kaggle-setup.md).
2. **Your PC:** install Python 3.8+ and OpenCode, then run the installer:
   - Linux / macOS / WSL: `sh install/install.sh`. See [docs/linux.md](docs/linux.md).
   - Windows: `powershell -ExecutionPolicy Bypass -File install\install.ps1`. See [docs/windows.md](docs/windows.md).
3. **Connect:** copy the `BASE URL / API KEY / MODEL` block printed by cell 4, then run `kaggle-url`.
4. **Use it:** run `unc` (interactive) or `unc run "your prompt"` (one-shot).
5. **Finish:** stop the heartbeat cell, then **stop the Kaggle session** so you don't waste GPU hours.

You repeat steps 1, 3 and 4 every time you start a new Kaggle session, because the URL and key change each session.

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
