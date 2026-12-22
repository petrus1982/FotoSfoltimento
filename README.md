# FotoSfoltimento
> **FotoSfoltimento 3.0.0 — Windows 11 x64:** nuova dashboard professionale, temi chiaro/scuro, italiano/inglese. La beta è stata collaudata personalmente dall’autore con esito positivo. / New professional dashboard, light/dark themes, Italian/English. The author successfully tested the beta on Windows 11. See / Vedi [DASHBOARD_3.0.md](DASHBOARD_3.0.md).


![FotoSfoltimento logo](assets/logo.png)

**Pietro Morena • 2026 • MIT • Italiano / English**

Private photo duplicate finder for Windows 11 and Android, with Linux and macOS preview builds / Ricerca privata dei duplicati fotografici per Windows 11 e Android, con anteprime Linux e macOS.

**[Sito ufficiale / Official website](https://petrus1982.github.io/FotoSfoltimento/)** · [Supporto / Support](https://github.com/petrus1982/FotoSfoltimento/issues)

## Download / Download

| Piattaforma / Platform | Versione / Release | Download |
|---|---|---|
| Windows 11 x64 | 3.0.0 — stable | [Release](https://github.com/petrus1982/FotoSfoltimento/releases/tag/v3.0.0) |
| Android 11+ | 1.0.0 — stable | [Release](https://github.com/petrus1982/FotoSfoltimento/releases/tag/mobile-v1.0.0) · [SourceForge](https://sourceforge.net/projects/fotosfoltimento/files/Android-1.0.0/) |
| Linux x64 and macOS Intel / Apple Silicon | 2.1.0 RC1 — preview | [Release](https://github.com/petrus1982/FotoSfoltimento/releases/tag/v2.1.0-rc.1) |

## Android — FotoSfoltimento Mobile 1.0.0

Versione ufficiale gratuita per Android 11 o successivo: copie esatte (SHA-256), somiglianze (dHash), confronto, selezione multipla, cestino di sistema e ripristino finché disponibile. Interfaccia IT/EN; nessuna pubblicità, account, tracciamento o permesso Internet. L’APK 1.0.0 è stato collaudato con esito positivo dall’autore su smartphone. [Scarica APK](https://github.com/petrus1982/FotoSfoltimento/releases/download/mobile-v1.0.0/FotoSfoltimento_Mobile_1.0.0.apk) e [checksum SHA-256](https://github.com/petrus1982/FotoSfoltimento/releases/download/mobile-v1.0.0/FotoSfoltimento_Mobile_1.0.0.apk.sha256); sorgenti e istruzioni in [mobile/](mobile/). Verificare il checksum prima dell’installazione, fare un backup e considerare che Android può svuotare automaticamente il cestino. Non ancora su Google Play o F-Droid.

Official free release for Android 11 or later: exact SHA-256 and similar dHash detection, comparison, bulk selection, system trash and restore while available. No ads, accounts, tracking or Internet permission. The author successfully tested the 1.0.0 APK on a physical smartphone. [Download APK](https://github.com/petrus1982/FotoSfoltimento/releases/download/mobile-v1.0.0/FotoSfoltimento_Mobile_1.0.0.apk) and [SHA-256 checksum](https://github.com/petrus1982/FotoSfoltimento/releases/download/mobile-v1.0.0/FotoSfoltimento_Mobile_1.0.0.apk.sha256); source and build instructions in [mobile/](mobile/). Verify the checksum before installing and keep a backup; Android may automatically empty its trash. Not yet on Google Play or F-Droid.

## Linux e macOS / Linux and macOS

I pacchetti anteprima 2.1 (ancora disponibili separatamente) introducono il supporto nativo Linux x64 e macOS Intel / Apple Silicon. Vedi [istruzioni e limiti multipiattaforma](MULTIPLATFORM.md). Il 21 dicembre 2026 i tre pacchetti pubblicati (Ubuntu 22.04 x64, macOS 15 Intel e Apple Silicon) hanno superato la verifica SHA-256, l'avvio grafico IT/EN, il self-test funzionale e 19 test di regressione ciascuno (57/57). [Rapporto GitHub Actions](https://github.com/petrus1982/FotoSfoltimento/actions/runs/50855518198). Il collaudo manuale approfondito rimane da completare; firma Developer ID e notarizzazione macOS sono in attesa. Gatekeeper ha respinto entrambe le build macOS nel controllo di distribuzione: non disattivarlo.

The existing 2.1 preview packages (still available separately) add native Linux x64 and macOS Intel / Apple Silicon support. See [platform instructions and limitations](MULTIPLATFORM.md). On 21 December 2026 all three published packages (Ubuntu 22.04 x64, macOS 15 Intel and Apple Silicon) passed SHA-256 verification, IT/EN GUI startup, functional self-test and 19 regression tests each (57/57). [GitHub Actions report](https://github.com/petrus1982/FotoSfoltimento/actions/runs/50855518198). In-depth manual testing remains pending, as do macOS Developer ID signing and notarization. Gatekeeper rejected both Mac builds in the distribution assessment; do not disable it.

## Italiano — desktop

FotoSfoltimento individua copie esatte (SHA-256), potenziali somiglianze, versioni ridimensionate e ritagli centrali. Si possono confrontare le foto affiancate, selezionare tutti i risultati su tutte le pagine e spostare i candidati in quarantena reversibile, anche in massa. Le immagini non sono caricate online. L'app non cancella definitivamente le foto.

### Avvio

- **Utenti finali:** scaricare la [release 3.0.0 Windows x64](https://github.com/petrus1982/FotoSfoltimento/releases/tag/v3.0.0), estrarre lo ZIP e avviare `FotoSfoltimento.exe`. Python non è necessario. L’autore Pietro Morena ha collaudato personalmente la beta 3.0.0-beta.1 su Windows 11 con esito positivo. La firma digitale è in attesa di approvazione.
- **Avvio dai sorgenti:** installare Python 3.10+ con Tcl/Tk; estrarre il progetto ed eseguire `Avvia_FotoSfoltimento.bat`. Internet è richiesto solo per scaricare le dipendenze.
- **Compilazione:** con Python 3.12 x64 su Windows 11, eseguire `Compila_Windows_x64.bat`. Il programma crea e verifica un eseguibile autonomo nella cartella `release`. In alternativa usare GitHub Actions (vedere sotto).

In **Impostazioni** scegliere **Italiano** o **English** e il tema chiaro/scuro. La scelta è memorizzata. Selezionare la cartella, avviare la scansione, filtrare e confrontare. Fare sempre una copia di sicurezza e provare su poche immagini. La selezione massiva di confronti visivi può includere foto differenti: riesaminare prima di confermare. In quarantena nessun file viene cancellato definitivamente.

### Aggiornamento da una versione precedente

Chiudere l'applicazione precedente. Sostituire i file del programma senza eliminare la cartella dei dati locali `%LOCALAPPDATA%\FotoSfoltimento` o le quarantene. Il database precedente rimane compatibile. Le preferenze di lingua e cartella sono locali.

## English — desktop

FotoSfoltimento finds exact copies (SHA-256), potential visual matches, resized images and centered crops. Review images side by side, select results across all pages, and move candidates into a reversible quarantine, individually or in bulk. No photos are uploaded. The app never permanently deletes your photos.

### Getting started

- **End users:** download the [Windows x64 release 3.0.0](https://github.com/petrus1982/FotoSfoltimento/releases/tag/v3.0.0), extract its ZIP and run `FotoSfoltimento.exe`. Python is not required. The author, Pietro Morena, successfully tested 3.0.0-beta.1 on Windows 11. Digital signing is pending.
- **Run from source:** install Python 3.10+ with Tcl/Tk, extract the project and run `Avvia_FotoSfoltimento.bat`. The first run downloads required libraries.
- **Build:** using Python 3.12 x64 on Windows 11, double-click `Compila_Windows_x64.bat`. The build script creates and verifies the standalone distribution in `release`. Alternatively, use GitHub Actions.

Choose **English** or **Italiano** and light/dark theme in **Settings**. Language is saved locally. Choose a folder, start scanning, then filter and compare results. Back up your archive and test a small folder first. Visual similarities can be different photographs; carefully review before bulk moves. Quarantined files can be restored.

### Upgrading from an earlier version

Close the old application and replace the program files. Do not remove the data folder `%LOCALAPPDATA%\FotoSfoltimento` or quarantine folders. The previous database remains compatible.

## Documentation / Documentazione

- [Guida dashboard 3.0 / Dashboard 3.0 guide (IT/EN)](DASHBOARD_3.0.md)
- [Manuale utente delle versioni precedenti / Earlier-version user guide (PDF)](Manuale_User_Guide.pdf)
- [Technical documentation / Documentazione tecnica](TECHNICAL.md)
- [Publishing guide / Guida alla pubblicazione](PUBLICATION.md)
- [Project site / Pagina di presentazione](https://petrus1982.github.io/FotoSfoltimento/)
- [Support and issues / Assistenza e segnalazioni](https://github.com/petrus1982/FotoSfoltimento/issues)
- [MIT License](LICENSE)
- [Third-party notices](THIRD_PARTY_NOTICES.md)

## Tests and limitations / Test e limiti

`python -m unittest discover -v` checks the engine, localization, bulk selection, cache, comparison and quarantine. `python FotoSfoltimento.py --self-test result.json` performs a non-interactive scan, move, restore and English CSV test. CI runs both source tests and the frozen application self-test before packaging.

The 3.0.0-beta.1 dashboard passed automated source and frozen Windows GUI tests and a successful manual Windows 11 test by the author, Pietro Morena. The stable Windows build is automatically tested again before publication. This is not exhaustive testing; always back up important photo archives. The executable is not digitally signed yet. Visual matching is heuristic: not all crops or transformations can be detected; similar photos may be distinct. Very low-contrast images are excluded from visual comparison, but exact SHA-256 matching still works. HEIC/RAW support depends on installed decoders; animated/multipage images are compared using the first frame. OS/library diagnostics may retain their original language.

## License / Licenza

Copyright (c) 2026 Pietro Morena. Original code and project assets: MIT. Third-party dependencies retain their own licenses. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
