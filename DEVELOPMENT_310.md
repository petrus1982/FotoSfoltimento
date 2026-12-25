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

## Still pending / Da completare
- Windows UI verification including bilingual and high-DPI layouts; >100,000-photo stress and memory benchmarks; blur threshold validation across diverse photo types; optional cross-root duplicate design.
- Drag and drop, accessibility/keyboard audit, full manual and additional diagnostics. Version resources, dependency notices, packaged installer/portable builds and signing checks still need the release phase. No release publication in this milestone.
