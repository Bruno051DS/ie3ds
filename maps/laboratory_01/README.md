# Future / Laboratorio temporale 01

**Prototipo originale in 3D**, non ancora integrato in Wildfire.

Contiene:
- ambiente low-poly con geometria e materiali originali;
- modello GLB con 25 mesh, 10 clip di animazione e 6 marker orientativi per spawn/eventi;
- geometria collisione separata con pavimento, contorno e ostacoli;
- sorgente Blender e generatore procedurale; nessun file di gioco commerciale;
- manifest con denominazione italiana, spagnola e inglese.

## Sorgenti
- `laboratorio_01.blend`: scena editabile, illuminazione e camera di anteprima.
- `laboratorio_01.glb`: geometria, materiali e animazioni, senza camera di presentazione.
- `laboratorio_01_collision.glb`: superfici di collisione sperimentali.
- `laboratorio_01.json`: ingombro, coordinate, marker e metadati.

## Rigenerazione

Con Blender 4.3:

    blender -b -P build_lab.py -- ./out
    blender -b -P build_collisions.py -- ./out

## Integrazione

Il formato GLB non è un formato nativo di Chrono Stones. È stata effettuata una prima esportazione statica in XPCK; restano da verificare la compatibilità con il gioco, l’associazione alla mappa iniziale, l’ID del personaggio giocabile, i trigger e le collisioni. Nessuna compatibilità con Azahar è ancora attestata.

Il layout e gli oggetti del laboratorio sono stati progettati da zero per Future. Nessun asset della ROM è incluso.

## Esportazione Level-5 sperimentale (statica)

`laboratorio_01_experimental.pck` contiene 39 record PRM (geometria visiva e collider), texture originali a tinta piatta e libreria RES, in un contenitore XPCK. È stato riletto con successo usando l'esportatore/parser Studio Eleven 1.2.0: 5.416 triangoli complessivi. Non include le animazioni native (presenti nel GLB come clip originali), script di mappa, né alcun dato estratto dal gioco.

Conversione sperimentale con Studio Eleven 1.2.0 (MIT), di Tiniifan e collaboratori:
[repository dell'addon](https://github.com/Tiniifan/studio_collection/tree/1.2.0).
Il codice dell'addon non è incluso in questo repository. Per eseguire `export_level5.py` e `validate_level5.py`, estrarre il tag 1.2.0 come pacchetto Python `studio_legacy` in una cartella di lavoro e indicare la cartella padre:

    blender -b laboratorio_01.blend -P export_level5.py -- . /percorso/addon
    blender -b -P validate_level5.py -- laboratorio_01_experimental.pck /percorso/addon

L'archivio PCK è **solo una prova di formato** fino a un test riuscito in Chrono Stones/Azahar. È necessario associare la mappa a dati e riferimenti effettivi del motore originale senza distribuire ROM o asset commerciali.

## Anteprima

Le due immagini e il video in `preview/` sono render Blender del prototipo, non screenshot dell'emulatore.
