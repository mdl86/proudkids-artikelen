"""Opgemaakte weekmail (HTML, geschikt voor mailprogramma's: tabellen en inline stijl, geen losse CSS).

maak_html(data) krijgt de cijfers per site (zie VOORBEELD onderaan) en geeft één HTML-document terug.
Ontwerp: per site een kaart in de eigen huisstijl, vier grote cijfers met een pijl t.o.v. vorige week,
daaronder in gewone woorden wat er nieuw is, wat het meest gelezen werd en waar mensen op zochten.
"""
from html import escape

HUISSTIJL = {
    "proudkids": {"naam": "Proudkids", "kleur": "#9B2456", "accent": "#FFB48A", "zacht": "#FBF4EE",
                  "inkt": "#2B1F2E", "rand": "#EFE5DD", "link": "#9B2456"},
    "energieverstand": {"naam": "Energieverstand", "kleur": "#0E1F2B", "accent": "#FFD21F", "zacht": "#F2F5F7",
                        "inkt": "#0E1F2B", "rand": "#E3E8EC", "link": "#1552C7"},
}
FONT = "font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;"
GROEN, GROEN_BG = "#0B6B2E", "#E3F4E8"
ROOD, ROOD_BG = "#A3261E", "#FCE8E6"
GRIJS, GRIJS_BG = "#4A5560", "#EEF1F4"


def getal(x):
    return f"{int(round(x or 0)):,}".replace(",", ".")


def euro(x):
    return "€ " + f"{float(x or 0):,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def verschil(nu, toen):
    """Chip met pijl: groen omhoog, rood omlaag, grijs als er niets te vergelijken is."""
    if toen is None:
        tekst, kl, bg = "eerste meting", GRIJS, GRIJS_BG
    elif not toen and not nu:
        tekst, kl, bg = "gelijk", GRIJS, GRIJS_BG
    elif not toen:
        tekst, kl, bg = "▲ nieuw", GROEN, GROEN_BG
    else:
        v = (nu - toen) / toen * 100
        if abs(v) < 1:
            tekst, kl, bg = "● gelijk", GRIJS, GRIJS_BG
        elif v > 0:
            tekst, kl, bg = f"▲ {v:.0f}% meer", GROEN, GROEN_BG
        else:
            tekst, kl, bg = f"▼ {abs(v):.0f}% minder", ROOD, ROOD_BG
    return (f'<span style="display:inline-block;padding:3px 9px;border-radius:999px;background:{bg};'
            f'color:{kl};font-size:13px;font-weight:700;{FONT}">{escape(tekst)}</span>')


def tegel(waarde, label, uitleg, chip, stijl):
    return (f'<td width="50%" valign="top" style="padding:6px;">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
            f'style="background:#FFFFFF;border:1px solid {stijl["rand"]};border-radius:14px;">'
            f'<tr><td style="padding:16px 16px 14px 16px;{FONT}">'
            f'<div style="font-size:15px;font-weight:700;color:{stijl["inkt"]};">{escape(label)}</div>'
            f'<div style="font-size:34px;line-height:40px;font-weight:800;color:{stijl["kleur"]};margin:6px 0 8px 0;">{waarde}</div>'
            f'{chip}'
            f'<div style="font-size:13px;line-height:18px;color:{GRIJS};margin-top:8px;">{escape(uitleg)}</div>'
            f'</td></tr></table></td>')


def lijstje(kop, items, stijl, leeg="Nog niets deze week."):
    if items:
        rijen = "".join(
            f'<tr><td valign="top" width="22" style="padding:5px 0;{FONT}font-size:16px;color:{stijl["kleur"]};font-weight:800;">{i}.</td>'
            f'<td style="padding:5px 0;{FONT}font-size:16px;line-height:23px;color:{stijl["inkt"]};">{tekst}</td></tr>'
            for i, tekst in enumerate(items, 1))
    else:
        rijen = f'<tr><td style="padding:5px 0;{FONT}font-size:16px;color:{GRIJS};">{escape(leeg)}</td></tr>'
    return (f'<tr><td style="padding:18px 22px 4px 22px;{FONT}">'
            f'<div style="font-size:18px;font-weight:800;color:{stijl["inkt"]};margin-bottom:4px;">{escape(kop)}</div>'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rijen}</table></td></tr>')


