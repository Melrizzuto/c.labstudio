# Produzione AI: metodo per la serie e per gli spot

Vale per **Calì & Mel** e per gli **spot** (Callipo, Chioschetto Calabrese, Casi d'uso, Rifatto e i lavori per i clienti).
Fonte: il making of di *Passport Rush* (canale Higgsfield Animation, "Master AI Animation in 3 Steps"), adattato ai nostri formati brevi.

## 1. Prima le risorse, poi le scene

Il risultato dipende quasi tutto da quanto sono coerenti i riferimenti di partenza. Nessuna clip si genera prima che il kit del progetto sia approvato.

| Pezzo del kit | Serie Calì & Mel | Spot |
| --- | --- | --- |
| Personaggi | model sheet in `personaggi/SCHEDA.md` | testimonial / mascotte: model sheet fronte, 3/4, profilo |
| **Prodotto** | – | packshot pulito del prodotto vero (etichetta, colori, proporzioni) |
| Ambienti | le due viste della stanza | 1–3 viste fisse del luogo (negozio, cucina, spiaggia…) |
| Scheda video | sì (vedi punto 2) | sì, per il testimonial |
| Palette e stile | feltro + pastello a cera + `printfx.py` | guida di stile del brand: colori, font, logo, tono |

Negli spot il **prodotto è il personaggio principale**: deve restare identico in tutte le inquadrature (etichetta leggibile, forma giusta). Quando il modello lo deforma, l'inquadratura si rifà oppure il packshot vero si sostituisce in montaggio.

## 2. Scheda personaggio in video

Oltre al model sheet in immagine, una clip di circa 10–12 s per personaggio: una battuta detta guardando in camera e poi una rotazione completa di 360°. Serve al modello video per voce, postura e modo di muoversi.
- Mel: battuta con la voce Carlotta, giro su se stessa.
- Calì: sbadiglio, coda, giro completo (controlla il puntino sul muso e l'unica macchia arancione).
- Spot: una per testimonial o mascotte.

## 3. Varianti di un personaggio: col modello video

Se serve una variante (spettinata, bagnata, col pigiama, sporca di farina), i modelli immagine tendono a cambiare il viso. Allora si genera una clip breve in cui la variante succede (vento, schizzo, cambio d'abito), si prende il fotogramma migliore e lo si salva come nuovo riferimento, con nome e ID nella scheda.

## 4. Scena semplice o scena difficile

- **Semplice** (una persona, una azione, camera ferma o lenta): direttamente immagine di partenza + clip.
- **Difficile** (movimento di camera preciso, traiettorie, tanti personaggi, scala diversa tra le cose): prima uno schizzo di blocking. Basta una pianta con frecce oppure un 3D grezzo con blocchi colorati (Blender o simili) da usare come immagine di partenza o come riferimento di posizione.
- Comparse e figure che si confondono: **colore diverso per ruolo** già nello schizzo.

Nei nostri formati (40 s di serie, spot da 15–30 s) quasi tutto deve essere "semplice": si scrive apposta con poche inquadrature chiare. È lì che si risparmiano crediti.

## 5. Errori già visti e come si evitano

- **Mai** passare le tavole dello storyboard come riferimento: il modello le copia nella scena. Usa le immagini di partenza o uno screenshot pulito.
- Una sola azione per generazione, pochi stacchi dentro la stessa clip.
- Scrivi la fisica in chiaro: direzione, chi spinge chi, cosa succede quando si frena.
- Stessa luce e ora del giorno ripetute nel prompt di tutte le inquadrature della sequenza.
- Oggetti che cambiano dimensione o posizione: descrivi dove stanno e quanto sono grandi rispetto al personaggio.
- Una gag delicata (es. il vento che strappa un vestito) si prova da sola prima, poi si inserisce nella scena.

## 6. Montare mentre si produce

Si monta in parallelo alla generazione: si prendono i pezzi migliori da generazioni diverse e si incollano (cut on action). Le inquadrature rifatte sono solo quelle che servono davvero. Poi controllo colore tra le inquadrature, voci ripulite a mano, foley ed effetti (vedi standard nella skill).

## 7. Checklist spot (in più rispetto alla serie)

1. Brief: obiettivo, pubblico, unico messaggio, durata (6 / 15 / 30 s) e formati (9:16, 1:1, 16:9).
2. Prodotto riconoscibile entro i primi 3 s; logo e claim nel finale.
3. Packshot finale reale (non generato) se l'etichetta non regge.
4. Diritti: niente marchi, persone o musica di altri; i lavori non commissionati si scrivono "concept non ufficiale, non affiliato".
5. Versioni: un master e poi i tagli per ogni formato.
6. Preventivo crediti prima di partire, aggiornato a fine lavoro (generazioni fatte, scarti, costo).

## 8. Numeri di riferimento

*Passport Rush*: 5 minuti, 9 persone, 3–4 settimane, circa 15.000 generazioni, circa 30.000 $ di crediti (contro circa 1 anno e 300–750 mila $ in produzione tradizionale). Il rapporto tra generazioni e secondi finali (circa 50 per secondo) spiega perché si scrive per poche inquadrature.
