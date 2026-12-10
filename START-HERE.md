# Start here: step-by-step guide for beginners

This guide assumes you've never used a terminal, Kaggle or OpenCode. Follow it from top to bottom.

**What you're building:** a free AI model that runs on Google-owned Kaggle computers (they have powerful graphics cards, so yours doesn't need one). You chat with it from your own computer through a program called **OpenCode**. It can also read and write files in a folder you choose.

**What you need:**
- A computer running Windows 10/11 or Linux, with an internet connection.
- A phone number (Kaggle needs it once, to unlock its free graphics cards).
- About 30 minutes the first time. After that, about 10 minutes each time you start it.

The guide has four parts:
- **Part 1: Kaggle account and notebook.** Done once.
- **Part 2: Install on your computer.** Done once.
- **Part 3: Using it.** Done every time.
- **Part 4: Finishing.** Done every time, so you don't waste your free hours.

---

## What is a terminal?

A terminal is a window where you type commands instead of clicking. In this guide, a grey box like this one is a command:

```
unc --help
```

To run it: **copy the line exactly** (or type it), click in the terminal window, **paste** it, then press **Enter**.

**How to open a terminal:**
- **Windows:** press the **Windows key**, type `terminal` (or `powershell`), and press **Enter**.
- **Linux:** press **Ctrl + Alt + T**, or search for "Terminal" in your apps menu.

**How to paste into a terminal:**
- **Windows:** **Ctrl + V** or right-click.
- **Linux:** **Ctrl + Shift + V**.

---

## Part 1: Kaggle account and notebook (one time only)

### Step 1.1: Make a Kaggle account
1. Go to <https://www.kaggle.com> and click **Register**. Signing in with Google is the easiest way.
2. Click your profile picture (top right) → **Settings**.
3. Find **Phone verification**, enter your phone number, and type in the code you get by text.
   *Without this, the free graphics cards and internet access stay locked.*

### Step 1.2: Download this project
1. At the top of this GitHub page, click the green **Code** button → **Download ZIP**.
2. Find the ZIP in your **Downloads** folder and extract it:
   - **Windows:** right-click it → **Extract All…** → **Extract**.
   - **Linux:** right-click it → **Extract Here**.
3. You now have a folder called `free-uncensored-opencode-main`. Inside it, the `notebook` folder holds the file `kaggle-uncensored-endpoint.ipynb`.

### Step 1.3: Put the notebook on Kaggle
1. On Kaggle, click **+ Create** (top left) → **New Notebook**.
2. In the notebook's menu bar, click **File** → **Import Notebook**.
3. Upload `kaggle-uncensored-endpoint.ipynb` from the `notebook` folder in step 1.2, then click **Import**.
4. Optionally, click the title at the top and rename it, for example to `my ai model`.
5. Leave it **private** (the default). Never make it public.

Kaggle saves the notebook automatically. Next time, find it under **Your Work** (left sidebar) → **Code**.

---

## Part 2: Install on your computer (one time only)

Do **either** the Windows steps **or** the Linux steps.

### Windows

**Step 2.1: Install Python and Node.js.** Open a terminal (Windows key → type `terminal` → Enter) and run these two commands one at a time. Click **Yes** if Windows asks for permission.

```
winget install -e --id Python.Python.3.12
```

```
winget install -e --id OpenJS.NodeJS.LTS
```

> If `winget` isn't recognised, install the two programs from their websites instead:
> - Python from <https://www.python.org/downloads/>. **Tick "Add python.exe to PATH"** on the first installer screen.
> - Node.js (the "LTS" version) from <https://nodejs.org>.

**Close the terminal and open a new one** so Windows finds the new programs.

**Step 2.2: Install OpenCode.**

```
npm install -g opencode-ai
```

Check that it worked. It should print a version number like `2.4.6`:

```
opencode --version
```

> If it says `'opencode' is not recognized`, close the terminal, open a new one, and try again.

**Step 2.3: Run this project's installer.** This command moves into the folder you extracted in step 1.2:

```
cd $HOME\Downloads\free-uncensored-opencode-main
```

> If you get an error, the ZIP may have made a folder inside a folder. Try this instead:
> `cd $HOME\Downloads\free-uncensored-opencode-main\free-uncensored-opencode-main`

