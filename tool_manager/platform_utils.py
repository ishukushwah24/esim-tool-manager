"""Detects the operating system and the available package manager."""
import os
import platform
import shutil


def detect_os():
    """Return 'linux', 'windows' or 'unsupported'."""
    system = platform.system().lower()
    if system == "linux":
        return "linux"
    if system == "windows":
        return "windows"
    return "unsupported"


def detect_package_manager(os_name=None):
    """Return the package manager name ('apt', 'winget', 'choco') or None."""
    os_name = os_name or detect_os()
    if os_name == "linux" and shutil.which("apt-get"):
        return "apt"
    if os_name == "windows":
        if shutil.which("winget"):
            return "winget"
        if shutil.which("choco"):
            return "choco"
    return None


def is_admin():
    """True if running as root (Linux). On Windows this simply returns False."""
    return hasattr(os, "geteuid") and os.geteuid() == 0
