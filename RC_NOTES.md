# FotoSfoltimento 3.1.0 RC 1 — Dashboard

**Candidata non pubblicata / Unpublished release candidate** — 25 dicembre / December 2026  
Pietro Morena • Windows 11 x64 • MIT • Italiano / English

## Italiano
- Dashboard chiara/scura/sistema, confronto fotografico ingrandito con zoom sincronizzato e separatore scorrevole, filtri e ricerca.
- Duplicati esatti verificati tramite SHA-256; suggerimenti visivi, ritagli e avvisi di qualità da valutare manualmente. Nessuna cancellazione automatica.
- Scansione di più archivi, report CSV dei duplicati esatti fra archivi, report PDF e CSV locali; quarantena reversibile con conferma e verifica degli hash.
- Trascinamento di cartelle/foto, scala configurabile, navigazione da tastiera e guida bilingue offline.
- Versione installabile e portable non firmata. Verifica origine e SHA-256; non aggirare blocchi di sicurezza.
- Questa RC mantiene l'identità delle anteprime (FotoSfoltimento-dev), separata dalla stabile 3.0.0, inclusi cache e quarantena. Non eliminare database o quarantene; usa la versione che ha eseguito lo spostamento per ripristinare. Non si tratta ancora della build stabile definitiva.

## English
- Light/dark/system dashboard, enlarged photo comparison with synchronized zoom and wipe slider, filters and search.
- Exact duplicates verified using SHA-256; visual similarity, crop and quality suggestions require manual review. No automatic deletion.
- Multiple archive scans, cross-archive exact-duplicate CSV report, local PDF and CSV reports; reversible quarantine with explicit confirmation and hash verification.
- Folder/photo drag and drop, configurable scaling, keyboard navigation and offline bilingual help.
- Unsigned installer and portable builds. Verify source and SHA-256; do not bypass security controls.
- This RC retains the separate preview identity (FotoSfoltimento-dev), including cache and quarantine, isolated from stable 3.0.0. Do not remove databases or quarantine folders; restore with the version that moved the photos. It is not yet a final stable build.

## Collaudo / Verification
Il 25/12/2026 l'autore ha confermato il funzionamento delle anteprime 3.1.0-dev e 1.2.0-dev sul proprio PC. L'esecuzione CI originale di FotoSfoltimento ha superato 44 test Windows, il test GUI del programma autonomo in entrambe le lingue e il confronto di 27 file fra portable e installazione: https://github.com/petrus1982/FotoSfoltimento/actions/runs/51805617836 . I nuovi binari RC richiedono un nuovo collaudo.
The author confirmed the previews worked on his PC on 25 December 2026. The original Windows CI run passed 44 tests, frozen bilingual GUI testing and an exact comparison of 27 installed/portable files. Rebuilt RC binaries require fresh verification.

## Dipendenze / Dependencies
Pin the same Python patch version and package versions as the tested Windows preview; inspect the lock file and bundled third-party licenses. Python, Tcl/Tk, Pillow and its bundled components, ReportLab, charset-normalizer, SQLite, PyInstaller bootloader exception and NSIS retain their original terms. A technical review is not legal certification or an exhaustive security audit.

## Checklist prima della pubblicazione stabile / Before stable publication
- [ ] Review the new build log, SHA-256, license inventory and actual screenshots; test on Windows 11 using copies, including scan, exact and visual matches, reports, quarantine and recovery.
- [ ] Confirm the outcome of WinGet PR 516982 for the *previous* 3.0.0 version; distinguish merge from availability. Do not replace its files or hashes.
- [ ] Verify signature status; choose stable install identity and confirm safe cache/quarantine migration or preserve old recovery using the earlier version. Rebuild and validate final binaries.
- [ ] Authorize publication; attach verified installer, portable, source and checksums to GitHub and SourceForge, check downloads and subsequently submit the new manifest with final hashes.
- [ ] Update AlternativeTo and existing bilingual portal pages/screenshots/download links, retaining stable URLs and SEO. Keep the existing FotoSfoltimento website. No paid services.
