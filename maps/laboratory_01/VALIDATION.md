# Verifica della demo 0.3 — 5 dicembre 2026

La nuova partita avvia il laboratorio con Canon. Su Azahar 2127.1 sono stati osservati il movimento libero, la camera che segue il personaggio, la minimappa e l'arresto contro console, analizzatore e bordo inferiore. I NPC della mappa sostituita sono rimossi anche dalla tabella base. Il video di 60 secondi e le PNG in `gameplay/` sono catture reali del gioco modificato.

## Build e patch

- Base completa ricomposta dai volumi caricati, CRC32 `f0db781e` verificato.
- Archivio originale `ie_b.fa`: 310.224.596 byte, SHA-256 `dab550d34a8be876f0da79cb66fe8d60281f88330f28746da4f8adccf9616baf`.
- Export riletto dal parser: 39 PRM, 25 mesh visive e 14 collider invisibili; 5.414 triangoli.
- Verificati assi Y-up, pavimento orizzontale, scala 10 e volumi di culling che contengono tutti i vertici.
- Animazione XIMA riletta: nome `mr01i01`, 120 frame, sette tracce UV per i display. Il ciclo dei display è indipendente dallo script iniziale; sono osservabili variazioni luminose nella registrazione.
- I due XQ32 originali di Future sono compilati con XtractQuery 6.0.3; lo script del prologo termina e restituisce il controllo al giocatore.
- `stage_lab.py` ricostruisce un archivio identico a quello usato nell'emulatore (`cmp` riuscito).
- La patch è stata applicata partendo direttamente dalla `.cci` completa con `tools/future_patch.py apply`. L'output è identico byte per byte all'archivio della demo.
- SHA-256 dell'output: `c0c224959e677e9e9ea81dad4f47067fa14892b8ac7f7abaa5f79ee0ec8c3603`.
- Tre test del lettore RomFS e dell'applicazione patch riusciti (`PYTHONPATH=tools python -m unittest discover -s tools/tests -v`).
- L'eseguibile Windows 0.2 incluso è quello già compilato e verificato dal workflow [47545913018](https://github.com/Bruno051DS/ie3ds/actions/runs/47545913018), con prova automatica su contenitore sintetico. La nuova patch reale è verificata con lo stesso codice Python su Linux.

## Limiti osservati

La stanza è un ambiente originale a materiali semplici, non la ricostruzione finale della mappa IE3 con arredamento GO. Canon usa il modello e le animazioni GO tramite riferimenti alla base locale. HUD, nome della zona e obiettivo restano quelli della base; storia Future e selettore lingua non sono parte di questa demo. Gli anelli e il cristallo dell'analizzatore restano statici nella versione nativa.

Il computer cloud usa rendering software `llvmpipe`. Durante le prove la velocità varia, circa 10–24 FPS nelle catture; non è una misura delle prestazioni su 3DS reale o sul PC dell'utente. Il video è in tempo reale e senza audio. L'hardware 3DS reale e il proseguimento della storia oltre la stanza non sono stati testati.
