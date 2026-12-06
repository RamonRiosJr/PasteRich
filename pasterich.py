import sys
import os
import re
import time
import threading
import subprocess
import tempfile
import json
import logging
import markdown
import keyboard
import pystray
import webbrowser
import urllib.request
import urllib.error
import shutil
from collections import OrderedDict
from PIL import Image
from typing import Optional, Dict, Any, Callable, List

__version__ = "1.3.0"

# ---------------------------------------------------------
# OS-Specific Imports and Helpers
# ---------------------------------------------------------

IS_WIN: bool = sys.platform == 'win32'
IS_MAC: bool = sys.platform == 'darwin'
IS_LINUX: bool = sys.platform.startswith('linux')

if IS_WIN:
    import win32clipboard
    import win32con
    import win32com.client

# ---------------------------------------------------------
# Brand, Formatting Profiles & Sample Content
# ---------------------------------------------------------

WEBSITE_URL = "https://ramonrios.net/pasterich"
GITHUB_REPO_URL = "https://github.com/RamonRiosJr/PasteRich"
SUPPORT_URL = "https://ramonrios.net/helpdesk"

SAMPLE_AI_MARKDOWN = """# Quarterly AI Rollout Summary

Here is a ready-to-paste summary prepared from **ChatGPT / Claude / Gemini**:

- **Zero cleanup required:** Headings, bold text, and bullets stay intact.
- **Native Word & Outlook tables:** Column headers and borders paste cleanly.
- **Local-first privacy:** Conversion runs 100% offline on your device.

| Metric | Before PasteRich | With PasteRich |
| :--- | :--- | :--- |
| Formatting Cleanup | 3-5 minutes | **0 seconds** |
| Tables & Lists | Broken asterisks | **Clean native styling** |
| Workflow | Copy -> Editor -> Fix | **Copy -> Press Hotkey** |

> Tip: Right-click the PasteRich tray icon anytime to switch between Word Professional, Modern, Minimal, Academic, or Code Documentation profiles.
"""

