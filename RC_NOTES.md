# FotoSfoltimento 3.1.0 — preparazione definitiva / final-version preparation

Build collaudata e pubblicata, non firmata / Tested and published, unsigned build — 26 dicembre 2026.

**Aggiornamento dopo la preparazione / Post-preparation update:** l’autore ha collaudato entrambe le build definitive e autorizzato la pubblicazione. [Release stabile / Stable release](https://github.com/petrus1982/FotoSfoltimento/releases/tag/v3.1.0). Il testo seguente conserva il contesto storico della preparazione.
Pietro Morena • Windows 11 x64 • MIT • Italiano / English.

## Italiano
Dashboard chiara/scura/sistema, confronto con zoom sincronizzato e separatore, archivi multipli, confronto esatto SHA-256, report, indicazioni di qualità, scala interfaccia e guida bilingue. Quarantena reversibile; nessuna eliminazione definitiva.
L'autore ha confermato il collaudo positivo della RC1: docs/QA_MANUALE_RC1.md. I binari ricompilati devono essere verificati separatamente.
La build usa il profilo stabile %LOCALAPPDATA%/FotoSfoltimento, con preferenze, cache e registro spostamenti della 3.0.0. Chiudere tutte le istanze e copiare il profilo e la quarantena prima dell'aggiornamento. Il nuovo schema aggiunge una tabella senza cancellare le precedenti; la scansione può ricalcolare le caratteristiche di immagini. Non fondere automaticamente i database delle anteprime. Conservare FotoSfoltimento-dev e FotoSfoltimento_Quarantena_dev; usare la RC per ripristinare eventuali foto spostate con essa. Entrambe le quarantene sono escluse dalla scansione.
La stabile 3.0.0 pubblicata rimane invariata; il nuovo setup è per l'utente corrente. Usare copie di prova, verificare SHA-256 e non aggirare blocchi.

## English
Light/dark/system dashboard, synchronized zoom and wipe comparison, multiple archives, exact SHA-256 cross-archive report, quality indicators, configurable scale and bilingual guide. Reversible quarantine; no permanent deletion.
The author reported successful manual RC1 acceptance: docs/QA_MANUALE_RC1.md. Rebuilt binaries require separate verification.
Final build uses the stable %LOCALAPPDATA%/FotoSfoltimento preferences, cache and move registry from 3.0.0. Close all instances and back up the profile and quarantine first. The schema adds a table without removing old tables; scans may recalculate features. Do not merge preview databases. Keep FotoSfoltimento-dev and FotoSfoltimento_Quarantena_dev, and restore preview moves with the RC itself. Both quarantine directories are excluded from scanning.
Public stable 3.0.0 is unchanged. Current-user setup; use disposable copies, verify SHA-256, never bypass security restrictions.

## Publication gate
- Verify final CI, checksums, licenses and manual upgrade/restore.
- Track WinGet PR 516982 for the previous 3.0.0, without changing its hashes; signing remains separate.
- Await explicit authorization to publish. No paid services.
