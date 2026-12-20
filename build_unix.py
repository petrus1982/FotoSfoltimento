# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
"""Native Linux/macOS build, integrity verification and archive creation."""
import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path
from build_windows import collect_notices
from platform_support import APP_VERSION

ROOT = Path(__file__).resolve().parent

def run(*args, **kwargs):
    subprocess.run([str(x) for x in args], check=True, **kwargs)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gui-test", action="store_true", help="Run the startup test under an available display")
    args = parser.parse_args()
    system, machine = platform.system(), platform.machine().lower()
    if system not in ("Linux", "Darwin") or machine not in ("x86_64", "amd64", "arm64", "aarch64"):
        raise SystemExit("Build on a native supported Linux or macOS system.")
    if sys.maxsize <= 2**32:
        raise SystemExit("64-bit Python required")
    arch = "arm64" if machine in ("arm64", "aarch64") else "x64"
    label = ("macOS" if system == "Darwin" else "Linux") + "_" + arch
    name = f"FotoSfoltimento_{APP_VERSION}_{label}"
    os.chdir(ROOT)
    run(sys.executable, "-m", "unittest", "discover", "-v")
    pyinstaller = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
                   "--onedir", "--name", "FotoSfoltimento",
                   "--add-data", "assets/logo.png:assets"]
    if system == "Darwin":
        # Pillow can convert the project PNG to an ICNS icon during the build.
        pyinstaller += ["--windowed", "--icon", "assets/logo.png",
                        "--osx-bundle-identifier", "io.github.petrus1982.FotoSfoltimento",
                        "--target-arch", "arm64" if arch == "arm64" else "x86_64"]
    run(*pyinstaller, "FotoSfoltimento.py")
    dist = ROOT / "dist"
    app = dist / ("FotoSfoltimento.app" if system == "Darwin" else "FotoSfoltimento")
    exe = app / ("Contents/MacOS/FotoSfoltimento" if system == "Darwin" else "FotoSfoltimento")
    if not exe.is_file():
        raise RuntimeError(f"Missing native executable: {exe}")
    if system == "Linux" and exe.read_bytes()[:4] != b"\x7fELF":
        raise RuntimeError("Not a native ELF executable")
    run("file", exe)
    release = ROOT / "release" / name
    if release.exists():
        shutil.rmtree(release)
    release.mkdir(parents=True)
    # Copy with symlinks and Unix executable bits intact.
    shutil.copytree(app, release / app.name, symlinks=True)
    packaged_exe = release / app.name / exe.relative_to(app)
    for filename in ("LICENSE", "THIRD_PARTY_NOTICES.md", "README.md", "Manuale_User_Guide.pdf", "MULTIPLATFORM.md"):
        shutil.copy2(ROOT / filename, release / filename)
    collect_notices(release / "third_party_licenses")
    (release / "build-dependencies.txt").write_text(subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True), encoding="utf-8")
    output = release / "self-test.json"
    run(packaged_exe, "--self-test", output, timeout=180)
    if not json.loads(output.read_text())["passed"]:
        raise RuntimeError("Frozen self-test did not pass")
    if args.gui_test:
        output = release / "gui-test.json"
        prefix = ["xvfb-run", "-a"] if system == "Linux" and not os.getenv("DISPLAY") else []
        run(*prefix, packaged_exe, "--gui-test", output, timeout=180)
        if not json.loads(output.read_text())["passed"]:
            raise RuntimeError("GUI smoke test did not pass")
    if system == "Darwin":
        archive = ROOT / "release" / (name + ".zip")
        # ditto preserves app bundle symbolic links, Unix permissions, metadata.
        run("ditto", "-c", "-k", "--sequesterRsrc", "--keepParent", release, archive)
    else:
        archive = ROOT / "release" / (name + ".tar.gz")
        with tarfile.open(archive, "w:gz", dereference=False) as tf:
            tf.add(release, arcname=name)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_name(archive.name + ".sha256").write_text(f"{digest}  {archive.name}\n", encoding="ascii")
    print(f"Native build verified: {archive}")

if __name__ == "__main__":
    main()
