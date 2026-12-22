# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
"""Small, testable platform boundary for user storage and opening folders."""
import os
import sys
import subprocess
from pathlib import Path

APP_VERSION = "3.0.0-beta.1"


def data_directory(platform=None, env=None, home=None):
    platform = sys.platform if platform is None else platform
    env = os.environ if env is None else env
    home = Path.home() if home is None else Path(home)
    if platform == "win32":
        return Path(env.get("LOCALAPPDATA") or home / "AppData" / "Local") / "FotoSfoltimento"
    if platform == "darwin":
        return home / "Library" / "Application Support" / "FotoSfoltimento"
    xdg = Path(env.get("XDG_DATA_HOME") or home / ".local" / "share")
    if not xdg.is_absolute():
        xdg = home / ".local" / "share"
    return xdg / "FotoSfoltimento"


def open_directory(path):
    path = str(Path(path).resolve(strict=True))
    if sys.platform == "win32":
        os.startfile(path)
    else:
        command = "open" if sys.platform == "darwin" else "xdg-open"
        # Absolute paths and argv (no shell) avoid option or shell injection.
        env = os.environ.copy()
        if sys.platform.startswith("linux") and getattr(sys, "frozen", False):
            # PyInstaller's libraries are for this process, not the file manager.
            original = env.pop("LD_LIBRARY_PATH_ORIG", None)
            if original is None:
                env.pop("LD_LIBRARY_PATH", None)
            else:
                env["LD_LIBRARY_PATH"] = original
        subprocess.Popen([command, path], env=env, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
