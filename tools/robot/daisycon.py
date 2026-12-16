#!/usr/bin/env python3
"""Daisycon-koppeling voor de artikelrobot.

  daisycon.py koppel       eenmalig: inloggen bij Daisycon en de sleutels op de server bewaren
  daisycon.py bijwerken    elke nacht: goedgekeurde campagnes en banners ophalen voor elke site
                           in ~/artikelrobot, AFFILIATE.md en banners.json bijwerken en pushen
  daisycon.py test         laat zien wat er gevonden wordt, zonder iets te wijzigen
  daisycon.py rapport      weekoverzicht naar de privé-map ~/artikelrobot/rapport (maandag via cron),
                           en om 8:00 (Amsterdam) als mail via energieverstand.nl naar de ontvangers
                           die in WordPress zijn ingesteld (Gereedschap > Artikelen ophalen)

Client ID en secret staan in ~/artikelrobot/.env (DAISYCON_CLIENT_ID, DAISYCON_CLIENT_SECRET),
de tokens in ~/artikelrobot/daisycon-tokens.json. Niets daarvan komt in GitHub.
"""
import base64
import datetime
import re
import getpass
import hashlib
import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

import requests

MAP = Path.home() / "artikelrobot"
ENV = MAP / ".env"
TOKENS = MAP / "daisycon-tokens.json"
LOG = MAP / "logs" / "daisycon.log"
SITES = ["proudkids", "energieverstand", "welkvakantiepark"]

LOGIN = "https://login.daisycon.com/oauth"
REDIRECT = "https://login.daisycon.com/oauth/cli"
CLIENT_ID = "98db8280-4adf-439a-b30a-d869b30aeedc"  # app "Artikelrobot" in Daisycon
API = "https://services.daisycon.com"

BEGIN = "<!-- daisycon: begin (automatisch bijgewerkt, niet met de hand wijzigen) -->"
EIND = "<!-- daisycon: eind -->"


def log(tekst):
    regel = f"{time.strftime('%Y-%m-%d %H:%M')} {tekst}"
    print(regel)
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a", encoding="utf-8") as f:
            f.write(regel + "\n")
    except OSError:
        pass


# ---------- sleutels en tokens ----------

def env_lezen():
    waarden = {}
    if ENV.exists():
        for r in ENV.read_text(encoding="utf-8").splitlines():
            if "=" in r and not r.lstrip().startswith("#"):
                k, v = r.split("=", 1)
                waarden[k.strip()] = v.strip()
    return waarden


def env_toevoegen(k, v):
    with ENV.open("a", encoding="utf-8") as f:
        f.write(f"{k}={v}\n")
    os.chmod(ENV, 0o600)


def env_wissen(*sleutels):
    if ENV.exists():
        regels = [r for r in ENV.read_text(encoding="utf-8").splitlines()
                  if r.split("=", 1)[0].strip() not in sleutels]
        ENV.write_text("\n".join(regels) + "\n", encoding="utf-8")
        os.chmod(ENV, 0o600)


def client():
    e = env_lezen()
    cid, geheim = e.get("DAISYCON_CLIENT_ID"), e.get("DAISYCON_CLIENT_SECRET")
    if not (cid and geheim):
        sys.exit("Daisycon is nog niet gekoppeld. Draai eerst: daisycon.py koppel")
    return cid, geheim


def tokens_bewaren(t):
    t["bewaard_op"] = int(time.time())
    TOKENS.write_text(json.dumps(t), encoding="utf-8")
    os.chmod(TOKENS, 0o600)


def koppel():
    # Altijd opnieuw vragen: een verkeerd bewaard secret is de meest voorkomende fout.
    env_wissen("DAISYCON_CLIENT_ID", "DAISYCON_CLIENT_SECRET")
    cid = CLIENT_ID  # staat vast; de Client ID is niet geheim
    while True:
        geheim = getpass.getpass("Plak het Client secret en druk Enter (je ziet niets verschijnen): ").strip()
        if not geheim or "*" in geheim or geheim == cid:
            print("Dat is niet het secret. In Daisycon: Genereer client secret, Opslaan, en dan het secret kopiëren.")
        elif geheim.startswith("def502"):
            print("Dat is een code van de inlogpagina, niet het secret. Kopieer het secret uit de app in Daisycon.")
        else:
            break
    env_toevoegen("DAISYCON_CLIENT_ID", cid)
    env_toevoegen("DAISYCON_CLIENT_SECRET", geheim)

    verifier = secrets.token_urlsafe(64)[:96]
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    url = f"{LOGIN}/authorize?" + urlencode({
        "response_type": "code", "client_id": cid, "redirect_uri": REDIRECT, "code_challenge": challenge,
    })
    print("\n1. Open dit adres in je browser en log in bij Daisycon:\n")
    print(url)
    print("\n2. Kies het account en sta de koppeling toe.")
    while True:
        code = input("3. Daisycon toont daarna een code op het scherm. Kopieer die, plak hem hier en druk Enter: ").strip()
        if code.startswith("http"):
            print("Dat is het adres. Open het in Chrome, klik op Grant access en plak de code die dan verschijnt.")
        elif code and code != cid:
            break
        else:
            print("Dat is de Client ID. Plak de code die Daisycon na Grant access laat zien.")

    gegevens = {"grant_type": "authorization_code", "redirect_uri": REDIRECT, "client_id": cid,
                "client_secret": geheim, "code": code, "code_verifier": verifier}
    r = requests.post(f"{LOGIN}/access-token", data=gegevens, timeout=30)
    if r.status_code == 401 and "invalid_client" in r.text:
        # Bij PKCE accepteert Daisycon de koppeling mogelijk ook zonder secret.
        r = requests.post(f"{LOGIN}/access-token", data={k: v for k, v in gegevens.items() if k != "client_secret"}, timeout=30)
        if r.status_code == 200 and "refresh_token" in r.text:
            env_wissen("DAISYCON_CLIENT_SECRET")
            env_toevoegen("DAISYCON_CLIENT_SECRET", "-")
    if r.status_code != 200 or "refresh_token" not in r.text:
        if "invalid_client" in r.text:
            print("\nHet Client secret klopt niet. In Daisycon: Genereer client secret, daarna rechtsonder op Opslaan klikken, en dan dat secret plakken.")
        sys.exit(f"Koppelen mislukt ({r.status_code}): {r.text[:300]}")
    tokens_bewaren(r.json())
    print("\nGekoppeld. De sleutels staan op deze server; ze worden elke nacht vernieuwd.")
    test()


def token():
    if not TOKENS.exists():
        sys.exit("Daisycon is nog niet gekoppeld. Draai eerst: daisycon.py koppel")
    t = json.loads(TOKENS.read_text(encoding="utf-8"))
    if time.time() - t.get("bewaard_op", 0) < 25 * 60:
        return t["access_token"]
    cid, geheim = client()
    gegevens = {"grant_type": "refresh_token", "client_id": cid, "client_secret": geheim,
                "refresh_token": t["refresh_token"], "redirect_uri": REDIRECT}
    if geheim == "-":
        del gegevens["client_secret"]
    r = requests.post(f"{LOGIN}/access-token", data=gegevens, timeout=30)
    if r.status_code != 200 or "refresh_token" not in r.text:
        log(f"FOUT vernieuwen token ({r.status_code}): {r.text[:200]}. Opnieuw koppelen: daisycon.py koppel")
        sys.exit(1)
    nieuw = r.json()
    tokens_bewaren(nieuw)  # een refresh token werkt maar één keer: meteen bewaren
    return nieuw["access_token"]


# ---------- API ----------

class Api:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {token()}"
        self.s.headers["Accept"] = "application/json"

    def get(self, pad, **params):
        r = self.s.get(API + pad, params=params, timeout=60)
        if r.status_code == 204:
            return []
        if r.status_code != 200:
            raise RuntimeError(f"{pad}: {r.status_code} {r.text[:200]}")
        return r.json()

    def post(self, pad, **params):
        r = self.s.post(API + pad, params=params, timeout=60)
        if r.status_code not in (200, 201, 204):
            raise RuntimeError(f"{pad}: {r.status_code} {r.text[:200]}")
        return r.json() if r.text.strip() else {}

    def alles(self, pad, **params):
        uit, pagina = [], 1
        while pagina <= 50:
            deel = self.get(pad, page=pagina, per_page=100, **params)
            if isinstance(deel, dict):
                deel = deel.get("results", [])
            uit.extend(deel)
            if len(deel) < 100:
                break
            pagina += 1
        return uit


