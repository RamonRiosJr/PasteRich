# PasteRich Product Roadmap

## Phase 1: Adoption (Shipped in v1.3.0)
- [x] **10-Second Interactive Onboarding:** Sample AI response button, live profile selector, browser preview, and first-paste confirmation badge.
- [x] **Cross-Platform Shortcut Picker:** Dark-mode Tkinter dialog with 1-click presets (`F8`, `Ctrl+Shift+V`, `Alt+V`, `F9`) across Windows, macOS, and Linux.
- [x] **Organized Tray / Menu Bar Controls:** Clean profile switcher, preferences submenu, and troubleshooting submenu.
- [x] **Clear Paste Confirmation:** Tray notification & tooltip showing when formatting is applied.
- [x] **Platform-Specific Download & Install Guides:** Dedicated instructions on `README.md` and `https://ramonrios.net/pasterich`.

## Phase 2: Differentiation (Shipped Core + Next)
- [x] **Built-In Formatting Profiles:** `Word Professional`, `Modern (GitHub)`, `Minimal`, `Academic`, and `Code Documentation`.
- [x] **Word-Friendly Inline Table & Code Styling:** Inline HTML attributes + table borders/cellpadding for reliable Word, Outlook, and Google Docs pasting.
- [ ] **Extended Markdown & Math Support:** LaTeX/MathML rendering (`$...$` / `$$...$$` from ChatGPT/Claude) into Word-compatible equations or clean formatted blocks, plus Mermaid diagram handling.
- [ ] **Optional Auto-Convert Clipboard Mode:** Opt-in clipboard watcher toggle that converts Markdown automatically on `Ctrl+C` without needing a separate paste hotkey.
- [ ] **Signed Cross-Platform Installers:** Code-signed `.msi` (Windows), notarized `.dmg` (macOS), and `.deb` / AppImage (Linux).

## Phase 3: Growth & Ecosystem
- [ ] **Portable Profile Export/Import & Community Themes:** Shareable CSS/JSON theme packs.
- [ ] **Localization:** UI translations for Spanish, Portuguese, French, German, and Japanese.
- [ ] **Plugin Development Guide & Official Integrations:** Document `plugins/` API and ship opt-in Odoo Helpdesk/CRM, Jira, and Linear plugins.
- [ ] **Privacy-Respecting Opt-In Feedback / Diagnostics Portal:** Strictly opt-in diagnostics and feature voting.
