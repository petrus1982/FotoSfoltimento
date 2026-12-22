# FotoSfoltimento — Microsoft Store preparation

Author: Pietro Morena · MIT · Free · Windows 11 x64 · 3.0.0.0

## Status / Stato
This is Store preparation, NOT a published Store listing or a Microsoft-signed deliverable. The DEV package has a provisional identity and is unsigned. It is not for Store upload or public distribution. Existing portable 3.0.0 downloads are unchanged. GitHub provenance is not an Authenticode signature.

1. Open https://storedeveloper.microsoft.com/ and use free individual developer registration; personally complete identity verification and review the agreement. No paid services.
2. Reserve FotoSfoltimento in Partner Center. From Product identity copy the exact Package/Identity/Name, Package/Identity/Publisher and Package/Properties/PublisherDisplayName. Dispatch the Windows Store candidate and build provenance workflow on main with these three inputs. Do not upload a DEV package.
3. Before submitting: locally test install, startup, both languages/themes, selected-folder scanning, quarantine and restoration, upgrade and uninstall/reinstall with a disposable set of photos on Windows 11. Verify that quarantine recovery information remains accessible and back it up. The full-trust desktop app needs ordinary user filesystem access; it does not request administrator rights. MakeAppx packaging/unpack checks and frozen application tests do not establish installed MSIX compatibility.
4. Capture real screenshots of the running packaged app in both languages and review them for privacy (use synthetic photos and paths).
5. Create the free listing in Italian and English, answer age-rating/privacy and market availability questions truthfully, set the price to Free, fill the restricted capability justification and provide the privacy URL. Upload the real Store-identity MSIX; submit for certification. Microsoft signs certified Store packages. Never use a self-signed certificate for public distribution.
6. Verify published Store page and install, then add its actual Store link to the public site and repository.

Privacy policy: https://petrus1982.github.io/FotoSfoltimento/privacy.html
Website: https://petrus1982.github.io/FotoSfoltimento/
Support: https://github.com/petrus1982/FotoSfoltimento/issues

## Store listing — Italiano

Nome: FotoSfoltimento

Descrizione breve: Individua le foto duplicate, confronta le immagini e sposta i doppioni in quarantena.

Descrizione: FotoSfoltimento è un programma gratuito e open source per Windows 11 progettato per organizzare grandi archivi fotografici. Individua duplicati esatti e immagini visivamente simili, confronta le anteprime e permette di selezionare più risultati contemporaneamente. I file selezionati vengono spostati in una cartella di quarantena anziché cancellati definitivamente; è prevista una funzione di ripristino. Include una dashboard con modalità chiara e scura, lingua italiana e inglese, e report esportabili. L'elaborazione avviene localmente. Prima di spostare foto importanti, verifica le selezioni e conserva un backup.

Parole chiave: foto duplicate, immagini simili, archivio fotografico, quarantena, confronto foto.

## Store listing — English

Name: FotoSfoltimento

Short description: Find duplicate photographs, compare images, and move selected copies to quarantine.

Description: FotoSfoltimento is a free, open-source Windows 11 application for organizing large photo collections. Find exact duplicates and visually similar images, compare previews and select multiple results at once. Selected files can be moved to a quarantine folder instead of permanently deleted, with a restore feature. The dashboard supports light and dark themes, Italian and English, and exportable reports. Processing takes place locally. Check selections and keep a backup before moving important photographs.

Keywords: duplicate photos, similar images, photo management, quarantine, photo comparison.

## Restricted capability justification (runFullTrust)
This is a classic desktop application built with Python/Tkinter and PyInstaller. It needs normal interactive-user access to user-selected local directories to enumerate and read images, compute file fingerprints, move explicitly selected duplicates to a quarantine folder, restore those files, and export reports. All operations are under the current user's permissions; no administrator elevation, background service, browser injection or network access is required.

## Provenance
The CI workflow builds new outputs, runs self-tests and dashboard checks, generates SLSA build-provenance attestations through GitHub and verifies them with the GitHub CLI. These apply only to the exact candidate hashes, not the previously released portable ZIP. To verify an artifact downloaded from a successful run:

    gh attestation verify <file> --repo petrus1982/FotoSfoltimento

For future official releases, run attestation on the exact finished executable and archive BEFORE publishing those same bytes. Keep checksum files and attested release outputs together. Store later signs its own package; the signed bytes will differ from the unsigned submitted MSIX.
