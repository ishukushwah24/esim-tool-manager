"""Checks that the system and the tools' dependencies are ready."""
import shutil
import sys

from .platform_utils import detect_os, detect_package_manager, is_admin
from .version_checker import get_installed_version


def check_system():
    """Return a list of (check_name, ok, message) for the basic system requirements."""
    results = []
    os_name = detect_os()
    results.append(("Operating system", os_name != "unsupported", os_name))

    pm = detect_package_manager(os_name)
    results.append(("Package manager", pm is not None, pm or "none found (need apt / winget / choco)"))

    py_ok = sys.version_info >= (3, 8)
    results.append(("Python >= 3.8", py_ok, "%d.%d.%d" % sys.version_info[:3]))

    if os_name == "linux":
        can_install = is_admin() or shutil.which("sudo") is not None
        results.append(("Root / sudo access", can_install, "ok" if can_install else "run as root or install sudo"))
    return results


def check_tool_dependencies(tools):
    """For each tool, report which of its `depends_on` tools are missing.
    Returns {tool_name: [missing_dependency, ...]}."""
    missing = {}
    for name, info in tools.items():
        missing[name] = [d for d in info.get("depends_on", []) if get_installed_version(tools[d]) is None]
    return missing
