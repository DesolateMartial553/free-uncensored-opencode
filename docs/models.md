# Models

The notebook has two built-in profiles. Choose one with `PROFILE = "..."` at the top of cell 2, or switch during a session with cell 5.

| Profile | Model | Size | Speed on 2× T4 | Good for |
|---|---|---|---|---|
| `coder` (default) | [Huihui Qwen3-Coder-30B-A3B abliterated](https://huggingface.co/mradermacher/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-i1-GGUF), Q4_K_M | ~19 GB | ~40 tokens/s (measured) | Coding, tool use, fast answers. It's a mixture-of-experts model with only ~3B parameters active per token, which is why it's fast. |
| `allrounder` | [`huihui_ai/Qwen3.8-abliterated:27b`](https://ollama.com/huihui_ai) | ~18 GB | ~10 to 15 tokens/s (estimate) | Writing, research, editing documents. A dense model: slower, but more careful. |

"Abliterated" means the model's refusal direction has been removed from its weights, so it answers instead of refusing. Its knowledge and skills are otherwise unchanged.

## Other options (commented in cell 2)

```python
# Single 16 GB GPU (e.g. Colab T4):
MODEL = "hf.co/bartowski/mlabonne_Qwen3-14B-abliterated-GGUF:Q4_K_M"
# Faster general model (mixture-of-experts, ~24 GB):
MODEL = "huihui_ai/Qwen3.6-abliterated:35b"
```

## Using any other model

Any Ollama tag, or any `hf.co/<user>/<repo>-GGUF:<quant>` link, works:

1. Set `NEW = "<tag>"` in cell 5 and run it. Alternatively, set `MODEL` in cell 2 before the first run.
2. `unc --list` shows what the server has (`*` marks the loaded model). `unc` uses the loaded one automatically.

**Rules of thumb for 2× T4 (32 GB VRAM in total):**
- Model file plus KV cache must fit in about 30 GB. At 65K context with a q8_0 cache, leave 4 to 8 GB for the cache.
- Q4_K_M is the best quality-per-GB for this hardware. Q5/Q6 only fit for models under about 20B parameters.
- After warm-up (cell 3), `ollama ps` must show **100% GPU**. Anything like `40%/60% CPU/GPU` means the model spilled into system RAM and will be very slow.
- The model must support **tool calling**, or OpenCode can't edit files or run commands with it.
- Disk space is limited and every model you pull stays on it until the session ends. Cell 5 runs `df -h` first so you can check.
