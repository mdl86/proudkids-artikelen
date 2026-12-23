#!/usr/bin/env python3
"""Artikelrobot: schrijft, controleert en plaatst één artikel per run.

Gebruik (vanuit de map van de repository):
  python3 tools/robot/robot.py nieuw              # volgend onderwerp uit ONDERWERPEN.md
  python3 tools/robot/robot.py herzien            # volgend oud artikel uit HERZIEN.md
  python3 tools/robot/robot.py nieuw --slug x     # een bepaald onderwerp
  python3 tools/robot/robot.py herzien --proef    # alles doen behalve pushen

Sleutels komen uit de omgeving: ANTHROPIC_API_KEY (verplicht), PEXELS_API_KEY en PIXABAY_API_KEY (optioneel).
"""
import argparse, base64, datetime, html, json, os, pathlib, re, subprocess, sys, tempfile, time

import anthropic
import requests

try:
    import trafilatura
except ImportError:
    trafilatura = None

try:
    import pypdf
except ImportError:  # installeert zichzelf in de venv van de robot; lukt dat niet, dan slaan we pdf's over
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pypdf"], check=True, timeout=180,
                       capture_output=True)
        import pypdf
    except Exception:
        pypdf = None

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parent.parent
CFG = json.loads((HIER / "robot.json").read_text(encoding="utf-8"))
STAAT_PAD = pathlib.Path(os.environ.get("ROBOT_STAAT", str(pathlib.Path.home() / ".artikelrobot-staat.json")))
MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus",
           "september", "oktober", "november", "december"]
VANDAAG = datetime.date.today()
DATUM = f"{VANDAAG.day} {MAANDEN[VANDAAG.month - 1]} {VANDAAG.year}"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0 Safari/537.36",
      "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
      "Accept-Language": "nl-NL,nl;q=0.9,en;q=0.5"}

client = anthropic.Anthropic()
verbruik = []
OPHAAL_FOUT = {}          # adres -> waarom het ophalen niet lukte (voor het logboek)
BEZIG = {"slug": "-"}     # onderwerp van deze run (voor het logboek als er iets onverwachts misgaat)


def log(t):
    print(f"[{datetime.datetime.now():%H:%M:%S}] {t}", flush=True)


def lees(naam):
    p = ROOT / naam
    return p.read_text(encoding="utf-8") if p.exists() else ""


def staat():
    try:
        return json.loads(STAAT_PAD.read_text(encoding="utf-8"))
    except Exception:
        return {}


def staat_opslaan(s):
    STAAT_PAD.write_text(json.dumps(s, indent=1), encoding="utf-8")


def sleutel(slug):
    return f"{ROOT.name}:{slug}"


# ---------- onderwerp kiezen ----------

def regels(bestand):
    uit = []
    for r in lees(bestand).splitlines():
        m = re.match(r"\s*\d+\.\s+(.*)", r)
        if m and "|" in m.group(1):
            uit.append([d.strip() for d in m.group(1).split("|")])
    return uit


def bestaat(slug):
    return (ROOT / "artikelen" / f"{slug}.json").exists()


def piekmaanden(d):
    """Extra veld 'piek: 8' of 'piek: 4, 5' in ONDERWERPEN.md: de maanden waarin er het meest op gezocht wordt."""
    for veld in d[4:]:
        if veld.lower().startswith("piek:"):
            return [int(x) for x in re.findall(r"\d+", veld) if 1 <= int(x) <= 12]
    return []


def extra_domeinen(d):
    """Extra veld 'domeinen: merk.nl, winkel.nl' in ONDERWERPEN.md: eigen sites van het merk of de verkoper.
    Nodig bij onderwerpen over een merk of product, anders vindt de robot alleen algemene bronnen."""
    for veld in d:
        if isinstance(veld, str) and veld.lower().startswith("domeinen:"):
            return [x.strip().lower().removeprefix("www.") for x in veld.split(":", 1)[1].split(",") if x.strip()]
    return []


def seizoen(d, maand=None):
    """'nu' als de piek binnen 0-2 maanden valt (dan voorrang), 'wacht' als het buiten het seizoen is, anders ''."""
    pieken = piekmaanden(d)
    if not pieken:
        return ""
    maand = maand or int(time.strftime("%m"))
    return "nu" if any((p - maand) % 12 <= 2 for p in pieken) else "wacht"


def kies(soort, slug=None, overslaan=()):
    s = staat()
    if soort == "nieuw":
        kandidaten = []
        for d in regels("ONDERWERPEN.md"):
            if len(d) < 4:
                continue
            o = {"slug": d[0], "titel": d[1], "categorie": d[2], "zoekwoorden": d[3],
                 "aanwijzing": next((v.split(":", 1)[1].strip() for v in d[4:]
                                     if v.lower().startswith("aanwijzing:")), ""),
                 "domeinen": extra_domeinen(d)}
            if slug and o["slug"] != slug:
                continue
            if slug:
                return o
            if bestaat(o["slug"]) or s.get(sleutel(o["slug"]), 0) >= 2 or o["slug"] in overslaan:
                continue
            kandidaten.append((seizoen(d), o))
        # Eerst wat nu in het seizoen valt, dan de rest in volgorde; buiten het seizoen wacht.
        for gewenst in ("nu", ""):
            for sz, o in kandidaten:
                if sz == gewenst:
                    return o
    else:
        oud = {a["slug"]: a for a in json.loads(lees("wordpress/thema/inc/oud.json") or "[]")}
        for d in regels("HERZIEN.md"):
            if len(d) < 3:
                continue
            o = {"slug": d[0], "categorie": d[1], "zoekwoorden": d[2],
                 "aanwijzing": d[3] if len(d) > 3 and not d[3].lower().startswith("domeinen:") else "",
                 "domeinen": extra_domeinen(d[3:]) if len(d) > 3 else []}
            if slug and o["slug"] != slug:
                continue
            if not slug and (bestaat(o["slug"]) or s.get(sleutel(o["slug"]), 0) >= 2 or o["slug"] in overslaan):
                continue
            a = oud.get(o["slug"], {})
            o["titel"] = a.get("titel", o["slug"])
            o["oude_tekst"] = re.sub(r"<!--.*?-->", "", a.get("inhoud", ""), flags=re.S)
            c = ROOT / "concepten" / f"{o['slug']}.json"
            if c.exists():
                o["concept"] = json.loads(c.read_text(encoding="utf-8"))
            return o
    return None