FORMATTING_PROFILES: "OrderedDict[str, Dict[str, Any]]" = OrderedDict([
    ("word_professional", {
        "label": "Word Professional",
        "description": "Calibri/Segoe UI, navy headings, solid table borders for Word & Outlook.",
        "pygments_style": "default",
        "css": """
body { font-family: "Segoe UI", Calibri, Arial, sans-serif; font-size: 11pt; line-height: 1.5; color: #1F2937; }
h1, h2, h3, h4 { color: #0F2942; font-weight: 700; margin-top: 14px; margin-bottom: 6px; }
p { margin: 0 0 10px 0; }
pre { background-color: #F3F4F6; border: 1px solid #D1D5DB; border-radius: 4px; padding: 12px; overflow: auto; }
code { font-family: Consolas, "Courier New", monospace; background-color: #F3F4F6; color: #111827; padding: 1px 4px; border-radius: 3px; font-size: 90%; }
pre code { background-color: transparent; padding: 0; }
blockquote { padding: 6px 12px; color: #374151; border-left: 3px solid #1D4ED8; background-color: #F8FAFC; margin: 10px 0; }
table { border-collapse: collapse; margin: 12px 0; width: 100%; }
table th { background-color: #1E3A5F; color: #FFFFFF; font-weight: 700; text-align: left; padding: 7px 10px; border: 1px solid #1E3A5F; }
table td { padding: 6px 10px; border: 1px solid #CBD5E1; color: #1F2937; }
table tr:nth-child(2n) td { background-color: #F8FAFC; }
a { color: #1D4ED8; text-decoration: underline; }
""",
        "inline": {
            "body": "font-family:'Segoe UI',Calibri,Arial,sans-serif;font-size:11pt;line-height:1.5;color:#1F2937;",
            "h1": "font-family:'Segoe UI',Calibri,Arial,sans-serif;font-size:18pt;font-weight:700;color:#0F2942;margin:14px 0 6px 0;",
            "h2": "font-family:'Segoe UI',Calibri,Arial,sans-serif;font-size:14pt;font-weight:700;color:#0F2942;margin:12px 0 6px 0;",
            "h3": "font-family:'Segoe UI',Calibri,Arial,sans-serif;font-size:12pt;font-weight:700;color:#1E3A5F;margin:10px 0 4px 0;",
            "h4": "font-family:'Segoe UI',Calibri,Arial,sans-serif;font-size:11pt;font-weight:700;color:#1E3A5F;margin:8px 0 4px 0;",
            "h5": "font-family:'Segoe UI',Calibri,Arial,sans-serif;font-size:10.5pt;font-weight:700;color:#334155;margin:6px 0 4px 0;",
            "h6": "font-family:'Segoe UI',Calibri,Arial,sans-serif;font-size:10pt;font-weight:700;color:#475569;margin:6px 0 4px 0;",
            "table": "border-collapse:collapse;width:100%;margin:10px 0;border:1px solid #CBD5E1;",
            "th": "background-color:#1E3A5F;color:#FFFFFF;font-weight:700;text-align:left;padding:7px 10px;border:1px solid #1E3A5F;",
            "td": "padding:6px 10px;border:1px solid #CBD5E1;color:#1F2937;",
            "blockquote": "border-left:3px solid #1D4ED8;background-color:#F8FAFC;padding:6px 12px;margin:10px 0;color:#374151;",
            "pre": "background-color:#F3F4F6;border:1px solid #D1D5DB;padding:10px;font-family:Consolas,'Courier New',monospace;font-size:9.5pt;",
            "code": "font-family:Consolas,'Courier New',monospace;background-color:#F3F4F6;color:#111827;padding:1px 4px;font-size:90%;",
            "hr": "border:none;border-top:1px solid #CBD5E1;margin:12px 0;",
            "a": "color:#1D4ED8;text-decoration:underline;",
        },
    }),
    ("modern", {
        "label": "Modern (GitHub)",
        "description": "Inter/Segoe UI with clean GitHub styling and Monokai code blocks.",
        "pygments_style": "monokai",
        "css": """
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; line-height: 1.55; color: #1F2328; }
h1, h2, h3, h4 { color: #1F2328; font-weight: 600; margin-top: 16px; margin-bottom: 8px; }
pre { background-color: #272822; color: #F8F8F2; border-radius: 6px; padding: 14px; overflow: auto; }
code { font-family: ui-monospace, SFMono-Regular, Consolas, monospace; background-color: rgba(175,184,193,0.2); padding: 0.2em 0.4em; border-radius: 6px; font-size: 85%; }
pre code { background-color: transparent; padding: 0; }
blockquote { padding: 0 1em; color: #656D76; border-left: 0.25em solid #D0D7DE; margin: 10px 0; }
table { border-collapse: collapse; margin-bottom: 16px; }
table th, table td { padding: 6px 13px; border: 1px solid #D0D7DE; }
table th { background-color: #F6F8FA; font-weight: 600; color: #1F2328; }
table tr:nth-child(2n) { background-color: #F6F8FA; }
a { color: #0969DA; text-decoration: underline; }
""",
        "inline": {
            "body": "font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;line-height:1.55;color:#1F2328;",
            "h1": "font-size:20pt;font-weight:600;color:#1F2328;margin:16px 0 8px 0;",
            "h2": "font-size:15pt;font-weight:600;color:#1F2328;margin:14px 0 6px 0;",
            "h3": "font-size:12.5pt;font-weight:600;color:#1F2328;margin:12px 0 4px 0;",
            "h4": "font-size:11pt;font-weight:600;color:#1F2328;margin:10px 0 4px 0;",
            "h5": "font-size:10.5pt;font-weight:600;color:#1F2328;margin:8px 0 4px 0;",
            "h6": "font-size:10pt;font-weight:600;color:#656D76;margin:8px 0 4px 0;",
            "table": "border-collapse:collapse;margin:12px 0;border:1px solid #D0D7DE;",
            "th": "background-color:#F6F8FA;color:#1F2328;font-weight:600;padding:6px 13px;border:1px solid #D0D7DE;text-align:left;",
            "td": "padding:6px 13px;border:1px solid #D0D7DE;color:#1F2328;",
            "blockquote": "padding:2px 12px;color:#656D76;border-left:4px solid #D0D7DE;margin:10px 0;",
            "pre": "background-color:#272822;color:#F8F8F2;padding:12px;font-family:Consolas,monospace;font-size:9.5pt;",
            "code": "font-family:Consolas,monospace;background-color:#EFF1F3;color:#1F2328;padding:2px 5px;font-size:90%;",
            "hr": "border:none;border-top:1px solid #D0D7DE;margin:14px 0;",
            "a": "color:#0969DA;text-decoration:underline;",
        },
    }),
    ("minimal", {
        "label": "Minimal",
        "description": "Lightweight neutral styling for Gmail, Outlook emails & Google Docs.",
        "pygments_style": "friendly",
        "css": """
body { font-family: Arial, Helvetica, sans-serif; font-size: 10.5pt; line-height: 1.5; color: #222222; }
h1, h2, h3, h4 { color: #111111; font-weight: 600; margin-top: 12px; margin-bottom: 4px; }
pre { background-color: #F7F7F7; padding: 10px; border-radius: 4px; overflow: auto; }
code { font-family: Consolas, monospace; background-color: #F3F4F6; padding: 1px 4px; font-size: 90%; }
pre code { background-color: transparent; padding: 0; }
blockquote { padding-left: 10px; color: #555555; border-left: 2px solid #CCCCCC; margin: 8px 0; }
table { border-collapse: collapse; margin: 10px 0; }
table th, table td { padding: 5px 10px; border: 1px solid #E5E7EB; text-align: left; }
table th { background-color: #F9FAFB; font-weight: 600; }
a { color: #2563EB; text-decoration: underline; }
""",
        "inline": {
            "body": "font-family:Arial,Helvetica,sans-serif;font-size:10.5pt;line-height:1.5;color:#222222;",
            "h1": "font-size:16pt;font-weight:600;color:#111111;margin:12px 0 4px 0;",
            "h2": "font-size:13pt;font-weight:600;color:#111111;margin:10px 0 4px 0;",
            "h3": "font-size:11.5pt;font-weight:600;color:#111111;margin:8px 0 4px 0;",
            "h4": "font-size:10.5pt;font-weight:600;color:#111111;margin:8px 0 4px 0;",
            "h5": "font-size:10pt;font-weight:600;color:#333333;margin:6px 0 4px 0;",
            "h6": "font-size:9.5pt;font-weight:600;color:#555555;margin:6px 0 4px 0;",
            "table": "border-collapse:collapse;margin:10px 0;border:1px solid #E5E7EB;",
            "th": "background-color:#F9FAFB;color:#111111;font-weight:600;padding:5px 10px;border:1px solid #E5E7EB;text-align:left;",
            "td": "padding:5px 10px;border:1px solid #E5E7EB;color:#222222;",
            "blockquote": "padding-left:10px;color:#555555;border-left:2px solid #CCCCCC;margin:8px 0;",
            "pre": "background-color:#F7F7F7;padding:10px;font-family:Consolas,monospace;font-size:9.5pt;",
            "code": "font-family:Consolas,monospace;background-color:#F3F4F6;padding:1px 4px;font-size:90%;",
            "hr": "border:none;border-top:1px solid #E5E7EB;margin:10px 0;",
            "a": "color:#2563EB;text-decoration:underline;",
        },
    }),
    ("academic", {
        "label": "Academic",
        "description": "Serif typography and formal print-ready tables for papers and reports.",
        "pygments_style": "xcode",
        "css": """
body { font-family: Georgia, "Times New Roman", Times, serif; font-size: 11.5pt; line-height: 1.65; color: #111827; }
h1, h2, h3, h4 { color: #111827; font-weight: 700; margin-top: 16px; margin-bottom: 6px; }
pre { background-color: #F9FAFB; border: 1px solid #9CA3AF; padding: 10px; overflow: auto; }
code { font-family: "Courier New", Consolas, monospace; background-color: #F3F4F6; padding: 1px 4px; font-size: 90%; }
pre code { background-color: transparent; padding: 0; }
blockquote { padding: 4px 14px; color: #374151; border-left: 3px solid #4B5563; font-style: italic; margin: 12px 18px; }
table { border-collapse: collapse; margin: 14px 0; width: 100%; }
table th { border-top: 2px solid #111827; border-bottom: 1.5px solid #111827; background-color: #F3F4F6; font-weight: 700; padding: 6px 10px; text-align: left; }
table td { padding: 6px 10px; border-bottom: 1px solid #D1D5DB; }
a { color: #1E40AF; text-decoration: underline; }
""",
        "inline": {
            "body": "font-family:Georgia,'Times New Roman',Times,serif;font-size:11.5pt;line-height:1.65;color:#111827;",
            "h1": "font-family:Georgia,'Times New Roman',serif;font-size:18pt;font-weight:700;color:#111827;margin:16px 0 6px 0;",
            "h2": "font-family:Georgia,'Times New Roman',serif;font-size:14pt;font-weight:700;color:#111827;margin:14px 0 6px 0;",
            "h3": "font-family:Georgia,'Times New Roman',serif;font-size:12pt;font-weight:700;color:#1F2937;margin:12px 0 4px 0;",
            "h4": "font-family:Georgia,'Times New Roman',serif;font-size:11pt;font-weight:700;color:#1F2937;margin:10px 0 4px 0;",
            "h5": "font-family:Georgia,'Times New Roman',serif;font-size:10.5pt;font-weight:700;color:#374151;margin:8px 0 4px 0;",
            "h6": "font-family:Georgia,'Times New Roman',serif;font-size:10pt;font-weight:700;color:#4B5563;margin:8px 0 4px 0;",
            "table": "border-collapse:collapse;width:100%;margin:14px 0;border:1px solid #9CA3AF;",
            "th": "background-color:#F3F4F6;color:#111827;font-weight:700;padding:6px 10px;border:1px solid #9CA3AF;text-align:left;",
            "td": "padding:6px 10px;border:1px solid #D1D5DB;color:#111827;",
            "blockquote": "padding:4px 14px;color:#374151;border-left:3px solid #4B5563;font-style:italic;margin:12px 18px;",
            "pre": "background-color:#F9FAFB;border:1px solid #9CA3AF;padding:10px;font-family:'Courier New',Consolas,monospace;font-size:9.5pt;",
            "code": "font-family:'Courier New',Consolas,monospace;background-color:#F3F4F6;padding:1px 4px;font-size:90%;",
            "hr": "border:none;border-top:1px solid #9CA3AF;margin:14px 0;",
            "a": "color:#1E40AF;text-decoration:underline;",
        },
    }),
    ("code_docs", {
        "label": "Code Documentation",
        "description": "High-clarity engineering spec layout with crisp inline code & Monokai blocks.",
        "pygments_style": "monokai",
        "css": """
body { font-family: "Segoe UI", Inter, Arial, sans-serif; font-size: 10.5pt; line-height: 1.55; color: #0F172A; }
h1, h2, h3, h4 { color: #0F172A; font-weight: 700; margin-top: 16px; margin-bottom: 6px; }
pre { background-color: #1E293B; color: #F8FAFC; border-radius: 6px; padding: 14px; overflow: auto; }
code { font-family: Consolas, "Fira Code", monospace; background-color: #E2E8F0; color: #0F172A; padding: 2px 5px; border-radius: 4px; font-size: 88%; }
pre code { background-color: transparent; padding: 0; }
blockquote { padding: 6px 12px; color: #334155; border-left: 4px solid #7C3AED; background-color: #F5F3FF; margin: 10px 0; }
table { border-collapse: collapse; margin: 12px 0; width: 100%; }
table th { background-color: #0F172A; color: #F8FAFC; font-weight: 600; padding: 7px 11px; border: 1px solid #334155; text-align: left; }
table td { padding: 6px 11px; border: 1px solid #CBD5E1; }
table tr:nth-child(2n) td { background-color: #F8FAFC; }
a { color: #6D28D9; text-decoration: underline; }
""",
        "inline": {
            "body": "font-family:'Segoe UI',Inter,Arial,sans-serif;font-size:10.5pt;line-height:1.55;color:#0F172A;",
            "h1": "font-size:18pt;font-weight:700;color:#0F172A;margin:16px 0 6px 0;",
            "h2": "font-size:14pt;font-weight:700;color:#0F172A;margin:14px 0 6px 0;",
            "h3": "font-size:12pt;font-weight:700;color:#1E293B;margin:12px 0 4px 0;",
            "h4": "font-size:11pt;font-weight:700;color:#1E293B;margin:10px 0 4px 0;",
            "h5": "font-size:10.5pt;font-weight:700;color:#334155;margin:8px 0 4px 0;",
            "h6": "font-size:10pt;font-weight:700;color:#475569;margin:8px 0 4px 0;",
            "table": "border-collapse:collapse;width:100%;margin:12px 0;border:1px solid #CBD5E1;",
            "th": "background-color:#0F172A;color:#F8FAFC;font-weight:600;padding:7px 11px;border:1px solid #334155;text-align:left;",
            "td": "padding:6px 11px;border:1px solid #CBD5E1;color:#0F172A;",
            "blockquote": "padding:6px 12px;color:#334155;border-left:4px solid #7C3AED;background-color:#F5F3FF;margin:10px 0;",
            "pre": "background-color:#1E293B;color:#F8FAFC;padding:12px;font-family:Consolas,monospace;font-size:9.5pt;",
            "code": "font-family:Consolas,monospace;background-color:#E2E8F0;color:#0F172A;padding:2px 5px;font-size:88%;",
            "hr": "border:none;border-top:1px solid #CBD5E1;margin:12px 0;",
            "a": "color:#6D28D9;text-decoration:underline;",
        },
    }),
])