def domein(url):
    h = (urlparse(url if "//" in url else "https://" + url).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


def zoek_media(api, pid, site_url):
    """Alle media van deze site, de actieve en goedgekeurde eerst."""
    d = domein(site_url)
    gevonden = []
    for m in api.alles(f"/publishers/{pid}/media"):
        velden = " ".join(str(m.get(k) or "") for k in ("location", "name")).lower()
        if d in velden or d.split(".")[0] in velden.replace(" ", ""):
            gevonden.append(m)
    gevonden.sort(key=lambda m: (str(m.get("status")).lower() != "active",
                                 not is_goedgekeurd(m.get("approval_status")), -int(m.get("id") or 0)))
    return gevonden


def netjes(url, mid, plek):
    """Daisycon geeft //host/...-adressen met invulplekken; maak er een volledig https-adres van."""
    url = (url or "").replace("&amp;", "&").strip()
    if url.startswith("//"):
        url = "https:" + url
    for ph in ("#MEDIA_ID#", "%23MEDIA_ID%23"):
        url = url.replace(ph, str(mid))
    for ph in ("#SUB_ID#", "%23SUB_ID%23"):
        url = url.replace(ph, plek)
    return url if "#" not in url else ""


def voor_land(naam, winkel, landen):
    """(NL) of (BE) in de naam, of een .nl/.be-winkel. Zonder landcode in de naam: op de winkel afgaan."""
    import re
    codes = re.findall(r"\(([A-Z]{2}(?:/[A-Z]{2})*)\)", naam)
    if codes:
        return any(c in landen for groep in codes for c in groep.split("/"))
    tld = domein(winkel).rsplit(".", 1)[-1].upper() if winkel else ""
    return tld in landen or len(tld) != 2  # .com, .eu en dergelijke tellen mee (zoals bol.com); buitenlandse landextensies niet


def is_goedgekeurd(status):
    return str(status or "").lower() in ("approved", "active", "goedgekeurd", "1")


def ophalen(api, pid, site_url, landen=("NL", "BE"), voorkeur=()):
    """Geeft (media, programma's, banners) of (media/None, None, None) als er (nog) niets is."""
    kandidaten = zoek_media(api, pid, site_url)
    if not kandidaten:
        return None, None, None
    m, abonnementen = kandidaten[0], None
    for k in kandidaten:
        try:
            abonnementen = api.alles(f"/publishers/{pid}/media/{k['id']}/subscriptions")
            m = k
            break
        except RuntimeError as fout:
            log(f"{domein(site_url)}: media {k['id']} overgeslagen ({k.get('status')}, {k.get('approval_status')}): {str(fout)[:80]}")
    if abonnementen is None:
        return m, [], []
    mid = m["id"]
    statussen = sorted({str(a.get("status")) for a in abonnementen})
    goed = set()
    for a in abonnementen:
        if is_goedgekeurd(a.get("status")):
            ids = a.get("program_ids") or []
            for i in (ids if isinstance(ids, list) else [ids]):
                try:
                    goed.add(int(i))
                except (TypeError, ValueError):
                    pass
    log(f"{domein(site_url)}: media {mid}, {len(abonnementen)} aanmeldingen (statussen: {', '.join(statussen) or 'geen'}), {len(goed)} goedgekeurd")

    advertenties = api.alles(f"/publishers/{pid}/material/ads", subscribed_only="true",
                             media_id=mid, placeholder_media_id=mid)
    per_programma, banners = {}, []
    for ad in advertenties:
        klik = netjes(ad.get("click_url"), mid, "artikel")
        q = parse_qs(urlparse(klik).query)
        try:
            si = int(q.get("si", ["0"])[0])
        except ValueError:
            continue
        if not klik.startswith("https://") or q.get("wi", [""])[0] != str(mid) or (goed and si not in goed):
            continue
        per_programma.setdefault(si, klik)
        b, h = int(ad.get("width") or 0), int(ad.get("height") or 0)
        beeld = netjes(ad.get("ad_url"), mid, "homepage")
        vorm = ("breed" if b >= 600 and h and b / h >= 3 else
                "blok" if 250 <= b <= 336 and 200 <= h <= 300 else "")
        if vorm and beeld.startswith("https://") and str(ad.get("type", "")).startswith("image/"):
            banners.append({"programma_id": si, "advertentie_id": int(ad.get("id") or 0), "vorm": vorm,
                            "link": netjes(ad.get("click_url"), mid, "homepage"),
                            "beeld": beeld, "breedte": b, "hoogte": h,
                            "bijgewerkt": ad.get("last_modified") or ""})

    programmas = []
    for si, klik in sorted(per_programma.items()):
        try:
            p = api.get(f"/publishers/{pid}/programs/{si}")
        except RuntimeError as fout:
            log(f"programma {si} niet op te halen: {fout}")
            p = {}
        if isinstance(p, list):
            p = p[0] if p else {}
        if str(p.get("status") or "").lower() in ("inactive", "paused", "stopped", "closed", "ended", "0"):
            log(f"programma {si} overgeslagen: status {p.get('status')}")
            continue
        naam = (p.get("name") or f"Programma {si}").replace("|", "/").strip()
        if not voor_land(naam, p.get("display_url") or "", landen):
            log(f"  overgeslagen (ander land): {naam}")
            continue
        omschrijving = " ".join(str(p.get(k) or "") for k in ("description", "short_description", "category_name"))
        programmas.append({"id": si, "naam": naam, "winkel": p.get("display_url") or "", "link": klik,
                           "omschrijving": " ".join(re.sub(r"<[^>]+>", " ", omschrijving).split())[:700]})
    namen = {p["id"]: p["naam"] for p in programmas}
    banners = [dict(b, programma=namen[b["programma_id"]]) for b in banners if b["programma_id"] in namen]
    # Per campagne en per vorm één banner: een voorkeursbanner, anders de nieuwste, dan de maat die het best past
    # (breed: zo dicht mogelijk bij 960 breed; blok: zo dicht mogelijk bij 300x250).
    def maat(b):
        return -abs(b["breedte"] - 960) if b["vorm"] == "breed" else -abs(b["breedte"] - 300) - abs(b["hoogte"] - 250)
    beste = {}
    for b in sorted(banners, key=lambda b: (b["advertentie_id"] in voorkeur, b["bijgewerkt"], maat(b)), reverse=True):
        beste.setdefault((b["programma_id"], b["vorm"]), b)
    banners = sorted(beste.values(), key=lambda b: (b["vorm"], b["programma"]))
    m["_feeds"] = productfeeds(api, pid, mid, {p["id"]: p["naam"] for p in programmas})
    return m, programmas, banners


def productfeeds(api, pid, mid, namen):
    """Adressen van de productfeeds van goedgekeurde campagnes (alleen op de server bewaard)."""
    try:
        feeds = api.alles(f"/publishers/{pid}/productfeeds.v2/program", media_id=mid,
                          placeholder_media_id=mid, placeholder_subid="prijzen")
    except RuntimeError as fout:
        log(f"productfeeds niet op te halen: {str(fout)[:120]}")
        return []
    uit = []
    for f in feeds:
        try:
            prog = int(f.get("program_id") or 0)
        except (TypeError, ValueError):
            continue
        taal = str(f.get("language_code") or "nl").lower()
        if prog in namen and taal in ("nl", "") and f.get("url"):
            uit.append({"programma_id": prog, "winkel": namen[prog], "url": netjes(f["url"], mid, "prijzen"),
                        "producten": f.get("products")})
    log(f"  {len(uit)} productfeeds")
    return uit


# ---------- bestanden in de site-map ----------

def affiliate_tekst(oud, programmas):
    regels = [BEGIN] + [f"{p['naam']} | Daisycon | {p['link']} | winkel: {p['winkel'] or 'zie link'}"
                        for p in programmas] + [EIND]
    blok = "\n".join(regels)
    if BEGIN in oud and EIND in oud:
        voor, rest = oud.split(BEGIN, 1)
        return voor + blok + rest.split(EIND, 1)[1]
    return oud.rstrip("\n") + "\n\n" + blok + "\n"


# ---------- prijstabellen uit productfeeds ----------

P_BEGIN, P_EIND = "<!-- prijzen:begin -->", "<!-- prijzen:eind -->"
MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september",
           "oktober", "november", "december"]


