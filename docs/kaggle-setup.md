# Kaggle setup (do this every session)

The model runs on a free Kaggle notebook with two NVIDIA T4 GPUs (2 × 16 GB). This guide covers the one-time account setup, then the steps you repeat each time.

## One-time setup

1. **Create an account** at <https://www.kaggle.com>.
2. **Verify your phone number:** *Settings → Phone verification*. Without it, Kaggle doesn't allow GPUs or internet access in notebooks.
3. **Import the notebook:**
   - Click **Create → New Notebook**.
   - In the notebook, choose **File → Import Notebook** and upload [`notebook/kaggle-uncensored-endpoint.ipynb`](../notebook/kaggle-uncensored-endpoint.ipynb) from this repo.
   - Rename it to anything you like, for example "cloud model".
4. **Keep it private.** Notebooks are private by default; leave them that way.

## Every session

### 1. Settings (the notebook's **Settings** menu)

| Setting | Value | Why |
|---|---|---|
| **Accelerator** | **GPU T4 x2** | The default model needs both GPUs (about 23 GB). A single P100 or T4 is too small. |
| **Internet** | **On** | Needed to download Ollama and the model, and for the tunnel. |
| Persistence | Off (default) | Not needed. |

Choosing GPU T4 x2 opens a box showing the GPU hours you have left; click **Turn on GPU T4 x2**. For internet, if the menu says **Turn off internet**, it's already on. The session starts automatically when you run cell 1.

### 2. Run the cells one at a time

> Don't use **Run All**: the last cell loops forever and would block cells further down.

| Cell | What it does | What you should see | Time |
|---|---|---|---|
| **1** Install | Checks internet, installs `zstd`, installs Ollama | `GPUs found: 2` and `CELL 1 OK: now run cell 2` | ~1 min |
| **2** Server + model | Starts Ollama with tuned settings and downloads the model chosen by `PROFILE` | A download progress bar, then the model listed by `ollama list` | ~3 to 6 min |
| **3** Warm-up (**required**) | Loads the model onto the GPUs so your first prompt doesn't time out | `PROCESSOR 100% GPU`, `CONTEXT 65536`, `Truncation warnings so far: 0` | ~1 to 8 min (first load is the slowest) |
| **4** Proxy + tunnel | Starts the locked proxy and a Cloudflare tunnel, then tests both | A self-test line, then a block with **BASE URL / API KEY / MODEL**. Right after a new tunnel starts, the self-test can show `err:URLError` while the hostname comes alive; `kaggle-url` tests it again | ~30 s |
| 5 (optional) | Switches model without restarting anything | `now serving ...` | a few min |
| **Heartbeat** (last) | Prints status every minute and keeps the session busy | Lines like `12:00:00 | model loaded: ... | tunnel: 200` | runs until you stop it |

### 3. Copy the block from cell 4

It looks like this:

```
======================================================================
BASE URL: https://some-random-words.trycloudflare.com/v1
API KEY: q1W2e3R4t5Y6u7I8o9P0aSdFgHjKlZx
MODEL: hf.co/mradermacher/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-i1-GGUF:Q4_K_M
======================================================================
```

Select those lines, press **Ctrl+C**, and run `kaggle-url` on your PC. See the [Linux](linux.md) or [Windows](windows.md) guide.

### 4. Start the heartbeat cell, then use `unc`

The heartbeat shows problems early. If `tunnel:` stops saying `200`, the tunnel died. If `truncation warnings` goes up, your conversation is longer than the model's context.

### 5. When you're done

1. Click **Cancel Run** in the toolbar to stop the heartbeat. A red `KeyboardInterrupt` is normal.
2. Click **Run → Stop session**. GPU hours keep counting until the session is stopped.
3. Never click **Save Version** after running cell 4: a saved version would contain your key in its output.

## Quotas and limits

- **About 30 GPU hours per week**, reset weekly. Your remaining quota is shown in the session panel.
- **One session lasts at most 12 hours.** After that, start again from step 1.
- Idle sessions may be stopped. The heartbeat counts as activity, but don't rely on it for unattended use.
- Kaggle's limits change from time to time. Check the [Kaggle docs](https://www.kaggle.com/docs/notebooks) if the numbers above look different.

## Re-running cells

- Re-running **cell 2 or 4 is safe.** They reuse the running server, the **same key** and the same tunnel. A new tunnel is only made if the old one died. If the URL changes, run `kaggle-url` again.
- After a **kernel restart**, the key and URL change, so run cells 2 to 4 again and then `kaggle-url`.

## Switching models (cell 5)

Edit the `NEW = ...` line, for example `MODELS["allrounder"]`, and run cell 5. It downloads the new model, unloads the old one and loads the new one. The URL and key **stay the same**, and `unc` picks up the loaded model by itself. See [models.md](models.md).