DEFAULT_PROFILE_KEY = "word_professional"

# ---------------------------------------------------------
# Configuration & Logging
# ---------------------------------------------------------

def get_exe_dir() -> str:
    """Returns the directory of the executable or script."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

# Setup Logging
log_path: str = os.path.join(get_exe_dir(), 'pasterich.log')
logging.basicConfig(
    filename=log_path,
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logging.info(f"PasteRich v{__version__} starting up...")

def get_config_path() -> str:
    """Returns the path to the configuration JSON file."""
    return os.path.join(get_exe_dir(), 'config.json')

def save_config(cfg: Optional[Dict[str, Any]] = None) -> bool:
    """Persists configuration safely to config.json."""
    target = cfg if cfg is not None else config
    config_path = get_config_path()
    try:
        tmp_path = f"{config_path}.tmp"
        with open(tmp_path, 'w', encoding='utf-8') as f:
            json.dump(target, f, indent=4)
        os.replace(tmp_path, config_path)
        return True
    except Exception as e:
        logging.error(f"Failed to save config: {e}")
        return False

def load_config() -> Dict[str, Any]:
    """Loads configuration from config.json, or creates a default if missing."""
    default_config: Dict[str, Any] = {
        "hotkey": "f8",
        "theme": "default",
        "profile": DEFAULT_PROFILE_KEY,
        "show_notifications": True,
        "auto_check_updates": True,
        "first_paste_succeeded": False,
        "plugins": {},
        "has_run_before": False,
    }
    config_path: str = get_config_path()

    if not os.path.exists(config_path):
        save_config(default_config)
        logging.info("Created default config.json")
        return default_config

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            user_config = json.load(f)
        merged = {**default_config, **user_config}
        if merged.get("profile") not in FORMATTING_PROFILES:
            merged["profile"] = DEFAULT_PROFILE_KEY
        return merged
    except Exception as e:
        logging.error(f"Failed to load config: {e}")
        return default_config

config: Dict[str, Any] = load_config()
tray_icon: Optional[pystray.Icon] = None
_onboarding_listeners: List[Callable[[], None]] = []

def get_active_profile_key() -> str:
    key = config.get("profile", DEFAULT_PROFILE_KEY)
    return key if key in FORMATTING_PROFILES else DEFAULT_PROFILE_KEY

def get_active_profile() -> Dict[str, Any]:
    return FORMATTING_PROFILES[get_active_profile_key()]

def get_active_pygments_style() -> str:
    profile = get_active_profile()
    return config.get("theme") or profile["pygments_style"]

# ---------------------------------------------------------
# Clipboard Operations
# ---------------------------------------------------------

def read_clipboard_text() -> Optional[str]:
    """Reads the current text content from the system clipboard."""
    if IS_WIN:
        try:
            win32clipboard.OpenClipboard()
            if win32clipboard.IsClipboardFormatAvailable(win32con.CF_UNICODETEXT):
                text = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
            elif win32clipboard.IsClipboardFormatAvailable(win32con.CF_TEXT):
                text = win32clipboard.GetClipboardData(win32con.CF_TEXT).decode('utf-8')
            else:
                text = None
            win32clipboard.CloseClipboard()
            return text
        except Exception as e:
            logging.error(f"Failed to read clipboard: {e}")
            return None
    elif IS_MAC:
        try:
            return subprocess.check_output(['pbpaste'], text=True)
        except Exception as e:
            logging.error(f"pbpaste error: {e}")
            return None
    elif IS_LINUX:
        try:
            return subprocess.check_output(['xclip', '-selection', 'clipboard', '-o'], text=True)
        except Exception:
            try:
                return subprocess.check_output(['xsel', '-b', '-o'], text=True)
            except Exception as e2:
                logging.error(f"Linux clipboard read error: {e2}")
                return None
    return None

def get_active_css() -> str:
    """Returns custom style.css if present, otherwise the active formatting profile's CSS."""
    custom_css_path: str = os.path.join(get_exe_dir(), 'style.css')
    if os.path.exists(custom_css_path):
        try:
            with open(custom_css_path, 'r', encoding='utf-8') as f:
                return f"<style>\n{f.read()}\n</style>\n"
        except Exception as e:
            logging.warning(f"Could not load custom css: {e}")

    profile = get_active_profile()
    return f"<style>\n{profile['css'].strip()}\n</style>\n"

def write_clipboard_html(text: str, html: str) -> None:
    """Injects HTML and fallback text into the system clipboard formatting."""
    css: str = get_active_css()

    if IS_WIN:
        prefix = (
            "Version:0.9\r\n"
            "StartHTML:{0:09d}\r\n"
            "EndHTML:{1:09d}\r\n"
            "StartFragment:{2:09d}\r\n"
            "EndFragment:{3:09d}\r\n"
        )
        html_prefix = f"<html>\r\n<head>\r\n{css}</head>\r\n<body>\r\n<!--StartFragment-->\r\n"
        html_suffix = "\r\n<!--EndFragment-->\r\n</body>\r\n</html>"

        prefix_len = len(prefix.format(0, 0, 0, 0).encode('utf-8'))
        html_prefix_len = len(html_prefix.encode('utf-8'))
        fragment_len = len(html.encode('utf-8'))
        html_suffix_len = len(html_suffix.encode('utf-8'))

        start_html = prefix_len
        start_fragment = start_html + html_prefix_len
        end_fragment = start_fragment + fragment_len
        end_html = end_fragment + html_suffix_len

        header = prefix.format(start_html, end_html, start_fragment, end_fragment)
        payload = header + html_prefix + html + html_suffix
        cf_html_bytes = payload.encode('utf-8') + b'\0'

        try:
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, text)
            win32clipboard.SetClipboardText(text)
            format_id = win32clipboard.RegisterClipboardFormat("HTML Format")
            win32clipboard.SetClipboardData(format_id, cf_html_bytes)
            win32clipboard.CloseClipboard()
            logging.info("Successfully injected CF_HTML into Windows clipboard.")
        except Exception as e:
            logging.error(f"Failed to write clipboard: {e}")

    elif IS_MAC:
        try:
            fd, html_path = tempfile.mkstemp(suffix='.html')
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write(f"<html><head>{css}</head><body>{html}</body></html>")

            rtf_path = html_path.replace('.html', '.rtf')
            subprocess.run(['textutil', '-format', 'html', '-convert', 'rtf', html_path], check=True)

            script = f'''
            set the clipboard to {{text:"{text.replace('"', '\\"')}", «class RTF »:read POSIX file "{rtf_path}" as «class RTF »}}
            '''
            subprocess.run(['osascript', '-e', script], check=True)

            os.remove(html_path)
            os.remove(rtf_path)
            logging.info("Successfully injected RTF into macOS clipboard.")
        except Exception as e:
            logging.error(f"Mac clipboard error: {e}")

    elif IS_LINUX:
        try:
            payload = f"<html><head>{css}</head><body>{html}</body></html>"
            subprocess.run(['xclip', '-selection', 'clipboard', '-t', 'text/html', '-i'], input=payload.encode('utf-8'), check=True)
            logging.info("Successfully injected HTML into Linux clipboard via xclip.")
        except Exception as e:
            logging.error(f"Linux xclip error: {e}")

