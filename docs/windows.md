# Windows guide

You have two options:

| | Option A: WSL (recommended) | Option B: native Windows |
|---|---|---|
| What | Run the Linux version inside Windows Subsystem for Linux | Run everything directly in PowerShell / Windows Terminal |
| Status | Uses the tested Linux path; OpenCode also recommends WSL on Windows | **Untested on real Windows**. The code supports it, but please report problems |
| Effort | One-time WSL install (~10 min) | Python + Node.js installers |

---

## Option A: WSL (recommended)

1. Open **PowerShell as Administrator** and run:
   ```powershell
   wsl --install
   ```
   Restart when asked. On first start, Ubuntu asks you to create a Linux username and password.
2. Open **Ubuntu** from the Start menu and run:
   ```sh
   sudo apt update && sudo apt install -y python3 git curl
   curl -fsSL https://opencode.ai/install | bash
   git clone https://github.com/DesolateMartial553/free-uncensored-opencode.git
   cd free-uncensored-opencode
   sh install/install.sh
   ```
   Close and reopen Ubuntu if the installer tells you `~/.local/bin` isn't on your PATH.
3. Follow the [Linux guide](linux.md) from **step 4**. `kaggle-url` reads the **Windows** clipboard automatically inside WSL, so copy the block in your browser and run `kaggle-url` in Ubuntu.

Your Windows files are under `/mnt/c/Users/<you>/` inside WSL, so you can `cd` there before running `unc` to work on them.

---

## Option B: native Windows

### 1. Install Python

- Download Python 3 from <https://www.python.org/downloads/windows/>.
- In the installer, **tick "Add python.exe to PATH"**, then click *Install Now*.
- Check it in a **new** terminal: `py --version` (or `python --version`).

### 2. Install OpenCode

Pick one:

```powershell
# with Node.js LTS from https://nodejs.org  (then open a new terminal)
npm install -g opencode-ai

# or with Scoop (https://scoop.sh)
scoop install opencode
```

Check it: `opencode --version`. If Windows says `opencode` isn't recognised after the npm install, open a new terminal. If it still fails, make sure `%APPDATA%\npm` is on your PATH.

### 3. Get the repo

- With Git: `git clone https://github.com/DesolateMartial553/free-uncensored-opencode.git`
- Or click **Code → Download ZIP** on GitHub and extract it, for example to `Documents\free-uncensored-opencode`.

### 4. Run the installer

Open **PowerShell** in the repo folder (Shift + right-click the folder → *Open in Terminal*) and run:

```powershell
powershell -ExecutionPolicy Bypass -File install\install.ps1
```

It will:
- copy `unc.py` and `kaggle-url.py` to `%LOCALAPPDATA%\Programs\free-uncensored-opencode`, and create `unc.cmd` and `kaggle-url.cmd` there so you can type `unc` and `kaggle-url`;
- add that folder to **your user PATH** (no admin rights needed);
- copy the default model rules to `%USERPROFILE%\.config\opencode-unc\AGENTS.md`, but never overwrite one you already have.

**Close the terminal and open a new one** so the PATH change takes effect.

### 5. Connect and use it

1. Start the Kaggle notebook and run cells 1 to 4 ([kaggle-setup.md](kaggle-setup.md)).
2. Select the **BASE URL / API KEY / MODEL** lines in cell 4's output and press **Ctrl+C**.
3. In a new terminal:
   ```powershell
   kaggle-url
   unc
   ```
   You can also paste the text directly: `kaggle-url "BASE URL: https://xxxx.trycloudflare.com/v1 API KEY: yourkey"`

All the commands from the Linux guide work the same way: `unc run "prompt"`, `unc --list`, `unc --model 27b`, `unc --dry-run`, `unc --help`.

### Where things are stored on Windows

| What | Where |
|---|---|
| Endpoint URL + key | `%USERPROFILE%\.config\opencode\kaggle.json` |
| Model rules (edit me) | `%USERPROFILE%\.config\opencode-unc\AGENTS.md` |
| unc chat history and sessions | `%LOCALAPPDATA%\opencode-unc\data` and `...\state` |
| Short-lived launch config | your temp folder (`%TEMP%\unc-*.json`), deleted when OpenCode exits |
| The commands | `%LOCALAPPDATA%\Programs\free-uncensored-opencode` |

On Windows, the key file is protected by your user account's folder permissions, not Linux-style file modes. Don't share your user profile folder.

### Windows-specific troubleshooting

| Problem | Fix |
|---|---|
| `running scripts is disabled on this system` | Use the exact command in step 4 (`-ExecutionPolicy Bypass` applies only to that one run). |
| `'unc' is not recognized` | Open a **new** terminal after installing. Check that `%LOCALAPPDATA%\Programs\free-uncensored-opencode` appears in `echo $env:Path`. |
| `Python was not found; run without arguments to install from the Microsoft Store` | That's the Store stub. Install Python from python.org with "Add to PATH" ticked, then re-run the installer. |
| `kaggle-url: no text found` | Copy the text again (not a screenshot), or pass it in quotes as shown above. |
| OpenCode looks garbled in the old console | Use **Windows Terminal** (free in the Microsoft Store). |

If something else breaks on native Windows, use Option A (WSL) and please open an issue with the error message.

### Uninstalling (native)

Delete these folders:
- `%LOCALAPPDATA%\Programs\free-uncensored-opencode`
- `%USERPROFILE%\.config\opencode-unc`
- `%LOCALAPPDATA%\opencode-unc`

Also delete the file `%USERPROFILE%\.config\opencode\kaggle.json`. Then remove the Programs folder from your user PATH: *Settings → System → About → Advanced system settings → Environment Variables*.
