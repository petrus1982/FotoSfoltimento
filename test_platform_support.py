# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile
from platform_support import data_directory, open_directory

class PlatformSupportTest(unittest.TestCase):
    def test_windows_existing_directory(self):
        self.assertEqual(data_directory("win32", {"LOCALAPPDATA": "/user/local"}, "/home"), Path("/user/local/FotoSfoltimento"))
    def test_macos(self):
        self.assertEqual(data_directory("darwin", {}, "/home"), Path("/home/Library/Application Support/FotoSfoltimento"))
    def test_linux_xdg(self):
        root = Path.cwd().resolve() / "data"
        self.assertEqual(data_directory("linux", {"XDG_DATA_HOME": str(root)}, "/home"), root / "FotoSfoltimento")
        for env in ({}, {"XDG_DATA_HOME": ""}, {"XDG_DATA_HOME": "relative"}):
            self.assertEqual(data_directory("linux", env, "/home"), Path("/home/.local/share/FotoSfoltimento"))
    def test_non_shell_open(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve()
            for platform, executable in (("darwin", "open"), ("linux", "xdg-open")):
                with patch("platform_support.sys.platform", platform), patch("platform_support.subprocess.Popen") as popen:
                    open_directory(path)
                    self.assertEqual(popen.call_args.args[0], [executable, str(path)])
                    self.assertNotIn("shell", popen.call_args.kwargs)

if __name__ == "__main__":
    unittest.main()