def write_clipboard_text(text: str) -> None:
    """Restores plain text back into the system clipboard."""
    if IS_WIN:
        try:
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, text)
            win32clipboard.SetClipboardText(text)
            win32clipboard.CloseClipboard()
        except Exception as e:
            logging.error(f"Failed restoring Windows clipboard text: {e}")
    elif IS_MAC:
        try:
            subprocess.run(['pbcopy'], input=text.encode('utf-8'))
        except Exception as e:
            logging.error(f"Failed restoring Mac clipboard text: {e}")
    elif IS_LINUX:
        try:
            subprocess.run(['xclip', '-selection', 'clipboard', '-i'], input=text.encode('utf-8'))
        except Exception as e:
            logging.error(f"Failed restoring Linux clipboard text: {e}")

# ---------------------------------------------------------
# Markdown Detection, Normalization & Rendering
# ---------------------------------------------------------

def normalize_ai_markdown(text: str) -> str:
    """Normalizes common ChatGPT/Claude/Gemini Markdown quirks before parsing."""
    normalized = text.replace('\r\n', '\n').replace('\r', '\n')
    lines = normalized.split('\n')
    out: List[str] = []

    for idx, line in enumerate(lines):
        prev = out[-1] if out else ''
        prev_stripped = prev.strip()
        cur_stripped = line.strip()

        is_bullet = bool(re.match(r'^[-*+]\s+\S', cur_stripped))
        is_numbered = bool(re.match(r'^\d+\.\s+\S', cur_stripped))
        is_fence_start = cur_stripped.startswith('```') and not (prev_stripped.startswith('```'))

        # Insert blank line before a list when preceded by non-list paragraph text
        if (is_bullet or is_numbered) and prev_stripped:
            prev_is_list = bool(re.match(r'^([-*+]|\d+\.)\s+\S', prev_stripped))
            if not prev_is_list and not prev_stripped.startswith('#'):
                out.append('')

        # Insert blank line before fenced code block when preceded by prose
        if is_fence_start and prev_stripped and not prev_stripped.startswith('#'):
            # Only add if we are not already inside a code block
            open_fences = sum(1 for item in out if item.strip().startswith('```'))
            if open_fences % 2 == 0:
                out.append('')

        # Insert blank line before Markdown table header when preceded by prose
        if (
            cur_stripped.startswith('|')
            and idx + 1 < len(lines)
            and re.match(r'^\s*\|[\s:|-]+\|\s*$', lines[idx + 1])
            and prev_stripped
            and not prev_stripped.startswith('|')
        ):
            out.append('')

        out.append(line)

    return '\n'.join(out)

def is_markdown(text: str) -> bool:
    """Detects if the given text contains Markdown syntax."""
    normalized = text.replace('\r\n', '\n').replace('\r', '\n')
    patterns = [
        r'```',
        r'\*\*',
        r'__',
        r'^#{1,6}\s',
        r'^\s*[-*+]\s',
        r'^\s*\d+\.\s',
        r'^\s*[-*+]\s+\[[ xX]\]\s',
        r'\[[^\]]+\]\([^)]+\)',
        r'^\s*>\s',
        r'^\s*\|.+\|\s*\n\s*\|[\s:|-]+\|\s*$',
        r'~~[^~\n]+~~',
        r'^\s*(?:---|\*\*\*|___)\s*$',
        r'`[^`\n]+`',
    ]
    for p in patterns:
        if re.search(p, normalized, re.MULTILINE):
            return True
    return False

def _inject_tag_style(html: str, tag: str, style: str, extra_attrs: str = "") -> str:
    """Adds inline style (and optional attrs) to matching HTML tags without overwriting existing style attributes."""
    pattern = re.compile(rf'<{tag}(\b[^>]*)>', re.IGNORECASE)

    def _repl(match: re.Match) -> str:
        attrs = match.group(1) or ""
        if re.search(r'\bstyle\s*=', attrs, re.IGNORECASE):
            return match.group(0)
        attr_prefix = f" {extra_attrs}" if extra_attrs and extra_attrs.split('=')[0] not in attrs.lower() else ""
        return f'<{tag}{attrs}{attr_prefix} style="{style}">'

    return pattern.sub(_repl, html)

def apply_profile_inline_styles(html: str, profile_key: Optional[str] = None) -> str:
    """Injects Word/Outlook/Google Docs friendly inline styles for the active profile."""
    key = profile_key if profile_key in FORMATTING_PROFILES else get_active_profile_key()
    inline_map: Dict[str, str] = FORMATTING_PROFILES[key]["inline"]

    result = html
    for tag in ("h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre", "code", "hr", "a"):
        if tag in inline_map:
            result = _inject_tag_style(result, tag, inline_map[tag])

    if "table" in inline_map:
        result = _inject_tag_style(result, "table", inline_map["table"], extra_attrs='border="1" cellpadding="6" cellspacing="0"')
    if "th" in inline_map:
        result = _inject_tag_style(result, "th", inline_map["th"])
    if "td" in inline_map:
        result = _inject_tag_style(result, "td", inline_map["td"])

    return result

def render_markdown_html(text: str, profile_key: Optional[str] = None) -> str:
    """Converts raw Markdown text into richly styled HTML ready for Word, Outlook, Docs & other apps."""
    key = profile_key if profile_key in FORMATTING_PROFILES else get_active_profile_key()
    profile = FORMATTING_PROFILES[key]
    pygments_style = profile["pygments_style"]
    if profile_key is None and config.get("theme"):
        # Preserve legacy user config override if explicitly customized from default
        if config.get("theme") != "monokai" or key == "modern":
            pygments_style = config["theme"]

    text_processed = normalize_ai_markdown(text)
    extensions = ['extra', 'codehilite', 'sane_lists', 'pymdownx.magiclink', 'pymdownx.tasklist', 'pymdownx.tilde']
    html: str = markdown.markdown(
        text_processed,
        extensions=extensions,
        extension_configs={
            'codehilite': {
                'noclasses': True,
                'pygments_style': pygments_style,
            }
        }
    )

    custom_css_path: str = os.path.join(get_exe_dir(), 'style.css')
    if not os.path.exists(custom_css_path):
        html = apply_profile_inline_styles(html, key)

    return html

def notify_paste_applied() -> None:
    """Records first paste success and shows a clear, non-blocking confirmation."""
    if not config.get("first_paste_succeeded", False):
        config["first_paste_succeeded"] = True
        save_config()

    for cb in list(_onboarding_listeners):
        try:
            cb()
        except Exception:
            pass

    profile_label = get_active_profile()["label"]
    hotkey = config.get("hotkey", "f8").upper()

    if tray_icon is not None:
        try:
            tray_icon.title = f"PasteRich ({hotkey}) · {profile_label}"
            if config.get("show_notifications", True):
                tray_icon.notify(f"Formatted with {profile_label}", "PasteRich — Pasted cleanly")
        except Exception as e:
            logging.debug(f"Tray notification skipped: {e}")

