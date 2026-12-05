# PROTOKOLLI I MATJES — VISOKO / ZAVIDOVIĆI
*[Italiano](PROTOCOLLO_MISURA_VISOKO.md) · [Srpskohrvatski](PROTOCOLLO_MISURA_VISOKO_SR-HR.md)*

Versioni 1.0 · 5 dhjetor 2026 · Diego Lorenzon (nyja Lushnjë)

Qëllimi: të ndajmë atë që masim ne nga ajo që raportojmë nga të tretët. Çdo fletë është e vlefshme vetëm nëse plotësohet me instrument të identifikuar, kushte të deklaruara dhe mundësi përsëritjeje.

## Fleta A — Arkeoakustika (20 Hz – 96 kHz)

| Fusha | Vlera |
|---|---|
| Data dhe ora vendore (UTC+1 / UTC+2) | |
| Vendi dhe koordinatat WGS84 (6 dhjetore) | |
| Lartësia mbi det dhe pozicioni i mikrofonit (lartësia nga toka, orientimi) | |
| Zinxhiri: mikrofon → parafitues → ndërfaqe → regjistrues | |
| Frekuenca e kampionimit / thellësia e bitit | |
| Përgjigja në frekuencë e deklaruar e mikrofonit | |
| Zhurma e sfondit të vendit (Leq, 60 s) | |
| Frekuenca dominante dhe gjerësia e brezit (FFT, mesatare 30 s) | |
| Prania e 28.300 Hz: po / jo / e pavlerësueshme | |
| Harmonikat e vëzhguara | |
| Moti (erë, shi, lagështi, temperaturë) | |
| Artefakte të sigurta: dridhje, elektronikë lokale, trafik, kafshë | |

**Rregulli i tre hapave.** Një majë në 28.300 Hz është e dhënë vetëm nëse:
1. shfaqet në të paktën **tre regjistrime të pavarura** të së njëjtës sesion;
2. **nuk** shfaqet në zhurmën e sfondit të të njëjtit instrument në një vend kontrolli;
3. **përsëritet** në një sesion të dytë, edhe pas muajsh.

Pa këto tre hapa mbetet **PROPOZUAR**, edhe nëse grafiku është i bukur.

## Fleta B — Gjeomagnetizmi

| Fusha | Vlera |
|---|---|
| Data dhe ora | |
| Vendi dhe koordinatat | |
| Instrumenti (modeli, numri serial) dhe data e kalibrimit të fundit | |
| Fusha totale F (nT), inklinacioni, deklinacioni | |
| Transekti: hapi, gjatësia, drejtimi | |
| Referenca vendore (IGRF ose stacion i afërt) | |
| Anomalia ndaj referencës (nT) | |
| Hekur, rrethime, automjete brenda 10 m | |
| Përsëritshmëria: 3 kalime, mesatarja dhe devijimi standard | |

## Fleta C — Mostra litike ("Zemra e Hënës")

| Fusha | Vlera |
|---|---|
| Emërtimi dhe skedari fotografik i referencës | |
| Vendi i gjetjes i deklaruar dhe shkalla e sigurisë | |
| Masa (g) dhe peshorja e përdorur | |
| Përmasat (mm), kaliperi | |
| Ngjyra, shkëlqimi, thyerja, përfshirjet | |
| Fortësia (test gërvishtjeje) | |
| Reagimi ndaj HCl të holluar | |
| Fluoreshenca UV (365 / 254 nm) | |
| Analiza XRD / XRF: laboratori, data, numri i raportit | |
| Kushtet e ruajtjes | |

## Fleta D — Sferat litike të Zavidoviqit

| Fusha | Vlera |
|---|---|
| Identifikuesi dhe koordinatat | |
| Diametri në tre akse (mm) | |
| Masa e matur ose e vlerësuar (dhe metoda) | |
| Litologjia në pamje, konkrecionet | |
| Konteksti stratigrafik i vëzhguar | |
| Gjendja e konservimit dhe kufizimi i vendit | |
| Rilievi fotogrametrik: numri i pamjeve, softueri, saktësia | |

## Shënim epistemik

Shifrat e përsëritura nga literatura — 28.300 Hz, gjeometritë piramidale, gjeopolimerët, korrelacionet gjeomagnetike — mbeten **PROPOZUAR** derisa të shfaqen në një fletë të plotësuar sipas këtij protokolli. Të citosh mirë një të dhënë të të tretëve nuk e kthen atë në të dhënë tonën: e bën thjesht një citim të ndershëm.

Kush i përdor këto fletë lutet të kthejë edhe **të dhënat negative**. Një vend që nuk rezonon është rezultat, jo dështim.
