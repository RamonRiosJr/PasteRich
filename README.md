<div align="center">
  <img src="assets/icon.png" width="128" height="128" alt="PasteRich Logo">
  <h1>PasteRich</h1>
  <h3>AI content. Perfectly pasted.</h3>
  <p><b>The lightweight formatting companion for ChatGPT, Claude, Gemini, and other AI tools.</b></p>
  <p>Stop fixing broken Markdown in Word, Outlook, and Google Docs. Copy from AI, press one keyboard shortcut, and paste clean rich text—100% locally and offline.</p>

  [![License: MIT](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)
  [![Version](https://img.shields.io/badge/version-1.3.0-blue.svg)](https://github.com/RamonRiosJr/PasteRich/releases/latest)
  [![Platform](https://img.shields.io/badge/platform-windows%20%7C%20macos%20%7C%20linux-lightgrey)](https://github.com/RamonRiosJr/PasteRich/releases/latest)
  [![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
  [![Website](https://img.shields.io/badge/website-ramonrios.net%2Fpasterich-0ea5e9.svg)](https://ramonrios.net/pasterich)
  [![Changelog](https://img.shields.io/badge/changelog-view-green)](CHANGELOG.md)
</div>

---

## Stop Fixing Formatting. Just Paste.

AI creates the content. PasteRich makes it ready to use.

When you copy a report, table, email, or code snippet from **ChatGPT**, **Claude**, or **Gemini**, pasting it into Microsoft Word, Outlook, Teams, or Google Docs leaves behind raw `**asterisks**`, `### headings`, broken pipe tables, and unstyled code blocks.

**PasteRich** is not another AI writer, Markdown editor, or clipboard history manager. It is a tiny native desktop utility that runs silently in your system tray/menu bar and turns AI-generated Markdown into cleanly styled rich text the moment you press **`F8`** (or any shortcut you choose).

```text
ChatGPT / Claude / Gemini  ──▶  Copy response  ──▶  Press F8  ──▶  Word / Outlook / Google Docs
   (Markdown output)            (Stay in app)      (100% local)     (Ready-to-use rich text)
```

---

## Why PasteRich vs. Other Approaches

| Typical Alternative | Competitor Approach | PasteRich Approach |
| :--- | :--- | :--- |
| **Markdown editors** | Open a separate editor to paste & export | **Stay in your current app** — convert directly on paste |
| **Browser converters** | Switch tabs, paste into a web tool, copy again | **Desktop-wide workflow** — works across Word, Outlook, Teams, Docs, Notion, Slack |
| **Word-only add-ins** | Locked inside Microsoft Word | **Cross-platform utility** — Windows (`CF_HTML`), macOS (`NSPasteboard` RTF), Linux (`xclip`) |
| **Document exporters** | Save and manage `.docx` / `.pdf` files | **Simply copy and paste** — preserves original clipboard text right after pasting |

---

## Key Features

- **One Keyboard Shortcut (`F8` default):** Copy from ChatGPT, Claude, Gemini, or any editor, switch to your destination app, and press `F8` (customizable anytime via the dark-mode **Change Shortcut...** dialog).
- **5 Built-In Formatting Profiles:** Right-click the tray icon → **Formatting Profile** to switch instantly between:
  1. **Word Professional** *(default)* — Calibri/Segoe UI, navy headings, crisp bordered & zebra-striped tables tailored for Word and Outlook.
  2. **Modern (GitHub)** — Clean GitHub-inspired styling with Monokai syntax highlighting.
  3. **Minimal** — Lightweight neutral typography ideal for Gmail, Outlook emails, and Google Docs.
  4. **Academic** — Georgia/Times serif typography with formal print-ready table rules.
  5. **Code Documentation** — High-clarity engineering spec styling with inline code pills and Monokai blocks.
- **10-Second Interactive First-Run Demo:** Copies a realistic AI sample to your clipboard, lets you preview the output, and confirms your first formatted paste live.
- **Clear Paste Confirmation:** Optional non-intrusive system tray notification & tray tooltip update confirming which profile was applied.
- **Smart AI Markdown Normalization:** Automatically fixes missing blank lines before lists, tables, and fenced code blocks, and handles Windows `CRLF` line endings cleanly.
- **Smart Pass-Through:** If your clipboard holds plain text without Markdown syntax, pressing `F8` performs a normal paste (`Ctrl+V` / `Cmd+V`).
- **Custom CSS Override (`style.css`):** Drop a `style.css` next to the PasteRich executable to apply your own corporate or personal styling.

---

## Local-First & Offline Privacy

People paste confidential business proposals, clinical notes, internal reports, and source code into desktop apps every day.

- **100% Local Formatting:** Every Markdown-to-HTML/RTF conversion happens locally on your CPU in milliseconds—zero cloud conversion, zero external API calls, and no account required.
- **Offline Ready:** Works completely offline. Optional background GitHub update checks can be turned off anytime via **Tray Menu → Preferences → Auto-Check for Updates**.
- **Optional Opt-In Plugins Only:** External AI/MCP plugins in `plugins/` are disabled by default and never load unless you explicitly enable and configure them in `config.json`.

---

## Download & Install (Windows · macOS · Linux)

Grab the latest standalone build from **[GitHub Releases](https://github.com/RamonRiosJr/PasteRich/releases/latest)** or **[ramonrios.net/pasterich](https://ramonrios.net/pasterich)**.

### Windows
1. Download **[PasteRich-Windows.exe](https://github.com/RamonRiosJr/PasteRich/releases/latest/download/PasteRich-Windows.exe)** (portable standalone executable—no installer required).
2. Double-click `PasteRich-Windows.exe` (if SmartScreen prompts on first run of a new release, click **More info → Run anyway**).
3. Complete the 10-second welcome demo, or copy any AI response and press **`F8`** inside Word, Outlook, or Teams.

### macOS
1. Download **[PasteRich-macOS.zip](https://github.com/RamonRiosJr/PasteRich/releases/latest/download/PasteRich-macOS.zip)** and unzip it.
2. Remove the macOS quarantine attribute for unsigned open-source builds if needed:
   ```bash
   xattr -cr PasteRich
   chmod +x PasteRich
   ```
3. Launch `PasteRich` and grant **Accessibility / Input Monitoring** permission in **System Settings → Privacy & Security** so global hotkeys work across apps.

### Linux
1. Install `xclip` (required for X11 HTML clipboard injection):
   ```bash
   sudo apt install -y xclip
   ```
2. Download **[PasteRich-Linux.zip](https://github.com/RamonRiosJr/PasteRich/releases/latest/download/PasteRich-Linux.zip)**, extract it, make it executable, and run:
   ```bash
   chmod +x PasteRich
   ./PasteRich
   ```

---

## Configuration (`config.json` & `style.css`)

Right-click the purple PasteRich tray icon to:
- Switch **Formatting Profile** (`Word Professional`, `Modern (GitHub)`, `Minimal`, `Academic`, `Code Documentation`)
- **Change Shortcut...** (1-click presets: `F8`, `Ctrl+Shift+V`, `Alt+V`, `F9`, or any custom shortcut)
- Toggle **Run on Startup**, **Paste Confirmation**, and **Auto-Check for Updates**

PasteRich persists settings in `config.json` next to the executable:

```json
{
    "hotkey": "f8",
    "theme": "default",
    "profile": "word_professional",
    "show_notifications": true,
    "auto_check_updates": true
}
```

---

## Guides & Tutorials

- [How to Paste ChatGPT Responses into Word Without Losing Formatting](https://ramonrios.net/pasterich)
- [PasteRich Product Page & Live Downloads](https://ramonrios.net/pasterich)
- [Internal Architecture & Plugin Engine](docs/ARCHITECTURE.md)
- [Product Positioning & Go-To-Market Playbook](docs/GTM_PLAYBOOK.md)

---

## Building from Source

PasteRich is built in Python with `PyInstaller`.

```bash
git clone https://github.com/RamonRiosJr/PasteRich.git
cd PasteRich
python -m venv venv
```

Activate your environment:
- **Windows:** `.\venv\Scripts\activate`
- **macOS/Linux:** `source venv/bin/activate`

Install dependencies, run tests, and build:
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python build.py
```

The standalone binary is created inside `dist/`.

---

## License

Distributed under the **MIT License**. See [LICENSE](LICENSE) for full details.
