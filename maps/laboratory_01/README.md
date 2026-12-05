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

Il formato GLB non è un formato nativo di Chrono Stones. Restano da verificare esportazione in formati Level-5, associazione alla mappa iniziale, ID del personaggio giocabile, trigger e collisioni. Nessuna compatibilità con Azahar è ancora attestata.

Il layout e gli oggetti del laboratorio sono stati progettati da zero per Future. Nessun asset della ROM è incluso.
