# FotoSfoltimento 3.1.0 RC 1 — Collaudo manuale / Manual acceptance test

**Data / Date:** 25 dicembre / December 2026  
**Esito dichiarato / Reported result:** positivo / positive.

L'autore Pietro Morena ha confermato di aver collaudato FotoSfoltimento 3.1.0 RC 1 e che tutto ha funzionato correttamente, senza segnalare anomalie. Non sono stati comunicati i singoli passi di prova, la variante installabile/portable effettivamente utilizzata o i dettagli dell'archivio fotografico; pertanto non si attribuiscono esiti individuali alle funzionalità non documentate.

The author, Pietro Morena, confirmed that he tested FotoSfoltimento 3.1.0 RC 1 and that everything worked correctly, with no reported anomalies. Individual manual test steps, the exact installer/portable variant used, and archive details were not supplied; individual manual checks are therefore not asserted.

## Collaudo automatizzato distinto / Separate automated verification

- [Build RC1](https://github.com/petrus1982/FotoSfoltimento/actions/runs/51816545370): 44 Windows tests passed, including frozen bilingual GUI tests, install/uninstall and file-preservation checks; 28 payload files verified for equivalence between installed and portable builds.
- [Exact build source](https://github.com/petrus1982/FotoSfoltimento/tree/2764b4e33a151c0fe2ee212ce006e75935aa08cb).
- Candidate packages remain unsigned and are not an official stable release. This documentation-only commit leaves the tested binaries unchanged. It neither settles the previous-version WinGet request nor authorizes final publication.

Prima della release stabile, verificare l'identità di installazione definitiva e la salvaguardia delle preferenze, della cache e delle quarantene esistenti, e collaudare i binari finali.
