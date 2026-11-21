"""Builds and runs install / update commands using the system package manager."""
import shutil
import subprocess

from .logger import get_logger
from .platform_utils import detect_os, detect_package_manager, is_admin
from .version_checker import get_installed_version, is_older, version_to_str

log = get_logger()


def build_command(tool, package_manager, upgrade=False):
    """Return the command (list) to install/upgrade `tool`, or None if no package is defined."""
    package = tool["packages"].get(package_manager)
    if not package:
        return None
    if package_manager == "apt":
        cmd = ["apt-get", "install", "-y"] + (["--only-upgrade"] if upgrade else []) + [package]
        if not is_admin() and shutil.which("sudo"):
            cmd = ["sudo"] + cmd
        return cmd
    if package_manager == "winget":
        action = "upgrade" if upgrade else "install"
        return ["winget", action, "--id", package, "-e",
                "--accept-source-agreements", "--accept-package-agreements"]
    if package_manager == "choco":
        return ["choco", "upgrade" if upgrade else "install", package, "-y"]
    return None


def install_tool(name, tools, dry_run=False, upgrade=False, _done=None):
    """Install (or upgrade) one tool, installing its dependencies first.
    Returns True on success."""
    _done = _done if _done is not None else set()
    if name in _done:
        return True
    _done.add(name)

    tool = tools[name]
    pm = detect_package_manager(detect_os())
    if pm is None:
        log.error("No supported package manager found. Cannot install %s.", name)
        return False

    # 1. dependencies first
    for dep in tool.get("depends_on", []):
        if not install_tool(dep, tools, dry_run, False, _done):
            log.error("Dependency %s of %s failed.", dep, name)
            return False

    # 2. skip if already installed (unless upgrading)
    current = get_installed_version(tool)
    if current and not upgrade:
        log.info("%s is already installed (version %s). Skipping.", name, version_to_str(current))
        return True

    # 3. run the package-manager command
    cmd = build_command(tool, pm, upgrade)
    if cmd is None:
        log.warning("No '%s' package defined for %s. Please install it manually.", pm, name)
        return False
    log.info("%s %s: %s", "Upgrading" if upgrade else "Installing", name, " ".join(cmd))
    if dry_run:
        log.info("[dry-run] command not executed.")
        return True
    try:
        result = subprocess.run(cmd)
    except OSError as err:
        log.error("Could not run command for %s: %s", name, err)
        return False
    if result.returncode != 0:
        log.error("Installation of %s failed (exit code %d).", name, result.returncode)
        return False

    # 4. verify version
    new = get_installed_version(tool)
    if new is None:
        log.warning("%s installed but not found on PATH. You may need to restart the terminal.", name)
        return True
    min_version = tuple(int(p) for p in tool["min_version"].split("."))
    if is_older(new, min_version):
        log.warning("%s version %s is older than required %s.", name, version_to_str(new), tool["min_version"])
    else:
        log.info("%s %s installed successfully.", name, version_to_str(new))
    return True
