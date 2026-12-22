# FotoSfoltimento 3.0.0 — desktop dashboard

**Pietro Morena · MIT · Free and open source**

Official Windows 11 x64 release. The author successfully tested the beta on Windows 11. No paid dependency or service is required; the executable is still unsigned. Linux/macOS 2.1 previews and Android 1.0 remain available separately.

## Italiano

- **Panoramica:** statistiche calcolate dal database locale, grafico per tipo di confronto, stima conservativa dello spazio dei soli duplicati esatti disponibili (non garantisce spazio liberato prima della rimozione dal volume).
- **Scansione:** cartella di origine, sensibilità, ricerca ritagli, rilettura, pausa/ripresa e interruzione sicura. Percentuale e tempo residuo riguardano la fase corrente, non un tempo totale inventato.
- **Risultati:** filtri preesistenti, ricerca per nome/percorso, elenco paginato (300) e griglia di miniature (24), selezione su tutte le pagine del filtro/ricerca correnti, confronto affiancato con zoom centrale e ingrandimento, esportazione CSV, quarantena individuale e massiva.
- **Quarantena:** elenco dei file registrati come spostati o in attesa, anteprima facoltativa, apertura cartella e ripristino multiplo. La cronologia mostra anche operazioni ripristinate e non riuscite.
- **Impostazioni:** temi chiaro/scuro persistenti, italiano/inglese con riavvio controllato dell'interfaccia, stesso logo e licenza.
- Il motore `motore.py` non è stato modificato: hash, database e protezioni originali rimangono inalterati. La selezione multipla non garantisce che le foto simili siano identiche. Verificare sempre le scelte e fare un backup prima di usare il programma.

Avvio dal sorgente (Python 3.12 + Tkinter già disponibile):

    python -m pip install -r requirements.txt
    python FotoSfoltimento.py

Test: `python -m unittest discover -v`; `python FotoSfoltimento.py --self-test result.json`. Con un display (Linux: xvfb-run), `python FotoSfoltimento.py --gui-test gui-result.json` usa solo un archivio temporaneo sintetico. La beta è stata collaudata personalmente dall’autore su Windows 11 con esito positivo il 22 dicembre 2026. La build stabile ripete i test automatici, incluso il test grafico IT/EN. Il manuale PDF delle versioni precedenti descrive il motore e le operazioni; per la nuova interfaccia fare riferimento a questa guida.

## English

The new desktop dashboard adds light/dark themes, real local archive statistics, stage-based progress, filtering/search, paginated list and thumbnail grid, comparison zoom, dedicated reversible quarantine and an archive move/restore log. Language preferences and the original local cache remain compatible. The unchanged matching engine still handles SHA-256, visual/crop comparisons, selection across pages, safe quarantine, restore and CSV export. No new runtime dependency is introduced. Test on a small backed-up archive; similarity is not proof of duplication. The stable Windows build repeats automated functional and graphical testing. The earlier PDF manual describes the older interface; use this guide for the new dashboard.
