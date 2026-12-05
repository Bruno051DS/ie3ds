# Future / Laboratorio 01 — demo 0.3

Demo tecnica integrata in **Inazuma Eleven GO Chrono Stones: Fiamma/Wildfire (Europa)** e visitata su Azahar 2127.1. Avviando una nuova partita, dopo il nome del salvataggio, Canon entra nel laboratorio e si può muovere liberamente.

La stanza usa geometria e texture originali create per Future, esportate nel formato del motore GO. Canon usa il modello e le animazioni già presenti nella copia locale del gioco. Il repository non contiene la ROM o modelli commerciali estratti. Questa stanza non è una ricostruzione fedele del laboratorio di IE3.

## Provare la demo

1. Aprire Future Patch 0.2 per Windows, oppure `python tools/future_patch.py gui` con Python 3.9+ e Tkinter.
2. Scegliere il proprio gioco europeo Wildfire `.cci` / `.3ds` già non cifrato, oppure l'archivio originale `ie_b.fa`.
3. Scegliere **`laboratorio-playable-v03.futurepatch`** e un nuovo output chiamato **`ie_b.fa`**.
4. In Azahar aprire la cartella mod del gioco e collocare l'output in `romfs/ie_b.fa`. Il percorso completo nella cartella dati è `load/mods/0004000000136C00/romfs/ie_b.fa`.
5. Avviare una **nuova partita** in un profilo di prova. I salvataggi già avanzati non sono verificati con questo prologo.

La patch pesa circa 254 KiB. Il programma produce localmente un archivio di circa 296 MiB: non si scarica una nuova ROM. Base e risultato sono verificati con SHA-256; l'originale non viene sovrascritto. La patch richiede la revisione indicata nel manifest e rifiuta una base diversa.

## Contenuto e limiti

- 25 mesh visive e 14 mesh invisibili di collisione, 5.414 triangoli.
- Canon selezionato con il riferimento di gioco `para_cp1765`.
- Scala confrontata con il personaggio; assi nativi `(x,z,-y)`, fattore 10.
- Camera del motore GO, minimappa originale, nessun NPC della mappa sostituita.
- Sette tracce UV native per il ciclo luminoso dei display. Non usano un video prerenderizzato o un ciclo bloccante del prologo.
- Movimento e collisioni provati contro console, analizzatore e bordo inferiore.

È una demo della stanza: titolo, obiettivo e nome della zona nel HUD sono ancora quelli del gioco base. La storia Future e il cambio lingua in gioco non sono implementati qui. Le animazioni di anelli e cristallo del GLB non sono ancora trasferite nella versione nativa. Il materiale a tinta piatta e la resa della stanza restano da rifinire; non è una sostituzione completa con arredamento GO estratto.

Le catture in **`gameplay/`** provengono da Azahar. I vecchi file in `preview/` sono render Blender e mostrano un'illuminazione e animazioni diverse.

## Riprodurre la build

Con Blender 4.3 e il tag 1.2.0 MIT di [Studio Eleven](https://github.com/Tiniifan/studio_collection/tree/1.2.0), estratto come pacchetto `studio_legacy` in una cartella di lavoro:

```sh
blender -b laboratorio_01.blend -P export_level5.py -- . /percorso/cartella-addon
blender -b -P validate_level5.py -- laboratorio_01_go_static.xc /percorso/cartella-addon
```

Il nome `go_static.xc` è mantenuto per compatibilità con i vecchi strumenti: ora include il ciclo UV dei display. Gli altri movimenti del modello restano statici.

I due script originali in `source/` sono compilati in XQ32 con [XtractQuery 6.0.3](https://github.com/onepiecefreak3/XtractQuery), usando le funzioni del gioco locale come riferimenti. I binari compilati originali di Future sono inclusi. `build_boot_assets.py` rigenera NPC vuoti e minimappa, con Pillow e Studio Eleven.

Dalla radice del repository, con il proprio archivio originale locale:

```sh
python maps/laboratory_01/stage_lab.py ie_b.fa ie_b-future.fa
python maps/laboratory_01/build_playable_patch.py ie_b.fa ie_b-future.fa demo.futurepatch
python tools/future_patch.py apply gioco.cci demo.futurepatch ie_b-verificato.fa
```

`build_slot_patch.py` e `laboratorio-slot-test.futurepatch` restano esperimenti precedenti di sola geometria. Non avviano questa demo. Per i risultati precisi vedere [VALIDATION.md](VALIDATION.md).
