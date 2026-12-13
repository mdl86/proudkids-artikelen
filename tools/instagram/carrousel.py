import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
ZACHT = (251, 244, 238)
INKT = (43, 31, 46)
BES = (155, 36, 86)
PERZIK = (255, 180, 138)
GRIJS = (90, 74, 85)
RAND = (226, 213, 204)
WIT = (255, 255, 255)
M = 96  # marge


def font(naam, grootte, gewicht):
    map_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
    pad = os.path.join(map_, {"kop": "space-grotesk-latin-wght-normal.ttf", "tekst": "inter-latin-wght-normal.ttf"}[naam])
    f = ImageFont.truetype(pad, grootte)
    f.set_variation_by_axes([gewicht])
    return f


def regels(d, tekst, f, breedte):
    if "\n" in tekst:
        return [r for deel in tekst.split("\n") for r in regels(d, deel, f, breedte)]
    uit, regel = [], ""
    for woord in tekst.split():
        proef = (regel + " " + woord).strip()
        if d.textlength(proef, font=f) <= breedte:
            regel = proef
        else:
            uit.append(regel)
            regel = woord
    if regel:
        uit.append(regel)
    return uit


def blok(d, x, y, tekst, f, kleur, breedte, interlinie=1.28):
    for r in regels(d, tekst, f, breedte):
        d.text((x, y), r, font=f, fill=kleur)
        y += int(f.size * interlinie)
    return y


def kader(d, nr, totaal, donker=False):
    kl = WIT if donker else BES
    d.text((M, H - 110), "proudkids.nl", font=font("kop", 34, 700), fill=kl)
    t = f"{nr}/{totaal}"
    f = font("tekst", 28, 500)
    d.text((W - M - d.textlength(t, font=f), H - 104), t, font=f, fill=(WIT if donker else GRIJS))
    if nr < totaal:
        kl2 = PERZIK if donker else BES
        x, y = W - M - 44, 92
        d.line((x, y, x + 40, y), fill=kl2, width=5)
        d.polygon([(x + 44, y), (x + 28, y - 12), (x + 28, y + 12)], fill=kl2)


def omslag(kicker, titel, sub, nr, totaal):
    im = Image.new("RGB", (W, H), BES)
    d = ImageDraw.Draw(im)
    d.ellipse((W - 420, -160, W + 220, 480), fill=(176, 58, 108))
    d.ellipse((-200, H - 520, 360, H + 40), fill=(140, 30, 76))
    d.rounded_rectangle((M, 250, M + d.textlength(kicker, font=font("tekst", 30, 600)) + 48, 306), 28, fill=PERZIK)
    d.text((M + 24, 258), kicker, font=font("tekst", 30, 600), fill=INKT)
    y = blok(d, M, 360, titel, font("kop", 92, 700), WIT, W - 2 * M, 1.12)
    blok(d, M, y + 40, sub, font("tekst", 40, 400), (246, 226, 234), W - 2 * M)
    d.text((M, H - 240), "Swipe voor de antwoorden", font=font("tekst", 30, 500), fill=PERZIK)
    kader(d, nr, totaal, donker=True)
    return im


def kopslide(kop, nr, totaal):
    im = Image.new("RGB", (W, H), ZACHT)
    d = ImageDraw.Draw(im)
    y = blok(d, M, 0, kop, font("kop", 76, 700), INKT, W - 2 * M, 1.12)
    return im, d, y + 50


