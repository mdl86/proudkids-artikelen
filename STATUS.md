# Status proudkids.nl

Lees dit eerst in elk gesprek over deze site. Werk het bij aan het eind van een gesprek waarin iets is veranderd: zet de datum bovenaan, pas de regels aan die niet meer kloppen, en zet wat je niet zeker weet onder "Onbekend". Geen wachtwoorden, sleutels of persoonsgegevens in dit bestand: de map is openbaar.

Laatst bijgewerkt: 14 december 2026 (weekmail, Analytics in het weekoverzicht).

## De site

- Adres: https://proudkids.nl. Nederlandstalige informatiesite voor ouders: zwangerschap, baby, peuter, kleuter, schoolkids. Ondertitel "Informatie over kinderen".
- Hosting en domein: mijn.host, Starter-pakket (gedeeld met energieverstand.nl en een andere site van de eigenaar; daarmee is het pakket vol). Nameservers van mijn.host, https via Let's Encrypt.
- WordPress, sitetaal Nederlands, tijdzone Amsterdam, adressen in de vorm `/titel/`.
- Thema: Proudkids 1.0.8 (bron in `wordpress/thema/`), live sinds 9 december 2026 (als `proudkids.zip` geüpload via Weergave > Thema's; 1.0.7 ging dezelfde middag live, daarvoor draaide 1.0.6). De themamap op de site heet `proudkids`. Toont Daisycon-banners die de plugin aanlevert op vijf plekken (zie Geld). Heeft rekenhulpen: een alinea met alleen `[rekenhulp:naam]` in een artikel wordt een rekenhulp (`inc/rekenhulpen.php`, `assets/js/rekenhulpen.js`; rekent in de browser, slaat niets op). Nu: `uitgerekende-datum` (sinds 1.0.8 met een derde keuze "De uitgerekende datum die ik al weet": toont hoeveel weken en dagen je vandaag zwanger bent; de regel voor de 13 wekenecho vervalt vanzelf voor data vanaf 1 januari 2028, omdat het aanbod volgens het RIVM dan stopt) en `verlof` (zwangerschaps- en bevallingsverlof met de uiterste data voor partnerverlof en ouderschapsverlof; rekent ook voor een tweeling of meerling en met de echte geboortedatum). Op een telefoon staat de uitkomst van een rekenhulp per regel onder elkaar. Testen zonder WordPress: de rekenregels zijn nagerekend met de voorbeelden van de Rijksoverheid (5 + 11 weken, 8 + 10 weken, meerling 4 + 16 weken).
- Plugins: Proudkids – artikelen ophalen 1.5.1 (bron in `wordpress/plugin/`, live sinds 14 december 2026, avond; banner bij het onderwerp en minder witruimte; kent brede en blokbanners; accepteert foto's van images.pexels.com en pixabay.com/get en haalt ze naar de eigen mediabibliotheek; haalt ook `banners.json` op), LiteSpeed Cache, Site Kit by Google, Complianz (cookiemelding), WP Consent API, Imunify Security.
- Contact op de site: info@proudkids.nl (mail komt aan, getest 7 december 2026). Geen naam, bedrijfsnaam, adres of KVK-nummer op de site: uitdrukkelijke wens van de eigenaar. In Complianz staat als eigenaar alleen "Proudkids" en als adres alleen "Nederland".
- Medische disclaimer in de footer en de pagina "Geen medisch advies".
- Mail van WordPress (zoals een wachtwoordreset) komt bij de eigenaar in de spam terecht.
- Na een wijziging op de site: cache van LiteSpeed legen (LiteSpeed Cache > Toolbox > Alles opschonen).



## Banners bij het onderwerp (sinds 14 december 2026, plugins live 14 december 21:35)

- `daisycon.py bijwerken` vraagt per nieuwe campagne één keer aan het kleine model (Haiku, eigen API-sleutel van de site) 10 tot 25 trefwoorden en bewaart die in `tools/robot/daisycon-trefwoorden.json` (eigen woorden kunnen erbij via `daisycon_trefwoorden` in `robot.json`, op campagnenaam). Daarna telt het script per gepubliceerd artikel hoe goed elke campagne past (treffers in titel en samenvatting tellen drie keer; alleen als een trefwoord in titel/samenvatting staat of 6 keer of vaker in de tekst) en zet de scores als `artikelen` in `banners.json`.
- De plugin (proudkids 1.5.1, energieverstand 1.6.4) toont in een artikel (onder de tekst en in de zijbalk) de campagne met de hoogste score; past er niets, dan per dag een andere.
- Gewicht naar opbrengst: zodra er minstens 100 kliks in 90 dagen zijn (`daisycon_gewicht_min_kliks`) krijgt elke campagne met 20+ kliks een gewicht 1 tot 5 naar opbrengst per klik (campagnes met minder kliks gewicht 2), en komen zwaardere campagnes vaker aan de beurt op de homepage en waar geen onderwerp past. Daarvoor is alles gelijk verdeeld.
- Witruimte rond de advertenties op de homepage kleiner (24 px boven en onder de advertentie, 24 en 32 px voor de secties ervoor en erna), via een stukje CSS in de plugin.
- Let op: de server start `daisycon.py` en haalt daarna pas de nieuwe versie op (de pull zit in het script zelf). Een wijziging aan `daisycon.py` werkt dus pas de tweede nacht. De eerste run met onderwerpkoppeling is daardoor die van 16 december 2026 (de run van 15 december draaide nog de oude versie; nagekeken).

## Scheiding van ander werk (sinds 14 december 2026)

- Wens van de eigenaar: niets van deze sites mag zijn andere bedrijf, andere sites, servers of Shopify raken, en andersom. De robot draait op een eigen server (ubuntu-4gb-fsn1-2); het andere werk heeft een eigen server. De Google Cloud-gebruiker voor de rapporten heeft alleen leesrecht op deze twee sites.
- De geplande taken (vangnet en mail ma/wo/vr) hebben in hun opdracht een harde regel: alleen git met deze twee repositories, WebFetch, WebSearch en de Agent-tool; nooit Shopify, Google Drive/Docs/Sheets/Slides, Claude Docs, Ubersuggest, SlickTrip, Spotify of Popi. De koppelingen zelf zijn per taak niet uit te zetten (ze volgen de accountinstellingen), dus deze regel is de afscherming. Nieuwe taken voor deze sites krijgen dezelfde regel.

## Verhuizing van JouwWeb

- Tot 30 november 2026 stond de site bij JouwWeb, met 18 artikelen van de vorige eigenaren. JouwWeb is opgezegd. Op 30 november verhuisd naar WordPress bij mijn.host.
- Bij het activeren zette het thema de 18 oude artikelen erop (met hun foto's, nu in de eigen mediabibliotheek) en maakte het 301-doorverwijzingen van alle oude JouwWeb-adressen: `/baby/2463523_babyvoeding` → `/babyvoeding/`, `/baby-s` → `/baby/`, `/<categorie>/blogs` → `/<categorie>/`. De oude inhoud staat in `wordpress/thema/inc/oud.json`.
- De oude artikelen worden een voor een herschreven met bronnen (volgorde in `HERZIEN.md`). Een herzien artikel vervangt de oude versie op hetzelfde adres, dus wat Google al kent blijft vindbaar.
- In de oude artikelen stonden winkellinks van de vorige eigenaren (bol.com, Etos en andere) zonder affiliatecode. Bij het herzien verdwijnen die, omdat ze niet in `AFFILIATE.md` staan.

## Zoekmachines en statistieken

- Google Search Console onder het Google-account mail@proudkids.nl (info@proudkids.nl is een oud Google-account van de vorige eigenaren; daar kan de eigenaar niet bij). Domein-eigendom geverifieerd met een CNAME-record bij mijn.host (`bp4eomhqqkch` → googlehosted); die moet blijven staan. De historie sinds 2016 is zichtbaar. Sitemap `https://proudkids.nl/wp-sitemap.xml` ingediend op 30 november 2026; op 6 december gelezen (succesvol, 27 adressen). Twee oude sitemaps van vóór 2018 staan er nog met "Kan niet ophalen"; `/sitemap.xml` verwijst door naar `/wp-sitemap.xml`. In Chrome: Search Console met `authuser=1` (mail@proudkids.nl); het standaardaccount heeft geen toegang.
- Search Console op 7 december 2026: 45 pagina's geïndexeerd; in 16 maanden 19 kliks en 3.420 vertoningen, gemiddelde positie 49. Google koppelt de site vooral aan babynamen (onder meer "babynaam inspiratie 2025", "jongensnamen 2025"), kinderwagens ("kinderwagen best getest" op positie 10 à 12), gentle parenting, babykamertrends, peuter slaapt slecht en kind wil niet eten. Daaruit zijn onderwerpen gemaakt (zie Artikelen).
- Oude adressen (7 december 2026 nagekeken): alle JouwWeb-adressen verwijzen goed door (ook `/blogs-2/` en `/blogs-3/`). Vier 404's in Search Console zijn producten van een webwinkel van vóór JouwWeb (`ballonnen.html`, `Allerlei-buttons.html`, `mini-haarband-…html`); die horen een 404 te geven. Externe links: 23, allemaal naar de homepage (vooral erikavantielen.be), die werkt.
- Google Analytics (GA4 "Proudkids.nl", G-0DVMBNF8QK, onder mail@proudkids.nl) via Site Kit, gekoppeld op 4 december 2026. Toestemmingsmodus in Site Kit aan, met WP Consent API: Analytics staat standaard op 'geweigerd' tot de bezoeker in de Complianz-melding akkoord geeft.

## Hoe artikelen op de site komen

1. De artikelrobot `tools/robot/robot.py` draait op de eigen server van de eigenaar (zie "De robot op de server"). Hij werkt met de Claude-API: Haiku zoekt bronnen (alleen de domeinen in `tools/robot/robot.json`), het script haalt de pagina's zelf op, Sonnet schrijft, een tweede Sonnet controleert en geeft alleen wijzigingen terug (`tools/robot/controle.md`), daarna `tools/nieuw_artikel.py`. Verslag per run in `tools/robot/logboek.txt`.
2. Drie soorten runs:
   - nieuw: maandag, woensdag en vrijdag rond 12:07 (Nederlandse wintertijd), het volgende onderwerp uit `ONDERWERPEN.md` dat nog niet bestaat. Onderwerpen met een vijfde veld `piek: 8` (maanden waarin het meest gezocht wordt) krijgen voorrang vanaf twee maanden vóór de piek en wachten buiten hun seizoen;
   - herzien: dinsdag, donderdag, zaterdag en zondag rond 12:37, het volgende oude JouwWeb-artikel uit `HERZIEN.md`. Staat er een concept in `concepten/`, dan controleert de robot dat eerst en haalt het daarna weg;
   - bijwerken: zondag rond 12:52, artikelen ouder dan 90 dagen.
3. De robot zet het artikel als `artikelen/<slug>.json` in deze map, werkt `index.json` bij en pusht naar `main` (als "Redactie").
4. De plugin op de site haalt elk uur nieuwe en bijgewerkte artikelen op, en direct na een push via `.github/workflows/site-seintje.yml`.
5. Wat de controle niet goedkeurt, wordt niet gepubliceerd. Na twee mislukte pogingen slaat de robot een onderwerp over.

Regels voor de inhoud: `REDACTIE.md`, `SJABLONEN.md`. Toegestane affiliatelinks: `AFFILIATE.md` (leeg = geen links).

Er is geen geplande taak in de cloud voor deze site. Zet er ook geen aan zolang de robot draait, anders komen er dubbele artikelen.

## Artikelen

Met bronnen, in `artikelen/` (15):

| Datum | Artikel | Soort |
|---|---|---|
| 30 nov 2026 | borstvoeding-afbouwen-liefdevol-en-op-jouw-tempo | herzien (met de hand) |
| 30 nov 2026 | kleutergedrag | herzien (met de hand) |
| 30 nov 2026 | peuter-eet-niet-paniek-nee-hoor-dit-helpt-echt | herzien (met de hand) |
| 30 nov 2026 | zelfvertrouwen-stimuleren | herzien (met de hand) |
| 1 dec 2026 | hippe-babynamen | herzien |
| 2 dec 2026 | kinderopvangtoeslag-2027 | nieuw |
| 3 dec 2026 | best-getest-kinderwagens | herzien |
| 4 dec 2026 | aanvullend-geboorteverlof | nieuw |
| 5 dec 2026 | gentle-parenting | herzien |
| 6 dec 2026 | babyuitzet | herzien |
| 7 dec 2026 | s-nachts-zindelijk-worden | nieuw |
| 7 dec 2026 | uitgerekende-datum-berekenen | nieuw, met rekenhulp (met de hand geschreven, aparte controleur) |
| 8 dec 2026 | tijd-voor-zindelijkheid | herzien |
| 9 dec 2026 | populairste-babynamen-2026 | nieuw |
| 9 dec 2026 | zwangerschapsverlof | nieuw, met rekenhulp `verlof` (met de hand geschreven, aparte controleur; titel "Zwangerschapsverlof berekenen") |
| 9 dec 2026 | uitgerekende-datum-berekenen | bijgewerkt (versie 4), heel artikel opnieuw gecontroleerd door een aparte controleur: nieuwe titel "Uitgerekende datum berekenen: hoeveel weken ben je zwanger?", nieuw deel over het aantal weken, link naar de verlofrekenhulp, RIVM-bronnen vervangen door de vaste folderpagina's op pns.nl, Rijksoverheid- en UWV-adressen vernieuwd, 13 wekenecho tot 1 januari 2028 |

Nog in de oude JouwWeb-versie online (9):

- Met een concept in `concepten/`: babyvoeding, een-slaapritme-opbouwen-voor-je-baby, kleuter-ontwikkeling, krampjes-herkennen-en-verlichten, peuter-slaapt-slecht-en-jij-dus-ook-hier-vind-je-rust, peuters-dealen-met-driftbuien.
- Zonder concept: 5x-verantwoorde-traktaties, de-10-leukste-gratis-uitjes-met-kinderen-in-nederland, de-leukste-babykamertrends-van-2025.

Volgende runs: de robot volgt `HERZIEN.md` en `ONDERWERPEN.md`. Onderwerp 18 (`zwangerschapsverlof`) bestaat nu en wordt dus overgeslagen.

`ONDERWERPEN.md` is op 7 december aangevuld (nu 66 onderwerpen): uit de Search Console-data babynamen 2026, jongens- en meisjesnamen 2026, babykamertrends 2026 (piek januari/februari) en kind wil niet eten per leeftijd, hoog in de lijst; `kinderwagen-kopen-waar-op-letten` omhoog; bij de Daisycon-campagnes onder meer kinderfiets, speelgoed, voorlezen, babykamer, naamstickers, oppas, dierentuin, knutselen en STEM-speelgoed; plus seizoensonderwerpen (cadeau per leeftijd, vakantie met baby, zon, RS-virus, Sinterklaas, kinderfeestje).

Foto's: de robot zoekt op Pexels (als er een sleutel is) en Pixabay, laat het kleine model 8 kandidaten echt bekijken en kiezen (of weigeren: geen tekeningen, fabrieken, merknamen, dubbele foto's via `beeld_id`), en schrijft de beschrijving op basis van wat er te zien is. Elke run vult hooguit 4 artikelen zonder foto aan (`robot.py fotos` doet alles); artikelen die op de site al een foto hebben (16 oude artikelen met foto's van JouwWeb, of `beeld_eigen` in de JSON) worden overgeslagen. Reserve-zoektermen per onderwerp in `robot.json` (`foto_reservetermen`). Sinds 7 december (avond) hebben alle proudkids-artikelen een foto.

Prijstabellen: `PRIJZEN.md` noemt artikelen die een tabel met actuele prijzen krijgen (kinderwagens, autostoelen, babyfoon, slaapzak, kinderfiets, babykamer). `daisycon.py` vult die tabel elke maandag uit de productfeeds van goedgekeurde campagnes (product, winkel, prijs, link, met datum en de zin dat wij de producten niet getest hebben) en zet hem vóór "Veelgestelde vragen". De prijzen komen rechtstreeks uit de feed, niet van de AI. De robot haalt de tabel weg voordat hij een artikel controleert of bijwerkt, en de wekelijkse prijs-commits tellen niet als 'bijgewerkt'. Nog geen feeds: Mijn Hummeltje heeft er geen; de andere campagnes moeten eerst goedgekeurd worden.

## Geld

- Nog geen inkomsten. In `AFFILIATE.md` staat Mijn Hummeltje (NL); de robot mag die link gebruiken waar hij past.
- Daisycon: account met developer-app "Sitebeheer" (aangemaakt 7 december 2026 als "Artikelrobot", op 15 december 2026 hernoemd; client-id en koppeling ongewijzigd; rechten: statistieken, campagnes, materiaal; "Product search" is eruit gehaald omdat de gebruiker dat recht niet heeft en alleen Daisycon het kan toekennen; redirect `https://login.daisycon.com/oauth/cli`). Media proudkids.nl heeft id 420918.
- Gekoppeld op 7 december 2026. Goedgekeurd voor proudkids (media 420918): 9 campagnes, waarvan 8 buitenlandse varianten van dezelfde winkel (DE, SE, DK, FI, UK, NO, IT, PL). Het script neemt alleen campagnes voor de landen in `daisycon_landen` in `tools/robot/robot.json` (NL, BE; .com en dergelijke tellen mee), dus nu alleen Mijn Hummeltje (NL, mijn-hummeltje.nl, campagne 16616). Een oude media 408764 voor proudkids staat bij Daisycon op verwijderd en wordt overgeslagen.
- `tools/robot/daisycon.py` draait elke nacht op de server en zet de goedgekeurde campagnes in `AFFILIATE.md` (tussen de daisycon-markeringen) en de brede banners in `banners.json`, en pusht. Zo komen goedgekeurde links vanzelf beschikbaar voor de artikelen, en verdwijnen ze als een campagne stopt.
- Advertentieplekken (thema 1.0.4 + plugin 1.5.0, live sinds 7 december 2026), elk met "Advertentie" erboven en een eigen sub-id (`ws=`) zodat Daisycon per plek laat zien wat werkt: homepage boven "Zo werken wij" (breed, `homepage`); homepage onder "Nieuw en bijgewerkt" een rij van max. 3 blokbanners van verschillende winkels (`homepage-rij`); in elk artikel tussen de veelgestelde vragen en de bronnen (breed, `artikel-onder`); zijbalk van artikelen onder "Lees ook" (blok 300x250, `zijbalk`); onder de lijst op onderwerp- en zoekpagina's (breed, `overzicht`/`zoeken`). Een plek zonder passende banner blijft leeg. De plugin leest `banners.json` (alleen links `https://<host>/c/?…` en beelden van static-dscn.net); `daisycon.py` zet per campagne de beste brede (rond 960 breed, verhouding ≥3:1) en blokbanner (rond 300x250) erin, met veld `vorm`. Rouleert per dag. Nu alleen de kerstbanner van Mijn Hummeltje (breed); blokbanners komen zodra een goedgekeurde campagne ze heeft.
- Links in bestaande artikelen: `daisycon.py` zet elke nacht (zonder AI) een affiliatelink op de eerste vermelding van een goedgekeurde winkel in lopende tekst (alinea, lijst, tabelcel), max. 3 per artikel, niet in "In het kort", koppen, bronnen of de prijstabel, altijd `rel="sponsored nofollow"`. Links naar campagnes die niet meer goedgekeurd zijn haalt het weer weg. Winkelnamen: naam zonder "(NL)" plus `daisycon_aliassen` in `robot.json`.
- Zelf aanmelden: elke maandag meldt `daisycon.py` de site aan bij max. `daisycon_aanmelden_per_week` (nu 3) nieuwe campagnes uit `daisycon_categorieen` (nu 34, Kinderen & Ouders), alleen NL/BE, niet op `daisycon_blokkade`. Geschiedenis in `~/artikelrobot/daisycon-aangemeld.json` op de server; staat in het weekoverzicht.
- Aanmeldingen op 7 december 2026 (proudkids, media 420918): goedgekeurd Mijn Hummeltje (NL, 7,5% per verkoop, geen productfeed) en Goedgemerkt (NL/BENL, naamstickers, meteen goedgekeurd). Aangevraagd, wacht op de adverteerder: Van Asten Babysuperstore, Easywalker, B-carebaby, Dreumesenzo, Little Dutch, Studio Bambacht, Kids-World, Ilovespeelgoed.nl, Lazy Lama, LEGO (EU), Vici Bikes, Pipoos, Tiny Library, Kwebbels Kinderboeken, invulboekjes.nl, MEL Science, Oppasland, Ouwehands Dierenpark, Beekse Bergen en Dierenbos (Libema; voorwaarden geaccepteerd: niet adverteren op hun merknaam). Afgewezen: De Roze Doos. Bewust overgeslagen: TEMU, AliExpress, Voghion, Dealrunner, reis- en fietswinkels. Na goedkeuring komen ze vanzelf in `AFFILIATE.md` en `banners.json` (één banner per campagne, per dag rouleren).
- Het zoeken in Daisycon (my.daisycon.com) geeft na een tiental pagina's een tijdje "403 Restricted Access"; even wachten en dan via de categoriepagina werken (categorie Kinderen & Ouders = `category_ids=34`).
- Weekoverzicht: `daisycon.py rapport` maakt elke maandag om 6:13 UTC een overzicht per site (kliks, transacties en vergoeding per campagne, kliks per plek, aanmeldstatus, wat de robot deed, meldingen uit het logboek) in de privé-repository `mdl86/sites-rapport` (`LAATSTE.md` en `weken/`). Verdiensten horen niet in de openbare mappen. Werkt sinds 7 december 2026 (deploy key "artikelrobot hetzner rapport" met schrijfrecht; eerste overzicht, week 49, staat erin). Bevat ook Google-cijfers uit Search Console (kliks, vertoningen, positie, verschil met de week ervoor, zoekwoorden, beste pagina's, zoekwoorden op positie 8 tot 20) zodra de sleutel op de server staat.
- Search Console-koppeling: Google Cloud-project "Sites rapport" (id `primeval-camera-517013-k3`, onder mail@proudkids.nl) met de Search Console API aan; serviceaccount `artikelrobot-rapport@primeval-camera-517013-k3.iam.gserviceaccount.com` (geen rollen in Google Cloud), in Search Console van proudkids.nl toegevoegd met rechten "Beperkt". De sleutel (JSON) maakt de eigenaar zelf en zet hij op de server als `~/artikelrobot/gsc-sleutel.json`. Energieverstand staat onder info@energieverstand.nl (in Chrome `authuser=2`); daar is dezelfde robotgebruiker op 7 december 2026 ook als "Beperkt" toegevoegd.
- AdSense: later, net als bij energieverstand. Dan is een door Google gecertificeerde cookiemelding nodig (bij Complianz een betaald pakket).
- Kosten: de Claude-API, ruwweg een paar tientallen centen per nieuw artikel en minder per herziening. Deze site gebruikt de algemene sleutel; energieverstand heeft een eigen sleutel, dus de kosten van proudkids zijn in console.anthropic.com te zien als wat op de algemene sleutel staat. Hosting valt onder het Starter-pakket van mijn.host.

## Volgende site (analyse 7 december 2026)

- Uitgezocht met Daisycon, Ubersuggest, Keyword Planner en Google Trends. Beste kandidaat: private lease (naam privateleaseverstand.nl, nog niet geregistreerd). Tweede: uitvaartverzekering (uitvaartverzekeringgids.nl). Voor energieverstand: "energie vergelijken".
- Advies: nog niet bouwen. In maart/april 2027 in Search Console en Daisycon kijken of energieverstand werkt; zo ja, dan private lease met dezelfde robot. Hosting regelt de eigenaar zelf (Starter-pakket bij mijn.host is vol). Afgesproken: sites blijven bij mijn.host (beheer, back-ups en mail geregeld), de robot op Hetzner; bij de volgende site ophogen naar Basic (5 domeinen: zwolsblond, energieverstand, proudkids, welkvakantiepark en ruimte voor één meer; besloten 15 december 2026, upgrade wordt verrekend). Bij een zesde site naar Advance.
- Volledige analyse: Google Doc "Nieuwe sites - analyse uitvaart en private lease (7 december 2026)" in de Google Drive van de eigenaar.
- Nieuwe analyse 14 december 2026 (Ubersuggest NL + openbare Daisycon-campagnepagina's, zonder Daisycon-login): top 3 (1) vakantieparken ("vakantiepark" 60.500/mnd, moeilijkheid 17; 189 van 300 long-tail-zoekwoorden moeilijkheid ≤30, samen ruim 540.000/mnd; Daisycon o.a. Dierenbos 5-12%, Beekse Bergen 3-8%, Campings.com NL 12%, Bungalows.nl; past bij het publiek van proudkids), (2) private lease (40.500/mnd, moeilijkheid 24; DirectLease €35, Lease'm €140 per contract, Daisycon Autoleasevergelijker; AFM-regels), (3) uitvaart(verzekering) (12.100/mnd, klikprijs €46, moeilijkheid 30; Monuta €80-145, DELA €145; alleen via de Daisycon-uitvaartverzekeringentool, geen advies, provisieverbod). Afgevallen: auto- en zorgverzekering (moeilijkheid 62-65), sim only (advertentiemoeilijkheid 100), huisdierenverzekering (60). "Warmtepomp" (40.500/mnd, moeilijkheid 12) hoort bij energieverstand, geen nieuwe site.
- Domeinkeuze vakantieparken (14 december 2026, eigenaar): welkvakantiepark.nl (toen nog vrij bij SIDN). De eigenaar registreert zelf bij mijn.host en hoogt het pakket op naar Basic; daarna site, robot en Daisycon opzetten zoals bij energieverstand.
- welkvakantiepark.nl geregistreerd en hosting opgehoogd naar Basic (15 december 2026, 20:17). Hoofddomein in het pakket; WordPress 7.2 geïnstalleerd via mijn.host Apps (geen submap, Nederlands, naam 'Welk vakantiepark', omschrijving 'Vakantieparken eerlijk vergeleken, met feiten van de parken zelf', beheerder 'wkp-beheer'; e-mail en wachtwoord heeft de eigenaar zelf ingevuld). Nog te doen: permalinks op berichtnaam, tijdzone, info@welkvakantiepark.nl, thema, eigen repository, plugin, robot.
- Ontwerp welkvakantiepark.nl (15 december 2026): Design-canvas in Claude "Welkvakantiepark.nl ontwerp" (https://claude.ai/artifact/8iKks4JbPtuqoiwoGDoyi4) met homepage + keuzehulp, lijstpagina met filters en vergelijken, parkpagina (feiten in een tabel, extra kosten, partnerlink gemarkeerd), vergelijkpagina en telefoonversie. Tweede versie (15 december 2026, na opmerking eigenaar dat de eerste te veel op de andere sites leek): eigen opbouw met zoekbalk, wensknoppen, tegelkaart van Nederland, lijst met kaart, tabbladen en boekbalk onderin; wit met meerblauw #0F6E74 en koraal #E8664A, Young Serif + Figtree. Namen en prijzen zijn voorbeelden.
- Ontwerpkeuze welkvakantiepark (15 december 2026, eigenaar): versie 2. Uitgewerkt met: seizoensknoppen onder de zoekbalk, 'Deals van partners' (native, uit productfeeds) i.p.v. losse banner op de homepage, per park in de lijst een knop 'Prijs bij [winkel]' (partnerlink) naast 'Bekijk park', één gesponsorde plek na het tweede resultaat, op de parkpagina 'Waar boek je dit park?' (prijsvergelijking, volgorde op prijs), boekbalk met laagste prijs, en telefoonschermen voor homepage en parkpagina. Versie 1 bewaard als aparte pagina in hetzelfde canvas.
- 15 december 2026: ophogen bij mijn.host wordt verrekend (gezien in het winkelmandje van de eigenaar: Basic €31,45 incl. btw voor een jaar na verrekening). Basic = max. 5 domeinen, Advance = max. 10. Bijgesteld advies: Basic is genoeg (3 sites nu + welkvakantiepark + later één); nu alleen welkvakantiepark starten, klein en zorgvuldig (eigen werkwijze voor parkpagina's: lijstjes en feiten van de parken zelf, eerst 10 pagina's die nagelopen zijn, dan pas de robot); private lease en uitvaart wachten tot de cijfers van maart 2027. De eigenaar moet nog kiezen.

## Vangnet (sinds 9 december 2026)

- Afspraak met de eigenaar: elke maandag, woensdag en vrijdag een nieuw artikel op beide sites.
- Geplande taak in Claude (cloud, computer hoeft niet aan): "Vangnet artikelen energieverstand en proudkids (ma/wo/vr)", om 15:43 Amsterdamse tijd. Kijkt of er die dag een nieuw bestand in `artikelen/` is gekomen. Zo niet, dan schrijft hij er zelf één volgens REDACTIE.md (twee controleurs na elkaar; alleen online als alles klopt, anders concept), zet "vangnet" in het logboek en een regel onder Open, en stuurt een pushmelding met de reden. Alles goed: geen melding.
- Geen dubbele artikelen: hij draait ruim drie uur na de robot en schrijft alleen als er die dag geen nieuw artikel is. De oude reservetaak "Energieverstand – nieuw artikel" is op 14 december 2026 verwijderd.
- Mail aan de eigenaar (sinds 10 december 2026): geplande taak "Mail: nieuwe artikelen energieverstand en proudkids (ma/wo/vr)" om 16:37, na robot en vangnet. Alleen lezen; stuurt per site titel, adres, online of concept, robot of vangnet. Gaat naar het e-mailadres van zijn Claude-account.

## Instagram (gepland voor januari 2027)

- Afgesproken op 13 december 2026: in januari een Instagram-account voor proudkids, waarop bij elk nieuw artikel automatisch een carrousel (6 slides, huisstijl) wordt geplaatst. Alleen proudkids; energieverstand niet (daar zoekt men op Google, niet op Instagram).
- Voorbeeld en tekenscript: `tools/instagram/carrousel.py` (voorbeelden zwangerschapsverlof en zindelijkheid; lettertypen in `tools/instagram/fonts/`). Tekst alleen uit het artikel zelf, met bron op de laatste slide.
- Nog te doen in januari: de eigenaar maakt een Instagram-zakelijk account met Facebook-pagina aan en logt zelf in; daarna koppeling met de Meta-API (Instagram Graph API) en de robot laat plaatsen na een nieuw artikel. Eerst een paar weken robot en vangnet goed laten draaien.

## Weekmail (sinds 14 december 2026)

- Elke maandag maakt `daisycon.py rapport` (cron 6:13 UTC, op de server vanuit de proudkids-kloon) het weekoverzicht van beide sites, nu ook met bezoekers uit Google Analytics (GA4 Data API; property-id's als `ga4_property` in elk `robot.json`; telt alleen bezoekers die cookies accepteren). Om 8:00 Amsterdamse tijd biedt de server het aan bij energieverstand.nl (`POST /wp-json/energieverstand/v1/rapport`, plugin 1.6.0), die het met wp_mail verstuurt vanaf info@energieverstand.nl.
- Ontvangers staan alleen in WordPress van energieverstand.nl (Gereedschap > Artikelen ophalen > Weekmail), niet in GitHub. Daar staat ook wanneer de laatste weekmail ging.
- Beveiliging: de server maakt zelf een geheime sleutel (`~/artikelrobot/rapport-token`, alleen op de server); alleen de SHA-256-hash staat in `rapport-sleutel.json` in de map van energieverstand (wordt 's nachts door `daisycon.py bijwerken` gepusht). De plugin vergelijkt de hash; hooguit één mail per 5 dagen; alleen foute sleutelpogingen tellen mee voor de blokkade (max. 20 per 10 minuten, plugin 1.6.3), dus de echte maandagmail kan niet geblokkeerd worden.
- Robotgebruiker `artikelrobot-rapport@…` is in Google Analytics van beide sites Kijker (14 december 2026); Google Analytics Data API staat aan in het Cloud-project "Sites rapport".
- Eerste weekmail: maandag 21 december 2026. Nakijken: kwam hij aan, staan de bezoekers erin?

## Open

- Plan (7 december 2026, doel: binnen 6 maanden 2.000 à 5.000 bezoekers per week en de eerste inkomsten): 1) meten (Search Console in het weekoverzicht), 2) rekenhulpen bouwen (eerste: uitgerekende datum; daarna onder meer zwangerschapsweek, kinderopvangtoeslag, TOG-slaapzak, kinderfietsmaat, babynamen), 3) hoofdpagina per leeftijdsfase en automatische interne links, 4) wekelijks de artikelen op positie 8 tot 20 verbeteren, 5) betrouwbaarheid (werkwijzepagina, gestructureerde gegevens, snelheid), 6) links van andere sites, 7) nieuwsbrief en Pinterest, 8) prijstabellen en later AdSense. Risico: Google straft massaal geproduceerde AI-teksten; liever minder en beter, met tools die anderen niet hebben.
- Tools en datasets (9 december 2026, uitgezocht met Ubersuggest, Nederland; afgesproken: alle vier, na elkaar, elke stap eerst goed live). Achtergrond: bij gewone zoekvragen staat het AI-antwoord van Google bovenaan, bij rekenvragen niet; tekst alleen is dus kwetsbaar, een tool of eigen gegevens met een datum niet.
  1. Verlofrekenhulp op proudkids: klaar en live op 9 december 2026 (`/zwangerschapsverlof/`). "Zwangerschapsverlof berekenen" circa 2.900 zoekopdrachten per maand, moeilijkheid 25.
  2. Terugleverkosten per leverancier op energieverstand: vervallen als aparte dataset (9 december 2026, avond). Bij het ophalen van de tarieven bleek dat minstens zeven sites al een tabel "terugleverkosten 2027 per leverancier" bijhouden (onder meer keuze.nl, energievergelijk.nl, e-wndr.nl en zonnesaldo.nl, deels met een controledatum per regel), dat hun cijfers elkaar tegenspreken (veel controlewerk om het goed te doen) en dat vergelijkers en Zonneplan ook "zonder terugleverkosten" al bedienen. De cijfers van Ubersuggest waren een momentopname van eind november en lieten dat niet zien. De robot schrijft de gewone artikelen (nr. 8 en 19 op de lijst van energieverstand). Les: eerst de zoekresultaten van de dag zelf bekijken, dan pas bouwen.
  3. Subsidiezoeker thuisbatterij per provincie en gemeente op energieverstand: "subsidie thuisbatterij" 5.400 per maand, moeilijkheid 12; per plaats of provincie samen circa 1.400. Staat als artikel op de lijst (nr. 7). Eerst natrekken met de zoekresultaten van de dag zelf (zie de les bij 2) voordat er iets gebouwd wordt.
  4. Babynamen-database op proudkids (cijfers van de SVB per jaar; eerst nakijken of hergebruik mag): alle varianten samen ruim 20.000 per maand, lage moeilijkheid, maar lage klikprijs (mediaan 0,38 euro). Piek in januari.
  5. In plaats van nummer 2 (afgesproken 9 december 2026, avond: "doe wat jou het beste lijkt"): meer rekenhulpen op proudkids, waar de site al gezag heeft. Eerst "hoeveel weken zwanger" (circa 3.600 zoekopdrachten per maand, moeilijkheid 19), daarna onder meer ouderschapsverlof berekenen (590) en kinderfietsmaat (590). Stand 9 december, laat: "hoeveel weken zwanger" is gedaan als uitbreiding van de bestaande pagina `uitgerekende-datum-berekenen` en niet als nieuwe pagina, omdat Google voor die vraag vooral rekenhulpen voor de uitgerekende datum toont (bovenaan een kleine verloskundigenpraktijk) en een tweede pagina met de eerste zou concurreren. Volgende kandidaat: TOG-waarde slaapzak (circa 2.400 zoekopdrachten per maand, moeilijkheid 17; past bij de goedgekeurde campagnes van Lilly+Sid en HEMA). Eerst natrekken; let op dat dit over veilig slapen gaat, dus alleen met bronnen als VeiligheidNL en met fabrikanten duidelijk als fabrikant.
