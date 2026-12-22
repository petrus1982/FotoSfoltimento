# FotoSfoltimento 3.0.0-beta.1 — desktop development

**Pietro Morena · MIT · Free and open source**

This development branch is the proposed dashboard, not a new stable release. The published desktop and Android versions remain unchanged. No paid dependency, signature, store, or service is required. The Windows build can be generated with the existing Windows build script, but it is not distributed as an official release yet.

## Italiano

- **Panoramica:** statistiche calcolate dal database locale, grafico per tipo di confronto, stima conservativa dello spazio dei soli duplicati esatti disponibili (non garantisce spazio liberato prima della rimozione dal volume).
- **Scansione:** cartella di origine, sensibilità, ricerca ritagli, rilettura, pausa/ripresa e interruzione sicura. Percentuale e tempo residuo riguardano la fase corrente, non un tempo totale inventato.
- **Risultati:** filtri preesistenti, ricerca per nome/percorso, elenco paginato (300) e griglia di miniature (24), selezione su tutte le pagine del filtro/ricerca correnti, confronto affiancato con zoom centrale e ingrandimento, esportazione CSV, quarantena individuale e massiva.
- **Quarantena:** elenco dei file registrati come spostati o in attesa, anteprima facoltativa, apertura cartella e ripristino multiplo. La cronologia mostra anche operazioni ripristinate e non riuscite.
- **Impostazioni:** temi chiaro/scuro persistenti, italiano/inglese con riavvio controllato dell'interfaccia, stesso logo e licenza.
- Il motore `motore.py` non è stato modificato: hash, database e protezioni originali rimangono inalterati. La selezione multipla non garantisce che le foto simili siano identiche. Verificare sempre le scelte e fare un backup prima di usare la beta.

Avvio dal sorgente (Python 3.12 + Tkinter già disponibile):

    python -m pip install -r requirements.txt
    python FotoSfoltimento.py

Test: `python -m unittest discover -v`; `python FotoSfoltimento.py --self-test result.json`. Con un display (Linux: xvfb-run), `python FotoSfoltimento.py --gui-test gui-result.json` usa solo un archivio temporaneo sintetico. La nuova GUI deve essere verificata manualmente prima di una release stabile. Il workflow QA usa runner standard del repository pubblico e non salva artefatti né pubblica release.

## English

The new desktop dashboard adds light/dark themes, real local archive statistics, stage-based progress, filtering/search, paginated list and thumbnail grid, comparison zoom, dedicated reversible quarantine and an archive move/restore log. Language preferences and the original local cache remain compatible. The unchanged matching engine still handles SHA-256, visual/crop comparisons, selection across pages, safe quarantine, restore and CSV export. No new runtime dependency is introduced. Test on a small backed-up archive; similarity is not proof of duplication. This is a beta, not a published stable binary.
