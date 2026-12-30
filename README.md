# FotoSfoltimento

> **FotoSfoltimento 3.1.0 — versione stabile / stable release.** Dashboard, zoom sincronizzato, confronto a separatore e archivi multipli. Collaudo dell'autore sulle due build definitive, 46 test automatizzati superati e 28 file verificati. Direct-download packages unsigned / pacchetti scaricabili direttamente non firmati.

[Microsoft Store (gratis / free)](https://apps.microsoft.com/detail/9MXSJF1LPR1R) · [Setup](https://github.com/petrus1982/FotoSfoltimento/releases/download/v3.1.0/FotoSfoltimento_3.1.0_Windows_x64_Setup_unsigned.exe) · [Portable](https://github.com/petrus1982/FotoSfoltimento/releases/download/v3.1.0/FotoSfoltimento_3.1.0_Windows_x64_Portable_unsigned.zip) · [SHA-256](https://github.com/petrus1982/FotoSfoltimento/releases/download/v3.1.0/SHA256.txt) · [Sorgenti e kit / Source and kit](https://github.com/petrus1982/FotoSfoltimento/releases/tag/v3.1.0) · [Build verificata](https://github.com/petrus1982/FotoSfoltimento/actions/runs/51926264791)
> Le versioni precedenti rimangono disponibili nello storico / Previous releases remain available.


![FotoSfoltimento logo](assets/logo.png)

![Dashboard 3.1.0 light](https://petrus1982.github.io/assets/fotosfoltimento-3.1.0-it-light.png)

![Dashboard 3.1.0 dark](https://petrus1982.github.io/assets/fotosfoltimento-3.1.0-it-dark.png)

**Pietro Morena • 2026 • MIT • Italiano / English**

Private photo duplicate finder for Windows 11 x64 / Ricerca privata dei duplicati fotografici per Windows 11 a 64 bit.

**[Pietro Morena Software — Portale ufficiale / Official portal](https://petrus1982.github.io/)** · [Pagina di FotoSfoltimento](https://petrus1982.github.io/progetti/fotosfoltimento/) · [English project page](https://petrus1982.github.io/en/projects/fotosfoltimento/)

**[Canale YouTube ufficiale / Official YouTube channel](https://www.youtube.com/@PietroMorenaSoftware)**

**[Sito ufficiale / Official website](https://petrus1982.github.io/FotoSfoltimento/)** · [Supporto / Support](https://github.com/petrus1982/FotoSfoltimento/issues)

[![Latest release](https://img.shields.io/github/v/release/petrus1982/FotoSfoltimento?label=release)](https://github.com/petrus1982/FotoSfoltimento/releases/latest) [![MIT license](https://img.shields.io/badge/license-MIT-blue)](https://github.com/petrus1982/FotoSfoltimento/blob/main/LICENSE) [![Windows desktop QA](https://github.com/petrus1982/FotoSfoltimento/actions/workflows/dashboard-3-test.yml/badge.svg?branch=main)](https://github.com/petrus1982/FotoSfoltimento/actions/workflows/dashboard-3-test.yml) [![GitHub stars](https://img.shields.io/github/stars/petrus1982/FotoSfoltimento?label=GitHub%20stars)](https://github.com/petrus1982/FotoSfoltimento/stargazers) [![Windows 3.0.0 ZIP downloads](https://img.shields.io/github/downloads/petrus1982/FotoSfoltimento/v3.0.0/FotoSfoltimento_3.0.0_Windows_x64.zip?label=3.0.0%20ZIP%20downloads)](https://github.com/petrus1982/FotoSfoltimento/releases/tag/v3.0.0)

## Download / Download

| Piattaforma / Platform | Versione / Release | Download |
|---|---|---|
| Windows 11 x64 | 3.1.0 — stable | [Microsoft Store](https://apps.microsoft.com/detail/9MXSJF1LPR1R) · [Release](https://github.com/petrus1982/FotoSfoltimento/releases/tag/v3.1.0) |

**Distribuzione attiva solo Windows 11 x64.** / **Active distribution for Windows 11 x64 only.**

## Italiano — desktop

FotoSfoltimento individua copie esatte (SHA-256), potenziali somiglianze, versioni ridimensionate e ritagli centrali. Si possono confrontare le foto affiancate, selezionare tutti i risultati su tutte le pagine e spostare i candidati in quarantena reversibile, anche in massa. Le immagini non sono caricate online. L'app non cancella definitivamente le foto.

### Avvio

- **Utenti finali:** installare gratuitamente dal [Microsoft Store](https://apps.microsoft.com/detail/9MXSJF1LPR1R) oppure scaricare la [release stabile 3.1.0](https://github.com/petrus1982/FotoSfoltimento/releases/tag/v3.1.0): setup o portable. Estrarre l'intero ZIP portable. Entrambi i pacchetti sono stati collaudati dall'autore. Non sono ancora firmati digitalmente.
- **Avvio dai sorgenti:** installare Python 3.10+ con Tcl/Tk; estrarre il progetto ed eseguire `Avvia_FotoSfoltimento.bat`. Internet è richiesto solo per scaricare le dipendenze.
- **Compilazione:** con Python 3.12 x64 su Windows 11, eseguire `Compila_Windows_x64.bat`. Il programma crea e verifica un eseguibile autonomo nella cartella `release`. In alternativa usare GitHub Actions (vedere sotto).

In **Impostazioni** scegliere **Italiano** o **English** e il tema chiaro/scuro. La scelta è memorizzata. Selezionare la cartella, avviare la scansione, filtrare e confrontare. Fare sempre una copia di sicurezza e provare su poche immagini. La selezione massiva di confronti visivi può includere foto differenti: riesaminare prima di confermare. In quarantena nessun file viene cancellato definitivamente.

### Aggiornamento da una versione precedente

Chiudere l'applicazione precedente. Sostituire i file del programma senza eliminare la cartella dei dati locali `%LOCALAPPDATA%\FotoSfoltimento` o le quarantene. Il database precedente rimane compatibile. Le preferenze di lingua e cartella sono locali.

## English — desktop

FotoSfoltimento finds exact copies (SHA-256), potential visual matches, resized images and centered crops. Review images side by side, select results across all pages, and move candidates into a reversible quarantine, individually or in bulk. No photos are uploaded. The app never permanently deletes your photos.

### Getting started

- **End users:** install for free from the [Microsoft Store](https://apps.microsoft.com/detail/9MXSJF1LPR1R) or download [stable release 3.1.0](https://github.com/petrus1982/FotoSfoltimento/releases/tag/v3.1.0): installer or portable. Extract the entire portable ZIP. Both packages were successfully tested by the author. They are unsigned.
- **Run from source:** install Python 3.10+ with Tcl/Tk, extract the project and run `Avvia_FotoSfoltimento.bat`. The first run downloads required libraries.
- **Build:** using Python 3.12 x64 on Windows 11, double-click `Compila_Windows_x64.bat`. The build script creates and verifies the standalone distribution in `release`. Alternatively, use GitHub Actions.

Choose **English** or **Italiano** and light/dark theme in **Settings**. Language is saved locally. Choose a folder, start scanning, then filter and compare results. Back up your archive and test a small folder first. Visual similarities can be different photographs; carefully review before bulk moves. Quarantined files can be restored.

### Upgrading from an earlier version

Close the old application and replace the program files. Do not remove the data folder `%LOCALAPPDATA%\FotoSfoltimento` or quarantine folders. The previous database remains compatible.

## Comunità / Community

**Ti è utile FotoSfoltimento? / Find FotoSfoltimento useful?** Una stella su [GitHub](https://github.com/petrus1982/FotoSfoltimento) è un modo facoltativo per sostenere il progetto. / A star on [GitHub](https://github.com/petrus1982/FotoSfoltimento) is an optional way to support the project.

Cerchiamo utenti Windows 11 x64 che vogliano provare la versione stabile e, quando disponibili, le future beta. Condividi un riscontro sincero, anche critico, senza inviare foto personali o informazioni sensibili. / We welcome Windows 11 x64 users who want to test the stable version and future betas when available. Share honest feedback, including problems, without uploading personal photos or sensitive information.

- [Partecipa ai test / Join testing](https://github.com/petrus1982/FotoSfoltimento/issues/new?template=test-feedback.md)
- [Segnala un problema / Report a bug](https://github.com/petrus1982/FotoSfoltimento/issues/new?template=bug-report.md)
- [Proponi una funzionalità / Suggest a feature](https://github.com/petrus1982/FotoSfoltimento/issues/new?template=feature-request.md)
- [Contribuire / Contributing](CONTRIBUTING.md) · [Roadmap](ROADMAP.md) · [Regole della comunità / Community guidelines](CODE_OF_CONDUCT.md)

## Documentation / Documentazione

- [Guida 3.1.0 italiana](GUIDE_DEV_IT.txt) · [English 3.1.0 guide](GUIDE_DEV_EN.txt)
- [Kit di collaudo / QA kit](https://github.com/petrus1982/FotoSfoltimento/releases/download/v3.1.0/FotoSfoltimento_Stable_Preparation_Kit.zip)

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
