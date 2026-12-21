# 2.1.0 – multiplatform update

- Native Linux x64 and macOS Intel / Apple Silicon build support.
- Platform-native data directories, file manager integration and macOS Command+A.
- 21 Dec 2026: published Linux x64, macOS Intel x64 and Apple Silicon arm64 packages passed SHA-256 and architecture checks, frozen functional and bilingual GUI startup tests, and 19 regression tests each (57/57). [QA run](https://github.com/petrus1982/FotoSfoltimento/actions/runs/50855518198).
- In-depth manual Linux/macOS validation remains pending; both Mac packages failed Gatekeeper distribution assessment. Developer ID signing and Apple notarization pending.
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
