# Troubleshooting

## In the Kaggle notebook

| Symptom | Cause | Fix |
|---|---|---|
| Cell 1: `No internet` | Internet is off, or your phone isn't verified | Settings → **Internet ON**. Verify your phone in your Kaggle account settings. |
| Cell 1: `GPUs found: 1` or `0` | Wrong accelerator | Settings → Accelerator **GPU T4 x2**, then restart the session. |
| Cell 2 download stops or fails | Network hiccup or full disk | Re-run cell 2 (it resumes). Check `df -h`. |
| Cell 3 shows `CPU` in PROCESSOR | Model too big for the GPUs | Use a smaller model or a lower quantisation ([models.md](models.md)). |
| Cell 3 or 5 time out | The first load from disk is slow | Re-run the cell. The second try is usually much faster. |
| Cell 4 self-test: `err:URLError` for both | The new tunnel hostname isn't reachable from inside Kaggle yet | Usually harmless. Run `kaggle-url` on your PC: if it shows 200 and 401, you're fine. |
| Cell 4: `tunnel failed: check cf.log` | Cloudflare quick tunnels are sometimes rate-limited | Wait a minute and re-run cell 4. |
| Cell 4: `without key -> 200` | Something other than the proxy answered | Restart the session and run cells 1 to 4 again. Don't use that URL. |
| Heartbeat: `tunnel: error …` | The tunnel died | Re-run cell 4 (it replaces a dead tunnel), then `kaggle-url` with the new block. |
| Heartbeat: truncation warnings go up | The conversation is longer than the context | In OpenCode, start a new session or use `/compact`. |
| Session stopped by itself | 12-hour limit, idle timeout or weekly quota | Start a new session. Check your quota in the session panel. |

## On your PC

| Message | Meaning | Fix |
|---|---|---|
| `kaggle-url: no text found` | The clipboard is empty, holds an image, or there's no clipboard tool | Copy the text again, or pass it in quotes: `kaggle-url "BASE URL: … API KEY: …"`. |
| `kaggle-url: no 'BASE URL: …' found` | Copied the wrong text | Copy the block between the `=====` lines from cell 4. |
| `with key -> 530` or `error:URLError` | The tunnel isn't ready yet, or it's gone | Wait 15 s and retry. If it repeats, re-run cell 4. |
| `with key -> 401` | Old key (the session or kernel restarted) | Copy the **new** block from cell 4. |
| `unc: no usable …kaggle.json yet` | `kaggle-url` hasn't saved anything yet | Run `kaggle-url` first. |
| `unc: Kaggle endpoint answered HTTP 401` | The key changed | Run `kaggle-url` with the latest block. |
| `unc: … HTTP 530/502` or `unreachable` | Session stopped, or the tunnel died | Start the notebook again (cells 1 to 4), then `kaggle-url`. |
| `unc: the opencode command was not found` | OpenCode isn't installed or isn't on your PATH | Install it ([linux.md](linux.md) / [windows.md](windows.md)) and open a new terminal. |
| `unc: command not found` | `~/.local/bin` isn't on your PATH | `export PATH="$HOME/.local/bin:$PATH"` in `~/.bashrc` / `~/.zshrc`. |
| The reply stops mid-way with `Kaggle proxy: …` | Ollama crashed or the stream broke | Check `ollama.log` in the notebook. Re-run cell 3 to reload the model. |
| Very slow first reply | Huge first prompt (OpenCode's system prompt) | Normal for the first message. Later ones reuse the cache and are faster. |
| The model doesn't use tools | The model lacks tool-calling support | Use one of the built-in profiles. |

## Check everything without starting OpenCode

```sh
unc --dry-run   # tests the endpoint and prints the config it would use (key shortened)
unc --list      # what the server is serving
```