Then run the installer:

```
powershell -ExecutionPolicy Bypass -File install\install.ps1
```

It should end with a green line starting with **Done**.

**Step 2.4: Close the terminal and open a new one**, then check that the commands work:

```
unc --help
```

```
kaggle-url --help
```

Both should print some help text. **Windows is done.** Go to [Part 3](#part-3-using-it-every-time).

> If the Windows installer doesn't work for you, the [Windows guide](docs/windows.md) has another way using WSL (Linux inside Windows).

---

### Linux

**Step 2.1: Install the tools.** Run the line for your Linux (if you're not sure, it's probably Ubuntu/Mint). It asks for your password; nothing shows while you type it, which is normal.

Ubuntu, Mint, Debian, Pop!_OS:
```
sudo apt update && sudo apt install -y python3 git curl wl-clipboard xclip
```

Fedora:
```
sudo dnf install -y python3 git curl wl-clipboard xclip
```

Arch, Manjaro, EndeavourOS, CachyOS:
```
sudo pacman -S --needed python git curl wl-clipboard xclip
```

**Step 2.2: Install OpenCode.**

```
curl -fsSL https://opencode.ai/install | bash
```

**Close the terminal and open a new one**, then check that it worked. It should print a version number:

```
opencode --version
```

**Step 2.3: Download this project and run its installer.** Run these three commands one at a time:

```
git clone https://github.com/DesolateMartial553/free-uncensored-opencode.git
```

```
cd free-uncensored-opencode
```

```
sh install/install.sh
```

It should end with **Done.**

If it also printed **"NOTE: … is not on your PATH yet"**, run this one line, then close the terminal and open a new one:

```
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
```

**Step 2.4: Check that the commands work:**

```
unc --help
```

It should print some help text. **Linux is done.**

---

## Part 3: Using it (every time)

### Step 3.1: Start the Kaggle notebook
1. Open <https://www.kaggle.com> → **Your Work** → **Code** → click your notebook → **Edit**.
2. In the notebook's menu bar, click **Settings**:
   - **Accelerator** → **GPU T4 x2**. A box pops up showing how many GPU hours you have left this week; click **Turn on GPU T4 x2**.
   - Internet: if the menu says **Turn on internet**, click it. If it says **Turn off internet**, internet is already on, so leave it alone.
3. You don't need to start the session yourself: it starts automatically when you run cell 1. The bottom bar says **Draft Session off (run a cell to start)** until then.

### Step 3.2: Run cells 1, 2, 3 and 4, one at a time
The notebook is split into boxes called **cells**. To run one, click inside it and press **Shift + Enter**, or click the ▶ button next to it.

Wait for each cell to **finish** before running the next. A cell has finished when the spinning circle next to it stops.

| Cell | Wait about | When it's done, you should see |
|---|---|---|
| **Cell 1** | 1 minute | `GPUs found: 2` and `CELL 1 OK: now run cell 2` |
| **Cell 2** | 3 to 6 minutes | A download bar reaching 100%, then a list with the model's name |
| **Cell 3** | 1 to 8 minutes | `100% GPU` and `CONTEXT 65536` |
| **Cell 4** | 30 seconds | A `self-test` line, then a block with **BASE URL**, **API KEY** and **MODEL**. The self-test may say `err:URLError` because the brand-new link takes a moment to start working. That's fine: carry on, and `kaggle-url` re-tests it in step 3.4. |

> **Don't use "Run All"**: the last cell runs forever and would block the others.
> If a cell shows a red error, read the message. It usually says exactly what to fix (for example "turn Internet ON"). Then run that cell again.

### Step 3.3: Copy the connection details
At the bottom of cell 4's output there's a block like this:

```
BASE URL: https://some-random-words.trycloudflare.com/v1
API KEY: q1W2e3R4t5Y6u7I8o9P0aSdFgHjKlZx
MODEL: hf.co/mradermacher/...
```

Select those three lines with your mouse and press **Ctrl + C**.

> This key is like a password to *your* model. Don't share it or post it anywhere.

### Step 3.4: Connect your computer
Open a terminal and run:

```
kaggle-url
```

It reads what you just copied. You want to see:

```
with key    -> 200 (want 200)
without key -> 401 (want 401: proves the endpoint is locked)
saved to ...
Now run:  unc
```

> - **It says it found no text?** Copy the block again, or paste it in quotes yourself:
>   `kaggle-url "BASE URL: https://....trycloudflare.com/v1 API KEY: yourkey"`
> - **It shows a number other than 200?** Wait 15 seconds and run `kaggle-url` again. A brand-new connection can take a moment to start.

### Step 3.5: Start chatting
First make a folder for the AI to work in, and move into it.

**Windows:**
```
mkdir $HOME\ai-work
```
```
cd $HOME\ai-work
```

**Linux:**
```
mkdir -p ~/ai-work && cd ~/ai-work
```

(Next time, just run the `cd` line: the folder already exists.)

Now start it:

```
unc
```

OpenCode opens in the terminal. **Type your message at the bottom and press Enter.** The first reply can take up to a minute; later ones are faster.

- The AI can create and edit files **in this folder**, and run commands. It asks before doing anything risky, like deleting.
- To ask a single question without opening the chat window: `unc run "your question here"`
- To leave OpenCode: type `/exit` and press Enter, or press **Ctrl + C**.

### Step 3.6: Start the heartbeat cell (recommended)
Back in Kaggle, run the **last cell** (the heartbeat) by clicking its ▶ button. (Shift + Enter also works, but on the last cell it adds an empty new cell below it.) Every minute it prints a line like `model loaded: ... | tunnel: 200`. If `tunnel:` stops saying `200`, the connection broke: run **cell 4** again, then repeat steps 3.3 and 3.4.

---

## Part 4: Finishing (every time, don't skip it)

Kaggle gives you about **30 free GPU hours a week**, and they keep counting while the session is on, even if you're not using it.

1. In the terminal, leave OpenCode (`/exit` or **Ctrl + C**).
2. In Kaggle, click **Cancel Run** in the toolbar to stop the heartbeat cell. A red `KeyboardInterrupt` message appears, which is normal.
3. In the menu bar, click **Run** → **Stop session**. You should see "Session stopped." and the bottom bar changes to **Draft Session off**.
4. **Never** click **Save Version**: it would save your key in the notebook.

Next time, start again from [Step 3.1](#step-31-start-the-kaggle-notebook). The key and link are new each time, which is why you repeat steps 3.3 and 3.4.

---

## Quick cheat-sheet (after the first time)

1. Kaggle: open the notebook → check **GPU T4 x2** + **Internet On** → run **cells 1, 2, 3, 4** one by one.
2. Copy the **BASE URL / API KEY / MODEL** block.
3. Terminal: `kaggle-url`
4. Terminal: `cd` into your work folder, then `unc`
5. Kaggle: run the **heartbeat** (last cell).
6. Done? `/exit`, **Cancel Run** on the heartbeat, then **Run → Stop session**.

## Something went wrong?

| What you see | What to do |
|---|---|
| Cell 1 says `No internet` | **Settings** menu → **Turn on internet**, then run cell 1 again. If the option is greyed out, verify your phone (step 1.1). |
| Cell 1 says `GPUs found: 1` or `0` | **Settings** menu → **Accelerator** → **GPU T4 x2**, then **Run → Stop session**, then run cell 1 again. |
| `unc: no usable ...kaggle.json yet` | You skipped step 3.4: run `kaggle-url`. |
| `unc: Kaggle endpoint answered HTTP 401` | The key changed (a new session). Copy the new block from cell 4 and run `kaggle-url`. |
| `unc: ... unreachable` or `HTTP 530` | The Kaggle session stopped or the link broke. Run cell 4 again (or all of cells 1 to 4 if the session stopped), then `kaggle-url`. |
| `'unc' is not recognized` / `command not found` | Close the terminal and open a new one. If it still fails, run the installer again (step 2.3). |
| The reply stops in the middle | Run cell 3 again in Kaggle, then ask again. |

More help: [troubleshooting](docs/troubleshooting.md) · [Windows details](docs/windows.md) · [Linux details](docs/linux.md) · [how it works](docs/how-it-works.md) · [other models](docs/models.md)
