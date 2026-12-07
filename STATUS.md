# Status proudkids.nl

Lees dit eerst in elk gesprek over deze site. Werk het bij aan het eind van een gesprek waarin iets is veranderd: zet de datum bovenaan, pas de regels aan die niet meer kloppen, en zet wat je niet zeker weet onder "Onbekend". Geen wachtwoorden, sleutels of persoonsgegevens in dit bestand: de map is openbaar.

Laatst bijgewerkt: 7 december 2026 (ochtend, na Daisycon-koppeling).

## De site

- Adres: https://proudkids.nl. Nederlandstalige informatiesite voor ouders: zwangerschap, baby, peuter, kleuter, schoolkids. Ondertitel "Informatie over kinderen".
- Hosting en domein: mijn.host, Starter-pakket (gedeeld met zwolsblond.nl en energieverstand.nl; daarmee is het pakket vol). Nameservers van mijn.host, https via Let's Encrypt.
- WordPress, sitetaal Nederlands, tijdzone Amsterdam, adressen in de vorm `/titel/`.
- Thema: Proudkids 1.0.2 (bron in `wordpress/thema/`), live sinds 7 december 2026. Toont boven het blok "Zo werken wij" een Daisycon-banner die de plugin aanlevert (zie Geld).
- Plugins: Proudkids – artikelen ophalen 1.3.0 (bron in `wordpress/plugin/`, accepteert alleen foto's van images.pexels.com; haalt sinds 7 december ook `banners.json` op), LiteSpeed Cache, Site Kit by Google, Complianz (cookiemelding), WP Consent API, Imunify Security.
- Contact op de site: info@proudkids.nl. Geen naam, bedrijfsnaam, adres of KVK-nummer op de site: uitdrukkelijke wens van de eigenaar. In Complianz staat als eigenaar alleen "Proudkids" en als adres alleen "Nederland".
- Medische disclaimer in de footer en de pagina "Geen medisch advies".
- Mail van WordPress (zoals een wachtwoordreset) komt bij de eigenaar in de spam terecht.
- Na een wijziging op de site: cache van LiteSpeed legen (LiteSpeed Cache > Toolbox > Alles opschonen).

## Verhuizing van JouwWeb

- Tot 30 november 2026 stond de site bij JouwWeb, met 18 artikelen van de vorige eigenaren. JouwWeb is opgezegd. Op 30 november verhuisd naar WordPress bij mijn.host.
- Bij het activeren zette het thema de 18 oude artikelen erop (met hun foto's, nu in de eigen mediabibliotheek) en maakte het 301-doorverwijzingen van alle oude JouwWeb-adressen: `/baby/2463523_babyvoeding` → `/babyvoeding/`, `/baby-s` → `/baby/`, `/<categorie>/blogs` → `/<categorie>/`. De oude inhoud staat in `wordpress/thema/inc/oud.json`.
- De oude artikelen worden een voor een herschreven met bronnen (volgorde in `HERZIEN.md`). Een herzien artikel vervangt de oude versie op hetzelfde adres, dus wat Google al kent blijft vindbaar.
- In de oude artikelen stonden winkellinks van de vorige eigenaren (bol.com, Etos en andere) zonder affiliatecode. Bij het herzien verdwijnen die, omdat ze niet in `AFFILIATE.md` staan.

## Zoekmachines en statistieken

- Google Search Console onder het Google-account mail@proudkids.nl (info@proudkids.nl is een oud Google-account van de vorige eigenaren; daar kan de eigenaar niet bij). Domein-eigendom geverifieerd met een CNAME-record bij mijn.host (`bp4eomhqqkch` → googlehosted); die moet blijven staan. De historie sinds 2016 is zichtbaar. Sitemap `https://proudkids.nl/wp-sitemap.xml` ingediend op 30 november 2026; gaf eerst "Kan niet ophalen" (door de verhuizing).
- Google Analytics (GA4 "Proudkids.nl", G-0DVMBNF8QK, onder mail@proudkids.nl) via Site Kit, gekoppeld op 4 december 2026. Toestemmingsmodus in Site Kit aan, met WP Consent API: Analytics staat standaard op 'geweigerd' tot de bezoeker in de Complianz-melding akkoord geeft.

## Hoe artikelen op de site komen

1. De artikelrobot `tools/robot/robot.py` draait op de eigen server van de eigenaar (zie "De robot op de server"). Hij werkt met de Claude-API: Haiku zoekt bronnen (alleen de domeinen in `tools/robot/robot.json`), het script haalt de pagina's zelf op, Sonnet schrijft, een tweede Sonnet controleert en geeft alleen wijzigingen terug (`tools/robot/controle.md`), daarna `tools/nieuw_artikel.py`. Verslag per run in `tools/robot/logboek.txt`.
2. Drie soorten runs:
   - nieuw: maandag, woensdag en vrijdag rond 12:07 (Nederlandse wintertijd), het volgende onderwerp uit `ONDERWERPEN.md` dat nog niet bestaat;
   - herzien: dinsdag, donderdag, zaterdag en zondag rond 12:37, het volgende oude JouwWeb-artikel uit `HERZIEN.md`. Staat er een concept in `concepten/`, dan controleert de robot dat eerst en haalt het daarna weg;
   - bijwerken: zondag rond 12:52, artikelen ouder dan 90 dagen.
3. De robot zet het artikel als `artikelen/<slug>.json` in deze map, werkt `index.json` bij en pusht naar `main` (als "Redactie").
4. De plugin op de site haalt elk uur nieuwe en bijgewerkte artikelen op, en direct na een push via `.github/workflows/site-seintje.yml`.
5. Wat de controle niet goedkeurt, wordt niet gepubliceerd. Na twee mislukte pogingen slaat de robot een onderwerp over.

Regels voor de inhoud: `REDACTIE.md`, `SJABLONEN.md`. Toegestane affiliatelinks: `AFFILIATE.md` (leeg = geen links).

Er is geen geplande taak in de cloud voor deze site. Zet er ook geen aan zolang de robot draait, anders komen er dubbele artikelen.

## Artikelen

Met bronnen, in `artikelen/` (10):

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

Nog in de oude JouwWeb-versie online (10):

- Met een concept in `concepten/`: babyvoeding, een-slaapritme-opbouwen-voor-je-baby, kleuter-ontwikkeling, krampjes-herkennen-en-verlichten, peuter-slaapt-slecht-en-jij-dus-ook-hier-vind-je-rust, peuters-dealen-met-driftbuien.
- Zonder concept: tijd-voor-zindelijkheid, 5x-verantwoorde-traktaties, de-10-leukste-gratis-uitjes-met-kinderen-in-nederland, de-leukste-babykamertrends-van-2025.

Volgende runs: nieuw op 7 december is `s-nachts-zindelijk-worden`, herzien op 8 december is `tijd-voor-zindelijkheid`.

Foto's: nieuwe artikelen krijgen de standaardillustratie (zie Open).

## Geld

- Nog geen inkomsten. `AFFILIATE.md` is leeg, dus er staan geen affiliatelinks in artikelen.
- Daisycon: account met developer-app "Artikelrobot" (aangemaakt 7 december 2026; rechten: statistieken, campagnes, materiaal; "Product search" is eruit gehaald omdat de gebruiker dat recht niet heeft en alleen Daisycon het kan toekennen; redirect `https://login.daisycon.com/oauth/cli`). Media proudkids.nl heeft id 420918.
- `tools/robot/daisycon.py` draait elke nacht op de server en zet de goedgekeurde campagnes in `AFFILIATE.md` (tussen de daisycon-markeringen) en de brede banners in `banners.json`, en pusht. Zo komen goedgekeurde links vanzelf beschikbaar voor de artikelen, en verdwijnen ze als een campagne stopt.
- Banner op de homepage: de plugin leest `banners.json` (alleen links van de vorm `https://<host>/c/?…` en beelden van static-dscn.net) en toont één banner per dag, op volle breedte, boven "Zo werken wij", met "Advertentie" erboven. Live sinds 7 december 2026. Tot de eerste nachtelijke run staat in `banners.json` met de hand de banner van campagne 16616 (kerstactie "de hele maand december").
- Meer adverteerders: in Daisycon aanmelden voor campagnes die bij de site passen (kinderwagens, autostoelen, babykamer, speelgoed). Na goedkeuring komen ze vanzelf in `AFFILIATE.md`. Eventueel later ook Awin of Impact (die links met de hand onder de markeringen).
- AdSense: later, net als bij energieverstand. Dan is een door Google gecertificeerde cookiemelding nodig (bij Complianz een betaald pakket).
- Kosten: de Claude-API, ruwweg een paar tientallen centen per nieuw artikel en minder per herziening. Deze site gebruikt de algemene sleutel; energieverstand heeft een eigen sleutel, dus de kosten van proudkids zijn in console.anthropic.com te zien als wat op de algemene sleutel staat. Hosting valt onder het Starter-pakket van mijn.host.

## Open

- Aanmelden voor meer Daisycon-campagnes die bij de site passen.
- Begin januari: kijken of de kerstbanner van campagne 16616 is vervangen (gebeurt vanzelf als Daisycon het materiaal aanpast).
- Daisycon koppelen op de server (twee pogingen op 7 december mislukt: eerst een verkeerd secret, daarna ontbrekende rechten, inmiddels opgelost). Op de server: `git -C ~/artikelrobot/proudkids pull -q --rebase origin main && ~/artikelrobot/venv/bin/python ~/artikelrobot/proudkids/tools/robot/daisycon.py koppel`. Het vraagt de Client ID, een vers gegenereerd Client secret (Daisycon toont het secret maar één keer) en de code die Daisycon na 'Grant access' toont. Daarna de eerste run nakijken in `~/artikelrobot/logs/daisycon.log` (of `daisycon.py test`).
- Foto's bij nieuwe artikelen: Pexels geeft geen nieuwe API-sleutels uit, dus nieuwe artikelen krijgen de standaardillustratie. Mogelijk alternatief: Pixabay (vergt een aanpassing van plugin en robot).
- Sitemap in Search Console nakijken (werd hij na de verhuizing gelezen?).
- Oude TXT-record `google-site-verification=WxUCeujLx…` in de DNS mag weg (hoorde bij een ander Google-account).
- Bing Webmaster Tools: aanmelden door Search Console te importeren.
- Testen of mail aan info@proudkids.nl en mail@proudkids.nl aankomt.
- Op 7 en 8 december komen twee artikelen over zindelijkheid kort na elkaar (`s-nachts-zindelijk-worden` en `tijd-voor-zindelijkheid`). Nakijken of ze elkaar niet herhalen en naar elkaar verwijzen.

## De robot op de server

- Hetzner-server van de eigenaar (naam ubuntu-4gb-fsn1-2; hij logt in met ssh vanaf zijn MacBook, in de terminal van VS Code). Zijn tweede server, iq-ads-agent, is voor ander werk.
- Map `~/artikelrobot`: één kloon per site (`proudkids/`, `energieverstand/`), deploy key per site (bij GitHub onder Settings > Deploy keys, met schrijfrecht), API-sleutels in `~/artikelrobot/.env`. Deze site gebruikt de algemene `ANTHROPIC_API_KEY`; een eigen sleutel kan als `ANTHROPIC_API_KEY_PROUDKIDS`.
- Gestart door cron (tijden in UTC, dus in de wintertijd een uur vroeger dan Nederlandse tijd): nieuw ma/wo/vr 11:07, herzien di/do/za/zo 11:37, bijwerken zo 11:52, Daisycon elke nacht 4:43.
- Daisycon: Client ID en secret in `~/artikelrobot/.env` (`DAISYCON_CLIENT_ID`, `DAISYCON_CLIENT_SECRET`), tokens in `~/artikelrobot/daisycon-tokens.json`. Het refresh-token werkt 30 dagen en wordt elke nacht vernieuwd; draait het script langer dan 30 dagen niet, dan opnieuw koppelen met `~/artikelrobot/venv/bin/python ~/artikelrobot/proudkids/tools/robot/daisycon.py koppel`. Log: `~/artikelrobot/logs/daisycon.log`. Het script bedient beide sites.
- Installeren of de planning bijwerken: `bash <(curl -fsSL https://raw.githubusercontent.com/mdl86/proudkids-artikelen/main/tools/robot/installeer.sh)`; het script laat daarna de planning zien. Het installeert de robot voor beide sites.
- Met de hand: `~/artikelrobot/draai.sh proudkids <nieuw|herzien|bijwerken>` (met `--proef` om niets te publiceren). Log: `~/artikelrobot/logs/proudkids.log`.
- De code van de robot is gelijk aan die in `mdl86/energieverstand-artikelen`; wijzig hem in beide mappen.

## Onbekend

- Welke adverteerder achter campagne 16616 zit; de eerste nachtelijke run zet de naam in `banners.json` en `AFFILIATE.md`.
- Of de Daisycon-koppeling werkt zoals verwacht: het script is gebouwd op de documentatie van Daisycon, maar nog niet met echte gegevens gedraaid. Welke statuswaarden Daisycon gebruikt voor goedgekeurde aanmeldingen, staat na de eerste run in het log.

- Of mail aan info@proudkids.nl en mail@proudkids.nl goed aankomt bij mijn.host.
- Of Google de sitemap inmiddels heeft gelezen.
- Vanaf hier niet te zien: of de cron-regels op de server nog zo staan (`crontab -l | grep artikelrobot`) en of er al een eigen `ANTHROPIC_API_KEY_PROUDKIDS` in `.env` staat.