# ---------- AI-aanroepen ----------

def vraag(model, system, berichten, tools=None, tool_choice=None, max_tokens=8000, naam=""):
    sys_blokken = [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
    for poging in range(4):
        try:
            kw = dict(model=model, max_tokens=max_tokens, system=sys_blokken, messages=berichten)
            if tools:
                kw["tools"] = tools
            if tool_choice:
                kw["tool_choice"] = tool_choice
            with client.messages.stream(**kw) as st:
                r = st.get_final_message()
            u = r.usage
            verbruik.append((naam, model, u.input_tokens, getattr(u, "cache_read_input_tokens", 0) or 0,
                             u.output_tokens))
            return r
        except (anthropic.RateLimitError, anthropic.APIConnectionError, anthropic.InternalServerError) as e:
            log(f"API-fout ({e.__class__.__name__}), opnieuw over {20 * (poging + 1)} s")
            time.sleep(20 * (poging + 1))
    raise SystemExit("API bleef fouten geven")


def tool_invoer(r, naam):
    for b in r.content:
        if b.type == "tool_use" and b.name == naam:
            return b.input
    return None


def vraag_tool(model, system, tekst, tool, naam, max_tokens=32000):
    """Vraag een antwoord via een tool. Sommige modellen staan geen verplichte tool toe,
    dus we vragen het en dringen zo nodig één keer aan."""
    berichten = [{"role": "user", "content": tekst + f"\n\nGeef je antwoord met de tool {tool['name']}."}]
    for _ in range(2):
        r = vraag(model, system, berichten, tools=[tool], max_tokens=max_tokens, naam=naam)
        uit = tool_invoer(r, tool["name"])
        if uit is not None:
            return uit
        berichten += [{"role": "assistant", "content": r.content},
                      {"role": "user", "content": f"Gebruik nu de tool {tool['name']} voor je antwoord."}]
    raise RuntimeError(f"geen antwoord via {tool['name']} (stop: {r.stop_reason})")


# Zinnen die verraden hoe een artikel tot stand kwam; die horen niet in een artikel.
WERKWIJZE = re.compile(r"\b(in deze run|deze run|hebben (?:we|wij) (?:niet )?(?:bij|uit) (?:de )?bronnen|"
                       r"(?:bij|uit) (?:de )?bronnen (?:hebben )?opgehaald|bronnen voor dit artikel|"
                       r"opgehaalde bronnen|we gokken niet|niet kunnen vaststellen)\b", re.I)


def werkwijze_in(art):
    return sorted(set(m.lower() for m in WERKWIJZE.findall(
        re.sub(r"<[^>]+>", " ", art.get("inhoud", "") + " " + art.get("samenvatting", "") + " " + art.get("titel", "")))))


def toegestaan(url, extra=()):
    host = re.sub(r"^www\.", "", requests.utils.urlparse(url).hostname or "")
    return any(host == d or host.endswith("." + d) for d in list(CFG["bron_domeinen"]) + list(extra))


def leesbaar_adres(u):
    """Webpagina's en (als pypdf er is) pdf's kan de robot lezen; andere downloads slaan we over."""
    pad = (requests.utils.urlparse(u).path or "").lower().rstrip("/")
    if pypdf is None and pad.endswith((".pdf", "/pdf")):
        return False
    return not pad.endswith((".odt", ".doc", ".docx", ".xls", ".xlsx", ".zip"))


def bronnen_zoeken(o, overslaan=()):
    vraagtekst = (
        f"Onderwerp voor een artikel op een Nederlandse informatiesite ({CFG.get('site', '')}): {o['titel']}\n"
        f"Zoekwoorden: {o['zoekwoorden']}\n{o.get('aanwijzing', '')}\n\n"
        "Zoek de beste Nederlandse pagina's die dit onderwerp feitelijk onderbouwen (regels, bedragen, "
        "adviezen, leeftijden). Kies 8 tot 10 gewone webpagina's, liefst van verschillende organisaties. "
        "Liefst gewone webpagina's; een pdf van een officiële organisatie mag ook als die het onderwerp echt dekt. "
        "Geen Word-, Excel- of zip-bestanden. "
        "Geef daarna alleen de adressen, één per regel, zonder verdere tekst.")
    extra = o.get("domeinen") or []
    if extra:
        vraagtekst += ("\n\nDit onderwerp gaat over concrete producten, merken of plekken. Zoek daarom ook de eigen pagina's "
                       "(prijzen, voorwaarden, openingstijden, specificaties, veiligheidsmeldingen) op: " + ", ".join(extra) +
                       ". Neem minstens twee van die pagina's op.")
    if overslaan:
        vraagtekst += ("\n\nDeze adressen zijn al geprobeerd; kies andere pagina's:\n" + "\n".join(overslaan))
    berichten = [{"role": "user", "content": vraagtekst}]
    tools = [{"type": CFG["zoektool"], "name": "web_search", "max_uses": CFG["max_zoekacties"],
              "allowed_domains": list(CFG["bron_domeinen"]) + list(o.get("domeinen") or [])}]
    tekst = ""
    for _ in range(4):
        try:
            r = vraag(CFG["model_klein"], "Je zoekt bronnen voor de redactie. Datum: " + DATUM,
                      berichten, tools=tools, max_tokens=2000, naam="bronnen zoeken")
        except anthropic.BadRequestError as e:
            geblokt = re.findall(r"'([a-z0-9.-]+\.[a-z]+)'", str(e)) if "not accessible" in str(e) else []
            if not geblokt:
                raise
            log(f"zoeken overslaat geblokte sites: {geblokt}")
            tools[0]["allowed_domains"] = [d for d in tools[0]["allowed_domains"] if d not in geblokt]
            continue
        tekst += "".join(b.text for b in r.content if b.type == "text")
        if r.stop_reason != "pause_turn":
            break
        berichten += [{"role": "assistant", "content": r.content}]
    urls = []
    for u in re.findall(r"https://[^\s)\]>\"']+", tekst):
        u = u.rstrip(".,;")
        if toegestaan(u, o.get("domeinen") or []) and leesbaar_adres(u) and u not in urls and u not in overslaan:
            urls.append(u)
    return urls[: 2 * CFG["max_bronnen"]]


def ophalen(url):
    url = html.unescape(url)
    try:
        h = requests.get(url, headers=UA, timeout=30, allow_redirects=True)
        if h.status_code != 200:
            log(f"  niet opgehaald ({h.status_code}): {url}")
            OPHAAL_FOUT[url] = f"code {h.status_code}"
            return None
        soort = h.headers.get("content-type", "html").lower()
        if "pdf" in soort or h.content[:5] == b"%PDF-":
            return pdf_lezen(url, h.content)
        if "html" not in soort:
            log(f"  geen webpagina ({h.headers.get('content-type')}): {url}")
            OPHAAL_FOUT[url] = "geen webpagina (pdf of download)"
            return None
        t = ""
        if trafilatura:
            t = trafilatura.extract(h.text, include_links=False, include_tables=True, favor_recall=True) or ""
        if len(t.split()) < 80:
            t = re.sub(r"<(script|style|nav|footer|header|noscript)[^>]*>.*?</\1>", " ", h.text, flags=re.S | re.I)
            t = html.unescape(re.sub(r"<[^>]+>", " ", t))
        titel = re.search(r"<title[^>]*>(.*?)</title>", h.text, re.S | re.I)
        woorden = t.split()
        if len(woorden) < 80:
            log(f"  te weinig tekst ({len(woorden)} woorden): {url}")
            OPHAAL_FOUT[url] = "te weinig tekst"
            return None
        return {"url": url, "titel": html.unescape(titel.group(1).strip() if titel else url)[:150],
                "tekst": " ".join(woorden[: CFG["woorden_per_bron"]])}
    except Exception as e:
        log(f"  ophalen mislukt: {url} ({e.__class__.__name__})")
        OPHAAL_FOUT[url] = e.__class__.__name__
        return None


def pdf_lezen(url, inhoud):
    """Tekst uit een pdf (officiële rapporten en brochures staan vaak alleen als pdf online)."""
    if pypdf is None:
        OPHAAL_FOUT[url] = "pdf (pypdf niet beschikbaar)"
        return None
    try:
        import io
        lezer = pypdf.PdfReader(io.BytesIO(inhoud))
        delen, woorden = [], 0
        for blad in lezer.pages[:40]:
            t = blad.extract_text() or ""
            delen.append(t)
            woorden += len(t.split())
            if woorden >= CFG["woorden_per_bron"]:
                break
        tekst = " ".join(" ".join(delen).split())
        if len(tekst.split()) < 80:
            log(f"  pdf zonder leesbare tekst: {url}")
            OPHAAL_FOUT[url] = "pdf zonder leesbare tekst"
            return None
        titel = ""
        try:
            titel = (lezer.metadata or {}).get("/Title") or ""
        except Exception:
            pass
        titel = str(titel).strip()
        if not titel or titel.lower() in ("untitled", "naamloos"):
            titel = url.rstrip("/").rsplit("/", 1)[-1]
        return {"url": url, "titel": (titel + " (pdf)")[:150],
                "tekst": " ".join(tekst.split()[: CFG["woorden_per_bron"]])}
    except Exception as e:
        log(f"  pdf lezen mislukt: {url} ({e.__class__.__name__})")
        OPHAAL_FOUT[url] = f"pdf onleesbaar ({e.__class__.__name__})"
        return None


def bronnen_ophalen(urls, maximaal=None):
    """Haalt adressen op in volgorde tot er genoeg bronnen zijn. Geeft (bronnen, adressen die niet lukten)."""
    maximaal = CFG["max_bronnen"] if maximaal is None else maximaal
    bronnen, mis = [], []
    for u in urls:
        if len(bronnen) >= maximaal:
            break
        b = ophalen(u)
        if b:
            bronnen.append(b)
        else:
            mis.append(u)
    return bronnen, mis


def fouten_kort(urls):
    """Korte opsomming voor het logboek: per mislukt adres de site en de reden."""
    if not urls:
        return "geen adressen gevonden"
    stukken = []
    for u in urls[:8]:
        host = (requests.utils.urlparse(u).hostname or "?")
        host = host[4:] if host.startswith("www.") else host
        stukken.append(host + ": " + OPHAAL_FOUT.get(html.unescape(u), "onbekend"))
    return "; ".join(stukken)


def bronnenblok(bronnen):
    return "\n\n".join(f"=== BRON {i + 1}: {b['titel']}\nAdres: {b['url']}\n{b['tekst']}"
                       for i, b in enumerate(bronnen))


def bestaande_artikelen():
    uit = []
    for p in sorted((ROOT / "artikelen").glob("*.json")):
        a = json.loads(p.read_text(encoding="utf-8"))
        uit.append(f"- {a['titel']}: {CFG['site']}/{a['slug']}/")
    for a in json.loads(lees("wordpress/thema/inc/oud.json") or "[]"):
        if not bestaat(a["slug"]):
            uit.append(f"- {a['titel']}: {CFG['site']}/{a['slug']}/")
    return "\n".join(uit)


ARTIKEL_TOOL = {
    "name": "artikel_opslaan",
    "description": "Sla het artikel op.",
    "input_schema": {"type": "object", "required": ["titel", "samenvatting", "inhoud", "foto_zoekterm"],
                     "properties": {
                         "titel": {"type": "string", "description": "10 tot 90 tekens"},
                         "samenvatting": {"type": "string", "description": "40 tot 160 tekens"},
                         "inhoud": {"type": "string", "description": "volledige inhoud in WordPress-blokopmaak"},
                         "foto_zoekterm": {"type": "string",
                                           "description": "2 tot 4 Engelse woorden voor een rustige stockfoto"}}}}

CONTROLE_TOOL = {
    "name": "controle_opslaan",
    "description": "Sla het oordeel van de controle op, met de wijzigingen als zoek-en-vervang.",
    "input_schema": {"type": "object", "required": ["oordeel", "verslag", "wijzigingen"],
                     "properties": {
                         "oordeel": {"type": "string",
                                     "enum": ["GOEDGEKEURD", "GOEDGEKEURD_NA_VERBETERING", "AFGEKEURD"]},
                         "verslag": {"type": "string"},
                         "titel": {"type": "string", "description": "alleen als de titel verandert"},
                         "samenvatting": {"type": "string", "description": "alleen als de samenvatting verandert"},
                         "wijzigingen": {"type": "array", "items": {
                             "type": "object", "required": ["oud", "nieuw"],
                             "properties": {
                                 "oud": {"type": "string",
                                         "description": "letterlijk stuk uit de inhoud, precies één keer aanwezig"},
                                 "nieuw": {"type": "string", "description": "vervanging; leeg = schrappen"}}}}}}}


def wijzigingen_toepassen(inhoud, wijzigingen):
    mis = []
    for w in wijzigingen or []:
        oud = w.get("oud", "")
        if oud and inhoud.count(oud) == 1:
            inhoud = inhoud.replace(oud, w.get("nieuw", ""))
        else:
            mis.append(oud[:80])
    return inhoud, mis


def regels_tekst():
    return (f"Datum van vandaag: {DATUM}.\n\n# REDACTIE.md\n{lees('REDACTIE.md')}\n\n"
            f"# SJABLONEN.md\n{lees('SJABLONEN.md')}\n\n# AFFILIATE.md\n{lees('AFFILIATE.md')}")


def schrijven(o, bronnen):
    system = ("Je bent de schrijver van de redactie. Volg de werkwijze hieronder, stap 2, 3 en de harde regels. "
              "Je doet geen eigen onderzoek: gebruik alleen de bronnen die je krijgt, en zet in het blok "
              "Bronnen alleen adressen uit die lijst. De foto en de controle regelt een ander; geef alleen een "
              "Engelse zoekterm voor de foto. Antwoord met de tool artikel_opslaan.\n\n" + regels_tekst())
    t = (f"Schrijf het artikel.\nSlug: {o['slug']}\nWerktitel: {o['titel']}\nCategorie: {o['categorie']}\n"
         f"Zoekwoorden: {o['zoekwoorden']}\n")
    if o.get("aanwijzing"):
        t += f"Aanwijzing: {o['aanwijzing']}\n"
    if o.get("oude_tekst"):
        t += ("\nDit is een herziening van een oud artikel dat al bij Google bekend is. Houd het onderwerp en "
              "wat goed was, maar alles moet nu op de bronnen steunen.\nOude tekst:\n" + o["oude_tekst"][:12000] + "\n")
    t += f"\nBestaande artikelen om naar te linken:\n{bestaande_artikelen()}\n\nBRONNEN\n{bronnenblok(bronnen)}"
    return vraag_tool(CFG["model_schrijven"], system, t, ARTIKEL_TOOL, "schrijven")


def controleren(a, bronnen, extra=""):
    system = lees("tools/robot/controle.md") + "\n\n" + regels_tekst()
    t = (extra + "\n\n" if extra else "") + (f"TITEL: {a['titel']}\nSAMENVATTING: {a['samenvatting']}\n\nINHOUD:\n{a['inhoud']}\n\n"
         f"BRONNEN (vandaag opgehaald)\n{bronnenblok(bronnen)}")
    return vraag_tool(CFG["model_controle"], system, t, CONTROLE_TOOL, "controle")


def herstellen(a, fout):
    system = ("Je herstelt een artikel zodat het door de technische keuring komt. Verander alleen wat nodig is "
              "voor de foutmelding; voeg geen nieuwe feiten toe. Antwoord met de tool artikel_opslaan.\n\n"
              + lees("SJABLONEN.md"))
    t = f"Foutmelding: {fout}\n\nTITEL: {a['titel']}\nSAMENVATTING: {a['samenvatting']}\n\nINHOUD:\n{a['inhoud']}"
    n = vraag_tool(CFG["model_schrijven"], system, t, ARTIKEL_TOOL, "herstellen")
    n["foto_zoekterm"] = a.get("foto_zoekterm", "")
    return n


# ---------- eigen controles ----------

def externe_links(inhoud):
    return re.findall(r'href="(https?://[^"]+)"', inhoud)


def zonder_prijzen(inhoud):
    """Haalt de prijstabel weg; die wordt door daisycon.py uit de productfeeds gemaakt en weer teruggezet."""
    return re.sub(r"<!-- prijzen:begin -->.*?<!-- prijzen:eind -->\s*", "", inhoud, flags=re.S)


def links_in_orde(inhoud, bronnen):
    """Elke externe link moet een opgehaalde bron, de eigen site of een regel uit AFFILIATE.md zijn."""
    inhoud = zonder_prijzen(inhoud)
    bron_urls = {b["url"].rstrip("/") for b in bronnen}
    aff = lees("AFFILIATE.md")
    fout = []
    for u in map(html.unescape, externe_links(inhoud)):
        if u.startswith(CFG["site"]) or u.rstrip("/") in bron_urls or (u in aff and "http" in aff):
            continue
        fout.append(u)
    return fout


def bronnen_uit_artikel(inhoud):
    deel = inhoud.split('class="wp-block-group ev-bronnen"', 1)
    return list(dict.fromkeys(html.unescape(u) for u in externe_links(deel[1]))) if len(deel) == 2 else []


# ---------- foto ----------

PEXELS_RE = r"https://images\.pexels\.com/photos/[0-9]+/[A-Za-z0-9_-]+\.(jpe?g|png)(\?[A-Za-z0-9=&%._-]*)?"
PIXABAY_RE = r"https://pixabay\.com/get/[A-Za-z0-9_-]+\.(jpe?g|png)"


def foto_kandidaten(zoekterm):
    """Foto's van Pexels (als daar een sleutel voor is) en Pixabay: dicts met url, klein (voorbeeld), tags, id."""
    pk, xk = os.environ.get("PEXELS_API_KEY"), os.environ.get("PIXABAY_API_KEY")
    if pk:
        r = requests.get("https://api.pexels.com/v1/search", headers={"Authorization": pk}, timeout=20,
                         params={"query": zoekterm, "orientation": "landscape", "per_page": 15})
        for f in r.json().get("photos", []):
            yield {"url": f["src"].get("large2x") or f["src"]["large"], "klein": f["src"].get("medium") or f["src"]["large"],
                   "tags": f.get("alt") or zoekterm, "id": f"pexels:{f.get('id')}"}
    if xk:
        r = requests.get("https://pixabay.com/api/", timeout=20, params={
            "key": xk, "q": zoekterm[:100], "image_type": "photo", "orientation": "horizontal",
            "safesearch": "true", "min_width": 1200, "per_page": 20})
        for f in r.json().get("hits", []):
            yield {"url": f.get("largeImageURL") or "", "klein": f.get("webformatURL") or "",
                   "tags": f.get("tags") or zoekterm, "id": f"pixabay:{f.get('id')}"}


FOTO_KIES = {
    "name": "foto_kiezen",
    "description": "Kies de foto die het best bij het artikel past, of geen.",
    "input_schema": {"type": "object", "required": ["nummer", "beschrijving"], "properties": {
        "nummer": {"type": "integer", "description": "nummer van de gekozen foto, of 0 als geen enkele foto past"},
        "beschrijving": {"type": "string", "description": "wat er echt op de gekozen foto te zien is, natuurlijk "
                                                         "Nederlands, 20 tot 120 tekens, geen namen; leeg bij 0"}}}}


def foto(zoektermen, slug, onderwerp=""):
    """Zoekt per zoekterm 8 kandidaten, laat het model ze echt bekijken en kiest er een (of geen).
    Geeft (url, beschrijving, id) of (None, None, None)."""
    if isinstance(zoektermen, str):
        zoektermen = [zoektermen]
    zoektermen = [z for z in zoektermen if z]
    if not (CFG.get("foto_zoeken") and zoektermen and
            (os.environ.get("PEXELS_API_KEY") or os.environ.get("PIXABAY_API_KEY"))):
        return None, None, None
    gebruikt = set()
    for p in (ROOT / "artikelen").glob("*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        if p.stem != slug and d.get("beeld_id"):
            gebruikt.add(d["beeld_id"])
    try:
        for term in zoektermen[:3]:
            kandidaten = []
            for k in foto_kandidaten(term):
                if k["id"] in gebruikt or not (re.fullmatch(PEXELS_RE, k["url"]) or re.fullmatch(PIXABAY_RE, k["url"])):
                    continue
                try:
                    r = requests.get(k["klein"], timeout=20)
                    if r.status_code != 200 or not r.headers.get("content-type", "").startswith("image/"):
                        continue
                    k["data"], k["type"] = base64.b64encode(r.content).decode(), r.headers["content-type"].split(";")[0]
                except requests.RequestException:
                    continue
                kandidaten.append(k)
                if len(kandidaten) >= 8:
                    break
            if not kandidaten:
                continue
            inhoud = []
            for i, k in enumerate(kandidaten, 1):
                inhoud += [{"type": "text", "text": f"Foto {i}:"},
                           {"type": "image", "source": {"type": "base64", "media_type": k["type"], "data": k["data"]}}]
            inhoud.append({"type": "text", "text": f"Artikel: {onderwerp or slug}"})
            r = vraag(CFG["model_klein"],
                      "Je kiest de openingsfoto voor een artikel op een Nederlandse informatiesite (" + CFG.get("site", "") +
                      "). Kies alleen een echte, natuurlijke foto die duidelijk bij het onderwerp past. Weiger (nummer 0): "
                      "tekeningen, illustraties, 3D-renders, collages, tekst of logo's in beeld, merknamen, sombere of "
                      "vervuilende beelden (fabrieken, rook), beelden die niets met het onderwerp te maken hebben, "
                      "ouderwetse of speelgoedversies van producten, en onveilige situaties met kinderen. "
                      "De omgeving moet voor een Nederlandse lezer herkenbaar zijn: Nederland of een vergelijkbaar westers land. "
                      "Het hoeft dus niet per se Nederland te zijn, maar weiger foto's waarvan de omgeving daar duidelijk "
                      "niet bij past (tropische of vervallen straten, schooluniformen en klaslokalen zoals je die hier "
                      "niet ziet, opschriften in een niet-westers schrift, palmen, woestijn). Kies bij twijfel liever "
                      "een neutrale foto dichtbij (handen, een tafel, een kind met een ouder thuis) of nummer 0. "
                      "Het gaat hierbij om de omgeving, niet om hoe de mensen op de foto eruitzien. "
                      "Beschrijf daarna kort wat er echt op de gekozen foto staat.",
                      [{"role": "user", "content": inhoud}], tools=[FOTO_KIES],
                      tool_choice={"type": "tool", "name": "foto_kiezen"}, max_tokens=400, naam="foto")
            keus = tool_invoer(r, "foto_kiezen") or {}
            n, beschrijving = int(keus.get("nummer") or 0), str(keus.get("beschrijving") or "").strip()[:140]
            if 1 <= n <= len(kandidaten) and len(beschrijving) >= 10:
                k = kandidaten[n - 1]
                return k["url"], beschrijving, k["id"]
            log(f"foto: geen passende foto bij '{term}'")
    except Exception as e:
        log(f"foto zoeken mislukt ({e.__class__.__name__}: {str(e)[:80]}); artikel krijgt de standaardillustratie")
    return None, None, None


# ---------- opslaan en pushen ----------

def keuring(o, a, status, beeld, alt, bijwerken, beeld_id=""):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(a["inhoud"])
    cmd = [sys.executable, str(ROOT / "tools/nieuw_artikel.py"), "--slug", o["slug"], "--titel", a["titel"].strip(),
           "--categorie", o["categorie"], "--samenvatting", a["samenvatting"].strip(), "--inhoud", f.name,
           "--status", status]
    if beeld:
        cmd += ["--beeld", beeld, "--beeld-alt", alt]
        if beeld_id:
            cmd += ["--beeld-id", beeld_id]
    if bijwerken:
        cmd.append("--bijwerken")
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    os.unlink(f.name)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def pushen(o, titel, extra=()):
    git("add", f"artikelen/{o['slug']}.json", "index.json", *extra)
    r = git("commit", "-m", f"Artikel: {titel}")
    if r.returncode:
        log("niets te committen")
        return True
    for _ in range(2):
        git("pull", "--rebase", "-q", "origin", "main")
        if git("push", "-q", "origin", "main").returncode == 0:
            return True
        time.sleep(10)
    return False


def fotos_aanvullen(proef=False, hoeveel=None):
    """Geeft artikelen die nog geen foto hebben alsnog een foto (Pixabay of Pexels). Hooguit `foto_aanvullen_per_run`
    per run (standaard 4), zodat het rustig gaat. De plugin haalt de foto daarna naar de eigen mediabibliotheek."""
    if not (CFG.get("foto_zoeken") and (os.environ.get("PEXELS_API_KEY") or os.environ.get("PIXABAY_API_KEY"))):
        return
    hoeveel = hoeveel or int(CFG.get("foto_aanvullen_per_run", 4))
    index_pad = ROOT / "index.json"
    gedaan = []
    for p in sorted((ROOT / "artikelen").glob("*.json")):
        if len(gedaan) >= hoeveel:
            break
        art = json.loads(p.read_text(encoding="utf-8"))
        if art.get("beeld") or art.get("beeld_eigen") or art.get("status") == "draft":
            continue
        try:  # Heeft het artikel op de site al een eigen foto (bijvoorbeeld van de oude site)? Dan niet vervangen.
            r = requests.get(CFG["site"].rstrip("/") + "/wp-json/wp/v2/posts", timeout=20,
                             params={"slug": p.stem, "_fields": "featured_media"})
            if r.status_code != 200 or any(x.get("featured_media") for x in r.json()):
                continue
        except (requests.RequestException, ValueError):
            continue
        try:
            r = vraag(CFG["model_klein"], "Geef drie verschillende Engelse zoektermen (elk 2 tot 4 woorden) waarmee je op "
                      "een stockfotosite een rustige, echte foto vindt die bij dit artikel past. Van specifiek naar "
                      "algemeen. Geen merknamen. Eén zoekterm per regel, verder niets.",
                      [{"role": "user", "content": art.get("titel", "") + "\n" + art.get("samenvatting", "")}],
                      max_tokens=300, naam="foto")
            termen = [z.strip(" -*•\"'.0123456789)") for z in
                      "".join(b.text for b in r.content if b.type == "text").splitlines()]
            termen = [z[:60] for z in termen if len(z) > 2]
            if not termen:
                log(f"foto aanvullen: geen zoektermen in antwoord ({str([b.type for b in r.content])}, "
                    f"stop: {getattr(r, 'stop_reason', '')})")
        except Exception as e:
            log(f"foto aanvullen: zoekterm mislukt ({e.__class__.__name__}: {str(e)[:100]})")
            termen = []
        reserve = (CFG.get("foto_reservetermen") or {}).get(art.get("categorie", ""), "")
        if reserve and reserve not in termen:
            termen = termen[:2] + [reserve]
        term = " / ".join(termen)
        beeld, alt, beeld_id = foto(termen, p.stem, art.get("titel", ""))
        if not beeld:
            log(f"foto aanvullen: geen foto gevonden voor {p.stem} ({term})")
            continue
        art["beeld"], art["beeld_alt"], art["beeld_id"] = beeld, alt, beeld_id
        art["versie"] = int(art.get("versie", 1)) + 1
        p.write_text(json.dumps(art, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        index = json.loads(index_pad.read_text(encoding="utf-8"))
        for regel in index:
            if regel.get("slug") == p.stem:
                regel["versie"] = art["versie"]
        index_pad.write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        gedaan.append(p.stem)
        log(f"foto aanvullen: {p.stem} ({term}): {alt}")
    if gedaan and not proef:
        git("add", "index.json", *[f"artikelen/{s}.json" for s in gedaan])
        git("commit", "-m", "Foto: " + ", ".join(gedaan))
        for _ in range(2):
            git("pull", "--rebase", "-q", "origin", "main")
            if git("push", "-q", "origin", "main").returncode == 0:
                break
            time.sleep(10)


def kosten():
    t_in = sum(v[2] for v in verbruik)
    t_cache = sum(v[3] for v in verbruik)
    t_uit = sum(v[4] for v in verbruik)
    return f"{len(verbruik)} aanroepen, {t_in} in (+{t_cache} uit cache), {t_uit} uit"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("soort", choices=["nieuw", "herzien", "bijwerken", "fotos"])
    p.add_argument("--slug")
    p.add_argument("--proef", action="store_true", help="niet committen of pushen")
    a = p.parse_args()

    if not a.proef:
        git("pull", "--rebase", "-q", "origin", "main")
    if a.soort == "fotos":
        return fotos_aanvullen(a.proef, 50)
    try:
        fotos_aanvullen(a.proef)
    except Exception as e:
        log(f"foto aanvullen mislukt ({e.__class__.__name__}: {str(e)[:100]})")
    if a.soort == "bijwerken":
        try:
            return bijwerken(a)
        except Mislukt:
            sys.exit(1)
    # Mislukt een onderwerp (te weinig bronnen, keuring niet gehaald), dan probeert dezelfde run het
    # volgende onderwerp, zodat er op een schrijfdag altijd een artikel bij komt. Hooguit 3 onderwerpen.
    geprobeerd = []
    for _ in range(1 if a.slug else CFG.get("onderwerpen_per_run", 3)):
        o = kies(a.soort, a.slug, geprobeerd)
        if not o:
            break
        geprobeerd.append(o["slug"])
        OPHAAL_FOUT.clear()
        try:
            return een_onderwerp(o, a)
        except Mislukt:
            opruimen()
            log("volgende onderwerp proberen")
    if not geprobeerd:
        log("niets meer te doen")
        return
    sys.exit(1)


class Mislukt(Exception):
    pass


def opruimen():
    """Haalt halve resultaten van een mislukt onderwerp weg (niet het logboek: dat is al gepusht)."""
    git("checkout", "-q", "HEAD", "--", "artikelen", "index.json")
    git("clean", "-fdq", "artikelen")


def een_onderwerp(o, a):
    BEZIG["slug"] = o["slug"]
    log(f"{a.soort}: {o['slug']}")

    if o.get("concept"):
        c = o["concept"]
        art = {"titel": c["titel"], "samenvatting": c["samenvatting"], "inhoud": c["inhoud"],
               "foto_zoekterm": ""}
        urls = bronnen_uit_artikel(c["inhoud"])
        log(f"bestaand concept, {len(urls)} bronnen opnieuw ophalen")
        bronnen = [b for b in (ophalen(u) for u in urls) if b]
    else:
        urls = bronnen_zoeken(o)
        log(f"{len(urls)} adressen gevonden")
        bronnen, mis = bronnen_ophalen(urls)
        if len(bronnen) < 4:
            meer = bronnen_zoeken(o, overslaan=urls)
            log(f"pas {len(bronnen)} bronnen opgehaald, {len(meer)} extra adressen gezocht")
            extra, mis2 = bronnen_ophalen(meer, CFG["max_bronnen"] - len(bronnen))
            bronnen, mis = bronnen + extra, mis + mis2
        log(f"{len(bronnen)} bronnen opgehaald")
        if len(bronnen) < 4:
            return mislukt(o, a, f"te weinig bronnen ({len(bronnen)} opgehaald; niet gelukt: {fouten_kort(mis)})")
        if o.get("domeinen") and not any(toegestaan(b["url"], o["domeinen"]) and not toegestaan(b["url"])
                                         for b in bronnen):
            return mislukt(o, a, "geen pagina van het merk, de verkoper of de plek zelf opgehaald")
        art = schrijven(o, bronnen)
        log(f"geschreven: {art['titel']}")

    if len(bronnen) < 4:
        return mislukt(o, a, f"te weinig bronnen op te halen ({len(bronnen)})")

    c = controleren(art, bronnen)
    log(f"controle: {c['oordeel']}")
    status = "draft" if c["oordeel"] == "AFGEKEURD" else "publish"
    if c["oordeel"] == "GOEDGEKEURD_NA_VERBETERING":
        art.update({k: c[k] for k in ("titel", "samenvatting") if c.get(k)})
        art["inhoud"], mis = wijzigingen_toepassen(art["inhoud"], c.get("wijzigingen"))
        log(f"{len(c.get('wijzigingen') or []) - len(mis)} wijzigingen verwerkt")
        if mis:
            log(f"wijzigingen niet te plaatsen, artikel blijft concept: {mis}")
            status = "draft"

    if werkwijze_in(art):
        log(f"tekst over hoe het artikel is gemaakt, artikel blijft concept: {werkwijze_in(art)}")
        status = "draft"

    vreemd = links_in_orde(art["inhoud"], bronnen)
    if vreemd:
        log(f"links die geen bron zijn: {vreemd}")
        status = "draft"

    beeld, alt, beeld_id = (foto([art.get("foto_zoekterm"), (CFG.get("foto_reservetermen") or {}).get(o.get("categorie", ""), "")], o["slug"], art.get("titel", o["titel"]))
                            if status == "publish" else (None, None, None))
    ok, uit = keuring(o, art, status, beeld, alt, bestaat(o["slug"]), beeld_id)
    if not ok:
        log(f"keuring: {uit}")
        art = herstellen(art, uit)
        ok, uit = keuring(o, art, status, beeld, alt, bestaat(o["slug"]), beeld_id)
    log(uit)
    if not ok:
        return mislukt(o, a, "keuring niet gehaald: " + uit)

    logregel = (f"{DATUM} | {o['slug']} | {status} | {c['oordeel']} | {len(bronnen)} bronnen | {kosten()}\n"
                f"  {c['verslag'].strip()}\n")
    (ROOT / "tools/robot/logboek.txt").open("a", encoding="utf-8").write(logregel)
    extra = ["tools/robot/logboek.txt"]
    if o.get("concept"):
        git("rm", "-q", f"concepten/{o['slug']}.json")
    if a.proef:
        kopie = pathlib.Path.home() / "artikelrobot" / "proef"
        kopie.mkdir(parents=True, exist_ok=True)
        (kopie / f"{o['slug']}.json").write_text(
            (ROOT / "artikelen" / f"{o['slug']}.json").read_text(encoding="utf-8"), encoding="utf-8")
        git("reset", "-q", "--hard", "HEAD")
        git("clean", "-fdq", "artikelen", "tools/robot/logboek.txt")
        log(f"proef: niet gepusht, kopie in {kopie}/{o['slug']}.json")
    elif not pushen(o, art["titel"], extra):
        raise SystemExit("pushen lukte niet")
    log(f"klaar: {CFG['site']}/{o['slug']}/ ({status}) | {kosten()}")
    log(f"verslag controle: {c['verslag']}")


BIJWERK_OPDRACHT = (
    "Dit is een periodieke bijwerking van een artikel dat al online staat. De bronnen zijn vandaag opnieuw "
    "opgehaald. Controleer of alles nog klopt met wat de bronnen nu zeggen: bedragen, percentages, data, "
    "regels, prijzen en jaartallen. Pas aan wat veranderd is en schrap wat niet meer te onderbouwen is. "
    "Verwijder bronnen die niet meer opgehaald konden worden uit de lijst, en zet nieuwe bronnen uit de lijst "
    "hieronder erbij als je ze gebruikt. Verander verder niets aan de tekst. Is alles nog juist, geef dan "
    "GOEDGEKEURD zonder wijzigingen. AFGEKEURD betekent hier: het artikel klopt niet meer en kan niet met "
    "kleine wijzigingen worden gerepareerd.")


def laatst_bekeken(pad):
    # Commits van daisycon.py (prijstabellen) tellen niet als inhoudelijk nakijken.
    datum = git("log", "-1", "--format=%cs", "--invert-grep", "--grep=^Daisycon:", "--",
                str(pad.relative_to(ROOT))).stdout.strip() or "2000-01-01"
    try:
        gecontroleerd = json.loads(pad.read_text(encoding="utf-8")).get("gecontroleerd", "")
    except Exception:
        gecontroleerd = ""
    return max(datum, gecontroleerd)


def bijwerken(a):
    grens = (VANDAAG - datetime.timedelta(days=CFG.get("bijwerken_na_dagen", 90))).isoformat()
    s = staat()
    kandidaten = []
    for pad in (ROOT / "artikelen").glob("*.json"):
        d = json.loads(pad.read_text(encoding="utf-8"))
        if d.get("status") != "publish" or s.get(sleutel("bijwerken:" + d["slug"]), 0) >= 2:
            continue
        if a.slug and d["slug"] != a.slug:
            continue
        datum = laatst_bekeken(pad)
        if a.slug or datum <= grens:
            kandidaten.append((datum, pad, d))
    if not kandidaten:
        log("niets bij te werken")
        return
    datum, pad, d = sorted(kandidaten, key=lambda k: k[0])[0]
    o = {"slug": d["slug"], "titel": d["titel"], "categorie": d["categorie"], "zoekwoorden": d["titel"],
         "aanwijzing": "Zoek de actuele stand van zaken."}
    BEZIG["slug"] = "bijwerken:" + o["slug"]
    log(f"bijwerken: {o['slug']} (laatst bekeken {datum})")

    urls = bronnen_uit_artikel(d["inhoud"])
    bronnen = [b for b in (ophalen(u) for u in urls) if b]
    log(f"{len(bronnen)} van {len(urls)} bronnen opnieuw opgehaald")
    if len(bronnen) < 4:
        extra_urls = [u for u in bronnen_zoeken(o, overslaan=urls) if u not in urls]
        bronnen += bronnen_ophalen(extra_urls, CFG["max_bronnen"] - len(bronnen))[0]
        log(f"aangevuld tot {len(bronnen)} bronnen")
    if len(bronnen) < 4:
        o["slug"] = "bijwerken:" + o["slug"]
        return mislukt(o, a, f"te weinig bronnen ({len(bronnen)}); artikel blijft zoals het is")

    art = {"titel": d["titel"], "samenvatting": d["samenvatting"], "inhoud": zonder_prijzen(d["inhoud"])}
    c = controleren(art, bronnen, BIJWERK_OPDRACHT)
    log(f"controle: {c['oordeel']}")
    if c["oordeel"] == "AFGEKEURD":
        o["slug"] = "bijwerken:" + o["slug"]
        return mislukt(o, a, "artikel klopt niet meer, blijft voorlopig online; verslag: " + c["verslag"])

    wijzigingen = c.get("wijzigingen") or []
    if c["oordeel"] == "GOEDGEKEURD" or not wijzigingen:
        d["gecontroleerd"] = VANDAAG.isoformat()
        pad.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        log("alles klopt nog; alleen de controledatum bijgewerkt")
        titel = d["titel"]
    else:
        art.update({k: c[k] for k in ("titel", "samenvatting") if c.get(k)})
        art["inhoud"], mis = wijzigingen_toepassen(art["inhoud"], wijzigingen)
        if mis:
            o["slug"] = "bijwerken:" + o["slug"]
            return mislukt(o, a, f"wijzigingen niet te plaatsen: {mis}")
        if werkwijze_in(art):
            o["slug"] = "bijwerken:" + o["slug"]
            return mislukt(o, a, f"tekst over hoe het artikel is gemaakt: {werkwijze_in(art)}")
        vreemd = links_in_orde(art["inhoud"], bronnen)
        if vreemd:
            o["slug"] = "bijwerken:" + o["slug"]
            return mislukt(o, a, f"links die geen bron zijn: {vreemd}")
        ok, uit = keuring(o, art, "publish", d.get("beeld"), d.get("beeld_alt"), True, d.get("beeld_id", ""))
        log(uit)
        if not ok:
            o["slug"] = "bijwerken:" + o["slug"]
            return mislukt(o, a, "keuring niet gehaald: " + uit)
        titel = art["titel"]

    (ROOT / "tools/robot/logboek.txt").open("a", encoding="utf-8").write(
        f"{DATUM} | {d['slug']} | bijgewerkt | {c['oordeel']} | {len(bronnen)} bronnen | {kosten()}\n"
        f"  {c['verslag'].strip()}\n")
    if a.proef:
        git("reset", "-q", "--hard", "HEAD")
        git("clean", "-fq", "tools/robot/logboek.txt")
        log("proef: niet gepusht")
    elif not pushen(o, "bijgewerkt: " + titel, ["tools/robot/logboek.txt"]):
        raise SystemExit("pushen lukte niet")
    log(f"klaar: {CFG['site']}/{d['slug']}/ | {kosten()}")
    log(f"verslag controle: {c['verslag']}")


def meld_in_logboek(slug, reden, proef=False):
    """Zet een mislukte run in het logboek op GitHub, zodat de reden ook zonder het serverlog te zien is.
    Het weekoverzicht leest deze regels mee. Mag zelf nooit een run laten struikelen."""
    try:
        reden = re.sub(r"sk-[A-Za-z0-9_-]{6,}", "sk-...", " ".join(str(reden).split()))[:400]
        regel = f"{DATUM} | {slug} | mislukt | {reden} | {kosten()}\n"
        if proef:
            log("proef: niet in het logboek gezet: " + regel.strip())
            return
        with (ROOT / "tools/robot/logboek.txt").open("a", encoding="utf-8") as f:
            f.write(regel)
        git("add", "tools/robot/logboek.txt")
        if git("commit", "-q", "-m", f"Robot: mislukt ({slug})", "--", "tools/robot/logboek.txt").returncode:
            return
        for _ in range(2):
            git("pull", "--rebase", "--autostash", "-q", "origin", "main")
            if git("push", "-q", "origin", "main").returncode == 0:
                return
            time.sleep(10)
    except Exception as e:
        log(f"logboek bijwerken mislukt ({e.__class__.__name__})")


def mislukt(o, a, reden):
    s = staat()
    s[sleutel(o["slug"])] = s.get(sleutel(o["slug"]), 0) + 1
    staat_opslaan(s)
    log(f"MISLUKT {o['slug']}: {reden} | {kosten()}")
    meld_in_logboek(o["slug"], reden, a.proef)
    raise Mislukt(reden)


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        if isinstance(e.code, str):  # bijvoorbeeld "API bleef fouten geven"
            meld_in_logboek(BEZIG["slug"], e.code, "--proef" in sys.argv)
        raise
    except Exception as e:
        meld_in_logboek(BEZIG["slug"], f"onverwachte fout: {e.__class__.__name__}: {e}", "--proef" in sys.argv)
        raise
