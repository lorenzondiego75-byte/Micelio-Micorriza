# PROTOKOL MERENJA — VISOKO / ZAVIDOVIĆI
*[Italiano](PROTOCOLLO_MISURA_VISOKO.md) · [Shqip](PROTOCOLLO_MISURA_VISOKO_SQ.md)*

Verzija 1.0 · 5. decembar 2026 · Diego Lorenzon (čvor Lushnjë)

Cilj: razdvojiti ono što merimo mi od onoga što prenosimo od trećih. Svaki list važi samo ako je popunjen sa identifikovanim instrumentom, navedenim uslovima i mogućnošću ponavljanja.

## List A — Arheoakustika (20 Hz – 96 kHz)

| Polje | Vrednost |
|---|---|
| Datum i lokalno vreme (UTC+1 / UTC+2) | |
| Lokalitet i koordinate WGS84 (6 decimala) | |
| Nadmorska visina i položaj mikrofona (visina od tla, orijentacija) | |
| Lanac: mikrofon → pretpojačalo → interfejs → snimač | |
| Frekvencija uzorkovanja / dubina bita | |
| Deklarisani frekvencijski odziv mikrofona | |
| Pozadinska buka lokaliteta (Leq, 60 s) | |
| Dominantna frekvencija i širina opsega (FFT, prosek 30 s) | |
| Prisustvo 28.300 Hz: da / ne / neprocenjivo | |
| Uočeni harmonici | |
| Vreme (vetar, kiša, vlažnost, temperatura) | |
| Sigurni artefakti: vibracije, lokalna elektronika, saobraćaj, životinje | |

**Pravilo tri koraka.** Pik na 28.300 Hz je podatak samo ako:
1. se pojavljuje u najmanje **tri nezavisna snimka** iste sesije;
2. **ne** pojavljuje se u pozadinskoj buci istog instrumenta na kontrolnoj lokaciji;
3. je **ponovljiv** u drugoj sesiji, i posle više meseci.

Bez ova tri koraka ostaje **PREDLOŽENO**, ma kako grafikon bio lep.

## List B — Geomagnetizam

| Polje | Vrednost |
|---|---|
| Datum i vreme | |
| Lokalitet i koordinate | |
| Instrument (model, serijski broj) i datum poslednje kalibracije | |
| Ukupno polje F (nT), inklinacija, deklinacija | |
| Transekt: korak, dužina, smer | |
| Lokalna referenca (IGRF ili obližnja stanica) | |
| Anomalija u odnosu na referencu (nT) | |
| Gvožđe, ograde, vozila unutar 10 m | |
| Ponovljivost: 3 prolaza, srednja vrednost i standardna devijacija | |

## List C — Litijski uzorak ("Srce Meseca")

| Polje | Vrednost |
|---|---|
| Oznaka i referentni foto-zapis | |
| Navedeno mesto nalaza i stepen sigurnosti | |
| Masa (g) i korišćena vaga | |
| Dimenzije (mm), pomično merilo | |
| Boja, sjaj, prelom, uključci | |
| Tvrdoća (test zareza) | |
| Reakcija na razblaženu HCl | |
| UV fluorescencija (365 / 254 nm) | |
| Analiza XRD / XRF: laboratorija, datum, broj izveštaja | |
| Uslovi čuvanja | |

## List D — Kamene sfere Zavidovića

| Polje | Vrednost |
|---|---|
| Identifikator i koordinate | |
| Prečnik na tri ose (mm) | |
| Izmerena ili procenjena masa (i metoda) | |
| Litologija na pogled, konkrecije | |
| Uočeni stratigrafski kontekst | |
| Stanje očuvanosti i zaštita lokaliteta | |
| Fotogrametrijsko snimanje: broj snimaka, softver, tačnost | |

## Epistemološka napomena

Brojke koje se ponavljaju iz literature — 28.300 Hz, piramidalne geometrije, geopolimeri, geomagnetne korelacije — ostaju **PREDLOŽENO** dok se ne pojave na listu popunjenom po ovom protokolu. Dobro citiran tuđi podatak ne postaje naš podatak: postaje samo pošten citat.

Ko koristi ove listove, moli se da vrati i **negativne podatke**. Lokalitet koji ne rezonira je rezultat, ne neuspeh.