def site_kaart(s):
    st = dict(HUISSTIJL.get(s["sleutel"], HUISSTIJL["energieverstand"]))
    b_nu, b_toen = s.get("bezoekers", (0, None))
    g_nu, g_toen = s.get("google_vertoningen", (0, None))
    a_nu, a_toen = s.get("adv_kliks", (0, None))
    verdiend = s.get("verdiend", 0)
    tegels = (
        "<tr>" + tegel(getal(b_nu), "Bezoekers", "Mensen die de site bekeken (alleen wie cookies accepteerde).",
                       verschil(b_nu, b_toen), st)
        + tegel(getal(g_nu), "Gezien in Google", f"Zo vaak stond de site in de zoekresultaten. {getal(s.get('google_kliks', (0,))[0])} keer aangeklikt.",
                verschil(g_nu, g_toen), st) + "</tr>"
        "<tr>" + tegel(getal(a_nu), "Klikken op advertenties", "Bezoekers die doorklikten naar een winkel of aanbieder.",
                       verschil(a_nu, a_toen), st)
        + tegel(euro(verdiend), "Verdiend", s.get("verdiend_uitleg") or "Commissie die deze week binnenkwam.",
                verschil(verdiend, s.get("verdiend_toen")), st) + "</tr>")
    nieuw = [f'<a href="{escape(u)}" style="color:{st["link"]};text-decoration:underline;">{escape(t)}</a>'
             for t, u in s.get("nieuw", [])]
    gelezen = [f'{escape(t)} <span style="color:{GRIJS};">({getal(n)}x)</span>' for t, n in s.get("gelezen", [])]
    zoek = [f'“{escape(t)}” <span style="color:{GRIJS};">({getal(n)}x gezien)</span>' for t, n in s.get("zoekwoorden", [])]
    extra = s.get("extra") or []
    extra_html = "".join(
        f'<tr><td style="padding:6px 22px 0 22px;{FONT}font-size:15px;line-height:22px;color:{st["inkt"]};">• {escape(r)}</td></tr>'
        for r in extra)
    return (
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
        f'style="background:{st["zacht"]};border-radius:18px;margin:0 0 22px 0;overflow:hidden;">'
        f'<tr><td style="background:{st["kleur"]};padding:18px 22px;{FONT}">'
        f'<span style="font-size:22px;font-weight:800;color:#FFFFFF;">{escape(st["naam"])}</span>'
        f'<span style="display:inline-block;margin-left:10px;padding:3px 10px;border-radius:999px;background:{st["accent"]};'
        f'color:{st["inkt"]};font-size:13px;font-weight:700;">{escape(s["domein"])}</span></td></tr>'
        f'<tr><td style="padding:12px 16px 4px 16px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{tegels}</table></td></tr>'
        + lijstje("Nieuw op de site", nieuw, st, "Geen nieuwe artikelen deze week.")
        + lijstje("Meest gelezen", gelezen, st)
        + lijstje("Waar mensen op zochten in Google", zoek, st, "Google toont de site nog nergens vaak.")
        + (f'<tr><td style="padding:16px 22px 0 22px;{FONT}font-size:18px;font-weight:800;color:{st["inkt"]};">Verder</td></tr>' + extra_html if extra else "")
        + f'<tr><td style="padding:0 0 20px 0;"></td></tr></table>')


