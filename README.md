# Future — Toolkit di sviluppo 3DS

Repository di strumenti e modifiche originali per il progetto Future.

## Future Patch (prototipo 0.2)

Un'utility portatile per distribuire aggiornamenti binari senza distribuire il file di gioco completo. Richiede Python 3.9+; l'interfaccia grafica usa Tkinter.

- Verifica la dimensione e l'hash SHA-256 della versione di partenza.
- Ricostruisce il file aggiornato in una nuova destinazione.
- Verifica l'hash del risultato prima di pubblicarlo.
- Non sovrascrive il file originale o altri file esistenti.

### Applicazione della patch

Scarica `tools/future_patch.py` e avvia:

    python future_patch.py gui

Oppure, da terminale:

    python future_patch.py apply base.3ds aggiornamento.futurepatch future.3ds

### Generazione (sviluppo)

    python future_patch.py create base.3ds versione-modificata.3ds aggiornamento.futurepatch

Il formato Future Patch v1 comprime dati nuovi e riferimenti ai blocchi invariati. La dimensione effettiva della patch dipende dall'entità delle modifiche binarie, dagli spostamenti dei dati e dalla compressione del file di gioco. Si tratta di un formato sperimentale, non di un formato ufficiale 3DS.

## Stato

La [demo Laboratorio 01](maps/laboratory_01/README.md) è integrata e provata su Azahar 2127.1: nuova partita con Canon, movimento libero, collisioni, minimappa e ciclo UV dei display. Le catture reali sono in `maps/laboratory_01/gameplay/`.

Il progetto prevede localizzazione italiana, spagnola e inglese; la demo mantiene ancora il HUD della base. Le ROM commerciali e i modelli proprietari estratti non fanno parte del repository.

### Base di gioco diretta

Le patch con metadati `container_path` e `title_id` accettano anche il gioco
`.cci` / `.3ds` già non cifrato. Future Patch legge il solo archivio richiesto
dalla RomFS, ne verifica il SHA-256 e crea il file mod di destinazione.
Il risultato è un archivio RomFS da installare nella cartella mod di Azahar,
non una nuova ROM. Il file di gioco originale rimane intatto.

Sono stati verificati lettura del contenitore, rigetto di titolo/revisione errati
e ricostruzione del file di prova. La patch laboratorio 0.3 configura il prologo tecnico e Canon; il salvataggio deve partire da una nuova partita di prova.
