# Third-party notices / Componenti di terze parti

FotoSfoltimento's original source and documentation are provided under MIT by Pietro Morena (2026). Third-party software retains its own licenses.

- Python and standard library: Python Software Foundation License and component notices: https://docs.python.org/3/license.html
- Tcl/Tk: their respective permissive terms: https://www.tcl.tk/software/tcltk/license.html
- Pillow: HPND License and bundled dependency notices: https://pillow.readthedocs.io/en/stable/about.html
- SQLite: public domain dedication: https://sqlite.org/copyright.html
- PyInstaller (build tool / bootloader): GPL with a special exception for distributed applications: https://pyinstaller.org/en/stable/license.html
- ReportLab: BSD license; see the collected distribution license.
- charset-normalizer: MIT license; see the collected distribution license.
- NSIS (installer compiler): retains its zlib/libpng license and included component notices.
- Other build dependencies retain their respective licenses.

The build script collects available license files from installed distributions and Python. Before publishing a binary, review all included runtime dependencies (including Pillow's bundled DLLs) and retain their applicable notices alongside the executable. Do not apply MIT to third-party components.

The source release does not redistribute the Python/Pillow/PyInstaller binaries.

