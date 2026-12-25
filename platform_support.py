# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
"""Windows boundary for user storage and opening folders."""
import os
import sys
from pathlib import Path

APP_VERSION = "3.1.0-rc.1"


def data_directory(platform=None, env=None, home=None):
    platform = sys.platform if platform is None else platform
    env = os.environ if env is None else env
    home = Path.home() if home is None else Path(home)
    if platform != "win32":
        raise OSError("FotoSfoltimento requires Windows.")
    return Path(env.get("LOCALAPPDATA") or home / "AppData" / "Local") / "FotoSfoltimento-dev"


def open_directory(path):
    path = str(Path(path).resolve(strict=True))
    if sys.platform != "win32":
        raise OSError("FotoSfoltimento requires Windows.")
    os.startfile(path)
