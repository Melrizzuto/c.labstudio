# Spot Amarelli v2: le 4 clip su Kling

Da fare su **kling.ai** (account di Melania), browser integrato dell'app desktop o Chrome.
Contesto: storyboard in `storyboard.html`, kit in `KIT.md`, immagini di partenza in `tavole/`.
Il resto dello spot (tavole 1, 5, 6, 7, 9) si fa in montaggio con HyperFrames: niente clip.

## Impostazioni uguali per tutte

- **Image to Video**, modello Kling più recente disponibile, modalità **Professional**.
- Formato **16:9**, durata **5 s**, una generazione per clip (prima di rifare, guarda).
- Prima di generare controlla che formato e durata non siano tornati ai valori di default.
- **Prompt negativo (uguale per tutte):**
  `text, subtitles, watermark, logo changes, extra tins, the tin changing size or design, deformed hands, extra fingers, face morphing, flicker, camera shake`

## Le clip

### Tavola 2 · Rossano, 1952 · `tavole/t2.jpg`
```
The grandfather gently places the small red tin into the boy's cupped hands. The boy laughs, closes his fingers around it and slips it into the pocket of his shorts. The camera slowly tilts down from their faces to the boy's hands and pocket. Natural, tender movement, warm morning light, gentle breeze in the alley. The tin keeps exactly its design and its small palm size.
```

### Tavola 3 · Napoli, 1958 · `tavole/t3.jpg`
```
The young man holds out the small red tin. The young woman hesitates, then takes it with both hands; their fingers touch for a moment and she smiles with teary eyes. The crowd moves softly in the background, smoke drifts from the ship's funnels. Slow push-in on the two of them. The tin keeps exactly its design and its small palm size.
```

### Tavola 4 · Buenos Aires, 1962 · `tavole/t4.jpg`
```
The bride brings the open tin closer to her face and breathes in its scent. She closes her eyes, a single tear runs down her cheek, then she smiles softly. Slow push-in from medium shot to close-up. The city lights twinkle outside the window, the veil moves slightly. The tin keeps exactly its design and its small palm size.
```

### Tavola 8 · La narratrice si gira · `tavole/t8.jpg`
```
The elderly woman lowers the typed page, looks straight into the camera with a warm, knowing smile and gives a small nod. Static camera, only she moves. Lamp light flickers softly. The worn tin on the desk stays still and unchanged.
```

## Dopo

1. Scarica le 4 clip (senza watermark se il piano lo permette) e mettile in `social/spot-amarelli-v2/clip/` come `c2.mp4`, `c3.mp4`, `c4.mp4`, `c8.mp4`.
2. Controlla: latta sempre uguale e piccola, mani a posto, visi uguali alle schede (`schede/`).
3. Se una clip non va, rifai solo quella cambiando una cosa sola del prompt.
