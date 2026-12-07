#!/usr/bin/env python3
"""Daisycon-koppeling voor de artikelrobot.

  daisycon.py koppel       eenmalig: inloggen bij Daisycon en de sleutels op de server bewaren
  daisycon.py bijwerken    elke nacht: goedgekeurde campagnes en banners ophalen voor elke site
                           in ~/artikelrobot, AFFILIATE.md en banners.json bijwerken en pushen
  daisycon.py test         laat zien wat er gevonden wordt, zonder iets te wijzigen

Client ID en secret staan in ~/artikelrobot/.env (DAISYCON_CLIENT_ID, DAISYCON_CLIENT_SECRET),
de tokens in ~/artikelrobot/daisycon-tokens.json. Niets daarvan komt in GitHub.
"""
import base64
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
SITES = ["proudkids", "energieverstand"]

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
        if beeld.startswith("https://") and str(ad.get("type", "")).startswith("image/") and b >= 600 and h and b / h >= 3:
            banners.append({"programma_id": si, "advertentie_id": int(ad.get("id") or 0), "link": netjes(ad.get("click_url"), mid, "homepage"),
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
        programmas.append({"id": si, "naam": naam, "winkel": p.get("display_url") or "", "link": klik})
    namen = {p["id"]: p["naam"] for p in programmas}
    banners = [dict(b, programma=namen[b["programma_id"]]) for b in banners if b["programma_id"] in namen]
    # Per campagne één banner: de nieuwste, en bij gelijke datum de breedte die het dichtst bij 960 ligt.
    beste = {}
    for b in sorted(banners, key=lambda b: (b["advertentie_id"] in voorkeur, b["bijgewerkt"], -abs(b["breedte"] - 960)), reverse=True):
        beste.setdefault(b["programma_id"], b)
    banners = sorted(beste.values(), key=lambda b: b["programma"])
    return m, programmas, banners


# ---------- bestanden in de site-map ----------

def affiliate_tekst(oud, programmas):
    regels = [BEGIN] + [f"{p['naam']} | Daisycon | {p['link']} | winkel: {p['winkel'] or 'zie link'}"
                        for p in programmas] + [EIND]
    blok = "\n".join(regels)
    if BEGIN in oud and EIND in oud:
        voor, rest = oud.split(BEGIN, 1)
        return voor + blok + rest.split(EIND, 1)[1]
    return oud.rstrip("\n") + "\n\n" + blok + "\n"


def git(map_, *args):
    return subprocess.run(["git", "-C", str(map_), *args], capture_output=True, text=True)


def bijwerken(alleen_kijken=False):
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
            m, programmas, banners = ophalen(api, pid, site, tuple(cfg.get("daisycon_landen", ["NL", "BE"])),
                                             tuple(cfg.get("daisycon_banner_voorkeur", [])))
        except RuntimeError as fout:
            log(f"{naam}: FOUT {fout}")
            continue
        if m is None:
            log(f"{naam}: geen media bij Daisycon gevonden voor {site}")
            continue
        if not is_goedgekeurd(m.get("approval_status")) and not programmas:
            log(f"{naam}: media nog niet goedgekeurd door Daisycon ({m.get('approval_status')})")
            continue
        log(f"{naam}: {len(programmas)} campagnes, {len(banners)} brede banners")
        for p in programmas:
            log(f"  {p['naam']} ({p['winkel']})")
        if alleen_kijken:
            continue
        if not programmas:
            log(f"{naam}: geen campagnes gevonden; bestanden blijven zoals ze zijn")
            continue

        aff = map_ / "AFFILIATE.md"
        aff.write_text(affiliate_tekst(aff.read_text(encoding="utf-8"), programmas), encoding="utf-8")
        (map_ / "banners.json").write_text(json.dumps(banners, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        git(map_, "add", "AFFILIATE.md", "banners.json")
        if git(map_, "diff", "--cached", "--quiet").returncode == 0:
            log(f"{naam}: niets veranderd")
            continue
        git(map_, "commit", "-q", "-m", "Daisycon: campagnes en banners bijgewerkt")
        r = git(map_, "push", "-q", "origin", "HEAD:main")
        log(f"{naam}: " + ("gepusht" if r.returncode == 0 else f"FOUT bij pushen: {r.stderr[:200]}"))


def test():
    bijwerken(alleen_kijken=True)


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


if __name__ == "__main__":
    opdracht = sys.argv[1] if len(sys.argv) > 1 else ""
    {"koppel": koppel, "bijwerken": bijwerken, "test": test, "debug": debug}.get(
        opdracht, lambda: sys.exit(__doc__))()
