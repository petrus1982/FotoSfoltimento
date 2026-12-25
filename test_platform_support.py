# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile
from platform_support import data_directory, open_directory


class PlatformSupportTest(unittest.TestCase):
    def test_windows_existing_directory(self):
        self.assertEqual(data_directory("win32", {"LOCALAPPDATA": "/user/local"}, "/home"), Path("/user/local/FotoSfoltimento-dev"))

    def test_windows_default_directory(self):
        self.assertEqual(data_directory("win32", {}, "/home"), Path("/home/AppData/Local/FotoSfoltimento-dev"))

    def test_windows_open(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve()
            with patch("platform_support.sys.platform", "win32"), patch("platform_support.os.startfile", create=True) as startfile:
                open_directory(path)
                startfile.assert_called_once_with(str(path))


if __name__ == "__main__":
    unittest.main()

