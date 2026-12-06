# Changelog

All notable changes to PasteRich will be documented in this file.

## [1.3.0] - 2026-12-05
### Added
- **5 Built-In Formatting Profiles:** Switch on the fly from the system tray between `Word Professional` (default), `Modern (GitHub)`, `Minimal`, `Academic`, and `Code Documentation`.
- **Word-Friendly Inline HTML Styling:** Injects clean inline styles and table borders/cellpadding onto headings, tables, blockquotes, and code blocks so Microsoft Word, Outlook, and Google Docs preserve formatting reliably.
- **Interactive 10-Second Onboarding:** Rebuilt the welcome screen with a 1-click sample AI response copier, live profile & shortcut controls, browser preview button, and live first-paste confirmation badge.
- **Cross-Platform Dark-Mode Shortcut Picker:** Replaced the Windows-only PowerShell prompt with a cross-platform Tkinter dialog supporting 1-click presets (`F8`, `Ctrl+Shift+V`, `Alt+V`, `F9`) and custom shortcuts.
- **Clear Paste Confirmation:** Added optional system tray notifications (`Preferences -> Paste Confirmation`) and active profile/shortcut status in the tray tooltip.
- **Offline Update Control:** Added `Preferences -> Auto-Check for Updates` so users can disable background GitHub release checks for strict offline operation.
- **Unit Test Suite:** Added `tests/test_pasterich.py` covering Markdown detection, AI output normalization, and all 5 formatting profiles.

### Fixed
- **AI Markdown Table & List Quirks:** Added `normalize_ai_markdown()` to handle Windows `CRLF` endings and insert missing blank lines before lists, Markdown tables, and fenced code blocks commonly emitted by ChatGPT, Claude, and Gemini.
- **Table-Only Detection:** `is_markdown()` now detects standalone Markdown tables, task lists, strikethrough, horizontal rules, and inline code.

## [1.2.5] - 2026-08-25
### Added
- Restart App button to system tray menu for quick refresh.

## [1.2.4] - 2026-07-29
### Fixed
- macOS and Linux artifact generation for GitHub release.

## [1.2.1] - 2026-07-29
### Added
- Version badge to README.
- Automated release workflow and version bumping script.

## [1.2.0] - 2026-07-29
### Added
- First-run welcome screen.
- Auto-update checker directly from GitHub releases.

## [1.1.0] - 2026-07-27
### Added
- Dynamic plugin architecture with AI Rewrite and MCP capabilities.
- Cross-platform GitHub Actions matrix build.
- Next-level Tkinter About UI and Support URLs to system tray menu.

## [1.0.0] - Initial Releases (2026-07-22 to 2026-07-24)
### Added
- Native Tkinter UI for changing hotkeys dynamically.
- Dynamic hotkey label to system tray menu.
- Enterprise Logging, Type Hints, and MIT License.
- Complete overhaul of README to an elite professional standard.
### Changed
- Changed default hotkey to F8.
### Fixed
- CF_HTML null terminator payload issue on Windows.
