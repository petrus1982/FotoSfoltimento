"""Italian/English localization. Copyright (c) 2026 Pietro Morena; MIT."""
import re
import locale

LANG = "it"
def system_language():
    try: return "it" if (locale.getlocale()[0] or "").lower().startswith("it") else "en"
    except Exception: return "en"

def set_language(lang):
    global LANG
    LANG = lang if lang in ("it","en") else "en"

EN = {
    "FotoSfoltimento 2.1 • Archivio fotografico":"FotoSfoltimento 2.1 • Photo archive",
    "Archivio fotografico  •  Analisi locale e quarantena reversibile":"Photo archive  •  Local scanning and reversible quarantine",
    "Nessuna cartella selezionata":"No folder selected",
    "Seleziona la cartella contenente le fotografie.":"Select the folder containing your photos.",
    "Nessuna scansione":"No scan yet", "In attesa":"Ready",
    "Tutti i confronti":"All comparisons", "Duplicati esatti":"Exact duplicates",
    "Somiglianze visive":"Visual similarities", "Possibili ritagli":"Possible crops",
    "Non leggibili / note":"Unreadable / notes", "Quarantena":"Quarantine",
    "Prudente (3)":"Strict (3)", "Equilibrata (5)":"Balanced (5)", "Ampia (7)":"Broad (7)",
    "Seleziona un confronto per esaminare le due foto.":"Select a comparison to review both photos.",
    "0 selezionati":"0 selected", "Scegli cartella…":"Choose folder…",
    "Avvia / riprendi scansione":"Start / resume scan", "Sensibilità visiva:":"Visual sensitivity:",
    "Cerca ritagli centrali":"Find centered crops", "Rileggi tutti i file":"Re-read all files",
    "Pausa":"Pause", "Interrompi":"Stop", "Riprendi":"Resume",
    "Risultati":"Results", "Mostra anche coppie non più presenti":"Include missing/moved pairs",
    "Esporta CSV…":"Export CSV…", "Tipo":"Type", "Foto consigliata / originale":"Suggested / original photo",
    "Altra foto / destinazione":"Other photo / destination", "Dettagli":"Details", "‹ Precedente":"‹ Previous",
    "Successiva ›":"Next ›", "Sposta tutti gli identici…":"Move all exact duplicates…",
    "Seleziona tutti (tutte le pagine)":"Select all (all pages)", "Deseleziona tutti":"Deselect all",
    "Sposta selezionati in quarantena…":"Quarantine selected…", "FOTO CONSIGLIATA":"SUGGESTED PHOTO",
    "ALTRA FOTO":"OTHER PHOTO", "Nessuna anteprima":"No preview",
    "Sposta foto sinistra…":"Move left photo…", "Sposta foto destra…":"Move right photo…",
    "Ripristina dalla quarantena…":"Restore from quarantine…", "Apri quarantena":"Open quarantine",
    "Seleziona l’archivio fotografico":"Select your photo archive", "Operazione in corso…":"Working…",
    "Scansione ripresa.":"Scan resumed.", "Pausa richiesta: riprenderà dal punto raggiunto.":"Pause requested: the scan will resume from its current point.",
    "Interruzione sicura in corso…":"Stopping safely…", "Operazione completata":"Operation completed",
    "Accesso parziale":"Partial access", "Scansione interrotta":"Scan stopped",
    "Risultati parziali. Avvia / riprendi per riutilizzare i file già analizzati.":"Partial results. Start / resume to reuse previously scanned files.",
    "Operazione non completata":"Operation not completed", "Errore":"Error",
    "  •  Risultati parziali":"  •  Partial results", "Identico (SHA-256)":"Identical (SHA-256)",
    "Somiglianza visiva":"Visual similarity", "Possibile ritaglio":"Possible crop", "Non leggibile":"Unreadable",
    "  •  Verifica sempre prima di spostare.":"  •  Always review before moving.",
    "Anteprima non disponibile":"Preview unavailable", "File non presente":"File missing",
    "\n\nAttenzione: immagini simili possono essere fotografie diverse.":"\n\nWarning: similar images may be different photographs.",
    "Conferma spostamento":"Confirm move", "Scansione incompleta":"Incomplete scan",
    "Completa la scansione prima dello spostamento massivo.":"Complete the scan before bulk moving.",
    "Nessun file da spostare":"No files to move",
    "Nessun candidato disponibile. Le voci di sola nota e le foto necessarie come riferimento sono escluse.":"No eligible candidates. Notes and photos required as references are excluded.",
    "\n\nATTENZIONE: le somiglianze e i ritagli possono includere fotografie diverse. La selezione massiva non equivale a una verifica manuale.":"\n\nWARNING: similar images and crops may include different photographs. Bulk selection is not manual verification.",
    "\n\nI file non leggibili possono avere un formato non supportato e potrebbero non essere danneggiati.":"\n\nUnreadable files may use an unsupported format and may not be damaged.",
    "Conferma spostamento in quarantena":"Confirm quarantine move",
    "Spostamento in quarantena":"Moving to quarantine", "Ripristino":"Restore",
    "Seleziona Quarantena nei filtri, quindi seleziona un file.":"Choose Quarantine in the filters, then select a file.",
    "Non è ancora presente una cartella di quarantena.":"No quarantine folder exists yet.",
    "Esporta report":"Export report", "Report esportato":"Report exported", "Attendere":"Please wait",
    "Attendi il completamento dello spostamento o ripristino.":"Wait for moving or restoring to finish.",
    "Esci":"Exit", "Interrompere la scansione? I dati analizzati saranno conservati.":"Stop the scan? Scanned data will be saved.",
    "Ricerca immagini":"Finding images", "Analisi file":"Scanning files", "Confronto visivo":"Visual comparison",
    "Confronto completato":"Comparison complete", "SHA-256 identico":"Identical SHA-256",
    "File modificato durante la scansione; riprovare":"File changed during scan; retry",
    "Percorso fuori dalla cartella selezionata":"Path outside the selected folder",
    "Collegamento non consentito":"Link not allowed", "File già in quarantena":"File already quarantined",
    "File non analizzato correttamente":"File was not scanned successfully",
    "Il file è cambiato: rifare la scansione":"File changed: scan again",
    "Copia da conservare non valida":"Invalid reference copy",
    "La foto da conservare è assente o modificata: rifare la scansione":"Reference photo missing or changed: scan again",
    "La copia da conservare non è più identica":"Reference copy is no longer identical",
    "Spostamento non ripristinabile":"Move cannot be restored",
    "Il percorso originale è occupato: nessun file sovrascritto":"Original path is occupied: no file overwritten",
    "File in quarantena assente o modificato":"Quarantined file missing or changed",
    "Stato":"Status","Entrambe presenti":"Both present","Almeno una assente":"At least one missing",
    "Nota":"Note","Cartella non accessibile":"Inaccessible folder",
    "moved":"Moved","pending":"Pending","failed":"Failed","restored":"Restored",
    "exact":"Exact duplicate","visual":"Visual similarity","crop":"Possible crop","error":"Unreadable",
}
# Dashboard 3.0 presentation
EN.update({'FotoSfoltimento 3.0 • Archivio fotografico': 'FotoSfoltimento 3.0 • Photo archive', 'Panoramica': 'Overview', 'Scansione': 'Scan', 'Cronologia': 'History', 'Impostazioni': 'Settings', 'ARCHIVIO': 'ARCHIVE', 'STRUMENTI': 'TOOLS', 'Elaborazione locale': 'Local processing', 'Chiaro': 'Light', 'Scuro': 'Dark', 'Organizza il tuo archivio fotografico in modo sicuro.': 'Organize your photo archive safely.', 'Nuova scansione': 'New scan', 'Foto analizzate': 'Photos scanned', 'File nell’archivio di scansione': 'Files in scan cache', 'Coppie rilevate': 'Matches found', 'Confronti registrati': 'Recorded comparisons', 'Spazio recuperabile': 'Recoverable space', 'Stima dei soli duplicati esatti': 'Exact duplicates only (estimate)', 'In quarantena': 'In quarantine', 'File registrati come spostati': 'Files recorded as moved', 'Archivio selezionato': 'Selected archive', 'Apri risultati': 'Open results', 'Tipologia dei risultati': 'Result types', 'Gestisci quarantena': 'Manage quarantine', 'Nessuna eliminazione definitiva. Gli spostamenti richiedono conferma.': 'No permanent deletion. Moves require confirmation.', 'Controlla l’avanzamento e personalizza la ricerca dei doppioni.': 'Monitor progress and customize duplicate detection.', 'Analisi delle fotografie': 'Photo analysis', 'Tempo residuo della fase': 'Estimated phase time left', 'Tempo trascorso:': 'Elapsed time:', 'Fasi della scansione': 'Scan phases', 'Cartella di origine': 'Source folder', 'Opzioni di scansione': 'Scan options', 'Analisi in sola lettura. Le fotografie originali non vengono modificate durante la scansione.': 'Read-only analysis. Original photos are not modified during scanning.', 'Risultati e confronto': 'Results and comparison', 'Verifica sempre le fotografie prima di spostarle.': 'Always review photos before moving them.', 'Cerca file:': 'Find files:', 'Griglia': 'Grid', 'Mostra anteprima': 'Show preview', 'Spostato il': 'Moved on', 'Dimensione': 'Size', 'Confronto fotografico': 'Photo comparison', 'Adatta': 'Fit', 'Doppio clic sulla foto per ingrandire.': 'Double-click a photo to enlarge.', 'Personalizza FotoSfoltimento senza modificare il tuo archivio.': 'Customize FotoSfoltimento without changing your archive.', 'Aspetto': 'Appearance', 'Informazioni': 'About', 'Open source · Licenza MIT': 'Open source · MIT license', 'Nessuna connessione di rete necessaria.': 'No network connection required.', 'Registro degli spostamenti e ripristini dell’archivio.': 'Archive move and restore log.', 'Controlla e ripristina le fotografie spostate dall’archivio.': 'Review and restore photos moved from the archive.', 'Posizione originale': 'Original location', 'Destinazione': 'Destination', 'Anteprima fotografica': 'Photo preview', 'Completata': 'Complete', 'In corso': 'In progress', 'Scansione completata': 'Scan completed', 'Risultati parziali': 'Partial results', 'Registrati in quarantena': 'Recorded in quarantine', 'Operazioni registrate': 'Recorded operations', 'Nessun file in quarantena': 'No quarantined files', 'Nessuna operazione registrata': 'No recorded operations'})
EN.update({"File in quarantena":"Quarantined files","Dimensione totale":"Total size","Stato dei file":"File status","Ripristinabili":"Restorable","Quarantena reversibile. I file possono essere ripristinati nella posizione originale.":"Reversible quarantine. Files can be restored to their original locations."})
EN.update({"Sistema":"System"})
EN.update({'FotoSfoltimento 3.1 • Archivio fotografico': 'FotoSfoltimento 3.1 • Photo archive', 'Possibile sfocatura': 'Possible blur', 'Possibile sottoesposizione': 'Possible underexposure', 'Possibile sovraesposizione': 'Possible overexposure', 'Qualità fotografica': 'Photo quality', 'Le cartelle non devono essere annidate.': 'Archive folders must not be nested.', 'Aggiungi archivio…': 'Add archive…', 'Scansiona tutti gli archivi': 'Scan all archives', 'Esporta report…': 'Export report…', 'Gruppi di foto…': 'Photo groups…', 'Gruppi di foto': 'Photo groups', 'Gruppo': 'Group', 'Gruppo / percorso': 'Group / path', 'Foto': 'Photos', 'Gruppi collegati da confronti: non tutte le foto sono necessariamente identiche.': 'Groups connected by matches: not every photo is necessarily identical.', 'Visualizzazione limitata ai primi 250 gruppi. Nessuno spostamento da questa schermata.': 'Showing the first 250 groups. No file moves from this screen.', 'Altri file non mostrati.': 'Additional files not shown.', 'Ricerca: ext:jpg, type:visual o più parole': 'Search: ext:jpg, type:visual or multiple words', 'Confronto scorrevole…': 'Wipe comparison…', 'Confronto scorrevole': 'Wipe comparison', 'Sinistra: foto consigliata · Destra: altra foto': 'Left: recommended photo · Right: other photo', 'Separatore': 'Divider', 'Zoom': 'Zoom', 'Le segnalazioni di qualità sono indicative. Nessuna eliminazione automatica.': 'Quality flags are advisory. No automatic deletion.', 'Report': 'Report', 'Confronti': 'Matches', 'Formato non supportato.': 'Unsupported format.', 'Guida (F1)': 'Help (F1)', 'Diagnostica…': 'Diagnostics…', 'Verifica aggiornamenti…': 'Check updates…', 'Contattare GitHub per verificare l’ultima release stabile? Nessun file verrà scaricato o installato.': 'Contact GitHub to check the latest stable release? No file will be downloaded or installed.', 'Nuova versione stabile disponibile.': 'A newer stable version is available.', 'Nessuna versione stabile più recente.': 'No newer stable version.', 'Scegli una cartella, quindi avvia la scansione.': 'Choose a folder, then start the scan.', 'Puoi aggiungere più archivi: scansione in sequenza, confronti separati per archivio.': 'You can add multiple archives: sequential scans, comparisons kept separate per archive.', 'I duplicati esatti sono verificati con SHA-256. Le similitudini, i ritagli e la qualità sono suggerimenti da controllare.': 'Exact duplicates are verified with SHA-256. Similarities, crops and quality are suggestions to review.', 'Il confronto scorrevole e lo zoom permettono di esaminare le due foto.': 'Wipe comparison and zoom let you inspect both photographs.', 'La quarantena richiede conferma ed è reversibile. Nessuna eliminazione definitiva.': 'Quarantine requires confirmation and is reversible. No permanent deletion.', 'I report PDF e CSV restano sul PC. La verifica degli aggiornamenti è facoltativa e non installa nulla.': 'PDF and CSV reports stay on the PC. Update checks are optional and install nothing.', 'Scorciatoie: Ctrl+O (cartella), Ctrl+A (risultati), F5 (aggiorna), F1 (guida).': 'Shortcuts: Ctrl+O (folder), Ctrl+A (results), F5 (refresh), F1 (help).', 'Controlli sintetici locali riusciti. Nessun file personale analizzato.': 'Local synthetic checks succeeded. No personal file analyzed.'})
# Templates cover generated text, including previously cached Italian descriptions.
PATTERNS = [
    (r"(\d+) fotogrammi: confrontato solo il primo",r"\1 frames: only the first was compared"),
    (r"(\d+) copie identiche trovate",r"\1 exact copies found"),
    (r"(\d+) da archivio · (\d+) non leggibili",r"\1 cached · \2 unreadable"),
    (r"Analizzate (\d+) immagini; (\d+) già in archivio; (\d+) non leggibili\. (\d+) errori di accesso\.",r"Scanned \1 images; \2 cached; \3 unreadable. \4 access errors."),
    (r"(\d+) cartelle non accessibili\. Consulta il report CSV\.",r"\1 inaccessible folders. See the CSV report."),
    (r"([\d.,]+) file  •  ([\d.,]+) identici  •  ([\d.,]+) visivi  •  ([\d.,]+) ritagli  •  ([\d.,]+) non leggibili  •  ([\d.,]+) in quarantena",r"\1 files  •  \2 exact  •  \3 visual  •  \4 crops  •  \5 unreadable  •  \6 quarantined"),
    (r"([\d]+–[\d]+) di (\d+)",r"\1 of \2"),
    (r"([\d.,]+) selezionati",r"\1 selected"),
    (r"Spostare in quarantena questo file\?\n\n(.*?)\n\nNessuna cancellazione definitiva\.",r"Move this file to quarantine?\n\n\1\n\nNo permanent deletion."),
    (r"Risultati selezionati: (\d+)\nFile distinti da spostare: (\d+)\n\nDuplicati esatti: (\d+)\nSomiglianze visive: (\d+)\nPossibili ritagli: (\d+)\nFile non leggibili: (\d+)\n\nRisultati esclusi o già rappresentati da un altro confronto: (\d+)\.\nPer ogni coppia spostata resta una foto di riferimento\. Gli hash saranno ricontrollati\. Nessuna cancellazione definitiva\.",r"Selected results: \1\nDistinct files to move: \2\n\nExact duplicates: \3\nVisual similarities: \4\nPossible crops: \5\nUnreadable files: \6\n\nExcluded or already represented results: \7.\nA reference photo remains for each moved pair. Hashes will be rechecked. No permanent deletion."),
    (r"(\d+) spostati",r"\1 moved"),
    (r"(\d+) file spostati in quarantena\. (\d+) non spostati\.",r"\1 files moved to quarantine. \2 not moved."),
    (r"\nDettagli: (.*)",r"\nDetails: \1"),
    (r"Ripristinare (\d+) file selezionati nel percorso originale\?",r"Restore \1 selected files to their original paths?"),
    (r"(\d+) ripristinati; (\d+) non ripristinati\.",r"\1 restored; \2 not restored."),
    (r"dHash (\d+)/64; aHash (\d+)/64; colore ([\d.]+)",r"dHash \1/64; aHash \2/64; color \3"),
    (r"Ritaglio centrale (\d+)%; dHash (\d+)/64; confronto da verificare",r"Centered crop \1%; dHash \2/64; review required"),
]

