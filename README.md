# eSim Automated Tool Manager

A small, beginner-friendly command-line tool (pure Python, no third-party packages) that installs,
checks and updates the external tools used by **eSim** (Ngspice, KiCad, GHDL, Verilator, Git, Python).

Submission for: **eSim Semester Long Internship - Autumn 2026, Task 5 (Tool Manager)**

**Author:** Ishu Kushwah | **College:** Madhav Institute of Technology and Science, Gwalior | **Email:** ishukushwah24@email.com | **GitHub:** ishukushwah24

## Requirements covered

| # | Requirement | How it is covered |
|---|-------------|-------------------|
| 1 | Tool Installation Management | `install` command uses apt (Linux) or winget/Chocolatey (Windows), installs dependencies first, checks the installed version against the required minimum version |
| 4 | Dependency Checker | `check-deps` command checks OS, package manager, Python, sudo, and missing tool-to-tool dependencies |
| 5 | User Interface | Simple CLI (`status`, `updates`, `logs`, ...) and a log file of every action (`logs/tool_manager.log`) |
| (extra) | Version / update check | `updates` and `update` commands compare installed version with the one the package manager offers (apt) |

## Project structure

```
esim-tool-manager/
├── main.py                      # entry point
├── tools.json                   # list of tools, min versions, package names
├── requirements.txt             # (empty - standard library only)
├── tool_manager/
│   ├── cli.py                   # command-line interface
│   ├── installer.py             # install / upgrade logic
│   ├── version_checker.py       # installed + available version detection
│   ├── dependency_checker.py    # system and tool dependency checks
│   ├── platform_utils.py        # OS and package manager detection
│   ├── config.py                # loads tools.json
│   └── logger.py                # file + console logging
├── tests/test_tool_manager.py   # unit tests
├── docs/DESIGN.md               # design document
└── logs/                        # log file is created here
```

## Prerequisites

- Python 3.8 or newer
- Linux (Ubuntu/Debian with `apt`) or Windows (with `winget` or Chocolatey)
- Admin rights (`sudo` on Linux / Administrator terminal on Windows) for real installs

No `pip install` is needed.

## How to run

```bash
git clone <your-repo-url>
cd esim-tool-manager

python3 main.py status                 # installed tools, versions, OK / OUTDATED / NOT INSTALLED
python3 main.py check-deps             # dependency checker
python3 main.py updates                # check for newer versions
python3 main.py install ngspice        # install one tool (dependencies are installed first)
python3 main.py install all            # install everything in tools.json
python3 main.py install kicad --dry-run  # show the command without running it
python3 main.py update ngspice         # upgrade one tool
python3 main.py logs -n 20             # show the last 20 log lines
```

On Windows use `python main.py ...` in an Administrator terminal.

## How to test

```bash
python3 -m unittest discover tests
```

Safe demo without changing the system: `python3 main.py install all --dry-run`

## Example output

```
$ python3 main.py status

TOOL         INSTALLED    REQUIRED   STATUS
----------------------------------------------------
python3      3.12.3       >= 3.8     OK
git          2.43.0       >= 2.20    OK
ngspice      -            >= 36      NOT INSTALLED
kicad        -            >= 7.0     NOT INSTALLED
ghdl         -            >= 2.0     NOT INSTALLED
verilator    -            >= 4.0     NOT INSTALLED

$ python3 main.py check-deps

System checks:
  [PASS] Operating system - linux
  [PASS] Package manager - apt
  [PASS] Python >= 3.8 - 3.12.3
  [PASS] Root / sudo access - ok
```

## Adding a new tool

Add an entry to `tools.json` with: `description`, `min_version`, `version_cmd`, `version_regex`,
`packages` (apt / winget / choco names, `null` if unavailable) and `depends_on`. No code change needed.

## Known limitations (kept simple on purpose)

- Update checking (available version) works with `apt` only; on Windows it shows `unknown`.
- Some tools (Ngspice, GHDL, Verilator) have no winget/choco package defined, so the tool tells the user to install them manually.
- macOS is not supported (optional in the task).
