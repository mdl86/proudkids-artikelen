# Status proudkids.nl

Lees dit eerst in elk gesprek over deze site. Werk het bij aan het eind van een gesprek waarin iets is veranderd: zet de datum bovenaan, pas de regels aan die niet meer kloppen, en zet wat je niet zeker weet onder "Onbekend". Geen wachtwoorden, sleutels of persoonsgegevens in dit bestand: de map is openbaar.

Laatst bijgewerkt: 4 december 2026.

## De site

- Adres: https://proudkids.nl. Nederlandstalige informatiesite voor ouders: zwangerschap, baby, peuter, kleuter, schoolkids.
- Tot 30 november 2026 stond de site bij JouwWeb (met artikelen van de vorige eigenaren). JouwWeb is opgezegd. Op 30 november verhuisd naar mijn.host (Starter-pakket, gedeeld met zwolsblond.nl en energieverstand.nl), nameservers van mijn.host, https via Let's Encrypt.
- WordPress, sitetaal Nederlands, tijdzone Amsterdam, adressen in de vorm `/titel/`, ondertitel "Informatie over kinderen".
- Thema: Proudkids 1.0.0 (bron in `wordpress/thema/`). Bij het activeren zette het thema de 18 oude JouwWeb-artikelen erop (met hun foto's, nu in de eigen mediabibliotheek) en maakte het 301-doorverwijzingen van alle oude JouwWeb-adressen (`/baby/2463523_babyvoeding` → `/babyvoeding/`, `/baby-s` → `/baby/`, `/<categorie>/blogs` → `/<categorie>/`). Oude inhoud staat in `wordpress/thema/inc/oud.json`.
- Plugins: Proudkids – artikelen ophalen 1.2.0 (bron in `wordpress/plugin/`, accepteert alleen foto's van images.pexels.com), LiteSpeed Cache, Site Kit by Google, Complianz, WP Consent API, Imunify Security.
- Contact op de site: info@proudkids.nl. Geen naam, bedrijfsnaam, adres of KVK-nummer op de site. In Complianz staat als eigenaar alleen "Proudkids" en als adres alleen "Nederland".
- Medische disclaimer in de footer en de pagina "Geen medisch advies".
- Mail van WordPress (zoals een wachtwoordreset) komt bij de eigenaar in de spam terecht.
- Na een wijziging op de site: cache van LiteSpeed legen (LiteSpeed Cache > Toolbox > Alles opschonen).

## Zoekmachines en statistieken

- Google Search Console onder het Google-account mail@proudkids.nl (info@proudkids.nl is een oud Google-account van de vorige eigenaren; daar kan de eigenaar niet bij). Domein-eigendom geverifieerd met een CNAME-record bij mijn.host (`bp4eomhqqkch` → googlehosted). Die CNAME moet blijven staan. De historie sinds 2016 is zichtbaar. Sitemap `https://proudkids.nl/wp-sitemap.xml` ingediend op 30 november 2026; gaf eerst "Kan niet ophalen" (verhuizing), later nakijken.
- Google Analytics (GA4 "Proudkids.nl", G-0DVMBNF8QK, onder mail@proudkids.nl) via Site Kit, gekoppeld op 4 december 2026. Complianz-cookiemelding (EU). Toestemmingsmodus in Site Kit aan, met WP Consent API: Analytics staat standaard op 'geweigerd' tot akkoord.

## Hoe artikelen op de site komen

1. De artikelrobot `tools/robot/robot.py` draait op de Hetzner-server van de eigenaar (naam ubuntu-4gb-fsn1-2; hij logt in met ssh vanaf zijn MacBook, in de terminal van VS Code; zijn andere server iq-ads-agent is voor ander werk). Map `~/artikelrobot`, één kloon per site, deploy key per site, API-sleutels in `~/artikelrobot/.env` (deze site gebruikt de algemene `ANTHROPIC_API_KEY`).
2. Per artikel: Haiku zoekt bronnen (alleen de domeinen in `tools/robot/robot.json`), het script haalt de pagina's zelf op, Sonnet schrijft, een tweede Sonnet controleert en geeft alleen wijzigingen terug (`tools/robot/controle.md`), daarna `tools/nieuw_artikel.py`, commit en push naar `main`. Verslag per run in `tools/robot/logboek.txt`, op de server in `~/artikelrobot/logs/proudkids.log`.
3. Planning in cron (tijden in UTC): nieuw artikel ma/wo/vr 11:07 (volgende onderwerp uit `ONDERWERPEN.md`), herziening van een oud artikel di/do/za/zo 11:37 (volgorde in `HERZIEN.md`), bijwerken van artikelen ouder dan 90 dagen zo 11:52.
4. De plugin op de site haalt elk uur op, en direct na een push. Een herzien oud artikel vervangt de oude versie op hetzelfde adres.
5. Installeren of de planning bijwerken: `bash <(curl -fsSL https://raw.githubusercontent.com/mdl86/proudkids-artikelen/main/tools/robot/installeer.sh)`. Met de hand: `~/artikelrobot/draai.sh proudkids <nieuw|herzien|bijwerken>` (met `--proef` om niets te publiceren). De robot-code is gelijk aan die in `mdl86/energieverstand-artikelen`; wijzig hem in beide mappen.
6. Er is geen geplande taak in de cloud voor deze site.

Regels voor de inhoud: `REDACTIE.md`, `SJABLONEN.md`. Toegestane affiliatelinks: `AFFILIATE.md` (leeg = geen links).

## Artikelen

- Herzien met bronnen (uit de 18 oude): borstvoeding-afbouwen-liefdevol-en-op-jouw-tempo, kleutergedrag, peuter-eet-niet-paniek-nee-hoor-dit-helpt-echt, zelfvertrouwen-stimuleren (30 nov), hippe-babynamen (1 dec), best-getest-kinderwagens (3 dec).
- Concepten van eerdere herzieningen in `concepten/` (de robot controleert die eerst): babyuitzet, babyvoeding, een-slaapritme-opbouwen-voor-je-baby, gentle-parenting, kleuter-ontwikkeling, krampjes-herkennen-en-verlichten, peuter-slaapt-slecht-en-jij-dus-ook-hier-vind-je-rust, peuters-dealen-met-driftbuien.
- Nog helemaal te herzien: 5x-verantwoorde-traktaties, de-10-leukste-gratis-uitjes-met-kinderen-in-nederland, de-leukste-babykamertrends-van-2025, tijd-voor-zindelijkheid.
- Nieuw: kinderopvangtoeslag-2027 (2 dec), aanvullend-geboorteverlof (4 dec).

## Geld

- Nog geen inkomsten. `AFFILIATE.md` is leeg, dus er staan geen affiliatelinks in artikelen.
- Affiliate (Daisycon, eventueel Awin of Impact) aanvragen bij ongeveer tien artikelen. Goedgekeurde links gaan in `AFFILIATE.md`.
- In de oude JouwWeb-artikelen stonden winkellinks van de vorige eigenaren (bol.com, Etos en andere) zonder affiliatecode. Bij het herzien verdwijnen die, omdat ze niet in `AFFILIATE.md` staan.
- AdSense: later, net als bij energieverstand. Dan is een door Google gecertificeerde cookiemelding nodig (bij Complianz een betaald pakket).
- Kosten: de robot gebruikt de Claude-API met de eigen sleutel van deze site. Ruwweg een paar tientallen centen per nieuw artikel en minder per herziening; precies te zien in console.anthropic.com. Hosting via het Starter-pakket van mijn.host.

## Open

- Foto's bij nieuwe artikelen: Pexels geeft geen nieuwe API-sleutels uit, dus nieuwe artikelen krijgen de standaardillustratie. Mogelijk alternatief: Pixabay (vergt een aanpassing van plugin en robot).
- Sitemap in Search Console nakijken (werd hij gelezen?).
- Oude TXT-record `google-site-verification=WxUCeujLx…` in de DNS mag weg (hoorde bij een ander Google-account).
- Bing Webmaster Tools: aanmelden door Search Console te importeren.
- Affiliate aanvragen bij ongeveer tien artikelen.

## Onbekend

- Of mail aan info@proudkids.nl en mail@proudkids.nl goed aankomt bij mijn.host.
