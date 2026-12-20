# FotoSfoltimento • Technical documentation / Documentazione tecnica

## Structure / Struttura
- `FotoSfoltimento.py`: Tkinter GUI, asynchronous worker, queue and pagination (300 rows/page).
- `motore.py`: scanning, SHA-256, perceptual matching, SQLite cache, quarantine journal, restore, report.
- `i18n.py`: Italian source strings and English translations; cached Italian descriptions translated at display/export time.
- `test_motore.py`, `test_i18n.py`, `smoke_test.py`: regression, scale and frozen executable checks.
- `build_windows.py`, `Compila_Windows_x64.bat`, `.github/workflows/windows-release.yml`: reproducible procedure, source tests, PyInstaller one-file x64, Windows version resource, frozen self-test, SHA-256 digest, distribution ZIP.

## Analysis / Analisi
Files are scanned recursively (excluding quarantine, symlinks, junctions and reparse points). SHA-256 of the entire file identifies exact duplicates. Exact groups retain one quality-ranked representative. The ranking is pixel count, byte size and deterministic path tie-breaker, not an absolute image-quality judgement.

For visual matching: orient by EXIF, flatten transparency against white, resize a copy, calculate 64-bit dHash and aHash, RGB mean and contrast. Thresholds 3/5/7. Four 16-bit index bands with one-bit neighbourhoods for thresholds 5 and 7 control candidate retrieval. Filter by Hamming distance, average hash and color; test centered crops (80% and 60%). The best prior match per image and best crop candidate are reported rather than enumerating every possible pair, bounding result growth. Low-contrast images skip visual matching. Heavy edits, arbitrary rotations and non-centered crops are not guaranteed. Worst-case comparisons can still be slow for very homogeneous collections.

SQLite (WAL) stores paths, size, nanosecond mtime, SHA-256, dimensions, features, pair records, progress metadata and moves. Data lives in `%LOCALAPPDATA%\FotoSfoltimento` on Windows. The cache uses size/mtime/version to reuse unchanged features. Force re-reading when files or decoders change. Stop commits computed features; restarting reconstructs visual pairs. Scanning does not alter image files.

## Quarantine & safety / Quarantena e sicurezza
Batch planning processes exact matches before visual/crop matches, deduplicates targets and reserves a direct keeper for each move in the batch. Before renaming, rehash the target and keeper; validate paths inside the root and reject links. A named keeper is required for pair moves; standalone unreadable rows need a recorded digest. Move with a unique destination, using same-volume rename; no overwrite or copy-delete fallback. SQLite records pending/moved/failed/restored. A sidecar JSON stores original path, target and checksum even if the cache is lost. Restoration validates the quarantined file, rejects occupied original paths, and reconstructs original directories when necessary. Do not edit the archive concurrently. Back up the entire archive and local journal. A quarantine on the same volume does not free disk space.

## Localization / Localizzazione
UI strings and report headers are localized with `i18n.tr`. Raw OS/Pillow errors may appear in their original language. Changing language rebuilds the interface when idle and retains preference and archive path; transient selections are reset. The database field values and quarantine name are intentionally stable across languages/versions.

## Test matrix / Collaudo
- Linux source: unit tests, synthetic 30,000-selection planning, exact, visual, crop, corrupt, stop/resume, safe move/restore, collision and changed-file protections, English CSV and dynamic UI text translations.
- Windows release: workflow is prepared but not executed here. It builds with 64-bit Python 3.12 and PyInstaller, validates PE signature, invokes executable noninteractive self-test, records hash and supplies runtime license files. Manual Windows GUI test still required.
- Before a public release: test actual Windows GUI in both languages; select an archive with a small copy of test photos, scan/pause/resume, preview, move and restore, export CSV, confirm zero unwanted changes. Test an archive of real size for timing/memory; synthetic tests do not establish full-scale runtime performance. Check licenses of bundled runtime DLLs and unsigned-code warnings. Do not advertise a binary before tests pass.

## Contributions / Contributi
Keep database compatibility, supply regression tests, preserve source data, and do not add telemetry or automatic permanent deletion. Do not commit any private images, reports, cache, quarantine, user data or secrets.
