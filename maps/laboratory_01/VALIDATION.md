# Verifica tecnica

- Base completa ricomposta dai volumi caricati: CRC32 `f0db781e`, uguale al valore registrato nell’archivio.
- Export GO: 39 mesh (25 visive, 14 collider), 5.414 triangoli riletti dal parser PRM; pavimento Y-up e scala controllati.
- Patch: 154.285 byte. Ricostruzione verificata con SHA-256; byte esterni allo slot identici alla base.
- Origine diretta `.cci`: individuazione RomFS e ricostruzione riuscite sulla base completa.
- Azahar 2127.1: registrato `LayeredFS replacement file in use for /ie_b.fa`; il gioco raggiunge il menu.
- Windows: build e prove automatiche del programma `.exe` riuscite nel workflow [47545913018](https://github.com/Bruno051DS/ie3ds/actions/runs/47545913018).

La mappa non è ancora stata visitata nell’emulatore. Gli script e l’ambiente dello slot non sono ancora adattati; la nuova scena iniziale, Canon e le animazioni native restano da configurare. La prova non attesta ancora che il personaggio possa muoversi nel laboratorio.
