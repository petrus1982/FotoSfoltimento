# FotoSfoltimento 2.1.0 – Linux / macOS

**Pietro Morena – MIT – Italiano / English**

## Italiano

La versione 2.1 aggiunge la compatibilità nativa. Il motore locale, la selezione
massiva, il confronto e la quarantena reversibile restano gli stessi.
Questa guida riguarda i pacchetti anteprima 2.1 già pubblicati. La release Windows stabile attuale è 3.0.0.

**Collaudo automatico del 21 dicembre 2026:** i pacchetti pubblicati Linux x64 (Ubuntu 22.04), macOS 15 Intel x64 e Apple Silicon arm64 hanno superato la verifica SHA-256, il controllo dell'architettura, il self-test funzionale, l'avvio grafico IT/EN e 19 test di regressione ciascuno (57/57). [Rapporto GitHub Actions](https://github.com/petrus1982/FotoSfoltimento/actions/runs/50855518198). Il collaudo manuale approfondito sulle tre piattaforme rimane da completare. Gatekeeper ha respinto entrambe le build Mac nella verifica di distribuzione: firma Developer ID e notarizzazione Apple sono ancora in attesa.

- **Linux x86_64:** estrarre il pacchetto `tar.gz` mantenendo intatta la cartella
  `FotoSfoltimento`; eseguire `./FotoSfoltimento/FotoSfoltimento` dalla cartella
  estratta. Build di riferimento Ubuntu 22.04; è richiesto un ambiente desktop
  grafico e potrebbero essere necessarie librerie di sistema. Non garantisce
  qualsiasi distribuzione Linux.
- **macOS:** scegliere arm64 (Apple Silicon M1 e successivi) oppure x64 (Intel).
  Estrarre lo ZIP e aprire `FotoSfoltimento.app`. La build è realizzata sul
  runner macOS 15; le versioni precedenti non sono garantite.
  Non è firmata con Developer ID né notarizzata da Apple: macOS può impedirne
  l'avvio. Non disattivare Gatekeeper; attendere una build notarizzata se
  macOS la blocca oppure utilizzare il sorgente in un ambiente Python locale.
- **Da sorgente:** Python 3.12 con Tcl/Tk, creare un ambiente virtuale e installare
  Pillow. Su Debian/Ubuntu può servire il pacchetto `python3-tk`.
  `python3 -m venv .venv`; `.venv/bin/python -m pip install -r requirements.txt`;
  `.venv/bin/python FotoSfoltimento.py`.
- **Compilazione nativa:** `.venv/bin/python -m pip install -r requirements-build.txt`;
  `.venv/bin/python build_unix.py`. I test e il checksum sono inclusi.
- Preferenze/cache: macOS `~/Library/Application Support/FotoSfoltimento`;
  Linux `${XDG_DATA_HOME:-~/.local/share}/FotoSfoltimento`.
  Il percorso Windows esistente non cambia.

Verificare il checksum SHA-256 prima di avviare: `sha256sum -c nomefile.sha256`
su Linux; `shasum -a 256 -c nomefile.sha256` su macOS. Prima di operare su archivi
reali fare un backup e testare scansione, selezione, quarantena e ripristino
su una copia di poche immagini. Non trasportare il database tra sistemi:
i percorsi assoluti sono diversi.

## English

Version 2.1 adds native support while preserving the original local scan,
bulk selection, preview and reversible quarantine. This guide refers to the published 2.1 preview packages. The current stable Windows release is 3.0.0.
**Automated QA, 21 December 2026:** the published Linux x64 (Ubuntu 22.04), macOS 15 Intel x64 and Apple Silicon arm64 packages passed SHA-256 and architecture checks, functional self-test, IT/EN GUI startup and 19 regression tests each (57/57). [GitHub Actions report](https://github.com/petrus1982/FotoSfoltimento/actions/runs/50855518198). In-depth manual validation remains pending. Gatekeeper rejected both Mac builds in its distribution assessment: Developer ID signing and Apple notarization remain pending.

- **Linux x86_64:** extract the tar.gz keeping the entire app directory together
  and run `./FotoSfoltimento/FotoSfoltimento` from the extracted directory.
  Built on Ubuntu 22.04; requires a graphical desktop and compatible system
  libraries. Other distributions are not guaranteed.
- **macOS:** choose arm64 for Apple Silicon or x64 for Intel. Extract the ZIP and
  open the .app. Built on macOS 15; older releases are not guaranteed.
  No Apple Developer ID signing or notarization is provided; Gatekeeper may
  block the application. Do not disable system security. If blocked, wait for
  a notarized build or run from source with a local Python environment.
- **Source:** Python 3.12 with Tcl/Tk; on Debian/Ubuntu install python3-tk if needed.
  Run `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`,
  then `.venv/bin/python FotoSfoltimento.py`.
- **Native build:** install requirements-build.txt in the venv and run
  `.venv/bin/python build_unix.py`; test reports and SHA-256 checksum are included.
- Preferences/cache: macOS ~/Library/Application Support/FotoSfoltimento;
  Linux XDG_DATA_HOME or ~/.local/share/FotoSfoltimento. Existing Windows storage
  remains unchanged.

Verify archives with sha256sum -c or shasum -a 256 -c, back up your archive,
and test a small copy of your photos before bulk moves. Do not migrate caches
between operating systems because they store absolute paths.
