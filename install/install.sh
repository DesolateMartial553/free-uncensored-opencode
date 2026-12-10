#!/usr/bin/env sh
# Installer for Linux, macOS and WSL.
# Copies `unc` and `kaggle-url` into ~/.local/bin and the default rules into ~/.config/opencode-unc.
# Safe to run again: it updates the two commands but never overwrites your own AGENTS.md.
set -eu

HERE=$(cd "$(dirname "$0")/.." && pwd)
BIN="${UNC_BIN_DIR:-$HOME/.local/bin}"
CONF="${UNC_CONFIG_DIR:-$HOME/.config/opencode-unc}"

say() { printf '%s\n' "$*"; }

command -v python3 >/dev/null 2>&1 || { say "python3 not found. Install Python 3.8+ first (e.g. sudo apt install python3)."; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' || { say "Python 3.8 or newer is needed."; exit 1; }

mkdir -p "$BIN" "$CONF"
for name in unc kaggle-url; do
    if [ -e "$BIN/$name" ] && ! cmp -s "$HERE/scripts/$name.py" "$BIN/$name"; then
        cp "$BIN/$name" "$BIN/$name.bak"
        say "backed up your existing $BIN/$name to $BIN/$name.bak"
    fi
    cp "$HERE/scripts/$name.py" "$BIN/$name"
    chmod 755 "$BIN/$name"
    say "installed $BIN/$name"
done

if [ -e "$CONF/AGENTS.md" ]; then
    say "kept your existing $CONF/AGENTS.md"
else
    cp "$HERE/config/AGENTS.md" "$CONF/AGENTS.md"
    say "installed default rules to $CONF/AGENTS.md"
fi

case ":$PATH:" in
    *":$BIN:"*) ;;
    *) say ""
       say "NOTE: $BIN is not on your PATH yet. Add this line to ~/.bashrc (or ~/.zshrc), then open a new terminal:"
       say "    export PATH=\"\$HOME/.local/bin:\$PATH\"" ;;
esac

if command -v opencode >/dev/null 2>&1; then
    say "OpenCode found: $(opencode --version 2>/dev/null | head -n 1)"
else
    say ""
    say "OpenCode is not installed yet. Install it, e.g.:  curl -fsSL https://opencode.ai/install | bash"
    say "(or: npm install -g opencode-ai), then open a new terminal."
fi
say ""
say "Done. Next: start the Kaggle notebook (docs/kaggle-setup.md), then run  kaggle-url  and  unc"
