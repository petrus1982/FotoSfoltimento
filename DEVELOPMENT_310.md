# FotoSfoltimento 3.1.0-dev — Dashboard / development preview

Development branch only. Windows 3.0.0, releases, Winget PR and existing Microsoft submissions remain unchanged. Do not distribute the development version as a stable release.

## First milestone / Primo traguardo
- Coordinated light/dark/system appearance. Enlarged resizable vertical photo comparison, live scan metrics and synchronized centered zoom.
- Wipe comparison with a movable divider (preview only), heuristic quality warnings for possible blur, underexposure or overexposure. Visual matches prefer unflagged images then resolution/detail; exact duplicates still use SHA-256. Heuristics are advisory, never automatic deletion criteria.
- Quality filters, multi-term search, `ext:jpg` and `type:visual` filters. Connected comparison groups are read-only and not proof of identity. Group preview capped at 250 groups and 200 members per group.
- Multiple independent archives scanned sequentially in a single action. Each root has its own existing database/quarantine; no cross-root deduplication (pending a safe design).
- Local searchable PDF report and existing CSV report; PDF uses ReportLab (BSD). A new cache table stores quality indicators, and existing scan entries are reanalyzed by the quality schema version. Existing quarantine operations remain subject to hash verification and explicit confirmation.
- Manual GitHub stable-release check, local help and synthetic diagnostics; no automatic installation or background network access. SQLite indexes for scan and result queries.

## Tests / Collaudi
`python -m unittest -v test_dashboard_dev` — isolated synthetic pictures and database; verifies scan caching, exact matches, quarantine/restore, report, grouping and comparison. GUI test mandatory on Windows, skipped elsewhere. No personal file or real network request in tests.

## Pending at first milestone (historical) / Da completare dopo il primo traguardo
- Windows UI verification including bilingual and high-DPI layouts; >100,000-photo stress and memory benchmarks; blur threshold validation across diverse photo types; optional cross-root duplicate design.
- Drag and drop, accessibility/keyboard audit, full manual and additional diagnostics. Version resources, dependency notices, packaged installer/portable builds and signing checks still need the release phase. No release publication in this milestone.

## Second milestone / Secondo traguardo — 2026-12-25
- Windows-native folder/photo drop (up to 256 file paths per drop); photo parent folders require confirmation, no automatic scan. No privilege elevation or external drag-and-drop package.
- Optional 100–200% interface scaling on restart, effective scale bounded by available desktop space; pane focus, search and page navigation shortcuts; new Italian/English labels and guide.
- Exact SHA-256 duplicates reuse successfully decoded current-version features/quality; each file still gets its own hash on a fresh scan. Forced scans reuse decoded features only within the current scan. Streamed narrow exact-match grouping keeps full features of distinct representative hashes only. Quarantine/recovery safety checks unchanged.
- Source test suite: 13 passed locally, 3 Windows-specific tests passed in Windows CI. All 16 tests passed without skips: https://github.com/petrus1982/FotoSfoltimento/actions/runs/51771761147. Includes decode-reuse and force-scan regression, unchanged quarantine/restore tests, helper checks and real synthetic WM_DROPFILES exercise on Windows.
- Local Linux stress: 100,001 separate synthetic PNG files, identical bytes, 100,000 exact pairs with one keeper; zero unreadable files, every original still present and independently SHA-256 checked. Scan 13.23 seconds, peak process RSS 127,100 KiB (approximately 124 MiB, includes fixture generation). This is an exact-duplicate workload, not 100,001 different high-resolution photos or a visual/crop benchmark.
- Reproducible optional benchmark: from repository root run `python benchmarks/stress_foto.py` (requires sufficient temporary disk space/inodes; creates and removes synthetic copies only). Not included in routine CI.
- Remaining: live Explorer drag and multi-monitor/high DPI layout verification; diverse high-resolution archive/visual/crop benchmarks, threshold calibration, full packaging and signing checks. Existing Windows 3.0.0 and WinGet PR remain untouched.
