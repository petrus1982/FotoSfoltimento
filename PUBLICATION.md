# Pubblicazione / Publishing

## IT — Passaggi consigliati

1. Accedi al tuo account GitHub e crea un repository pubblico denominato `FotoSfoltimento`.
2. Estrai questo ZIP. Carica i **contenuti** della cartella del progetto alla radice del repository, inclusi LICENSE, README.md, assets, docs e la cartella nascosta .github. Non caricare cache, .venv, file personali né foto. Il metodo Git da terminale mantiene anche i file nascosti. Se il caricamento web non include la cartella .github, creala e aggiungi manualmente il workflow con il percorso .github/workflows/windows-release.yml.
3. Dalla scheda Actions, seleziona **Build and verify Windows x64** e **Run workflow**. Dopo il completamento, scarica l'artefatto. In alternativa esegui Compila_Windows_x64.bat su Windows 11 con Python 3.12 x64. Il file di release ZIP sarà in release/.
4. Prima di pubblicare: collauda manualmente l'EXE su Windows 11, verifica entrambe le lingue, controlla il contenuto della cartella third_party_licenses e gli avvisi di ogni DLL. L'eseguibile non è firmato digitalmente: Windows potrebbe presentare un avviso SmartScreen. Non chiedere agli utenti di disattivare protezioni. Se necessario, firma il binario con un certificato di firma codice; ricrea gli hash dopo la firma.
5. Crea una release GitHub v2.0.0, allegando lo ZIP Windows x64 verificato e le note di rilascio. Il file SHA256SUMS.txt nella release consente agli utenti di verificare l'EXE (PowerShell: `Get-FileHash .\FotoSfoltimento.exe -Algorithm SHA256`).
6. In Settings > Pages, scegli la pubblicazione dalla branch principale, cartella /docs. La pagina è bilingue e non contiene URL inventati; nella versione pubblicata va collegato il repository/release effettivo. Il sito HTML incluso ricava automaticamente il collegamento alle release dal classico indirizzo GitHub Pages del progetto. Verifica che il link punti al repository reale, o modificalo nel file docs/index.html.
7. Facoltativamente carica lo ZIP della release verificata su Google Drive, con accesso "Chiunque abbia il link" come visualizzatore; inserisci tale link su una pagina Google Sites o sul sito ufficiale. La presenza nei risultati Google richiede indicizzazione e non è garantita.
8. Mantieni sempre disponibili i sorgenti MIT e l'avviso sulle dipendenze. Non distribuire dati personali.

## EN — Suggested steps

1. Create a public GitHub repository named `FotoSfoltimento`.
2. Upload the **contents** of this project directory, including LICENSE, README.md, assets, docs and hidden .github workflow folder. Use Git to preserve hidden files or create the workflow path manually. Never upload personal photos, cache, quarantine, or virtual environments.
3. In Actions, run **Build and verify Windows x64** manually, then download the resulting artifact. You can also build locally on Windows 11 with Python 3.12 x64 and Compila_Windows_x64.bat.
4. Manually test the executable on Windows 11 in both languages and review bundled dependency notices before distribution. The binary is unsigned unless you sign it separately. Do not instruct users to disable system protections. Regenerate checksums after signing.
5. Create a GitHub release v2.0.0 and attach the verified Windows x64 ZIP. Verify executable SHA-256 with PowerShell `Get-FileHash .\FotoSfoltimento.exe -Algorithm SHA256`.
6. Enable Pages from the main branch and /docs. Verify the page's repository link or replace it with the actual public repository or release URL. Optionally upload the verified release ZIP to Google Drive and share it with viewer permission for anyone with the link. Google indexing is not guaranteed.

## Help / Riferimenti
- https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository
- https://docs.github.com/en/actions
- https://docs.github.com/en/pages
- https://support.google.com/drive/answer/7166529
- https://pyinstaller.org/en/stable/
- https://opensource.org/license/mit