def paste_rich(icon: Optional[Any] = None, item: Optional[Any] = None) -> None:
    """The main routine: reads markdown, parses it, sets clipboard, and simulates a paste keystroke."""
    logging.info("Triggered PasteRich hotkey.")
    text: Optional[str] = read_clipboard_text()
    if not text or not text.strip():
        logging.info("Clipboard is empty.")
        return

    if not is_markdown(text):
        logging.info("No markdown detected, passing through native paste.")
        if not item:
            keyboard.send('cmd+v' if IS_MAC else 'ctrl+v')
        return

    html: str = render_markdown_html(text)
    write_clipboard_html(text, html)
    time.sleep(0.1)  # Sync clipboard

    if not item:
        # Wait for physical modifiers to be released so they don't taint the paste
        while keyboard.is_pressed('ctrl') or keyboard.is_pressed('shift') or keyboard.is_pressed('alt') or keyboard.is_pressed('windows'):
            time.sleep(0.01)
        keyboard.send('cmd+v' if IS_MAC else 'ctrl+v')

    notify_paste_applied()

    def restore() -> None:
        time.sleep(0.5)
        write_clipboard_text(text)
        logging.info("Original clipboard text restored.")

    threading.Thread(target=restore, daemon=True).start()

# ---------------------------------------------------------
# Auto-Start Logic
# ---------------------------------------------------------

def get_startup_path() -> Optional[str]:
    """Resolves the OS-specific path for auto-start configurations."""
    if IS_WIN:
        startup_dir = os.path.join(os.environ['APPDATA'], r'Microsoft\Windows\Start Menu\Programs\Startup')
        return os.path.join(startup_dir, 'PasteRich.lnk')
    elif IS_MAC:
        return os.path.expanduser('~/Library/LaunchAgents/com.pasterich.plist')
    elif IS_LINUX:
        return os.path.expanduser('~/.config/autostart/pasterich.desktop')
    return None

def is_startup_enabled(icon: Optional[Any] = None, item: Optional[Any] = None) -> bool:
    """Checks if the application is currently configured to run on startup."""
    path = get_startup_path()
    return os.path.exists(path) if path else False

def toggle_startup(icon: Any, item: Any) -> None:
    """Toggles the auto-start functionality based on the OS."""
    path = get_startup_path()
    if not path:
        return

    if os.path.exists(path):
        os.remove(path)
        logging.info(f"Removed startup script at {path}")
    else:
        exe_path = get_exe_dir() if getattr(sys, 'frozen', False) else os.path.abspath(__file__)
        exe_full_path = sys.executable if getattr(sys, 'frozen', False) else os.path.abspath(__file__)
        if IS_WIN:
            try:
                shell = win32com.client.Dispatch("WScript.Shell")
                shortcut = shell.CreateShortCut(path)
                shortcut.Targetpath = exe_full_path
                shortcut.WorkingDirectory = exe_path
                shortcut.IconLocation = exe_full_path
                shortcut.save()
                logging.info(f"Created Windows startup shortcut at {path}")
            except Exception as e:
                logging.error(f"Failed to create shortcut: {e}")
        elif IS_MAC:
            plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.pasterich</string>
    <key>ProgramArguments</key>
    <array>
        <string>{exe_full_path}</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>"""
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(plist_content)
            logging.info(f"Created macOS LaunchAgent at {path}")
        elif IS_LINUX:
            desktop_content = f"""[Desktop Entry]
