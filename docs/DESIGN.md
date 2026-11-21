# Design Document - eSim Automated Tool Manager
**Author:** Ishu Kushwah 
**College:** Madhav Institute of Technology and Science, Gwalior
**Task:** eSim Semester Long Internship - Autumn 2026, Task 5

## 1. Problem statement
eSim relies on external tools (Ngspice, KiCad, GHDL, Verilator, ...). Installing, checking versions and
keeping them updated by hand is slow and error-prone. The Tool Manager automates this from one CLI.

## 2. Scope
Implemented requirements (task asks for any 2; three are implemented):
1. Tool Installation Management (with version control via minimum versions)
4. Dependency Checker
5. User Interface (CLI + action log)

Plus a simple update check. Configuration handling, Mac support and package-manager integrations
beyond apt/winget/choco are out of scope for this basic prototype.

## 3. Architecture

```
                 +------------------+
   user -------> |   main.py / cli  |   (argparse commands)
                 +--------+---------+
                          |
     +--------------+-----+---------+------------------+
     |              |               |                  |
+----v-----+  +-----v------+  +-----v--------+  +------v-----+
| installer|  | version_   |  | dependency_  |  |  logger    |
|  .py     |  | checker.py |  | checker.py   |  |  .py       |
+----+-----+  +-----+------+  +-----+--------+  +------+-----+
     |              |               |                  ^
     +------+-------+---------------+                  |
            |                                          |
   +--------v---------+     +-----------+      logs/tool_manager.log
   | platform_utils.py|     | config.py |
   | (OS, pkg manager)|     | tools.json|
   +------------------+     +-----------+
```

## 4. Modules

| Module | Responsibility |
|--------|----------------|
| `cli.py` | Parses commands (`status`, `check-deps`, `install`, `update`, `updates`, `logs`), prints tables, calls other modules |
| `config.py` | Reads `tools.json` (single source of truth for tools) |
| `platform_utils.py` | Detects OS (Linux/Windows), package manager (apt/winget/choco) and admin rights |
| `version_checker.py` | Runs `<tool> --version`, parses the version with a regex into a tuple, compares versions; asks `apt-cache policy` for the available version |
| `dependency_checker.py` | Checks system requirements and whether each tool's `depends_on` tools are installed |
| `installer.py` | Builds the package-manager command, installs dependencies first, runs it, verifies the version afterwards |
| `logger.py` | Writes every action to the console and `logs/tool_manager.log` |

## 5. Configuration format (`tools.json`)

```json
"ngspice": {
  "description": "Circuit simulator used by eSim",
  "min_version": "36",
  "version_cmd": ["ngspice", "--version"],
  "version_regex": "ngspice-(\\d+(?:\\.\\d+)*)",
  "packages": {"apt": "ngspice", "winget": null, "choco": null},
  "depends_on": []
}
```

## 6. Component interaction (install flow)

1. User runs `python3 main.py install kicad`.
2. `cli` loads tools from `config` and calls `installer.install_tool("kicad")`.
3. `platform_utils` detects the OS and package manager (e.g. apt).
4. Dependencies in `depends_on` (python3) are installed first (recursively; skipped if already installed).
5. `version_checker` checks if kicad is already installed; if yes, it is skipped.
6. `installer` builds the command (`sudo apt-get install -y kicad`) and runs it with `subprocess` (no shell).
7. `version_checker` re-reads the version and compares it with `min_version`; a warning is logged if too old.
8. Every step is logged by `logger`.

## 7. Version control approach
Each tool has a `min_version`. Versions are parsed into integer tuples (`"2.43.0" -> (2, 43, 0)`)
so that `3.10 > 3.8` is compared correctly. After installing, the installed version is verified
against the minimum and a warning is logged if it is not satisfied.

## 8. Error handling
- No package manager found: error logged, nothing run.
- No package defined for the current OS: warning asking for manual install.
- Command failure: exit code logged, dependent installs stopped.
- Tool installed but not on PATH: warning to restart the terminal.
- Version command timeout (20 s) is handled.

## 9. Design choices
- **Standard library only** - nothing extra to install, easy to run and review.
- **JSON config** - new tools are added without code changes.
- **`--dry-run`** - lets reviewers test safely.
- **Command lists, not shell strings** - avoids shell-injection problems.

## 10. Testing
`tests/test_tool_manager.py` covers version parsing, version comparison, config validity and
install command generation. Run with `python3 -m unittest discover tests`.

## 11. Limitations and future work
Configuration handling (PATH / environment variables), update detection on Windows, macOS/Homebrew
support and a GUI can be added later.