EN.update({'Trascina cartelle o fotografie qui': 'Drop folders or photos here', 'Scegli cartella (Ctrl+O)': 'Choose folder (Ctrl+O)', 'Attendi il completamento dell’operazione prima di trascinare file.': 'Wait for the current operation to finish before dropping files.', 'Trascina cartelle o fotografie esistenti.': 'Drop existing folders or photos.', 'Aggiungere le cartelle che contengono le fotografie trascinate? Nessuna scansione verrà avviata automaticamente.': 'Add the folders containing the dropped photos? No scan will start automatically.', 'Archivi aggiunti. Avvia la scansione quando desideri.': 'Archives added. Start scanning when ready.', 'Scala salvata. Riavvia il programma per applicarla.': 'Scale saved. Restart the application to apply it.', 'Scala interfaccia (al riavvio)': 'Interface scale (next startup)'})

EN.update({'Scala adattata allo spazio disponibile sullo schermo.': 'Scale adjusted to fit the available screen space.', 'Su Windows trascina cartelle o foto nella finestra. Per le foto viene chiesta conferma della cartella; la scansione non parte automaticamente.': 'On Windows, drop folders or photos into the window. Photo parent folders require confirmation; scanning does not start automatically.', 'Scala interfaccia: dal 100% al 200%, adattata alla dimensione dello schermo al riavvio.': 'Interface scale: 100% to 200%, adjusted to screen size on restart.', 'Scorciatoie: Ctrl+O (cartella), Ctrl+Maiusc+O (aggiungi archivio), Ctrl+L (ricerca), Ctrl+A (risultati), Ctrl+PagSu/PagGiù (pagine), F6/Maiusc+F6 (focus), F5 (aggiorna), F1 (guida).': 'Shortcuts: Ctrl+O (folder), Ctrl+Shift+O (add archive), Ctrl+L (search), Ctrl+A (results), Ctrl+PageUp/PageDown (pages), F6/Shift+F6 (focus), F5 (refresh), F1 (help).'})

EN.update({'Confronta archivi…': 'Compare archives…', 'Servono almeno due archivi.': 'At least two archives are required.', 'Completa prima la scansione di tutti gli archivi.': 'Complete scanning all archives first.', 'Gruppi identici tra archivi': 'Exact groups across archives', 'File verificati': 'Verified files', 'File modificati o assenti': 'Changed or missing files', 'Seleziona una foto del gruppo.': 'Select a photo from the group.'})

EN['Guida non disponibile. Ripristina il pacchetto completo.']='Help unavailable. Restore the complete package.'

def tr(s):
    if LANG != "en" or not isinstance(s,str): return s
    if s in EN: return EN[s]
    for pattern,replacement in PATTERNS:
        if re.fullmatch(pattern,s,flags=re.DOTALL):
            return re.sub(pattern,replacement,s,flags=re.DOTALL)
    return s