- De robot kent `[rekenhulp:...]` niet. Bij het bijwerken na 90 dagen nakijken dat de alinea met de rekenhulp in `uitgerekende-datum-berekenen` en `zwangerschapsverlof` blijft staan (of de robot leren die alinea te bewaren).
- In het artikel over zwangerschapsverlof staat bewust geen maximum voor extra verlof bij ziekenhuisopname van het kind: het UWV noemt 9 weken, de Rijksoverheid 10.
- De adressen van Ouders van Nu in de bronnenlijst van `uitgerekende-datum-berekenen` zijn door de controleur (9 december) niet rechtstreeks op te halen; de site lijkt geautomatiseerd ophalen te weigeren. De pagina's staan nog wel in de zoekresultaten. Bij de volgende bijwerking door de robot kan dat een bron schelen.
- Bij het bijwerken van een artikel met de hand: geef `--beeld` en `--beeld-alt` opnieuw mee aan `tools/nieuw_artikel.py --bijwerken`, anders verdwijnt de foto uit het artikelbestand (de site houdt hem dan wel, maar de robot ziet hem niet meer in de map).
- Later (op verzoek van de eigenaar uitgesteld, 7 december 2026): een nieuwsbrief (ouders blijven jaren doelgroep) en Pinterest (elk nieuw artikel automatisch als pin). AdSense pas bij meer artikelen en bezoekers.
- Over een paar dagen kijken welke aangevraagde Daisycon-campagnes zijn goedgekeurd (gebeurt vanzelf in de nachtelijke run; staat ook in het weekoverzicht).
- De kerstbanner (advertentie 1810680) staat als voorkeur met einddatum 31 december 2026 in `robot.json`; daarna kiest het script vanzelf de nieuwste brede banner. Niets meer aan doen.
- Weekoverzicht waarschuwt nu onder "Let op" als de robot 3 dagen niets plaatste (tegoed op console.anthropic.com?) of als de Daisycon-koppeling 2 dagen niet is vernieuwd. Automatisch bijladen van tegoed kan de eigenaar zelf aanzetten in de Anthropic-console (betaalinstelling).
- Oude TXT-record `google-site-verification=WxUCeujLx…` op 14 december 2026 door de eigenaar verwijderd; SPF en de CNAME `bp4eomhqqkch` staan nog (nagekeken).
- Bing Webmaster Tools: klaar (14 december 2026). Beide sites geïmporteerd uit Search Console (alleen leesrecht), sitemap `wp-sitemap.xml` ingediend; Bing heeft tot 48 uur nodig voor de eerste cijfers.
- Mail aan mail@proudkids.nl en info@ komt aan (getest 7 en 14 december 2026).
- Op 7 en 8 december komen twee artikelen over zindelijkheid kort na elkaar (`s-nachts-zindelijk-worden` en `tijd-voor-zindelijkheid`). Nakijken of ze elkaar niet herhalen en naar elkaar verwijzen.

