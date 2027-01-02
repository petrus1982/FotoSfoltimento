# FotoSfoltimento — Informativa sulla privacy / Privacy policy

**Ultimo aggiornamento / Last updated: 2 gennaio 2027 / 2 January 2027**

Questa informativa riguarda FotoSfoltimento per Windows, versioni 3.0.0 e 3.1.0, distribuito gratuitamente da Pietro Morena. / This policy applies to FotoSfoltimento for Windows, versions 3.0.0 and 3.1.0, distributed free of charge by Pietro Morena.

## Italiano

### 1. Dati trattati e finalità

FotoSfoltimento è un'applicazione desktop che analizza esclusivamente gli archivi fotografici selezionati dall'utente per individuare duplicati e somiglianze, confrontare risultati e consentire lo spostamento reversibile in quarantena.

- **Fotografie e percorsi:** il programma legge i file nelle cartelle scelte, i relativi nomi e percorsi, le dimensioni, le date di modifica, il formato e le dimensioni in pixel. Legge l'orientamento EXIF quando necessario per l'analisi e genera anteprime locali. Le fotografie originali non vengono modificate durante la scansione.
- **Dati di scansione:** calcola impronte SHA-256, caratteristiche visive (hash percettivi, colore, contrasto e, nella 3.1.0, indicatori di qualità), associazioni tra immagini, risultati, avanzamento ed eventuali errori di accesso. Queste informazioni possono identificare file o rivelare dati personali contenuti nei percorsi.
- **Preferenze e diagnostica:** conserva localmente la lingua, il tema, le cartelle selezionate e altre impostazioni dell'interfaccia. Eventuali messaggi diagnostici e di errore possono includere percorsi.
- **Quarantena:** solo a seguito di selezione e conferma dell'utente, il programma sposta i file in una cartella di quarantena nell'archivio. Registra il percorso originale e la destinazione, l'impronta SHA-256, la data, il motivo e lo stato dell'operazione. Un file JSON di ripristino conserva informazioni utili al recupero. Il programma non cancella definitivamente le fotografie.
- **Report:** su richiesta dell'utente, l'applicazione esporta i risultati in CSV (e, nella 3.1.0, anche in PDF). I report possono contenere percorsi e informazioni sui file. L'utente sceglie dove salvarli.

### 2. Conservazione e trasmissione

Le fotografie, le anteprime, i dati di scansione, il database SQLite, i registri di quarantena, le preferenze e i report sono elaborati e conservati sul dispositivo o negli archivi selezionati dall'utente. Il database e le preferenze si trovano normalmente in `%LOCALAPPDATA%\FotoSfoltimento`; le fotografie in quarantena rimangono nella cartella `FotoSfoltimento_Quarantena` dell'archivio. La cache serve anche a riutilizzare i risultati di scansioni precedenti.

FotoSfoltimento non invia automaticamente fotografie, percorsi, hash, database, report, dati diagnostici o dati di quarantena al produttore o a servizi esterni; non implementa telemetria, pubblicità o account utente. Non è necessaria una connessione a Internet per le funzioni di analisi e quarantena.

**Controllo aggiornamenti (3.1.0):** solo dopo che l'utente avvia e conferma il controllo, il programma esegue una richiesta HTTPS all'API pubblica di GitHub per conoscere l'ultima release stabile. La richiesta include identificazione dell'applicazione (User-Agent) e i normali metadati della connessione, quali l'indirizzo IP, trattati dal servizio GitHub. Non trasmette foto, percorsi, hash, report o database e non scarica o installa automaticamente aggiornamenti. L'utente può evitare il controllo. Informazioni sul trattamento di GitHub: [GitHub Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).

Il download del software, l'uso dei siti di distribuzione o l'invio volontario di segnalazioni sono interazioni separate, soggette alle informative dei relativi servizi. Eventuali cartelle sincronizzate con servizi cloud possono essere gestite da software indipendente da FotoSfoltimento.

### 3. Durata, cancellazione e sicurezza

Non è previsto un termine di cancellazione automatica della cache o delle quarantene. Le informazioni locali rimangono finché l'utente le conserva; possono permanere dopo aggiornamento o disinstallazione. Sono accessibili secondo i permessi del sistema operativo e non è garantita una cifratura aggiuntiva del database da parte dell'applicazione. Si raccomanda di proteggere il dispositivo, limitare l'accesso e conservare copie di sicurezza.

Per eliminare le informazioni locali:

1. Chiudere l'applicazione dopo avere ripristinato dalla quarantena ogni fotografia che si desidera conservare. Eseguire un backup dei file e del registro di ripristino prima di procedere.
2. Eliminare manualmente la cartella dei dati locali `%LOCALAPPDATA%\FotoSfoltimento` per rimuovere cache, preferenze e registri presenti al suo interno. La successiva scansione ricostruirà la cache.
3. Eliminare, se non più necessari, i report esportati e i residui delle quarantene manualmente. Cancellare una quarantena che contiene ancora foto può comportare la perdita definitiva dei file; non farlo senza avere verificato e ripristinato le fotografie desiderate.

