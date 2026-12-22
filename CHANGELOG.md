# 22 December 2026 — Windows-only project scope

- Active distribution and maintenance limited to Windows 11 x64. Earlier platform-specific work is preserved in the archive branch. Windows 3.0.0 binaries remain unchanged.

# 3.0.0 — Dashboard (22 December 2026)

- New desktop dashboard, light/dark themes, persisted theme and bilingual navigation.
- Real archive statistics and stage-based progress with a cautious phase time estimate.
- Search, paginated list and thumbnail grid, side-by-side comparison and zoom.
- Dedicated reversible quarantine and move/restore history.
- Unchanged matching and quarantine engine; existing cache and safety checks retained.
- Windows 11 x64 stable release: author personally tested the 3.0.0-beta.1 dashboard successfully. The final build retains the tested behavior and changes the version labels. Windows signing pending. The active distribution is Windows only.

# 2.1.0 – historical multiplatform update (archived)

- Native Linux x64 and macOS Intel / Apple Silicon build support.
- Platform-native data directories, file manager integration and macOS Command+A.
- 21 Dec 2026: published Linux x64, macOS Intel x64 and Apple Silicon arm64 packages passed SHA-256 and architecture checks, frozen functional and bilingual GUI startup tests, and 19 regression tests each (57/57). [QA run](https://github.com/petrus1982/FotoSfoltimento/actions/runs/50855518198).
- This platform work is archived; not part of the current distribution.
- The existing Windows 2.0.0 release remains available.

# Changelog

## 2.0.0
- Italian / English interface, persisted language and localized CSV.
- MIT licensing and attribution to Pietro Morena.
- Logo, bilingual user guide, technical and publishing documentation.
- Source and frozen executable self-tests and Windows x64 build automation.
- Existing version 1.1 cache and quarantine retained.
- Source package and Windows executable verified; initial interactive Windows 11 test by the author succeeded. Windows signing pending.

## 1.1
- Selection across all pages and bulk move/restore, including visual and crop candidates.
- Keeper protection, rehashing and per-batch confirmation.

## 1.0
- Exact and perceptual duplicate scanning, side-by-side previews, resumable cache, quarantine and CSV export.