## De robot op de server

- Hetzner-server van de eigenaar (naam ubuntu-4gb-fsn1-2; hij logt in met ssh vanaf zijn MacBook, in de terminal van VS Code). Ander werk van de eigenaar draait op een aparte server.
- Map `~/artikelrobot`: één kloon per site (`proudkids/`, `energieverstand/`), deploy key per site (bij GitHub onder Settings > Deploy keys, met schrijfrecht), API-sleutels in `~/artikelrobot/.env`. Deze site gebruikt de algemene `ANTHROPIC_API_KEY`; een eigen sleutel kan als `ANTHROPIC_API_KEY_PROUDKIDS`.
- Gestart door cron (tijden in UTC, dus in de wintertijd een uur vroeger dan Nederlandse tijd): nieuw ma/wo/vr 11:07, herzien di/do/za/zo 11:37, bijwerken zo 11:52, Daisycon elke nacht 4:43 (prijstabellen op maandag), weekoverzicht maandag 6:13.
- Sleutels in `.env`: ook `PIXABAY_API_KEY` (optioneel, voor foto's). Privé-map voor het weekoverzicht: `~/artikelrobot/rapport` (kloon van `mdl86/sites-rapport`, eigen deploy key `~/artikelrobot/deploykey-rapport`). Productfeeds worden per dag bewaard in `~/artikelrobot/feeds/`.
- Daisycon: Client ID en secret in `~/artikelrobot/.env` (`DAISYCON_CLIENT_ID`, `DAISYCON_CLIENT_SECRET`), tokens in `~/artikelrobot/daisycon-tokens.json`. Het refresh-token werkt 30 dagen en wordt elke nacht vernieuwd; draait het script langer dan 30 dagen niet, dan opnieuw koppelen met `~/artikelrobot/venv/bin/python ~/artikelrobot/proudkids/tools/robot/daisycon.py koppel`. Log: `~/artikelrobot/logs/daisycon.log`. Het script bedient beide sites. Controle zonder iets te wijzigen: `daisycon.py test`; ruwe gegevens bekijken: `daisycon.py debug`. Het schrijft nooit een lege lijst weg als er geen campagnes gevonden worden.
- Installeren of de planning bijwerken: `bash <(curl -fsSL https://raw.githubusercontent.com/mdl86/proudkids-artikelen/main/tools/robot/installeer.sh)`; het script laat daarna de planning zien. Het installeert de robot voor beide sites.
- Met de hand: `~/artikelrobot/draai.sh proudkids <nieuw|herzien|bijwerken>` (met `--proef` om niets te publiceren). Log: `~/artikelrobot/logs/proudkids.log`.
- De code van de robot is gelijk aan die in `mdl86/energieverstand-artikelen`; wijzig hem in beide mappen.
- Sinds 9 december 2026 zet de robot een mislukte run of onverwachte fout met de reden in `tools/robot/logboek.txt` en pusht dat (commit `Robot: mislukt (<slug>)`); het weekoverzicht neemt die regels mee. Daarvoor stond de reden alleen in het serverlog. Ook nieuw: bij het zoeken slaat hij pdf's en andere downloads over, vraagt 8 tot 10 adressen en doet zo nodig één tweede zoekronde. Aanleiding en test: zie de STATUS van energieverstand ("De robot op de server"). De eerste run met de echte API (`herzien`, donderdag 10 december 11:37 UTC) ging goed: `babyvoeding` herzien en gepubliceerd met 12 bronnen, controle GOEDGEKEURD_NA_VERBETERING.
- Sinds 9 december 2026 (avond) leest de robot ook pdf's en probeert hij bij een mislukt onderwerp (nieuw of herzien) in dezelfde run het volgende, hooguit 3 (`onderwerpen_per_run`). Zie de STATUS van energieverstand.

## Privacy

- 7 december 2026 (avond): op "Hoe wij werken" stond het privé-adres van de eigenaar (het WordPress-beheerdersadres), omdat het contactadres in de Customizer leeg was. Thema 1.0.5 valt nooit meer terug op het beheerdersadres: de shortcode `[ev_email]` toont alleen een adres op @proudkids.nl, anders info@proudkids.nl. Daarna beide sites volledig gescand (alle pagina's uit de sitemap, feeds, wp-json/users): nergens meer een adres buiten het eigen domein.

## Onbekend

- Of er kliks of verkopen via Daisycon binnenkomen. In Daisycon onder Statistieken; kliks van de homepage hebben sub-id `homepage`, uit artikelen `artikel`.
- Hoe de productfeeds van Daisycon er precies uitzien: `daisycon.py` leest JSON en XML en zoekt per product naar titel, link en prijs. Na de eerste goedgekeurde campagne met een feed toont `daisycon.py debug` de feeds; daarna de eerste prijstabel nakijken op de site.
- Vanaf hier niet te zien: of de cron-regels op de server nog zo staan (`crontab -l | grep artikelrobot`) en of er al een eigen `ANTHROPIC_API_KEY_PROUDKIDS` in `.env` staat.
