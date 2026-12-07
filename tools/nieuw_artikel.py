#!/usr/bin/env python3
"""Controleert een artikel en zet het klaar voor de site.

Gebruik:
  python3 tools/nieuw_artikel.py --slug wanneer-zindelijk-worden \
      --titel "Wanneer wordt een kind zindelijk?" --categorie peuter \
      --samenvatting "Een of twee zinnen." --inhoud /pad/naar/inhoud.html \
      [--beeld https://images.pexels.com/photos/... --beeld-alt "Wat er op de foto staat"]
      [--status publish|draft] [--bijwerken]
"""
import argparse, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATEGORIEEN = {"zwangerschap", "baby", "peuter", "kleuter", "schoolkids"}
TOEGESTANE_BLOKKEN = {"group", "paragraph", "heading", "list", "list-item", "table", "details"}


def fout(tekst):
    print("FOUT: " + tekst)
    sys.exit(1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--slug", required=True)
    p.add_argument("--titel", required=True)
    p.add_argument("--categorie", required=True)
    p.add_argument("--samenvatting", required=True)
    p.add_argument("--inhoud", required=True)
    p.add_argument("--beeld", default="", help="foto van Pexels (images.pexels.com) of Pixabay (pixabay.com/get)")
    p.add_argument("--beeld-alt", default="", help="beschrijving van de foto")
    p.add_argument("--beeld-id", default="", help="herkomst van de foto, bijvoorbeeld pixabay:12345 (tegen dubbele foto's)")
    p.add_argument("--status", default="publish", choices=["publish", "draft"])
    p.add_argument("--bijwerken", action="store_true", help="bestaand artikel vervangen (versie gaat omhoog)")
    a = p.parse_args()

    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a.slug) or len(a.slug) > 80:
        fout("slug mag alleen kleine letters, cijfers en streepjes bevatten")
    if a.categorie not in CATEGORIEEN:
        fout("categorie moet een van deze zijn: " + ", ".join(sorted(CATEGORIEEN)))
    if not (10 <= len(a.titel) <= 90):
        fout("titel moet 10 tot 90 tekens zijn")
    if not (40 <= len(a.samenvatting) <= 200):
        fout("samenvatting moet 40 tot 200 tekens zijn")

    if a.beeld:
        if not (re.fullmatch(r"https://images\.pexels\.com/photos/[0-9]+/[A-Za-z0-9_-]+\.(jpe?g|png)(\?[A-Za-z0-9=&%._-]*)?", a.beeld)
                or re.fullmatch(r"https://pixabay\.com/get/[A-Za-z0-9_-]+\.(jpe?g|png)", a.beeld)):
            fout("beeld moet een fotobestand op images.pexels.com of pixabay.com/get zijn")
        if not (10 <= len(a.beeld_alt) <= 140):
            fout("bij een beeld hoort een beschrijving (--beeld-alt) van 10 tot 140 tekens")

    inhoud = pathlib.Path(a.inhoud).read_text(encoding="utf-8").strip()
    if len(inhoud.encode("utf-8")) > 150_000:
        fout("inhoud is te groot")

    openers = re.findall(r"<!-- wp:([a-z-]+)(?: \{.*?\})? -->", inhoud)
    sluiters = re.findall(r"<!-- /wp:([a-z-]+) -->", inhoud)
    onbekend = set(openers) - TOEGESTANE_BLOKKEN
    if onbekend:
        fout("niet-toegestane blokken: " + ", ".join(sorted(onbekend)))
    if sorted(openers) != sorted(sluiters):
        fout("blokken zijn niet netjes geopend en gesloten")
    zonder_blokken = re.sub(r"<!--.*?-->", "", inhoud, flags=re.S)
    if re.search(r"<(script|style|iframe|img|form|input|object|embed)\b", zonder_blokken, re.I):
        fout("inhoud bevat html die niet is toegestaan")
    if re.search(r"\son[a-z]+\s*=", zonder_blokken, re.I) or "javascript:" in zonder_blokken.lower():
        fout("inhoud bevat scriptcode")
    if 'class="wp-block-group ev-kort"' not in inhoud:
        fout('het blok "In het kort" ontbreekt')
    if 'class="wp-block-group ev-bronnen"' not in inhoud:
        fout('het blok "Bronnen" ontbreekt')
    if len(re.findall(r'<h2 class="wp-block-heading"', inhoud)) < 3:
        fout("minstens drie tussenkoppen (h2) nodig")
    bronnen = inhoud.split('class="wp-block-group ev-bronnen"', 1)[1]
    if len(re.findall(r'<a href="https://', bronnen)) < 4:
        fout("minstens vier bronnen met een https-link nodig")
    woorden = len(re.sub(r"<[^>]+>", " ", zonder_blokken).split())
    if woorden < 600:
        fout(f"artikel is te kort ({woorden} woorden, minimaal 600)")
    if re.search(r"\[[A-Z ]{3,}\]|lorem ipsum", zonder_blokken, re.I):
        fout("er staat nog een invulplek in de tekst")

    doel = ROOT / "artikelen" / f"{a.slug}.json"
    versie = 1
    if doel.exists():
        if not a.bijwerken:
            fout("dit artikel bestaat al; gebruik --bijwerken om het te vervangen")
        versie = int(json.loads(doel.read_text(encoding="utf-8")).get("versie", 1)) + 1

    gegevens = {
        "slug": a.slug, "titel": a.titel, "categorie": a.categorie,
        "samenvatting": a.samenvatting, "status": a.status, "versie": versie,
    }
    if a.beeld:
        gegevens["beeld"] = a.beeld
        gegevens["beeld_alt"] = a.beeld_alt
        if re.fullmatch(r"(pixabay|pexels):[0-9]+", a.beeld_id):
            gegevens["beeld_id"] = a.beeld_id
    gegevens["inhoud"] = inhoud
    doel.write_text(json.dumps(gegevens, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    index_pad = ROOT / "index.json"
    index = [r for r in json.loads(index_pad.read_text(encoding="utf-8")) if r.get("slug") != a.slug]
    index.append({"slug": a.slug, "versie": versie})
    index_pad.write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"OK: artikelen/{a.slug}.json (versie {versie}, {woorden} woorden, status {a.status})")


if __name__ == "__main__":
    main()
