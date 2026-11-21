"""Basic unit tests. Run with: python3 -m unittest discover tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tool_manager.config import load_tools
from tool_manager.installer import build_command
from tool_manager.version_checker import is_older, parse_version


class VersionTests(unittest.TestCase):
    def test_parse_git(self):
        self.assertEqual(parse_version("git version 2.43.0", r"git version (\d+(?:\.\d+)*)"), (2, 43, 0))

    def test_parse_ngspice(self):
        text = "****** ngspice-42 : Circuit level simulation program"
        self.assertEqual(parse_version(text, r"ngspice-(\d+(?:\.\d+)*)"), (42,))

    def test_parse_none(self):
        self.assertIsNone(parse_version("nothing here"))

    def test_compare(self):
        self.assertTrue(is_older((3, 8), (3, 10)))
        self.assertFalse(is_older((5, 0, 1), (5, 0)))


class ConfigTests(unittest.TestCase):
    def test_all_tools_have_required_fields(self):
        for name, tool in load_tools().items():
            for key in ("min_version", "version_cmd", "packages", "depends_on"):
                self.assertIn(key, tool, "%s missing %s" % (name, key))


class InstallCommandTests(unittest.TestCase):
    def test_choco_install(self):
        tool = load_tools()["git"]
        self.assertEqual(build_command(tool, "choco"), ["choco", "install", "git", "-y"])

    def test_missing_package_returns_none(self):
        self.assertIsNone(build_command(load_tools()["ngspice"], "winget"))


if __name__ == "__main__":
    unittest.main()