L'utente controlla le cartelle esaminate e può interrompere le scansioni, ripristinare file compatibilmente con le condizioni di ripristino, esportare o eliminare i propri dati locali. Prima di condividere report o log, verificare ed eventualmente rimuovere i dati personali.

### 4. Contatti e richieste

Autore e manutentore: Pietro Morena. Per domande sulla privacy o segnalazioni, utilizzare il [supporto ufficiale del progetto](https://github.com/petrus1982/FotoSfoltimento/issues) oppure i recapiti pubblicati sul [profilo GitHub del manutentore](https://github.com/petrus1982). Il tracker è pubblico: non inviare fotografie, percorsi personali, database, log non anonimizzati o altri dati riservati. Per richieste riguardanti dati personali comunicati volontariamente al manutentore, chiedere prima un canale riservato. L'utente può esercitare i diritti applicabili secondo la normativa sulla protezione dei dati e rivolgersi all'autorità competente.

## English

### 1. Data processed and purposes

FotoSfoltimento is a desktop application that analyses user-selected photo archives to identify duplicates and visual similarities, compare results and optionally move selected files into reversible quarantine.

- **Photos and paths:** it reads files in selected folders, names, paths, sizes, modification times, formats and pixel dimensions. It reads EXIF orientation when needed and creates local previews. Scanning does not modify original photos.
- **Scan data:** it calculates SHA-256 digests, visual features (perceptual hashes, colour, contrast and, in 3.1.0, quality indicators), relationships between images, results, progress and access errors. This information may identify files or reveal personal information in paths.
- **Preferences and diagnostics:** language, theme, selected folders and other interface settings are saved locally. Diagnostic and error messages may include file paths.
- **Quarantine:** only after user selection and confirmation, files are moved into a quarantine folder in the archive. The application records the original and destination paths, SHA-256 digest, date, reason and status. A JSON recovery record retains information needed for restoration. The app does not permanently delete photos.
- **Reports:** on request, the application exports results as CSV (and, in 3.1.0, PDF). Reports may contain paths and file information. Users choose their destination.

### 2. Storage and transmission

Photos, previews, scan data, the SQLite database, quarantine records, preferences and reports are processed and stored on the device or in user-selected archives. The database and preferences are normally stored in `%LOCALAPPDATA%\FotoSfoltimento`; quarantined photos remain in the archive's `FotoSfoltimento_Quarantena` folder. Caching allows reuse of earlier scan results.

FotoSfoltimento does not automatically transmit photos, paths, hashes, databases, reports, diagnostic information or quarantine data to the developer or external services; it does not implement telemetry, advertising or user accounts. Internet access is not required for scanning and quarantine.

**Update check (3.1.0):** only when the user initiates and confirms a check, the app sends an HTTPS request to GitHub's public API to identify the latest stable release. The request includes an application-identifying User-Agent and normal connection metadata, such as the IP address, processed by GitHub. No photos, paths, hashes, reports or databases are transmitted, and updates are not automatically downloaded or installed. Users can choose not to check. See the [GitHub Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).

Downloading software, using distribution websites, or voluntarily submitting feedback are separate interactions subject to those services' privacy policies. Cloud-synchronised folders may be managed by software independent of FotoSfoltimento.

### 3. Retention, deletion and security

There is no automatic expiration of scan caches or quarantines. Local data remains as long as users retain it and may survive upgrades or uninstallation. Local data is subject to operating-system permissions; additional application-level database encryption is not guaranteed. Users should secure their devices, restrict access and keep backups.

To remove local data:

1. Restore any photos you want to keep from quarantine and close the application. Back up your files and recovery records first.
2. Manually delete the local data folder `%LOCALAPPDATA%\FotoSfoltimento` to remove caches, preferences and records it contains. The next scan will rebuild its cache.
3. Manually remove unwanted exported reports and remaining quarantine files only when no longer needed. Deleting a quarantine containing photos can permanently destroy them; verify and restore any photos you wish to preserve first.

Users control which folders are scanned and may stop scanning, restore files subject to restoration conditions, export or delete their local data. Review and remove personal information before sharing reports or logs.

### 4. Contact and requests

Developer and maintainer: Pietro Morena. For privacy questions or reports, use the [official project support](https://github.com/petrus1982/FotoSfoltimento/issues) or contact details published on the [maintainer's GitHub profile](https://github.com/petrus1982). The issue tracker is public: do not submit photos, personal paths, databases, unredacted logs or other confidential data. For requests concerning personal data voluntarily supplied to the maintainer, first request a private channel. Users may exercise applicable data protection rights and contact their competent supervisory authority.

---

[Project source code / Codice sorgente](https://github.com/petrus1982/FotoSfoltimento) · [Technical documentation / Documentazione tecnica](TECHNICAL.md) · [Official website / Sito ufficiale](https://petrus1982.github.io/FotoSfoltimento/)