def centreer(im, totaal_nr):
    """Inhoud is vanaf y=0 getekend; schuif hem verticaal naar het midden en teken het kader."""
    nr, totaal = totaal_nr
    bbox = Image.eval(im, lambda v: 255 - v).convert("L").point(lambda v: 255 if v > 12 else 0).getbbox()
    hoog = bbox[3] if bbox else 0
    top = max(170, (H - hoog) // 2 - 30)
    uit = Image.new("RGB", (W, H), ZACHT)
    uit.paste(im.crop((0, 0, W, H - top)), (0, top))
    d = ImageDraw.Draw(uit)
    d.rectangle((0, 0, 18, H), fill=PERZIK)
    kader(d, nr, totaal)
    return uit


def tekstslide(kop, alineas, nr, totaal, accent=None):
    im, d, y = kopslide(kop, nr, totaal)
    if accent:
        groot, klein = accent
        d.text((M, y), groot, font=font("kop", 190, 700), fill=BES)
        y += 215
        y = blok(d, M, y, klein, font("tekst", 42, 600), INKT, W - 2 * M) + 40
    for a in alineas:
        y = blok(d, M, y, a, font("tekst", 44, 400), GRIJS, W - 2 * M, 1.4) + 36
    return centreer(im, (nr, totaal))


def lijstslide(kop, items, nr, totaal, nummers=False):
    im, d, y = kopslide(kop, nr, totaal)
    f = font("tekst", 44, 450)
    for i, it in enumerate(items, 1):
        if nummers:
            d.ellipse((M, y + 2, M + 52, y + 58), fill=BES)
            n = str(i)
            fn = font("kop", 30, 700)
            d.text((M + 26 - d.textlength(n, font=fn) / 2, y + 9), n, font=fn, fill=WIT)
        else:
            d.ellipse((M + 14, y + 16, M + 36, y + 38), fill=PERZIK)
        y = blok(d, M + 80, y, it, f, INKT, W - 2 * M - 80, 1.32) + 28
    return centreer(im, (nr, totaal))


def tabelslide(kop, kolommen, rijen, voet, nr, totaal):
    im, d, y = kopslide(kop, nr, totaal)
    breed = W - 2 * M
    x0 = [M + int(breed * p) for p in kolommen[1]]
    fk = font("tekst", 32, 600)
    d.rounded_rectangle((M - 20, y, W - M + 20, y + 78), 18, fill=BES)
    for x, t in zip(x0, kolommen[0]):
        d.text((x, y + 20), t, font=fk, fill=WIT)
    y += 90
    for i, rij in enumerate(rijen):
        hoogte = 0
        for j, (x, t) in enumerate(zip(x0, rij)):
            w = (x0[j + 1] - x - 20) if j + 1 < len(x0) else (W - M - x)
            f = font("tekst", 40, 700 if j == len(rij) - 1 else 400)
            yy = blok(d, x, y, t, f, INKT, w, 1.25)
            hoogte = max(hoogte, yy - y)
        y += hoogte + 22
        if i < len(rijen) - 1:
            d.line((M, y - 10, W - M, y - 10), fill=RAND, width=2)
    blok(d, M, y + 30, voet, font("tekst", 36, 400), GRIJS, W - 2 * M, 1.4)
    return centreer(im, (nr, totaal))


def slot(kop, tekst, adres, bron, nr, totaal):
    im = Image.new("RGB", (W, H), INKT)
    d = ImageDraw.Draw(im)
    y = blok(d, M, 200, kop, font("kop", 76, 700), WIT, W - 2 * M, 1.12) + 40
    y = blok(d, M, y, tekst, font("tekst", 40, 400), (220, 207, 216), W - 2 * M, 1.4) + 60
    f = font("tekst", 36, 600)
    d.rounded_rectangle((M, y, M + d.textlength(adres, font=f) + 64, y + 84), 42, fill=PERZIK)
    d.text((M + 32, y + 20), adres, font=f, fill=INKT)
    y += 150
    d.text((M, y), "Link in bio · bewaar deze post", font=font("tekst", 30, 500), fill=PERZIK)
    blok(d, M, H - 250, bron, font("tekst", 26, 400), (170, 155, 168), W - 2 * M, 1.4)
    kader(d, nr, totaal, donker=True)
    return im


def bewaar(naam, slides):
    for i, im in enumerate(slides, 1):
        im.save(f"uit/{naam}-{i}.png")


if __name__ == "__main__":
    import os
    os.makedirs("uit", exist_ok=True)  # voorbeelden komen in ./uit
    T = 6
    bewaar("zwangerschapsverlof", [
        omslag("Zwanger?", "Wanneer begint je zwangerschaps-\nverlof?", "Zo reken je het uit, in 5 slides.", 1, T),
        tekstslide("Je kiest zelf de startdag", [
            "Je zwangerschapsverlof gaat in tussen 6 en 4 weken vóór de dag ná je uitgerekende datum.",
            "Verwacht je een tweeling of meerling? Dan is dat tussen 10 en 8 weken."], 2, T,
            accent=("6–4", "weken vóór de dag na je uitgerekende datum")),
        tekstslide("Na de geboorte: minstens 10 weken", [
            "Je bevallingsverlof begint de dag na de geboorte en duurt altijd minstens 10 weken.",
            "Samen duurt je verlof minstens 16 weken. Bij een tweeling of meerling 20 weken."], 3, T,
            accent=("16", "weken verlof, minimaal")),
        lijstslide("Later gestopt of kind eerder?", [
            "Dagen zwangerschapsverlof die je niet opnam, schuiven door naar je bevallingsverlof.",
            "Begin je 5 weken van tevoren? Dan krijg je 1 week extra bevallingsverlof.",
            "Let op: ben je ziek in de weken waarin je al met verlof had mogen gaan, dan schuiven die dagen niet door."], 4, T),
        tabelslide("Je kind komt eerder of later", (["Je kind komt", "Voor", "Na", "Samen"], [0, .46, .64, .81]), [
            ["op de uitgerekende dag", "6 wk", "10 wk", "16 wk"],
            ["1 week te vroeg", "5 wk", "11 wk", "16 wk"],
            ["2 weken te laat", "8 wk", "10 wk", "18 wk"]],
            "Voorbeeld van de Rijksoverheid voor iemand die 6 weken van tevoren stopt met werken.", 5, T),
        slot("Reken je eigen data uit", "Met de gratis rekenhulp zie je meteen wanneer je verlof begint en eindigt. Ook voor het verlof van je partner.",
             "proudkids.nl/zwangerschapsverlof", "Bron: UWV en Rijksoverheid, regels zoals beschreven in december 2026. Geen persoonlijk advies; vraag het na bij je werkgever of het UWV.", 6, T),
    ])
    bewaar("zindelijkheid", [
        omslag("Peuter", "Is je peuter klaar voor het potje?", "Wanneer je begint en hoe je het aanpakt.", 1, T),
        tabelslide("Er is geen vaste leeftijd", (["Leeftijd", "Wat gebeurt er meestal?"], [0, .36]), [
            ["1,5 tot 2 jaar", "Interesse in het potje"],
            ["2 tot 3 jaar", "Controle over blaas en darmen"],
            ["3 tot 4 jaar", "’s nachts zindelijk"]],
            "Elk kind is anders en is op een ander moment klaar. Overdag en ’s nachts zijn twee aparte stappen.", 2, T),
        lijstslide("5 tekenen dat je kind eraan toe is", [
            "Het doet na wat anderen doen",
            "Het weet wat waar hoort",
            "Het zegt ‘nee’ en laat zien dat het een eigen persoon is",
            "Het laat merken dat de luier nat of vies is",
            "Het ziet anderen naar de wc gaan en doet dat na"], 3, T, nummers=True),
        lijstslide("Zo begin je", [
            "Zet een potje neer. In het begin mag je kind er gewoon met luier op.",
            "Kleding die makkelijk uit en aan gaat.",
            "Vaste momenten: na het wakker worden, na het eten, voor het weggaan en na thuiskomst.",
            "Houd het kort: een paar minuten is genoeg."], 4, T, nummers=True),
        tekstslide("Blijf positief", [
            "Kies een rustige periode. Dus niet als je kind ziek is, of bij een verhuizing of een broertje of zusje op komst.",
            "Straf nooit als het niet lukt. Moeten kinderen iets wat ze niet leuk vinden, dan gaan ze zich verzetten en duurt leren langer."], 5, T),
        slot("Alles over zindelijk worden", "Lees het hele stuk, ook over ’s nachts droog worden en wat je doet als het niet lukt.",
             "proudkids.nl/tijd-voor-zindelijkheid", "Bron: GroeiGids. Vragen of lukt het niet? Neem contact op met het consultatiebureau. Bij pijn of klachten rond het poepen: bel de huisarts.", 6, T),
    ])