def feed_producten(feed):
    """Downloadt een feed (hooguit één keer per dag) en geeft een korte lijst producten terug."""
    import re
    cache = MAP / "feeds" / f"{feed['programma_id']}.json"
    cache.parent.mkdir(exist_ok=True)
    if cache.exists() and time.time() - cache.stat().st_mtime < 20 * 3600:
        return json.loads(cache.read_text(encoding="utf-8"))
    url = feed["url"]
    if "type=" not in url:
        url += ("&" if "?" in url else "?") + "type=JSON"
    r = requests.get(url, timeout=300)
    r.raise_for_status()
    producten = []

    def veld(d, *namen):
        for n in namen:
            for k, v in d.items():
                if k.lower() == n and v not in (None, "", [], {}):
                    return v
        return None

    def verzamel(o):
        if isinstance(o, dict):
            info = o.get("product_info") if isinstance(o.get("product_info"), dict) else o
            titel, link, prijs = veld(info, "title", "name"), veld(info, "link", "url", "deeplink"), veld(info, "price")
            if titel and link and prijs:
                try:
                    bedrag = float(str(prijs).replace(",", "."))
                except ValueError:
                    bedrag = 0
                voorraad = str(veld(info, "in_stock", "stock") or "true").lower()
                if bedrag > 0 and voorraad not in ("false", "0", "no"):
                    link = str(link).replace("&amp;", "&")
                    link = "https:" + link if link.startswith("//") else link
                    producten.append({"titel": str(titel)[:120], "link": link, "prijs": bedrag,
                                      "merk": str(veld(info, "brand") or "")[:40]})
                return
            for v in o.values():
                verzamel(v)
        elif isinstance(o, list):
            for v in o:
                verzamel(v)

    try:
        verzamel(r.json())
    except ValueError:
        import xml.etree.ElementTree as ET
        for el in ET.fromstring(r.content).iter():
            kids = {c.tag.lower(): (c.text or "").strip() for c in el}
            if kids.get("title") and kids.get("link") and kids.get("price"):
                verzamel(kids)
    cache.write_text(json.dumps(producten, ensure_ascii=False), encoding="utf-8")
    return producten


def prijzen_regels(map_):
    import re
    bestand = map_ / "PRIJZEN.md"
    if not bestand.exists():
        return []
    uit = []
    for r in bestand.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*\d+\.\s+(.*)", r)
        if m and "|" in m.group(1):
            d = [x.strip() for x in m.group(1).split("|")]
            termen = [x.strip().lower() for x in d[1].split(",") if x.strip()]
            minimum = float(d[2]) if len(d) > 2 and d[2].replace(".", "").isdigit() else 0
            uit.append((d[0], termen, minimum))
    return uit


def prijzen_blok(producten, mid):
    from html import escape
    vandaag = time.localtime()
    datum = f"{vandaag.tm_mday} {MAANDEN[vandaag.tm_mon - 1]} {vandaag.tm_year}"
    def euro(x):
        return "€ " + f"{x:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    rijen = "".join(
        f"<tr><td>{escape(p['titel'])}</td><td>{escape(p['winkel'])}</td><td>{euro(p['prijs'])}</td>"
        f"<td><a href=\"{escape(p['link'])}\" rel=\"sponsored nofollow noopener\" target=\"_blank\">Bekijk bij {escape(p['winkel'])}</a></td></tr>"
        for p in producten)
    return (f"{P_BEGIN}\n<!-- wp:html -->\n<div class=\"ev-prijzen\"><p class=\"ev-prijzen__titel\"><strong>Prijzen bij webwinkels</strong></p>"
            f"<figure class=\"wp-block-table\"><table><thead><tr><th>Product</th><th>Winkel</th><th>Prijs</th><th></th></tr></thead>"
            f"<tbody>{rijen}</tbody></table></figure>"
            f"<p class=\"ev-klein\">Prijzen opgehaald op {datum} uit de productinformatie van de winkels. Ze kunnen inmiddels anders zijn. "
            f"Wij hebben deze producten niet getest. Koop je via een van deze links, dan krijgen wij mogelijk een vergoeding.</p></div>\n"
            f"<!-- /wp:html -->\n{P_EIND}")


def blok_plaatsen(inhoud, blok):
    import re
    if P_BEGIN in inhoud and P_EIND in inhoud:
        voor, rest = inhoud.split(P_BEGIN, 1)
        return voor + blok + rest.split(P_EIND, 1)[1]
    for anker in ('<!-- wp:heading -->\n<h2 class="wp-block-heading">Veelgestelde vragen',
                  '<!-- wp:group {"className":"ev-bronnen"}'):
        if anker in inhoud:
            i = inhoud.index(anker)
            return inhoud[:i] + blok + "\n\n" + inhoud[i:]
    return inhoud + "\n\n" + blok


