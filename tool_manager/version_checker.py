"""Finds installed / available versions of tools and compares them."""
import re
import shutil
import subprocess

from .platform_utils import detect_os


def parse_version(text, regex=r"(\d+(?:\.\d+)*)"):
    """Extract the first version in `text` using `regex` and return it as a tuple of ints.
    Example: 'git version 2.43.0' -> (2, 43, 0). Returns None if nothing matches."""
    if not text:
        return None
    match = re.search(regex, text)
    if not match:
        return None
    value = match.group(1) if match.groups() else match.group(0)
    return tuple(int(p) for p in value.split("."))


def version_to_str(version):
    return ".".join(str(p) for p in version) if version else "-"


def get_installed_version(tool):
    """Run the tool's version command. Returns a version tuple, or None if not installed."""
    cmd = tool.get("version_cmd_" + detect_os(), tool["version_cmd"])
    if shutil.which(cmd[0]) is None:
        return None
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return parse_version(result.stdout + "\n" + result.stderr, tool.get("version_regex", r"(\d+(?:\.\d+)*)"))


def get_available_version(tool, package_manager):
    """Ask the package manager which version it can install (apt only for now).
    Returns a version tuple or None when unknown."""
    if package_manager != "apt":
        return None
    package = tool["packages"].get("apt")
    if not package or shutil.which("apt-cache") is None:
        return None
    try:
        result = subprocess.run(["apt-cache", "policy", package], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    match = re.search(r"Candidate:\s*(\S+)", result.stdout)
    if not match or match.group(1) == "(none)":
        return None
    candidate = match.group(1).split(":", 1)[-1]  # drop apt epoch like '1:'
    return parse_version(candidate)


def is_older(a, b):
    """True if version a is older than version b."""
    return a < b