Type=Application
Exec={exe_full_path}
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
Name=PasteRich
Comment=Start PasteRich daemon"""
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(desktop_content)
            logging.info(f"Created Linux desktop autostart entry at {path}")

# ---------------------------------------------------------
# Auto-Update Logic
# ---------------------------------------------------------

def cleanup_old_executable() -> None:
    """Removes the old executable left behind by a previous update."""
    if getattr(sys, 'frozen', False) and IS_WIN:
        exe_path = sys.executable
        old_exe_path = f"{exe_path}.old"
        if os.path.exists(old_exe_path):
            try:
                os.remove(old_exe_path)
                logging.info(f"Cleaned up old executable: {old_exe_path}")
            except Exception as e:
                logging.error(f"Failed to cleanup old executable: {e}")

def check_for_updates_wrapper(icon: Optional[Any] = None, item: Optional[Any] = None) -> None:
    threading.Thread(target=check_for_updates, args=(True,), daemon=True).start()

def check_for_updates(manual: bool = False) -> None:
    """Checks the GitHub repository for new releases."""
    repo_url = "https://api.github.com/repos/RamonRiosJr/PasteRich/releases/latest"
    try:
        req = urllib.request.Request(repo_url, headers={'User-Agent': 'PasteRich'})
        with urllib.request.urlopen(req, timeout=8) as response:
            data = json.loads(response.read().decode())
            latest_version = data.get("tag_name", "").lstrip("v")

            if not latest_version:
                if manual:
                    show_message_box("Update Check", "Could not determine the latest version.")
                return

            current_tuple = tuple(map(int, __version__.split('.')))
            latest_tuple = tuple(map(int, latest_version.split('.')))

            if latest_tuple > current_tuple:
                logging.info(f"New version found: {latest_version}")
                prompt_update(data, latest_version)
            else:
                if manual:
                    show_message_box("Update Check", f"You are on the latest version ({__version__}).")
                logging.info("Already on the latest version.")
    except Exception as e:
        logging.error(f"Error checking for updates: {e}")
        if manual:
            show_message_box("Update Check", f"Failed to check for updates: {e}")

def prompt_update(release_data: dict, new_version: str) -> None:
    """Prompts the user to update and initiates the download."""
    msg = f"A new version of PasteRich (v{new_version}) is available. Would you like to download and install it now?"
    if show_prompt_box("Update Available", msg):
        threading.Thread(target=perform_update, args=(release_data,), daemon=True).start()

def show_message_box(title: str, msg: str) -> None:
    """Shows a native message box."""
    if IS_WIN:
        ps = f"Add-Type -AssemblyName PresentationFramework; [System.Windows.MessageBox]::Show('{msg}', '{title}')"
        subprocess.run(["powershell", "-Command", ps], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0)
    elif IS_MAC:
        script = f'display dialog "{msg}" with title "{title}" buttons {{"OK"}} default button "OK"'
        subprocess.run(["osascript", "-e", script])

def show_prompt_box(title: str, msg: str) -> bool:
    """Shows a yes/no prompt and returns True if user chose Yes."""
    if IS_WIN:
        ps = f"Add-Type -AssemblyName PresentationFramework; $res = [System.Windows.MessageBox]::Show('{msg}', '{title}', 'YesNo'); if ($res -eq 'Yes') {{ exit 0 }} else {{ exit 1 }}"
        return subprocess.run(["powershell", "-Command", ps], creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0).returncode == 0
    elif IS_MAC:
        script = f'display dialog "{msg}" with title "{title}" buttons {{"Yes", "No"}} default button "Yes"'
        res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
        return "button returned:Yes" in res.stdout
    return False

def perform_update(release_data: dict) -> None:
    """Downloads and applies the update."""
    assets = release_data.get("assets", [])
    target_asset = None

    for asset in assets:
        name = asset.get("name", "").lower()
        if IS_WIN and name.endswith(".exe"):
            target_asset = asset
            break
        elif IS_MAC and ("mac" in name or "darwin" in name):
            target_asset = asset
            break
        elif IS_LINUX and ("linux" in name):
            target_asset = asset
            break

    if not target_asset:
        logging.error("No suitable asset found for this OS in the latest release.")
        show_message_box("Update Failed", "No suitable asset found for this OS in the latest release.")
        return

    download_url = target_asset.get("browser_download_url")
    logging.info(f"Downloading update from {download_url}...")

    try:
        temp_dir = tempfile.mkdtemp()
        temp_file = os.path.join(temp_dir, target_asset.get("name"))

        req = urllib.request.Request(download_url, headers={'User-Agent': 'PasteRich'})
        with urllib.request.urlopen(req) as response, open(temp_file, 'wb') as out_file:
            shutil.copyfileobj(response, out_file)

        logging.info("Download complete. Applying update...")

        if getattr(sys, 'frozen', False):
            exe_path = sys.executable
            if IS_WIN:
                old_exe_path = f"{exe_path}.old"
                if os.path.exists(old_exe_path):
                    os.remove(old_exe_path)
                os.rename(exe_path, old_exe_path)
                shutil.copy2(temp_file, exe_path)
            else:
                shutil.copy2(temp_file, exe_path)
                os.chmod(exe_path, 0o755)

            logging.info("Update applied. Restarting...")
            subprocess.Popen([exe_path])
            os._exit(0)
        else:
            show_message_box("Update Complete", "PasteRich is running as a script. Update downloaded to temp folder, please apply manually.")

    except Exception as e:
        logging.error(f"Failed to perform update: {e}")
        show_message_box("Update Error", f"An error occurred during update: {e}")

def periodic_update_check() -> None:
    """Checks for updates once a day when auto-check is enabled."""
    while True:
        time.sleep(86400)
        if config.get("auto_check_updates", True):
            check_for_updates(manual=False)

# ---------------------------------------------------------
# Tray Actions, Profile Switching & UI Dialogs
# ---------------------------------------------------------

def set_profile(profile_key: str) -> None:
    """Activates a formatting profile and saves it to config.json."""
    if profile_key not in FORMATTING_PROFILES:
        return
    config["profile"] = profile_key
    config["theme"] = FORMATTING_PROFILES[profile_key]["pygments_style"]
    save_config()
    profile_label = FORMATTING_PROFILES[profile_key]["label"]
    logging.info(f"Formatting profile changed to: {profile_label} ({profile_key})")
    if tray_icon is not None:
        try:
            tray_icon.title = f"PasteRich ({config.get('hotkey', 'f8').upper()}) · {profile_label}"
            tray_icon.update_menu()
        except Exception:
            pass

def make_profile_handler(profile_key: str):
    def _handler(icon: pystray.Icon, item: Any) -> None:
        set_profile(profile_key)
    return _handler

def make_profile_checker(profile_key: str):
    def _checker(item: Any) -> bool:
        return get_active_profile_key() == profile_key
    return _checker

def is_notifications_enabled(item: Any) -> bool:
    return bool(config.get("show_notifications", True))

def toggle_notifications(icon: pystray.Icon, item: Any) -> None:
    config["show_notifications"] = not bool(config.get("show_notifications", True))
    save_config()

def is_auto_update_enabled(item: Any) -> bool:
    return bool(config.get("auto_check_updates", True))

def toggle_auto_update(icon: pystray.Icon, item: Any) -> None:
    config["auto_check_updates"] = not bool(config.get("auto_check_updates", True))
    save_config()

def create_image() -> Image.Image:
    """Generates or loads the application icon for the system tray."""
    if getattr(sys, 'frozen', False):
        bundled_icon = os.path.join(sys._MEIPASS, 'assets', 'icon.ico')
        if os.path.exists(bundled_icon):
            return Image.open(bundled_icon)

    icon_path = os.path.join(get_exe_dir(), 'assets', 'icon.ico')
    if os.path.exists(icon_path):
        return Image.open(icon_path)

    logging.warning("No icon.ico found in assets, falling back to generated image.")
    return Image.new('RGB', (64, 64), color=(138, 43, 226))

def quit_app(icon: pystray.Icon, item: Any) -> None:
    """Terminates the application."""
    logging.info("Shutting down PasteRich.")
    icon.stop()

def restart_app(icon: pystray.Icon, item: Any) -> None:
    """Restarts the application completely."""
    logging.info("Restarting PasteRich.")
    icon.stop()
    subprocess.Popen([sys.executable] + sys.argv[1:])
    os._exit(0)

def rebind_hotkey(icon: Optional[Any] = None, item: Optional[Any] = None) -> None:
    """Refreshes the hotkey binding."""
    try:
        hotkey = config.get("hotkey", 'f8')
        keyboard.unhook_all_hotkeys()
        keyboard.add_hotkey(hotkey, paste_rich, suppress=True)
        logging.info(f"Successfully rebound hotkey: {hotkey}")
    except Exception as e:
        logging.error(f"Failed to rebind hotkey: {e}")

def show_hotkey_dialog(on_saved: Optional[Callable[[str], None]] = None) -> None:
    """Cross-platform dark-mode Tkinter dialog for changing the global shortcut."""
    import tkinter as tk
    from tkinter import font

    root = tk.Tk()
    root.title("PasteRich — Change Shortcut")
    root.geometry("430x310")
    root.configure(bg="#0D1117")
    root.attributes('-topmost', True)
    root.resizable(False, False)

    root.update_idletasks()
    x = (root.winfo_screenwidth() - 430) / 2
    y = (root.winfo_screenheight() - 310) / 2
    root.geometry(f"+{int(x)}+{int(y)}")

    title_font = font.Font(family="Segoe UI", size=16, weight="bold")
    tk.Label(root, text="Global Paste Shortcut", font=title_font, fg="#58A6FF", bg="#0D1117").pack(pady=(20, 4))
    tk.Label(
        root,
        text="Choose a 1-click preset or enter any keyboard shortcut (e.g. f8, ctrl+shift+v).",
        font=("Segoe UI", 9),
        fg="#8B949E",
        bg="#0D1117",
        wraplength=370,
        justify="center",
    ).pack(pady=(0, 12))

    entry_var = tk.StringVar(value=config.get("hotkey", "f8"))
    entry = tk.Entry(
        root,
        textvariable=entry_var,
        font=("Consolas", 13, "bold"),
        bg="#161B22",
        fg="#F0F6FC",
        insertbackground="#58A6FF",
        relief="flat",
        justify="center",
        width=24,
    )
    entry.pack(ipady=6, pady=(0, 10))
    entry.focus_set()

    preset_frame = tk.Frame(root, bg="#0D1117")
    preset_frame.pack(pady=(0, 10))
    for preset in ("f8", "ctrl+shift+v", "alt+v", "f9"):
        tk.Button(
            preset_frame,
            text=preset.upper(),
            command=lambda p=preset: entry_var.set(p),
            bg="#21262D",
            fg="#C9D1D9",
            activebackground="#30363D",
            activeforeground="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=10,
            pady=4,
            bd=0,
        ).pack(side="left", padx=4)

    status_lbl = tk.Label(root, text="", font=("Segoe UI", 9), fg="#F85149", bg="#0D1117")
    status_lbl.pack(pady=(2, 8))

    def save_and_close() -> None:
        candidate = entry_var.get().strip().lower()
        if not candidate:
            status_lbl.config(text="Please enter a shortcut key.", fg="#F85149")
            return
        try:
            keyboard.unhook_all_hotkeys()
            keyboard.add_hotkey(candidate, paste_rich, suppress=True)
            config["hotkey"] = candidate
            save_config()
            if tray_icon is not None:
                try:
                    tray_icon.title = f"PasteRich ({candidate.upper()}) · {get_active_profile()['label']}"
                    tray_icon.update_menu()
                except Exception:
                    pass
            logging.info(f"Hotkey dynamically changed to {candidate}")
            if on_saved is not None:
                on_saved(candidate)
            root.destroy()
        except Exception as e:
            logging.error(f"Failed to change hotkey to '{candidate}': {e}")
            rebind_hotkey()
            status_lbl.config(text=f"Invalid shortcut '{candidate}': {e}", fg="#F85149")

    btn_frame = tk.Frame(root, bg="#0D1117")
    btn_frame.pack(pady=8)
    tk.Button(
        btn_frame,
        text="Save Shortcut",
        command=save_and_close,
        bg="#238636",
        fg="#FFFFFF",
        activebackground="#2EA043",
        activeforeground="#FFFFFF",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        width=14,
        pady=6,
        bd=0,
    ).pack(side="left", padx=6)
    tk.Button(
        btn_frame,
        text="Cancel",
        command=root.destroy,
        bg="#21262D",
        fg="#C9D1D9",
        activebackground="#30363D",
        activeforeground="#FFFFFF",
        font=("Segoe UI", 10),
        relief="flat",
        cursor="hand2",
        width=10,
        pady=6,
        bd=0,
    ).pack(side="left", padx=6)

    root.bind("<Return>", lambda _evt: save_and_close())
    root.mainloop()

def prompt_hotkey_change(icon: Optional[pystray.Icon] = None, item: Optional[Any] = None) -> None:
    """Opens the cross-platform shortcut picker in a dedicated UI thread."""
    threading.Thread(target=show_hotkey_dialog, daemon=True).start()

def open_url(url: str):
    def inner(icon, item):
        webbrowser.open(url)
    return inner

def preview_sample_in_browser() -> None:
    """Renders the built-in AI Markdown sample with the active profile and opens a local HTML preview."""
    html = render_markdown_html(SAMPLE_AI_MARKDOWN)
    css = get_active_css()
    profile_label = get_active_profile()["label"]
    doc = (
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        f"<title>PasteRich Preview — {profile_label}</title>{css}"
        "<style>.banner{font-family:Segoe UI,Arial,sans-serif;background:#0D1117;color:#E2E8F0;"
        "padding:12px 18px;border-radius:8px;margin-bottom:20px;font-size:13px;}"
        ".sheet{max-width:780px;margin:28px auto;padding:28px;border:1px solid #CBD5E1;"
        "border-radius:10px;background:#FFFFFF;}</style></head><body>"
        f"<div class='sheet'><div class='banner'><strong>PasteRich Live Output Preview</strong> "
        f"&middot; Profile: <strong>{profile_label}</strong> &middot; 100% Local Offline Render</div>"
        f"{html}</div></body></html>"
    )
    fd, path = tempfile.mkstemp(prefix="pasterich_preview_", suffix=".html")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(doc)
    webbrowser.open(f"file://{path}")

def show_about_window() -> None:
    import tkinter as tk
    from tkinter import font

    root = tk.Tk()
    root.title("About PasteRich")
    root.geometry("460x410")
    root.configure(bg="#0D1117")
    root.attributes('-topmost', True)
    root.resizable(False, False)

    root.update_idletasks()
    x = (root.winfo_screenwidth() - 460) / 2
    y = (root.winfo_screenheight() - 410) / 2
    root.geometry(f"+{int(x)}+{int(y)}")

    title_font = font.Font(family="Segoe UI", size=24, weight="bold")
    tk.Label(root, text="PasteRich", font=title_font, fg="#58A6FF", bg="#0D1117").pack(pady=(26, 4))
    tk.Label(
        root,
        text="AI content. Perfectly pasted.",
        font=("Segoe UI", 11, "bold"),
        fg="#E6EDF3",
        bg="#0D1117",
    ).pack()
    tk.Label(
        root,
        text=f"Version {__version__} · {get_active_profile()['label']} · Local-First",
        font=("Segoe UI", 9),
        fg="#8B949E",
        bg="#0D1117",
    ).pack(pady=(4, 10))
    tk.Label(
        root,
        text="The lightweight formatting companion for ChatGPT, Claude, Gemini & more. No editor, no cloud conversion, no account required.",
        font=("Segoe UI", 10),
        fg="#C9D1D9",
        bg="#0D1117",
        wraplength=380,
        justify="center",
    ).pack(pady=(4, 18))

    btn_style = {
        "bg": "#21262D", "fg": "#C9D1D9", "activebackground": "#30363D", "activeforeground": "#FFFFFF",
        "font": ("Segoe UI", 10, "bold"), "relief": "flat", "cursor": "hand2", "width": 28, "bd": 0, "pady": 6,
    }

    tk.Button(root, text="Website & Guides (ramonrios.net)", command=lambda: webbrowser.open(WEBSITE_URL), **btn_style).pack(pady=4)
    tk.Button(root, text="GitHub Docs & Releases", command=lambda: webbrowser.open(GITHUB_REPO_URL), **btn_style).pack(pady=4)
    tk.Button(root, text="Support Helpdesk", command=lambda: webbrowser.open(SUPPORT_URL), **btn_style).pack(pady=4)
    tk.Button(root, text="MIT License", command=lambda: webbrowser.open(f"{GITHUB_REPO_URL}/blob/master/LICENSE"), **btn_style).pack(pady=4)

    root.mainloop()

def show_about(icon: pystray.Icon, item: Any) -> None:
    threading.Thread(target=show_about_window, daemon=True).start()

def show_welcome_window() -> None:
    import tkinter as tk
    from tkinter import font

    root = tk.Tk()
    root.title("Welcome to PasteRich — 10-Second Demo")
    root.geometry("520x580")
    root.configure(bg="#0D1117")
    root.attributes('-topmost', True)
    root.resizable(False, False)

    root.update_idletasks()
    x = (root.winfo_screenwidth() - 520) / 2
    y = (root.winfo_screenheight() - 580) / 2
    root.geometry(f"+{int(x)}+{int(y)}")

    title_font = font.Font(family="Segoe UI", size=22, weight="bold")
    tk.Label(root, text="PasteRich", font=title_font, fg="#58A6FF", bg="#0D1117").pack(pady=(20, 2))
    tk.Label(root, text="AI content. Perfectly pasted.", font=("Segoe UI", 12, "bold"), fg="#F0F6FC", bg="#0D1117").pack()
    tk.Label(
        root,
        text="Try a 10-second live demo right now — copy from AI, press one shortcut, paste anywhere.",
        font=("Segoe UI", 9),
        fg="#8B949E",
        bg="#0D1117",
        wraplength=460,
        justify="center",
    ).pack(pady=(4, 14))

    card = tk.Frame(root, bg="#161B22", highlightbackground="#30363D", highlightthickness=1, padx=18, pady=14)
    card.pack(fill="x", padx=24)

    copy_status = tk.Label(card, text="Step 1: Load a realistic AI response onto your clipboard.", font=("Segoe UI", 10), fg="#C9D1D9", bg="#161B22", anchor="w", justify="left")
    copy_status.pack(fill="x")

    def copy_sample() -> None:
        write_clipboard_text(SAMPLE_AI_MARKDOWN)
        copy_status.config(text="✓ Sample AI response copied! Now switch to Word, Docs, or Outlook.", fg="#3FB950")

    tk.Button(
        card,
        text="1. Copy Sample AI Response",
        command=copy_sample,
        bg="#1F6FEB",
        fg="#FFFFFF",
        activebackground="#388BFD",
        activeforeground="#FFFFFF",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        pady=6,
        bd=0,
    ).pack(fill="x", pady=(8, 12))

    hotkey_lbl = tk.Label(
        card,
        text=f"Step 2: Press {config.get('hotkey', 'f8').upper()} inside any app to paste cleanly.",
        font=("Segoe UI", 10, "bold"),
        fg="#F0F6FC",
        bg="#161B22",
        anchor="w",
        justify="left",
    )
    hotkey_lbl.pack(fill="x")

    controls_row = tk.Frame(card, bg="#161B22")
    controls_row.pack(fill="x", pady=(8, 10))

    tk.Button(
        controls_row,
        text="Change Shortcut",
        command=lambda: threading.Thread(
            target=show_hotkey_dialog,
            args=(lambda new_hk: root.after(0, lambda: hotkey_lbl.config(text=f"Step 2: Press {new_hk.upper()} inside any app to paste cleanly.")),),
            daemon=True,
        ).start(),
        bg="#21262D",
        fg="#C9D1D9",
        activebackground="#30363D",
        activeforeground="#FFFFFF",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        padx=10,
        pady=5,
        bd=0,
    ).pack(side="left")

    profile_labels = [v["label"] for v in FORMATTING_PROFILES.values()]
    label_to_key = {v["label"]: k for k, v in FORMATTING_PROFILES.items()}
    profile_var = tk.StringVar(value=get_active_profile()["label"])

    def on_profile_pick(selected_label: str) -> None:
        key = label_to_key.get(selected_label)
        if key:
            set_profile(key)

    opt = tk.OptionMenu(controls_row, profile_var, *profile_labels, command=on_profile_pick)
    opt.config(bg="#21262D", fg="#C9D1D9", activebackground="#30363D", activeforeground="#FFFFFF", relief="flat", highlightthickness=0, font=("Segoe UI", 9, "bold"))
    opt["menu"].config(bg="#161B22", fg="#C9D1D9", activebackground="#1F6FEB", activeforeground="#FFFFFF")
    opt.pack(side="right")

    tk.Button(
        card,
        text="Preview Formatted Output in Browser",
        command=preview_sample_in_browser,
        bg="#21262D",
        fg="#58A6FF",
        activebackground="#30363D",
        activeforeground="#FFFFFF",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        pady=5,
        bd=0,
    ).pack(fill="x", pady=(2, 10))

    paste_status_lbl = tk.Label(
        card,
        text="✓ First formatted paste complete! You're all set." if config.get("first_paste_succeeded") else "Step 3: Waiting for your first formatted paste...",
        font=("Segoe UI", 10, "bold"),
        fg="#3FB950" if config.get("first_paste_succeeded") else "#D29922",
        bg="#161B22",
        anchor="w",
    )
    paste_status_lbl.pack(fill="x")

    def poll_first_paste() -> None:
        try:
            if not root.winfo_exists():
                return
            if config.get("first_paste_succeeded"):
                paste_status_lbl.config(text="✓ First formatted paste complete! You're all set.", fg="#3FB950")
            else:
                root.after(500, poll_first_paste)
        except Exception:
            pass

    root.after(500, poll_first_paste)

    lbl_update = tk.Label(
        root,
        text="Offline update check disabled (Preferences → Auto-Check for Updates)."
        if not config.get("auto_check_updates", True)
        else "Checking for updates...",
        font=("Segoe UI", 9, "italic"),
        fg="#8B949E",
        bg="#0D1117",
    )
    lbl_update.pack(pady=(12, 4))

    update_btn = tk.Button(
        root,
        text="Download Update",
        bg="#238636",
        fg="#ffffff",
        activebackground="#2EA043",
        activeforeground="#FFFFFF",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        width=20,
        bd=0,
        pady=4,
    )

    def check_updates_bg() -> None:
        repo_url = "https://api.github.com/repos/RamonRiosJr/PasteRich/releases/latest"
        try:
            req = urllib.request.Request(repo_url, headers={'User-Agent': 'PasteRich'})
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                latest_version = data.get("tag_name", "").lstrip("v")

                if latest_version:
                    current_tuple = tuple(map(int, __version__.split('.')))
                    latest_tuple = tuple(map(int, latest_version.split('.')))
                    if latest_tuple > current_tuple:
                        lbl_update.config(text=f"Update Available: v{latest_version}", fg="#3FB950", font=("Segoe UI", 9, "bold"))
                        update_btn.config(command=lambda: [root.destroy(), threading.Thread(target=perform_update, args=(data,), daemon=True).start()])
                        update_btn.pack(pady=4)
                        return
                lbl_update.config(text=f"PasteRich v{__version__} is up to date.", fg="#8B949E", font=("Segoe UI", 9))
        except Exception as e:
            logging.error(f"Error checking updates on welcome screen: {e}")
            lbl_update.config(text="Running offline · Update check skipped.")

    if config.get("auto_check_updates", True):
        threading.Thread(target=check_updates_bg, daemon=True).start()

    tk.Label(
        root,
        text="100% local formatting · Works offline · No account required",
        font=("Segoe UI", 9),
        fg="#8B949E",
        bg="#0D1117",
    ).pack(pady=(6, 8))

    tk.Button(
        root,
        text="Start Using PasteRich",
        command=root.destroy,
        bg="#238636",
        fg="#FFFFFF",
        activebackground="#2EA043",
        activeforeground="#FFFFFF",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        width=22,
        bd=0,
        pady=7,
    ).pack(pady=(2, 16))

    root.mainloop()

def show_welcome(icon: Optional[pystray.Icon] = None, item: Optional[Any] = None) -> None:
    threading.Thread(target=show_welcome_window, daemon=True).start()

def load_plugins() -> None:
    """Dynamically loads and registers enabled plugins from the plugins/ directory."""
    plugins_cfg = config.get("plugins", {})
    if not plugins_cfg:
        return

    plugins_dir = os.path.join(get_exe_dir(), 'plugins')
    if not os.path.exists(plugins_dir):
        return

    if plugins_dir not in sys.path:
        sys.path.insert(0, plugins_dir)

    import importlib
    for plugin_name, p_config in plugins_cfg.items():
        if p_config.get("enabled", False):
            try:
                module = importlib.import_module(plugin_name)
                module.register(p_config, sys.modules[__name__])
                logging.info(f"Successfully loaded and registered plugin: {plugin_name}")
            except Exception as e:
                logging.error(f"Failed to load plugin {plugin_name}: {e}")

def periodic_refresh() -> None:
    """Periodically refreshes the hotkey binding to prevent it from dropping."""
    while True:
        time.sleep(600)
        try:
            rebind_hotkey()
        except Exception:
            pass

def build_tray_menu() -> pystray.Menu:
    """Builds the cleanly organized system tray / menu bar menu."""
    profile_items = [
        pystray.MenuItem(
            meta["label"],
            make_profile_handler(key),
            checked=make_profile_checker(key),
            radio=True,
        )
        for key, meta in FORMATTING_PROFILES.items()
    ]

    preferences_menu = pystray.Menu(
        pystray.MenuItem('Run on Startup', toggle_startup, checked=is_startup_enabled),
        pystray.MenuItem('Paste Confirmation', toggle_notifications, checked=is_notifications_enabled),
        pystray.MenuItem('Auto-Check for Updates', toggle_auto_update, checked=is_auto_update_enabled),
    )

    troubleshooting_menu = pystray.Menu(
        pystray.MenuItem('Refresh Shortcut', rebind_hotkey),
        pystray.MenuItem('Restart PasteRich', restart_app),
        pystray.MenuItem('Check for Updates Now', check_for_updates_wrapper),
    )

    return pystray.Menu(
        pystray.MenuItem(
            lambda text: f"PasteRich v{__version__} · Shortcut: {config.get('hotkey', 'f8').upper()}",
            lambda icon, item: None,
            enabled=False,
        ),
        pystray.MenuItem('Paste Rich Now', paste_rich),
        pystray.MenuItem('Formatting Profile', pystray.Menu(*profile_items)),
        pystray.MenuItem('Change Shortcut...', prompt_hotkey_change),
        pystray.MenuItem('Quick Demo & Onboarding', show_welcome),
        pystray.MenuItem('Preferences', preferences_menu),
        pystray.MenuItem('Troubleshooting', troubleshooting_menu),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem('About PasteRich', show_about),
        pystray.MenuItem('Website & Guides', open_url(WEBSITE_URL)),
        pystray.MenuItem('GitHub & Docs', open_url(GITHUB_REPO_URL)),
        pystray.MenuItem('Support', open_url(SUPPORT_URL)),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem('Quit', quit_app),
    )

def main() -> None:
    global tray_icon

    if "--paste" in sys.argv:
        paste_rich()
        sys.exit(0)

    image = create_image()
    menu = build_tray_menu()
    initial_title = f"PasteRich ({config.get('hotkey', 'f8').upper()}) · {get_active_profile()['label']}"
    tray_icon = pystray.Icon("PasteRich", image, initial_title, menu)

    cleanup_old_executable()

    threading.Thread(target=periodic_refresh, daemon=True).start()
    threading.Thread(target=periodic_update_check, daemon=True).start()

    try:
        hotkey = config.get("hotkey", 'f8')
        keyboard.add_hotkey(hotkey, paste_rich, suppress=True)
        logging.info(f"Successfully bound hotkey: {hotkey}")

        load_plugins()

        if not config.get("has_run_before", False):
            config["has_run_before"] = True
            save_config()
            show_welcome()

    except Exception as e:
        logging.error(f"Failed to bind hotkey: {e}")

    tray_icon.run()

if __name__ == '__main__':
    main()
