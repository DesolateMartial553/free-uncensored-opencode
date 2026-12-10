# How it works

```
OpenCode (your PC)
   │  HTTPS, "Authorization: Bearer <key>"
   ▼
Cloudflare quick tunnel  (https://random-words.trycloudflare.com)
   ▼
Auth proxy, aiohttp, port 18080   (Kaggle notebook, cell 4)
   │  only /v1/* and GET /api/ps, only with the key
   ▼
Ollama, port 11434   (cell 2)  ──►  model on 2× T4 GPUs
```

## The Kaggle side (notebook)

**Cell 2: Ollama settings.** These are tuned for 2× T4 with OpenCode:

| Setting | Value | Reason |
|---|---|---|
| `OLLAMA_KEEP_ALIVE` | `-1` | Never unload the model. An idle unload made the next prompt slow enough to time out. |
| `OLLAMA_CONTEXT_LENGTH` | `65536` | OpenCode's system prompt and tool definitions are large. The default context is far too small. |
| `OLLAMA_NUM_PARALLEL` | `1` | Each parallel slot needs its own KV cache. One slot leaves the most memory for context. |
| `OLLAMA_FLASH_ATTENTION` + `OLLAMA_KV_CACHE_TYPE=q8_0` | on | Halves KV-cache memory with negligible quality loss. |

**Cell 4: the auth proxy.** Ollama has no authentication, so it only listens on `127.0.0.1`, and a small proxy sits in front of it:

- Every request must carry `Authorization: Bearer <key>`. The comparison is constant-time (`hmac.compare_digest`).
- Only the OpenAI-compatible `/v1/*` API and a read-only `GET /api/ps` are allowed. Everything else, including Ollama's admin API (`/api/pull`, `/api/delete`, …) and path tricks (`..`, `//`, `\`), gets a 404.
- OpenCode sends `max_completion_tokens`, but Ollama's OpenAI layer only reads `max_tokens`, so the proxy copies the value across. If a request sets no limit, it is capped at 16384 tokens so a runaway reply can't fill the context.
- During long silences (prompt processing, tool calls that Ollama holds back until complete) the proxy sends an SSE comment (`: ping`) every 15 s. Without it, Cloudflare drops connections after about 100 s of silence.
- If Ollama stops mid-reply, the proxy sends a clear error event instead of silently ending the stream.
- When OpenCode hangs up, the request to Ollama is cancelled, so the GPU stops working on a reply nobody will read.
- `proxy.log` records one line per request: sizes, timings and how it ended. It never records prompt or reply text.

**The tunnel.** `cloudflared tunnel --url` makes a free, temporary public HTTPS address with no Cloudflare account needed. The address changes every time a new tunnel starts. Afterwards the cell tests itself through the tunnel: the key must get 200 and no key must get 401.

**The key** is `secrets.token_urlsafe(24)`, about 190 bits of randomness, generated fresh each session. Re-running cell 4 keeps the same key.

## The PC side

**`kaggle-url`** pulls the URL and key out of the copied text. It only accepts `*.trycloudflare.com` hosts, tests both requests, and writes `~/.config/opencode/kaggle.json` with mode 600 from the moment the file is created.

**`unc`** checks the endpoint, asks `/api/ps` which model is loaded and how big its context is, and then:

1. Writes a temporary OpenCode config (mode 600) with a single provider, `kaggle`. The model is fixed, `small_model` (used for session titles) is the same model, and the context/output limits are declared. Without the limits, OpenCode assumes a 200K context and never compacts the conversation, so Ollama silently drops the oldest messages instead.
2. Points OpenCode at its own folders with `XDG_DATA_HOME`, `XDG_STATE_HOME` and `OPENCODE_CONFIG_DIR`. Your normal OpenCode logins, history, plugins, MCP servers and rules are not visible to it.
3. Sets `OPENCODE_DISABLE_FREE_MODELS=1` and disables Claude Code compatibility loading, so no other model or skill shows up.
4. Removes common provider API-key variables (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, …) from the environment.
5. Copies your normal `permission` rules, then denies `websearch`, `webfetch`, `skill`, `subagent` and `execute`. Those are the paths a prompt could take off your Kaggle box.
6. Starts `opencode --standalone`.

With these steps there is nothing to fall back to: if the Kaggle endpoint is down, `unc` refuses to start instead of quietly using another model.

## Files

| File | Contains | Shared? |
|---|---|---|
| `~/.config/opencode/kaggle.json` | URL + key | Never commit or share it (it's in `.gitignore`). |
| `~/.config/opencode-unc/AGENTS.md` | Rules for the model | Yours to edit |
| `~/.local/share/opencode-unc/`, `~/.local/state/opencode-unc/` | unc sessions and history | Private |
| `$XDG_RUNTIME_DIR/unc-*.json` | Short-lived launch config including the key | Deleted automatically |
| Notebook: `ollama.log`, `proxy.log`, `cf.log` | Server logs (no prompt text in `proxy.log`) | Lost when the session stops |