def maak_html(data):
    sites = data["sites"]
    som_b = sum(s.get("bezoekers", (0,))[0] or 0 for s in sites)
    som_g = sum(s.get("google_vertoningen", (0,))[0] or 0 for s in sites)
    som_e = sum(s.get("verdiend", 0) or 0 for s in sites)
    som_n = sum(len(s.get("nieuw", [])) for s in sites)
    let_op = data.get("let_op") or []
    if let_op:
        status = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#FFF4CC;border:2px solid #F2C200;border-radius:14px;">'
                  f'<tr><td style="padding:14px 18px;{FONT}font-size:16px;line-height:23px;color:#3D3000;">'
                  f'<b style="font-size:17px;">⚠️ Even aandacht nodig</b><br>' + "<br>".join("• " + escape(r) for r in let_op) + '</td></tr></table>')
    else:
        status = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{GROEN_BG};border-radius:14px;">'
                  f'<tr><td style="padding:14px 18px;{FONT}font-size:16px;line-height:23px;color:{GROEN};">'
                  f'<b>✅ Alles draait.</b> Je hoeft niets te doen.</td></tr></table>')
    samenvatting = (f'Samen <b>{getal(som_b)} bezoekers</b>, <b>{getal(som_g)} keer gezien in Google</b>, '
                    f'<b>{euro(som_e)} verdiend</b> en <b>{som_n} nieuwe artikelen</b>.')
    kaarten = "".join(site_kaart(s) for s in sites)
    return f"""<!DOCTYPE html>
<html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><title>Weekoverzicht week {data['week']}</title></head>
<body style="margin:0;padding:0;background:#E9EDF1;">
<div style="display:none;max-height:0;overflow:hidden;">{escape(f"{getal(som_b)} bezoekers, {getal(som_g)}x gezien in Google, {euro(som_e)} verdiend")}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#E9EDF1;"><tr><td align="center" style="padding:20px 10px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;">
<tr><td style="padding:6px 6px 14px 6px;{FONT}">
<div style="font-size:14px;font-weight:700;color:{GRIJS};text-transform:uppercase;letter-spacing:.06em;">Weekoverzicht · week {data['week']}</div>
<div style="font-size:28px;line-height:34px;font-weight:800;color:#0E1F2B;margin:4px 0 8px 0;">{escape(data['periode'])}</div>
<div style="font-size:17px;line-height:25px;color:#22303B;">{samenvatting}</div>
</td></tr>
<tr><td style="padding:0 0 22px 0;">{status}</td></tr>
<tr><td>{kaarten}</td></tr>
<tr><td style="padding:4px 8px 24px 8px;{FONT}font-size:13px;line-height:19px;color:{GRIJS};">
Bezoekers komen uit Google Analytics (alleen wie cookies accepteerde, dus het echte aantal ligt hoger). Google-cijfers lopen twee dagen achter.
Advertenties en verdiensten komen uit Daisycon; een verkoop telt pas mee als de winkel hem goedkeurt.
Deze mail komt elke maandag om 8:00 automatisch.</td></tr>
</table></td></tr></table></body></html>"""


VOORBEELD = {
    "week": 50, "periode": "7 t/m 13 december 2026", "let_op": [],
    "sites": [
        {"sleutel": "proudkids", "domein": "proudkids.nl",
         "bezoekers": (22, None), "google_vertoningen": (1415, 280), "google_kliks": (1,), "adv_kliks": (27, None),
         "verdiend": 0, "verdiend_toen": None,
         "nieuw": [("Babynamen 2026: populairste namen", "https://proudkids.nl/populairste-babynamen-2026/"),
                   ("Jongensnamen 2026", "https://proudkids.nl/jongensnamen-2026/"),
                   ("Babyvoeding schema van 0 tot 12 maanden", "https://proudkids.nl/babyvoeding/")],
         "gelezen": [("Homepage", 16), ("Gentle parenting", 4), ("Aanvullend geboorteverlof", 3)],
         "zoekwoorden": [("aanvullend geboorteverlof", 79), ("aanvragen aanvullend geboorteverlof", 28), ("aanvullend geboorteverlof 9 weken", 23)],
         "extra": ["Advertenties: 15 winkels goedgekeurd, 18 wachten nog op antwoord.",
                   "Meeste klikken naar Mijn Hummeltje (10), Little Dutch (8) en Goedgemerkt (5)."]},
        {"sleutel": "energieverstand", "domein": "energieverstand.nl",
         "bezoekers": (11, None), "google_vertoningen": (276, 139), "google_kliks": (0,), "adv_kliks": (0, None),
         "verdiend": 0, "verdiend_toen": None,
         "nieuw": [("Beste thuisbatterij met stekker", "https://energieverstand.nl/beste-thuisbatterij-met-stekker/"),
                   ("Buurtbatterij: wat is het en wat kost het?", "https://energieverstand.nl/buurtbatterij/"),
                   ("Subsidie voor een thuisbatterij per provincie", "https://energieverstand.nl/subsidie-thuisbatterij-provincie-gemeente/")],
         "gelezen": [("Homepage", 13)],
         "zoekwoorden": [("capaciteit thuisbatterij", 5), ("engie thuisbatterij prijs", 4), ("hoe groot moet een thuisbatterij zijn", 2)],
         "extra": ["Daisycon heeft de site goedgekeurd. Op de site: Energievergelijker en energiedirect.",
                   "Wachten op antwoord: Vattenfall, Budget Thuis, Essent, Eneco en Innova."]},
    ],
}

if __name__ == "__main__":
    import sys
    sys.stdout.write(maak_html(VOORBEELD))
