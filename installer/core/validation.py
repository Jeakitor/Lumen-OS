"""Rules for what counts as a valid configuration.

Each function returns an error message, or None when the value is fine.
Nothing here knows about the UI, so the install engine can use the same rules.
"""
import re
from functools import lru_cache
from pathlib import Path
from zoneinfo import available_timezones

# Debian's list of keyboard layouts, from the xkb-data package.
XKB_LAYOUTS = Path("/usr/share/X11/xkb/rules/base.lst")
# Used only where that file is missing, such as when developing on Windows.
FALLBACK_LAYOUTS = frozenset({"us", "gb", "in", "de", "fr", "es", "it", "pt", "br", "ru", "jp"})

# Linux usernames: start with a lowercase letter or _, 32 characters at most.
USERNAME = re.compile(r"[a-z_][a-z0-9_-]{0,31}")
# Accounts that already exist on a fresh Debian system.
RESERVED_USERNAMES = frozenset({
    "root", "daemon", "bin", "sys", "sync", "games", "man", "lp", "mail", "news",
    "uucp", "proxy", "www-data", "backup", "list", "irc", "nobody", "sudo",
})


@lru_cache
def keyboard_layouts(path: Path = XKB_LAYOUTS) -> frozenset[str]:
    """Read the layout codes from the '! layout' section of base.lst."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return FALLBACK_LAYOUTS
    layouts, in_section = set(), False
    for line in lines:
        if line.startswith("!"):
            in_section = line.split()[1:] == ["layout"]
        elif in_section and line.strip():
            layouts.add(line.split()[0])
    return frozenset(layouts) or FALLBACK_LAYOUTS


def username_error(username: str) -> str | None:
    if not username:
        return "Choose a username."
    if not USERNAME.fullmatch(username):
        return "Username: start with a lowercase letter, then a-z, 0-9, _ or -."
    if username in RESERVED_USERNAMES:
        return "That username is used by the system. Choose another."
    return None


def password_error(password: str, confirm: str) -> str | None:
    if not password:
        return "Password cannot be empty."
    if password != confirm:
        return "Passwords do not match."
    return None


def timezone_error(timezone: str) -> str | None:
    if timezone not in available_timezones():
        return "Unknown timezone. Use a name like Asia/Kolkata."
    return None


def keyboard_error(layout: str) -> str | None:
    if layout not in keyboard_layouts():
        return "Unknown keyboard layout. Use a code like us, gb or in."
    return None
