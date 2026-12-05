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


## Test di inserimento nell’archivio GO

È disponibile un secondo export, \`laboratorio_01_go_static.xc\`, con assi Y-up,
scala provvisoria 50 e nomi collider \`mr01i01_col.yukaN\` / \`mr01i01_col.kabeN\`.
La patch \`laboratorio-slot-test.futurepatch\` inserisce questa geometria nello slot
\`data/map/mr01i01/mr01i01.xc\` dell’archivio originale \`ie_b.fa\` europeo.

È una prova tecnica statica: l’ambiente, gli eventi e gli script di quella mappa
mantengono ancora i dati della base. La patch non imposta il laboratorio come
prima scena, non seleziona Canon e non converte le dieci animazioni originali del
prototipo. La visita allo slot modificato richiede un test in Azahar.

La ricostruzione dell’archivio e il suo SHA-256 sono verificati; tutti i byte
esterni allo slot sostituito restano identici alla base. La patch contiene solo
la geometria originale di Future e istruzioni di copia dalla base locale.

Con Future Patch aggiornato si può selezionare direttamente il contenitore
\`.cci\` / \`.3ds\` già non cifrato. Il risultato è il file mod \`ie_b.fa\`.
Per il test, metterlo nella cartella mod di Azahar:

    load/mods/0004000000136C00/romfs/ie_b.fa

Il percorso iniziale dipende dalla cartella dati configurata in Azahar. La ROM
resta intatta. Fare la prova con un salvataggio separato.

Per rigenerare la patch, con l’archivio locale della revisione prevista:

    python build_slot_patch.py ie_b.fa laboratorio_01_go_static.xc laboratorio-slot-test.futurepatch

\`integration_status.json\` riporta esattamente i controlli riusciti e ciò che
resta da verificare. L’avvio della ROM base su Azahar non dimostra ancora il
funzionamento della nuova mappa.
