"""Command-line interface for the eSim Tool Manager."""
import argparse

from .config import load_tools
from .dependency_checker import check_system, check_tool_dependencies
from .installer import install_tool
from .logger import get_logger, read_log
from .platform_utils import detect_os, detect_package_manager
from .version_checker import (get_available_version, get_installed_version, is_older,
                              version_to_str)

log = get_logger()


def cmd_status(tools, _args):
    """Show every tool with installed version, required version and state."""
    print("\n%-12s %-12s %-10s %-s" % ("TOOL", "INSTALLED", "REQUIRED", "STATUS"))
    print("-" * 52)
    for name, info in tools.items():
        installed = get_installed_version(info)
        required = tuple(int(p) for p in info["min_version"].split("."))
        if installed is None:
            status = "NOT INSTALLED"
        elif is_older(installed, required):
            status = "OUTDATED"
        else:
            status = "OK"
        print("%-12s %-12s %-10s %-s" % (name, version_to_str(installed), ">= " + info["min_version"], status))
        log.info("status check: %s installed=%s status=%s", name, version_to_str(installed), status)
    print()


def cmd_check_deps(tools, _args):
    """Check system requirements and inter-tool dependencies."""
    print("\nSystem checks:")
    for name, ok, msg in check_system():
        print("  [%s] %s - %s" % ("PASS" if ok else "FAIL", name, msg))
    print("\nTool dependencies:")
    for name, missing in check_tool_dependencies(tools).items():
        if missing:
            print("  [MISSING] %s needs: %s" % (name, ", ".join(missing)))
            log.warning("%s is missing dependencies: %s", name, ", ".join(missing))
        else:
            print("  [OK]      %s" % name)
    print()


def cmd_install(tools, args):
    names = list(tools) if args.tool == "all" else [args.tool]
    for name in names:
        install_tool(name, tools, dry_run=args.dry_run)


def cmd_updates(tools, _args):
    """Compare installed versions with what the package manager offers."""
    pm = detect_package_manager(detect_os())
    print("\n%-12s %-12s %-12s %-s" % ("TOOL", "INSTALLED", "AVAILABLE", "UPDATE?"))
    print("-" * 52)
    for name, info in tools.items():
        installed = get_installed_version(info)
        available = get_available_version(info, pm)
        if installed is None:
            note = "not installed"
        elif available is None:
            note = "unknown"
        elif is_older(installed, available):
            note = "UPDATE AVAILABLE"
        else:
            note = "up to date"
        print("%-12s %-12s %-12s %-s" % (name, version_to_str(installed), version_to_str(available), note))
        log.info("update check: %s installed=%s available=%s -> %s",
                 name, version_to_str(installed), version_to_str(available), note)
    print()


def cmd_update(tools, args):
    install_tool(args.tool, tools, dry_run=args.dry_run, upgrade=True)


def cmd_logs(_tools, args):
    for line in read_log(args.lines):
        print(line)


def build_parser():
    parser = argparse.ArgumentParser(prog="esim-tool-manager",
                                     description="Install and check the external tools used by eSim.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="show installed tools and versions").set_defaults(func=cmd_status)
    sub.add_parser("check-deps", help="check system and tool dependencies").set_defaults(func=cmd_check_deps)
    sub.add_parser("updates", help="check for available updates").set_defaults(func=cmd_updates)

    p = sub.add_parser("install", help="install a tool (or 'all')")
    p.add_argument("tool", choices=sorted(load_tools()) + ["all"])
    p.add_argument("--dry-run", action="store_true", help="show the command without running it")
    p.set_defaults(func=cmd_install)

    p = sub.add_parser("update", help="upgrade a single tool")
    p.add_argument("tool", choices=sorted(load_tools()))
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_update)

    p = sub.add_parser("logs", help="show the action log")
    p.add_argument("-n", "--lines", type=int, default=20)
    p.set_defaults(func=cmd_logs)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    args.func(load_tools(), args)