def prijzen_bijwerken(map_, feeds, naam):
    """Ververst de prijstabellen uit PRIJZEN.md: op maandag, of als een tabel nog ontbreekt."""
    regels = prijzen_regels(map_)
    if not regels or not feeds:
        return
    maandag = time.strftime("%u") == "1"
    alle = None
    index_pad = map_ / "index.json"
    index = json.loads(index_pad.read_text(encoding="utf-8"))
    gewijzigd = 0
    for slug, termen, minimum in regels:
        pad = map_ / "artikelen" / f"{slug}.json"
        if not pad.exists():
            continue
        art = json.loads(pad.read_text(encoding="utf-8"))
        if P_BEGIN in art["inhoud"] and not maandag:
            continue
        if alle is None:
            alle = []
            for f in feeds:
                try:
                    alle += [dict(p, winkel=f["winkel"].replace(" (NL)", "").replace(" (BE-NL)", ""),
                                  programma_id=f["programma_id"]) for p in feed_producten(f)]
                except Exception as fout:
                    log(f"  feed {f['winkel']} mislukt: {fout.__class__.__name__}")
        passend = [p for p in alle if p["prijs"] >= minimum and any(t in p["titel"].lower() for t in termen)
                   and p["link"].startswith("https://") and "#" not in p["link"]]
        passend.sort(key=lambda p: p["prijs"])
        # Spreiding over de prijsklassen, zes in totaal; bij meer winkels hooguit drie per winkel.
        gekozen, per_winkel = [], {}
        limiet = 6 if len({p["winkel"] for p in passend}) == 1 else 3
        if passend:
            stappen = [round(i * (len(passend) - 1) / 9) for i in range(10)]
            for i in dict.fromkeys(stappen):
                p = passend[i]
                if per_winkel.get(p["winkel"], 0) < limiet and p["titel"] not in {g["titel"] for g in gekozen}:
                    gekozen.append(p)
                    per_winkel[p["winkel"]] = per_winkel.get(p["winkel"], 0) + 1
                if len(gekozen) == 6:
                    break
        if not gekozen:
            if P_BEGIN not in art["inhoud"]:
                continue
            nieuw = blok_plaatsen(art["inhoud"], f"{P_BEGIN}\n{P_EIND}")
        else:
            nieuw = blok_plaatsen(art["inhoud"], prijzen_blok(gekozen, 0))
        if nieuw == art["inhoud"]:
            continue
        art["inhoud"] = nieuw
        art["versie"] = int(art.get("versie", 1)) + 1
        pad.write_text(json.dumps(art, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        for r in index:
            if r.get("slug") == slug:
                r["versie"] = art["versie"]
        gewijzigd += 1
        log(f"{naam}: prijstabel {slug}: {len(gekozen)} producten")
    if gewijzigd:
        index_pad.write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


# ---------- affiliatelinks bij bestaande vermeldingen ----------

def winkelnamen(programma, cfg):
    """Namen waaronder een winkel in een tekst kan staan: de naam zonder landcode, plus eigen aliassen uit robot.json."""
    import re
    kaal = re.sub(r"\s*\([^)]*\)", "", programma["naam"]).strip()
    namen = [kaal] + list(cfg.get("daisycon_aliassen", {}).get(programma["naam"], []))
    return [n for n in dict.fromkeys(namen) if len(n) >= 4]


def links_in_artikelen(map_, programmas, cfg, naam):
    """Zet een affiliatelink op de eerste vermelding van een goedgekeurde winkel in de lopende tekst (REDACTIE.md:
    alleen waar de winkel al genoemd wordt, hooguit 3 per artikel, niet in 'In het kort', koppen of bronnen) en haalt
    links weg van campagnes die niet meer in AFFILIATE.md staan. Geen AI: alleen bestaande woorden worden een link."""
    import re
    from html import escape
    toegestaan = {p["link"] for p in programmas}
    index_pad = map_ / "index.json"
    index = json.loads(index_pad.read_text(encoding="utf-8"))
    gewijzigd = 0
    for pad in sorted((map_ / "artikelen").glob("*.json")):
        art = json.loads(pad.read_text(encoding="utf-8"))
        if art.get("status") != "publish":
            continue
        inhoud = oud = art["inhoud"]
        # 1. verouderde affiliatelinks (buiten de prijstabel) weer gewone tekst maken
        prijs = re.search(re.escape(P_BEGIN) + ".*?" + re.escape(P_EIND), inhoud, re.S)
        def ontkoppel(m):
            if prijs and prijs.start() <= m.start() < prijs.end():
                return m.group(0)
            href = m.group(1).replace("&amp;", "&")
            return m.group(0) if href in toegestaan else m.group(2)
        inhoud = re.sub(r'<a href="([^"]+)" rel="sponsored nofollow"[^>]*>(.*?)</a>', ontkoppel, inhoud, flags=re.S)
        # 2. nieuwe links op bestaande vermeldingen
        bestaand = len(re.findall(r'rel="sponsored nofollow"', re.sub(re.escape(P_BEGIN) + ".*?" + re.escape(P_EIND), "", inhoud, flags=re.S)))
        for p in programmas:
            if bestaand >= 3 or p["link"] in inhoud.replace("&amp;", "&"):
                continue
            # Plekken waar geen link mag komen: In het kort, bronnen, prijstabel, koppen, samenvattingen en bestaande links.
            verboden = []
            for patroon in (r'<div class="wp-block-group ev-kort">.*?<!-- /wp:group -->',
                            r'<div class="wp-block-group ev-bronnen">.*?<!-- /wp:group -->',
                            re.escape(P_BEGIN) + ".*?" + re.escape(P_EIND),
                            r"<h[1-6][^>]*>.*?</h[1-6]>", r"<summary>.*?</summary>", r"<a\b[^>]*>.*?</a>", r"<[^>]+>"):
                verboden += [(m.start(), m.end()) for m in re.finditer(patroon, inhoud, re.S)]
            for n in winkelnamen(p, cfg):
                for m in re.finditer(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", inhoud):
                    if any(a <= m.start() < b for a, b in verboden):
                        continue
                    open_ = max(inhoud.rfind("<p", 0, m.start()), inhoud.rfind("<li", 0, m.start()),
                                inhoud.rfind("<td", 0, m.start()))
                    dicht = max(inhoud.rfind("</p>", 0, m.start()), inhoud.rfind("</li>", 0, m.start()),
                                inhoud.rfind("</td>", 0, m.start()))
                    if open_ <= dicht:  # alleen in lopende tekst
                        continue
                    link = f'<a href="{escape(p["link"])}" rel="sponsored nofollow">{m.group(0)}</a>'
                    inhoud = inhoud[:m.start()] + link + inhoud[m.end():]
                    bestaand += 1
                    log(f"{naam}: link naar {p['naam']} in {art['slug']}")
                    break
                else:
                    continue
                break
        if inhoud != oud:
            art["inhoud"] = inhoud
            art["versie"] = int(art.get("versie", 1)) + 1
            pad.write_text(json.dumps(art, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            for r in index:
                if r.get("slug") == art["slug"]:
                    r["versie"] = art["versie"]
            gewijzigd += 1
    if gewijzigd:
        index_pad.write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


# ---------- automatisch aanmelden bij passende campagnes ----------

AANGEMELD = MAP / "daisycon-aangemeld.json"


def aanmelden(api, pid, mid, cfg, naam):
    """Meldt de site op maandag aan bij hooguit `daisycon_aanmelden_per_week` nieuwe campagnes uit de categorieën in
    robot.json (`daisycon_categorieen`), alleen NL/BE en niet op de blokkadelijst. Campagnes met extra voorwaarden
    weigert Daisycon via de API; die blijven voor de eigenaar. Alles komt in het weekoverzicht."""
    categorieen = cfg.get("daisycon_categorieen") or []
    aantal = int(cfg.get("daisycon_aanmelden_per_week", 0))
    if not categorieen or not aantal or time.strftime("%u") != "1":
        return
    blokkade = [b.lower() for b in cfg.get("daisycon_blokkade", [])]
    landen = tuple(cfg.get("daisycon_landen", ["NL", "BE"]))
    al = set()
    for a in api.alles(f"/publishers/{pid}/media/{mid}/subscriptions"):
        for i in a.get("program_ids") or []:
            try:
                al.add(int(i))
            except (TypeError, ValueError):
                pass
    geschiedenis = json.loads(AANGEMELD.read_text(encoding="utf-8")) if AANGEMELD.exists() else []
    al |= {g["id"] for g in geschiedenis if g.get("site") == naam}
    kandidaten = []
    for c in categorieen:
        for p in api.alles(f"/publishers/{pid}/programs", category_id=c, media_id=mid):
            try:
                pid_ = int(p.get("id") or 0)
            except (TypeError, ValueError):
                continue
            pnaam = str(p.get("name") or "")
            if (not pid_ or pid_ in al or str(p.get("status") or "active").lower() not in ("active", "1")
                    or not voor_land(pnaam, p.get("display_url") or "", landen)
                    or any(b in pnaam.lower() for b in blokkade)):
                continue
            kandidaten.append((float(p.get("score") or 0) if not isinstance(p.get("score"), dict) else 0, pid_, pnaam))
    gedaan = 0
    for _, pid_, pnaam in sorted(kandidaten, reverse=True):
        if gedaan >= aantal:
            break
        try:
            api.post(f"/publishers/{pid}/programs/{pid_}/subscriptions/{mid}")
            uitslag = "aangemeld"
            gedaan += 1
        except RuntimeError as fout:
            uitslag = f"niet gelukt ({str(fout)[:80]})"
        geschiedenis.append({"site": naam, "id": pid_, "naam": pnaam, "datum": time.strftime("%Y-%m-%d"), "uitslag": uitslag})
        log(f"{naam}: aanmelden bij {pnaam}: {uitslag}")
    AANGEMELD.write_text(json.dumps(geschiedenis, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------- banner bij het onderwerp, en vaker tonen wat verdient ----------

TREFWOORDEN = "tools/robot/daisycon-trefwoorden.json"


def anthropic_sleutel(naam):
    env = {**env_lezen(), **os.environ}
    return env.get(f"ANTHROPIC_API_KEY_{naam.upper()}") or env.get("ANTHROPIC_API_KEY") or ""


def woorden_vragen(programma, cfg, naam):
    """Vraagt het kleine model één keer per campagne welke woorden in een artikel erop wijzen dat de lezer
    interesse heeft in wat deze winkel verkoopt. Lukt dat niet, dan alleen de winkelnaam."""
    reserve = [w.lower() for w in winkelnamen(programma, cfg)]
    sleutel = anthropic_sleutel(naam)
    if not sleutel:
        return reserve, "naam"
    vraag = (f"Website: {cfg.get('site')} (Nederlandstalige informatiesite).\n"
             f"Adverteerder: {programma['naam']} ({programma.get('winkel') or ''}).\n"
             f"Omschrijving: {programma.get('omschrijving') or '-'}\n\n"
             "Geef 10 tot 25 Nederlandse woorden of korte woordgroepen (kleine letters) die in een artikel op deze site "
             "staan als de lezer waarschijnlijk interesse heeft in wat deze adverteerder verkoopt. Specifiek, geen "
             "algemene woorden als 'kopen', 'prijs', 'kind', 'energie' of 'huis'. Alleen een JSON-lijst, niets anders.")
    try:
        r = requests.post("https://api.anthropic.com/v1/messages", timeout=60, headers={
            "x-api-key": sleutel, "anthropic-version": "2023-06-01", "content-type": "application/json"},
            json={"model": cfg.get("model_klein", "claude-haiku-5-5"), "max_tokens": 1200,
                  "messages": [{"role": "user", "content": vraag}]})
        r.raise_for_status()
        tekst = "".join(b.get("text", "") for b in r.json().get("content", []))
        try:
            lijst = json.loads(tekst[tekst.index("["):tekst.rindex("]") + 1])
        except ValueError:
            # Afgekapt of met uitleg eromheen: pak de losse woorden tussen aanhalingstekens.
            lijst = re.findall(r'"([^"\n]{3,40})"', tekst)
        if not lijst:
            raise ValueError("geen woorden in het antwoord")
        woorden = [str(w).strip().lower() for w in lijst if 3 <= len(str(w).strip()) <= 40][:25]
        return list(dict.fromkeys(reserve + woorden)), "model"
    except Exception as fout:
        log(f"{naam}: trefwoorden voor {programma['naam']} niet opgehaald ({fout.__class__.__name__}); alleen de naam")
        return reserve, "naam"


def trefwoorden(map_, programmas, cfg, naam):
    """Trefwoorden per campagne, bewaard in de map (openbaar, alleen woorden). Eigen woorden uit robot.json
    (`daisycon_trefwoorden`, op campagnenaam) gaan altijd mee. Een campagne met alleen de naam wordt de volgende
    nacht opnieuw geprobeerd."""
    pad = map_ / TREFWOORDEN
    bewaard = json.loads(pad.read_text(encoding="utf-8")) if pad.exists() else {}
    vandaag = time.strftime("%Y-%m-%d")
    for p in programmas:
        k = str(p["id"])
        oud = bewaard.get(k)
        # Alleen de naam (het model gaf niets bruikbaars): de volgende nacht opnieuw proberen.
        if not oud or (oud.get("bron") == "naam" and oud.get("datum", "") < vandaag):
            woorden, bron = woorden_vragen(p, cfg, naam)
            bewaard[k] = {"naam": p["naam"], "woorden": woorden, "bron": bron, "datum": vandaag}
            log(f"{naam}: trefwoorden voor {p['naam']}: {', '.join(woorden[:8])}{' ...' if len(woorden) > 8 else ''}")
    pad.write_text(json.dumps(bewaard, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    eigen = cfg.get("daisycon_trefwoorden", {})
    return {int(k): list(dict.fromkeys(v["woorden"] + [w.lower() for w in eigen.get(v["naam"], [])]))
            for k, v in bewaard.items()}


def onderwerp_scores(map_, programmas, woorden_per_programma):
    """Per gepubliceerd artikel: hoe goed past elke campagne? Telt hoe vaak de trefwoorden voorkomen;
    in titel en samenvatting telt een treffer drie keer.
    Een campagne telt alleen mee als een trefwoord in titel of samenvatting staat, of 6 keer of vaker in de tekst. Geeft {programma_id: {slug: score}}."""
    uit = {p["id"]: {} for p in programmas}
    for pad in sorted((map_ / "artikelen").glob("*.json")):
        art = json.loads(pad.read_text(encoding="utf-8"))
        if art.get("status") != "publish":
            continue
        kop = f" {art.get('titel', '')} {art.get('samenvatting', '')} ".lower()
        romp = " " + " ".join(re.sub(r"<[^>]+>", " ", art.get("inhoud", "")).split()).lower() + " "
        for p in programmas:
            in_kop = in_romp = 0
            for w in woorden_per_programma.get(p["id"], []):
                patroon = r"(?<![a-zà-ÿ0-9])" + re.escape(w) + r"(?![a-zà-ÿ0-9])"
                in_kop += 3 * len(re.findall(patroon, kop))
                in_romp += min(len(re.findall(patroon, romp)), 5)
            # Past alleen als het onderwerp in titel of samenvatting staat, of vaak genoeg in de tekst.
            if in_kop or in_romp >= 6:
                uit[p["id"]][art["slug"]] = min(in_kop + in_romp, 99)
    return uit


def gewichten(api, pid, mid, cfg, naam):
    """Zodra er genoeg kliks zijn (`daisycon_gewicht_min_kliks`, standaard 100 in 90 dagen): campagnes die per klik
    meer opleveren vaker tonen (gewicht 1 tot 5). Campagnes met minder dan 20 kliks: gewicht 2, zodat nieuwe
    campagnes een kans houden. Daarvoor: iedereen gewicht 1 (gelijk verdeeld)."""
    eind = datetime.date.today()
    stats = api.alles(f"/publishers/{pid}/statistics/program", start=str(eind - datetime.timedelta(days=90)),
                      end=str(eind), currency_code="EUR", media_id=mid)
    kliks = {int(s.get("program_id") or 0): float(s.get("click_raw") or 0) for s in stats}
    euro = {int(s.get("program_id") or 0): float(s.get("transaction_open_amount") or 0)
            + float(s.get("transaction_approved_amount") or 0) for s in stats}
    if sum(kliks.values()) < int(cfg.get("daisycon_gewicht_min_kliks", 100)):
        log(f"{naam}: nog te weinig kliks voor gewichten ({int(sum(kliks.values()))})")
        return {}
    epc = {k: euro[k] / kliks[k] for k in kliks if kliks[k] >= 20}
    hoogste = max(epc.values(), default=0)
    uit = {k: (1 + round(4 * v / hoogste) if hoogste > 0 else 1) for k, v in epc.items()}
    log(f"{naam}: gewichten " + ", ".join(f"{k}={v}" for k, v in sorted(uit.items())))
    return uit


def banners_verrijken(map_, api, pid, mid, programmas, banners, cfg, naam):
    try:
        woorden = trefwoorden(map_, programmas, cfg, naam)
        scores = onderwerp_scores(map_, programmas, woorden)
    except Exception as fout:
        log(f"{naam}: onderwerpkoppeling mislukt: {fout.__class__.__name__}: {str(fout)[:150]}")
        scores = {}
    try:
        gewicht = gewichten(api, pid, mid, cfg, naam)
    except Exception as fout:
        log(f"{naam}: gewichten mislukt: {fout.__class__.__name__}: {str(fout)[:150]}")
        gewicht = {}
    for b in banners:
        b["artikelen"] = scores.get(b["programma_id"], {})
        b["gewicht"] = gewicht.get(b["programma_id"], 2 if gewicht else 1)
    gekoppeld = sum(1 for p in programmas if scores.get(p["id"]))
    log(f"{naam}: {gekoppeld} van {len(programmas)} campagnes passen bij minstens één artikel")
    return banners


def git(map_, *args):
    return subprocess.run(["git", "-C", str(map_), *args], capture_output=True, text=True)


def bijwerken(alleen_kijken=False):
    if not alleen_kijken:
        try:
            rapport_sleutel()
        except Exception as fout:
            log(f"rapport-sleutel: fout {fout.__class__.__name__}")
    api = Api()
    pid = api.get("/publishers")[0]["id"]
    for naam in SITES:
        map_ = MAP / naam
        if not (map_ / ".git").exists():
            continue
        if not alleen_kijken:
            git(map_, "pull", "-q", "--rebase", "origin", "main")
        cfg = json.loads((map_ / "tools/robot/robot.json").read_text(encoding="utf-8"))
        site = cfg["site"]
        try:
            vandaag = time.strftime("%Y-%m-%d")
            voorkeur = tuple(v["id"] if isinstance(v, dict) else v for v in cfg.get("daisycon_banner_voorkeur", [])
                             if not isinstance(v, dict) or str(v.get("tot", "9999")) >= vandaag)
            m, programmas, banners = ophalen(api, pid, site, tuple(cfg.get("daisycon_landen", ["NL", "BE"])), voorkeur)
        except RuntimeError as fout:
            log(f"{naam}: FOUT {fout}")
            continue
        if m is None:
            log(f"{naam}: geen media bij Daisycon gevonden voor {site}")
            continue
        if not is_goedgekeurd(m.get("approval_status")) and not programmas:
            log(f"{naam}: media nog niet goedgekeurd door Daisycon ({m.get('approval_status')})")
            continue
        log(f"{naam}: {len(programmas)} campagnes, {sum(b['vorm'] == 'breed' for b in banners)} brede en "
            f"{sum(b['vorm'] == 'blok' for b in banners)} blokbanners")
        for p in programmas:
            log(f"  {p['naam']} ({p['winkel']})")
        if alleen_kijken:
            continue
        if not programmas:
            log(f"{naam}: geen campagnes gevonden; bestanden blijven zoals ze zijn")
            continue

        aff = map_ / "AFFILIATE.md"
        aff.write_text(affiliate_tekst(aff.read_text(encoding="utf-8"), programmas), encoding="utf-8")
        banners = banners_verrijken(map_, api, pid, m["id"], programmas, banners, cfg, naam)
        (map_ / "banners.json").write_text(json.dumps(banners, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        try:
            prijzen_bijwerken(map_, m.get("_feeds") or [], naam)
        except Exception as fout:  # prijzen mogen de rest nooit tegenhouden
            log(f"{naam}: prijzen bijwerken mislukt: {fout.__class__.__name__}: {str(fout)[:150]}")
        try:
            links_in_artikelen(map_, programmas, cfg, naam)
        except Exception as fout:
            log(f"{naam}: links in artikelen mislukt: {fout.__class__.__name__}: {str(fout)[:150]}")
        try:
            aanmelden(api, pid, m["id"], cfg, naam)
        except Exception as fout:
            log(f"{naam}: aanmelden mislukt: {fout.__class__.__name__}: {str(fout)[:150]}")
        git(map_, "add", "AFFILIATE.md", "banners.json", "artikelen", "index.json", TREFWOORDEN)
        if git(map_, "diff", "--cached", "--quiet").returncode == 0:
            log(f"{naam}: niets veranderd")
            continue
        git(map_, "commit", "-q", "-m", "Daisycon: campagnes en banners bijgewerkt")
        r = git(map_, "push", "-q", "origin", "HEAD:main")
        log(f"{naam}: " + ("gepusht" if r.returncode == 0 else f"FOUT bij pushen: {r.stderr[:200]}"))


def test():
    bijwerken(alleen_kijken=True)


# ---------- weekoverzicht (privé) ----------

def euro(x):
    return "€ " + f"{float(x or 0):,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".")


GSC_SLEUTEL = MAP / "gsc-sleutel.json"


def google_cijfers(site_url, start, eind, info=None):
    """Search Console: kliks, vertoningen en positie voor deze week en de week ervoor, plus kansen."""
    import datetime
    if not GSC_SLEUTEL.exists():
        return ["- Google: nog geen koppeling met Search Console (sleutel ontbreekt op de server)"]
    try:
        from google.oauth2 import service_account
        from google.auth.transport.requests import AuthorizedSession
    except ImportError:
        return ["- Google: pakket google-auth ontbreekt (installatiescript opnieuw draaien)"]
    os.chmod(GSC_SLEUTEL, 0o600)
    cred = service_account.Credentials.from_service_account_file(
        str(GSC_SLEUTEL), scopes=["https://www.googleapis.com/auth/webmasters.readonly"])
    sessie = AuthorizedSession(cred)
    eigendom = "sc-domain:" + domein(site_url)
    adres = ("https://searchconsole.googleapis.com/webmasters/v3/sites/"
             + requests.utils.quote(eigendom, safe="") + "/searchAnalytics/query")

    def vraag(van, tot, dimensies=(), rijen=10):
        r = sessie.post(adres, json={"startDate": str(van), "endDate": str(tot), "dimensions": list(dimensies),
                                     "rowLimit": rijen, "dataState": "all"}, timeout=60)
        if r.status_code != 200:
            raise RuntimeError(f"{r.status_code} {r.text[:150]}")
        return r.json().get("rows", [])

    # Google loopt een paar dagen achter: schuif de week twee dagen op.
    eind = eind - datetime.timedelta(days=2)
    start = start - datetime.timedelta(days=2)
    vorige = (start - datetime.timedelta(days=7), start - datetime.timedelta(days=1))
    try:
        nu = (vraag(start, eind) or [{}])[0]
        toen = (vraag(*vorige) or [{}])[0]
        woorden = vraag(start, eind, ["query"], 10)
        paginas = sorted(vraag(start, eind, ["page"], 25), key=lambda r: (-r.get("clicks", 0), -r.get("impressions", 0)))[:6]
        kansen = [r for r in vraag(start - datetime.timedelta(days=21), eind, ["query"], 200)
                  if 8 <= r.get("position", 0) <= 20 and r.get("impressions", 0) >= 10]
    except RuntimeError as fout:
        return [f"- Google: niet op te halen ({str(fout)[:120]})"]

    def pijl(a, b):
        if not b:
            return ""
        v = (a - b) / b * 100
        return f" ({'+' if v >= 0 else ''}{v:.0f}% t.o.v. de week ervoor)"
    if info is not None:
        info["google_vertoningen"] = (int(nu.get("impressions", 0)), int(toen.get("impressions", 0)) if toen else None)
        info["google_kliks"] = (int(nu.get("clicks", 0)), int(toen.get("clicks", 0)) if toen else None)
        info["zoekwoorden"] = [(r["keys"][0], int(r["impressions"])) for r in sorted(woorden, key=lambda r: -r["impressions"])[:3]]
    regels = [f"- Google ({start:%-d-%-m} t/m {eind:%-d-%-m}): {int(nu.get('clicks', 0))} kliks{pijl(nu.get('clicks', 0), toen.get('clicks', 0))}, "
              f"{int(nu.get('impressions', 0))} vertoningen{pijl(nu.get('impressions', 0), toen.get('impressions', 0))}, "
              f"gemiddelde positie {nu.get('position', 0):.1f}"]
    if woorden:
        regels.append("  - Meeste vertoningen: " + "; ".join(
            f"{r['keys'][0]} ({int(r['impressions'])}x, pos. {r['position']:.0f})"
            for r in sorted(woorden, key=lambda r: -r["impressions"])[:8]))
    if paginas:
        regels.append("  - Pagina's die het meest in Google verschijnen: " + "; ".join(
            f"{r['keys'][0].rstrip('/').split('/')[-1] or 'homepage'} ({int(r['impressions'])}x, {int(r['clicks'])} kliks)"
            for r in paginas))
    if kansen:
        regels.append("  - Bijna op pagina 1 (positie 8 tot 20, laatste 4 weken): " + "; ".join(
            f"{r['keys'][0]} (pos. {r['position']:.0f}, {int(r['impressions'])}x)"
            for r in sorted(kansen, key=lambda r: -r["impressions"])[:8]))
    return regels


def analytics_cijfers(property_id, start, eind, info=None, titels=None):
    """Google Analytics 4: bezoekers, sessies en weergaven deze week en de week ervoor, plus de drukste pagina's.
    Telt alleen bezoekers die in de cookiemelding akkoord gaven."""
    import datetime
    if not property_id:
        return ["- Bezoekers: nog geen Google Analytics-property ingesteld (robot.json: ga4_property)"]
    if not GSC_SLEUTEL.exists():
        return ["- Bezoekers: sleutel voor Google ontbreekt op de server"]
    from google.oauth2 import service_account
    from google.auth.transport.requests import AuthorizedSession
    cred = service_account.Credentials.from_service_account_file(
        str(GSC_SLEUTEL), scopes=["https://www.googleapis.com/auth/analytics.readonly"])
    sessie = AuthorizedSession(cred)
    adres = f"https://analyticsdata.googleapis.com/v1beta/properties/{property_id}:runReport"
    vorige = (start - datetime.timedelta(days=7), start - datetime.timedelta(days=1))

    def vraag(lichaam):
        r = sessie.post(adres, json=lichaam, timeout=60)
        if r.status_code != 200:
            raise RuntimeError(f"{r.status_code} {r.text[:150]}")
        return r.json().get("rows", [])

    maten = [{"name": "activeUsers"}, {"name": "sessions"}, {"name": "screenPageViews"}]
    try:
        rijen = vraag({"dateRanges": [{"startDate": str(start), "endDate": str(eind), "name": "nu"},
                                      {"startDate": str(vorige[0]), "endDate": str(vorige[1]), "name": "toen"}],
                       "metrics": maten})
        paginas = vraag({"dateRanges": [{"startDate": str(start), "endDate": str(eind)}],
                         "dimensions": [{"name": "pagePath"}], "metrics": [{"name": "screenPageViews"}],
                         "orderBys": [{"metric": {"metricName": "screenPageViews"}, "desc": True}], "limit": 6})
        kanalen = vraag({"dateRanges": [{"startDate": str(start), "endDate": str(eind)}],
                         "dimensions": [{"name": "sessionDefaultChannelGroup"}], "metrics": [{"name": "sessions"}],
                         "orderBys": [{"metric": {"metricName": "sessions"}, "desc": True}], "limit": 6})
    except RuntimeError as fout:
        return [f"- Bezoekers: niet op te halen uit Google Analytics ({str(fout)[:120]})"]
    per = {}
    for r in rijen:
        naam = (r.get("dimensionValues") or [{}])[0].get("value", "nu")
        per[naam] = [float(m.get("value") or 0) for m in r.get("metricValues", [])]
    nu, toen = per.get("nu", [0, 0, 0]), per.get("toen", [0, 0, 0])
    if info is not None:
        info["bezoekers"] = (int(nu[0]), int(toen[0]) if "toen" in per else None)
        def titel(pad):
            slug = pad.strip("/").split("/")[-1]
            return "Homepage" if not slug else (titels or {}).get(slug, slug.replace("-", " ").capitalize())
        info["gelezen"] = [(titel(r["dimensionValues"][0]["value"]), int(float(r["metricValues"][0]["value"]))) for r in paginas[:3]]

    def pijl(a, b):
        if not b:
            return ""
        v = (a - b) / b * 100
        return f" ({'+' if v >= 0 else ''}{v:.0f}%)"
    regels = [f"- Bezoekers ({start:%-d-%-m} t/m {eind:%-d-%-m}): {int(nu[0])} bezoekers{pijl(nu[0], toen[0])}, "
              f"{int(nu[1])} bezoeken{pijl(nu[1], toen[1])}, {int(nu[2])} paginaweergaven{pijl(nu[2], toen[2])} "
              "(t.o.v. de week ervoor; alleen wie de cookies accepteerde)"]
    if paginas:
        regels.append("  - Meest bekeken: " + "; ".join(
            f"{(r['dimensionValues'][0]['value'].strip('/') or 'homepage')} ({int(float(r['metricValues'][0]['value']))}x)"
            for r in paginas))
    if kanalen:
        nl = {"Organic Search": "Google e.d.", "Direct": "direct", "Referral": "via andere sites",
              "Organic Social": "social media", "Unassigned": "onbekend"}
        regels.append("  - Waar ze vandaan komen: " + ", ".join(
            f"{nl.get(r['dimensionValues'][0]['value'], r['dimensionValues'][0]['value'])} {int(float(r['metricValues'][0]['value']))}"
            for r in kanalen))
    return regels


RAPPORT_TOKEN = MAP / "rapport-token"
MAIL_SITE = "energieverstand"  # deze site verstuurt de weekmail


def rapport_sleutel():
    """Zorgt voor een geheime sleutel op de server en zet alleen de hash ervan in de openbare map van de mailsite.
    De WordPress-plugin vergelijkt de hash; zo hoeft niemand een wachtwoord over te typen."""
    if not RAPPORT_TOKEN.exists():
        RAPPORT_TOKEN.write_text(secrets.token_urlsafe(32), encoding="utf-8")
    os.chmod(RAPPORT_TOKEN, 0o600)
    token = RAPPORT_TOKEN.read_text(encoding="utf-8").strip()
    hash_ = hashlib.sha256(token.encode()).hexdigest()
    map_ = MAP / MAIL_SITE
    if not (map_ / ".git").exists():
        return token
    git(map_, "pull", "-q", "--rebase", "origin", "main")
    bestand = map_ / "rapport-sleutel.json"
    inhoud = json.dumps({"sha256": hash_, "uitleg": "Hash van de sleutel waarmee de server de weekmail aanbiedt. "
                         "De sleutel zelf staat alleen op de server."}, indent=2) + "\n"
    if not bestand.exists() or bestand.read_text(encoding="utf-8") != inhoud:
        bestand.write_text(inhoud, encoding="utf-8")
        git(map_, "add", "rapport-sleutel.json")
        git(map_, "commit", "-q", "-m", "Rapport: hash van de mailsleutel")
        r = git(map_, "push", "-q", "origin", "HEAD:main")
        log("rapport-sleutel: " + ("hash gepusht" if r.returncode == 0 else f"FOUT bij pushen: {r.stderr[:150]}"))
    return token


def md_naar_html(tekst):
    import html as h
    uit, open_ = [], 0

    def sluit(tot):
        nonlocal open_
        while open_ > tot:
            uit.append("</ul>")
            open_ -= 1
    for r in tekst.splitlines():
        diep = 2 if r.startswith("  - ") else 1 if r.startswith("- ") else 0
        if diep:
            while open_ < diep:
                uit.append("<ul>")
                open_ += 1
            sluit(diep)
            uit.append(f"<li>{h.escape(r.lstrip()[2:])}</li>")
            continue
        sluit(0)
        if r.startswith("## "):
            uit.append(f"<h2 style='margin:24px 0 6px;font-size:18px'>{h.escape(r[3:])}</h2>")
        elif r.startswith("# "):
            uit.append(f"<h1 style='font-size:21px'>{h.escape(r[2:])}</h1>")
        elif r.strip():
            uit.append(f"<p>{h.escape(r)}</p>")
    sluit(0)
    return ("<div style='font-family:Arial,sans-serif;font-size:14px;line-height:1.5;color:#222;max-width:720px'>"
            + "\n".join(uit) + "</div>")


def rapport_mailen(tekst, titel, html=None):
    """Biedt het overzicht om 8:00 Amsterdamse tijd aan bij energieverstand.nl, dat het mailt."""
    import datetime
    from zoneinfo import ZoneInfo
    token = rapport_sleutel()
    tz = ZoneInfo("Europe/Amsterdam")
    nu = datetime.datetime.now(tz)
    acht = nu.replace(hour=8, minute=0, second=0, microsecond=0)
    if os.environ.get("RAPPORT_NU") != "1" and nu < acht:
        time.sleep((acht - nu).total_seconds())
    site = json.loads((MAP / MAIL_SITE / "tools/robot/robot.json").read_text(encoding="utf-8"))["site"].rstrip("/")
    for poging in range(3):
        try:
            r = requests.post(site + "/wp-json/energieverstand/v1/rapport", timeout=60,
                              json={"token": token, "onderwerp": titel, "html": html or md_naar_html(tekst), "tekst": tekst})
            log(f"rapport-mail: {r.status_code} {r.text[:150]}")
            if r.status_code == 200:
                return True
        except requests.RequestException as fout:
            log(f"rapport-mail: fout {fout.__class__.__name__}")
        time.sleep(120)
    return False


def rapport():
    """Weekoverzicht naar de privé-map ~/artikelrobot/rapport (mdl86/sites-rapport); verdiensten niet in de openbare mappen."""
    import datetime
    api = Api()
    pid = api.get("/publishers")[0]["id"]
    eind = datetime.date.today() - datetime.timedelta(days=1)
    start = eind - datetime.timedelta(days=6)
    jaar, week, _ = eind.isocalendar()
    regels = [f"# Weekoverzicht week {week} ({start:%-d-%-m} t/m {eind:%-d-%-m-%Y})", ""]
    let_op = []
    if TOKENS.exists() and time.time() - TOKENS.stat().st_mtime > 2 * 86400:
        let_op.append("De Daisycon-koppeling is al meer dan 2 dagen niet vernieuwd. Kijk in ~/artikelrobot/logs/daisycon.log; "
                      "na 30 dagen moet je opnieuw koppelen (daisycon.py koppel).")
    for naam in SITES:
        if (MAP / naam / ".git").exists():
            laatst = git(MAP / naam, "log", "-1", "--author=Redactie", "--grep=^Artikel:", "--format=%ct").stdout.strip()
            if laatst and time.time() - int(laatst) > 3 * 86400:
                let_op.append(f"De robot heeft voor {naam} al {int((time.time() - int(laatst)) / 86400)} dagen niets geplaatst. "
                              "Kijk of er nog tegoed is op console.anthropic.com en lees ~/artikelrobot/logs/" + naam + ".log.")
    if let_op:
        regels += ["## Let op", ""] + [f"- {r}" for r in let_op] + [""]
    if AANGEMELD.exists():
        deze_week = [g for g in json.loads(AANGEMELD.read_text(encoding="utf-8")) if g.get("datum", "") >= str(start)]
        if deze_week:
            regels += ["## Automatisch aangemeld bij Daisycon", ""] + \
                      [f"- {g['site']}: {g['naam']} ({g['uitslag']}, {g['datum']})" for g in deze_week] + [""]
    mail_sites = []
    for naam in SITES:
        map_ = MAP / naam
        if not (map_ / ".git").exists():
            continue
        site = json.loads((map_ / "tools/robot/robot.json").read_text(encoding="utf-8"))["site"]
        regels += [f"## {domein(site)}", ""]
        info = {"sleutel": naam, "domein": domein(site), "extra": []}
        mail_sites.append(info)
        titels = {}
        for f in (map_ / "artikelen").glob("*.json"):
            try:
                a = json.loads(f.read_text(encoding="utf-8"))
                titels[a["slug"]] = a.get("titel", a["slug"]).split(":")[0]
            except (ValueError, KeyError):
                pass
        nieuw = git(map_, "log", f"--since={start} 00:00", f"--until={eind} 23:59", "--diff-filter=A",
                    "--name-only", "--format=", "--", "artikelen/").stdout.split()
        info["nieuw"] = [(json.loads((map_ / n).read_text(encoding="utf-8")).get("titel", n), site.rstrip("/") + "/" + Path(n).stem + "/")
                         for n in dict.fromkeys(nieuw) if (map_ / n).exists()][:6]
        cfg_site = json.loads((map_ / "tools/robot/robot.json").read_text(encoding="utf-8"))
        try:
            regels += analytics_cijfers(cfg_site.get("ga4_property"), start, eind, info, titels)
        except Exception as fout:  # Google mag het overzicht nooit tegenhouden
            regels.append(f"- Bezoekers: fout ({fout.__class__.__name__}: {str(fout)[:100]})")
        try:
            regels += google_cijfers(site, start, eind, info)
        except Exception as fout:  # Google mag het overzicht nooit tegenhouden
            regels.append(f"- Google: fout ({fout.__class__.__name__}: {str(fout)[:100]})")
        kand = zoek_media(api, pid, site)
        m = kand[0] if kand else None
        if m and is_goedgekeurd(m.get("approval_status")):
            mid = m["id"]
            try:
                stats = api.alles(f"/publishers/{pid}/statistics/program", start=str(start), end=str(eind),
                                  currency_code="EUR", media_id=mid)
                som = lambda k: sum(float(s.get(k) or 0) for s in stats)
                try:
                    vorig = api.alles(f"/publishers/{pid}/statistics/program", start=str(start - datetime.timedelta(days=7)),
                                      end=str(start - datetime.timedelta(days=1)), currency_code="EUR", media_id=mid)
                    vorig_kliks = sum(float(s.get("click_raw") or 0) for s in vorig)
                    vorig_euro = sum(float(s.get(k) or 0) for s in vorig for k in ("transaction_open_amount", "transaction_approved_amount"))
                except RuntimeError:
                    vorig_kliks = vorig_euro = None
                info["adv_kliks"] = (int(som("click_raw")), int(vorig_kliks) if vorig_kliks is not None else None)
                info["verdiend"] = som("transaction_open_amount") + som("transaction_approved_amount")
                info["verdiend_toen"] = vorig_euro
                info["verdiend_uitleg"] = (f"{int(som('transaction_unique'))} verkopen of aanmeldingen; wordt definitief als de winkel ze goedkeurt."
                                           if som("transaction_unique") else "Nog geen verkopen of aanmeldingen deze week.")
                top = [s for s in sorted(stats, key=lambda s: -float(s.get("click_raw") or 0)) if float(s.get("click_raw") or 0)][:3]
                if top:
                    info["extra"].append("Meeste klikken naar " + ", ".join(
                        f"{s.get('program_name')} ({int(float(s.get('click_raw') or 0))})" for s in top) + ".")
                regels.append(f"- Daisycon: {int(som('click_raw'))} kliks, {int(som('transaction_unique'))} transacties, "
                              f"vergoeding open {euro(som('transaction_open_amount'))}, goedgekeurd {euro(som('transaction_approved_amount'))}, "
                              f"afgekeurd {euro(som('transaction_disapproved_amount'))}")
                for s in sorted(stats, key=lambda s: -float(s.get("click_raw") or 0))[:8]:
                    if float(s.get("click_raw") or 0) or float(s.get("transaction_unique") or 0):
                        regels.append(f"  - {s.get('program_name')}: {int(float(s.get('click_raw') or 0))} kliks, "
                                      f"{int(float(s.get('transaction_unique') or 0))} transacties")
                sub = api.alles(f"/publishers/{pid}/statistics/subid", start=str(start), end=str(eind),
                                currency_code="EUR", media_id=mid)
                plekken = ", ".join(f"{s.get('subid') or 'onbekend'} {int(float(s.get('click_raw') or 0))}" for s in sub
                                    if float(s.get("click_raw") or 0))
                if plekken:
                    regels.append(f"  - Kliks per plek: {plekken}")
            except RuntimeError as fout:
                regels.append(f"- Daisycon-statistieken niet op te halen: {str(fout)[:120]}")
            try:
                abon = api.alles(f"/publishers/{pid}/media/{mid}/subscriptions")
                tel = {}
                for a in abon:
                    n = len(a.get("program_ids") or [])
                    tel[str(a.get("status"))] = tel.get(str(a.get("status")), 0) + n
                nl = {"approved": "goedgekeurd", "open": "aangevraagd", "disapproved": "afgewezen"}
                regels.append("- Campagnes (alle landen): " + ", ".join(f"{v} {nl.get(k, k)}" for k, v in sorted(tel.items())))
                info["extra"].append(f"Advertenties: {tel.get('approved', 0)} winkels goedgekeurd, {tel.get('open', 0)} wachten nog op antwoord.")
            except RuntimeError:
                pass
        else:
            regels.append(f"- Daisycon: media nog niet goedgekeurd ({m.get('approval_status') if m else 'niet gevonden'})")
            info["extra"].append("Daisycon heeft de site nog niet goedgekeurd; daarom nog geen advertenties.")
        log_ = git(map_, "log", f"--since={start} 00:00", f"--until={eind} 23:59", "--author=Redactie",
                   "--format=%s").stdout.splitlines()
        stukken = [r for r in log_ if not r.startswith("Daisycon:")]
        regels.append(f"- Robot: {len(stukken)} wijzigingen" + (":" if stukken else ""))
        regels += [f"  - {r}" for r in stukken[:15]]
        logboek = map_ / "tools/robot/logboek.txt"
        if logboek.exists():
            def datum_van(r):
                import re
                m = re.match(r"(\d{1,2}) ([a-z]+) (\d{4})", r)
                if m and m.group(2) in MAANDEN:
                    return datetime.date(int(m.group(3)), MAANDEN.index(m.group(2)) + 1, int(m.group(1)))
                return datetime.date(2000, 1, 1)
            fouten = [r for r in logboek.read_text(encoding="utf-8").splitlines()[-400:]
                      if datum_van(r) >= start and any(w in r.lower() for w in ("mislukt", "fout", "afgekeurd", "overgeslagen"))]
            if fouten:
                regels.append(f"- Aandacht: {len(fouten)} meldingen in het logboek")
                regels += [f"  - {r[:160]}" for r in fouten[-5:]]
        regels.append("")
    tekst = "\n".join(regels) + "\n"
    rmap = MAP / "rapport"
    if (rmap / ".git").exists():
        git(rmap, "pull", "-q", "--rebase", "origin", "main")
        (rmap / "weken").mkdir(exist_ok=True)
        (rmap / "weken" / f"{jaar}-W{week:02d}.md").write_text(tekst, encoding="utf-8")
        (rmap / "LAATSTE.md").write_text(tekst, encoding="utf-8")
        git(rmap, "add", "-A")
        git(rmap, "commit", "-q", "-m", f"Weekoverzicht week {week}")
        r = git(rmap, "push", "-q", "origin", "HEAD:main")
        log("rapport: " + ("gepusht" if r.returncode == 0 else f"FOUT bij pushen: {r.stderr[:150]}"))
    else:
        pad = MAP / "logs" / f"rapport-{jaar}-W{week:02d}.md"
        pad.write_text(tekst, encoding="utf-8")
        log(f"rapport: geen privé-map, bewaard in {pad}")
    print(tekst)
    html = None
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import weekmail
        html = weekmail.maak_html({"week": week, "periode": f"{start:%-d} t/m {eind:%-d} " + MAANDEN[eind.month - 1] + f" {eind.year}",
                                   "let_op": let_op, "sites": mail_sites})
    except Exception as fout:  # valt terug op de eenvoudige opmaak
        log(f"rapport-mail: opmaak mislukt ({fout.__class__.__name__}: {str(fout)[:100]})")
    if not rapport_mailen(tekst, f"Weekoverzicht week {week}: proudkids, energieverstand en welkvakantiepark", html):
        log("rapport-mail: niet verstuurd")


def debug():
    """Laat zien hoe Daisycon de gegevens teruggeeft (geen sleutels)."""
    api = Api()
    pid = api.get("/publishers")[0]["id"]
    for m in api.alles(f"/publishers/{pid}/media"):
        print("MEDIA", {k: m.get(k) for k in ("id", "name", "location", "status", "approval_status")})
    for naam in SITES:
        map_ = MAP / naam
        if not (map_ / ".git").exists():
            continue
        site = json.loads((map_ / "tools/robot/robot.json").read_text(encoding="utf-8"))["site"]
        kand = zoek_media(api, pid, site)
        if not kand or not is_goedgekeurd(kand[0].get("approval_status")):
            continue
        mid = kand[0]["id"]
        sub = api.alles(f"/publishers/{pid}/media/{mid}/subscriptions")
        print("ABONNEMENTEN", json.dumps(sub[:3])[:600])
        for extra in ({"subscribed_only": "true", "media_id": mid, "placeholder_media_id": mid}, {"media_id": mid}, {}):
            ads = api.alles(f"/publishers/{pid}/material/ads", **extra)
            print("ADS", extra, "aantal", len(ads))
            for ad in ads[:3]:
                print("  ", {k: (str(v)[:160] if v is not None else None) for k, v in ad.items() if k != "content"})
            if ads:
                break
        try:
            feeds = api.alles(f"/publishers/{pid}/productfeeds.v2/program", media_id=mid, placeholder_media_id=mid)
            print("FEEDS", len(feeds))
            for f in feeds[:5]:
                print("  ", {k: str(v)[:160] for k, v in f.items() if k not in ("locale_ids", "subscribed_media_ids")})
        except RuntimeError as fout:
            print("FEEDS fout", str(fout)[:200])


if __name__ == "__main__":
    opdracht = sys.argv[1] if len(sys.argv) > 1 else ""
    {"koppel": koppel, "bijwerken": bijwerken, "test": test, "debug": debug, "rapport": rapport}.get(
        opdracht, lambda: sys.exit(__doc__))()
