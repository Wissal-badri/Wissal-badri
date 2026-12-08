#!/usr/bin/env python3
"""Dessine les cartes SVG du README dans cards/ à partir de data/profil.json.

Chaque carte est un SVG autonome affiché par <img> : GitHub n'y exécute aucun
script, donc seules les animations CSS et les polices intégrées en data URI
fonctionnent. Les textes des cartes sont dans le bloc CONTENU ci-dessous.

Les polices sont des sous-ensembles ASCII : pas d'accents ni de caractères
spéciaux (tiret long, point médian) dans les textes des cartes.
FIGE=1 désactive les animations (pratique pour un aperçu).
"""
import base64
import datetime as dt
import json
import os
from html import escape

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CARTES = os.path.join(RACINE, "cards")
FIGE = bool(os.environ.get("FIGE"))

# ─────────────────────────────── CONTENU ───────────────────────────────
PROFIL = {
    "surtitre": "SOFTWARE ENGINEERING STUDENT  /  CASABLANCA",
    "prenom": "Wissal",
    "nom": "Badri",
    "accroche": ["I build full-stack web and mobile apps,", "from the database to the interface."],
}
PILE = [  # (rubrique, technologies) affichées dans le terminal de l'en-tête
    ("front", "react angular flutter"),
    ("back", "spring-boot .net laravel"),
    ("", "node express"),
    ("data", "oracle postgres mysql mongo"),
]
TUILES = [  # (fichier, étiquette, thème, nombre, mot, texte) ; "{repos}" vient des données
    ("build", "BUILD", "prune", "{repos}", "repositories",
     "Web, mobile and backend projects, from Spring Boot APIs to Flutter apps."),
    ("stack", "STACK", "lilas", "20+", "technologies",
     "React, Angular, Flutter, Spring Boot, .NET, Laravel, Oracle and more."),
    ("study", "STUDY", "encre", "2027", "engineering degree",
     "Software engineering at ESTEM, Casablanca, since 2022."),
]
DEPOTS = [  # (dépôt, description, technologies)
    ("Estem_Admission",
     "Admission platform for ESTEM: online applications, document uploads, status tracking and an AI assistant.",
     "React / Express / MongoDB"),
    ("ElvaraAndCo",
     "Full-stack e-commerce site for a luxury fashion brand, with a customer shop and an admin space.",
     "React / Express / MySQL"),
    ("SalesTrack",
     "Sales and CRM tracking app with JWT sessions, a REST API and a custom design system.",
     "React / Express / Sequelize"),
]
LIENS = [  # (fichier, surtitre, texte) : une carte par lien en bas du README
    ("link-linkedin", "CONNECT", "LinkedIn"),
    ("link-email", "WRITE TO ME", "Email"),
    ("link-repos", "BROWSE", "All repositories"),
]

# ─────────────────────────────── STYLE ───────────────────────────────
PAPIER, PAPIER_2, FILET = "#f7f5f9", "#ebe6f0", "#e2dce8"
ENCRE, ENCRE_2, GRIS = "#17141c", "#3b3542", "#6f6878"
PRUNE, LILAS = "#6b3f8f", "#c9a0dc"
THEMES = {  # fond, texte, nombre, texte secondaire
    "prune": ("#5a3478", "#ffffff", "#ffffff", "#e6d6ef"),
    "lilas": (LILAS, ENCRE, ENCRE, "#3b2a48"),
    "encre": (ENCRE, "#ffffff", LILAS, "#b9b2c2"),
}
CHALEUR = [PAPIER_2, "#e3cdee", "#c9a0dc", "#a174bf", PRUNE, "#4a2766"]

L, ECART = 880, 12
TIERS = L / 3
SERIF = "'Instrument Serif', Georgia, serif"
SANS = "Geist, system-ui, -apple-system, 'Segoe UI', sans-serif"
MONO = "'Geist Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
POLICES = {
    "serif": ("Instrument Serif", "normal", 400, "serif-400.woff"),
    "serif-i": ("Instrument Serif", "italic", 400, "serif-italic.woff"),
    "sans": ("Geist", "normal", 400, "geist-400.woff"),
    "sans-g": ("Geist", "normal", 600, "geist-600.woff"),
    "mono": ("Geist Mono", "normal", 400, "geistmono-400.woff"),
}

ANIMATIONS = """
@keyframes monte{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes parait{from{opacity:0}to{opacity:1}}
@keyframes pousse{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes clignote{50%{opacity:0}}
.m{opacity:0;transform-box:fill-box;animation:monte .8s cubic-bezier(.2,.7,.2,1) both}
.p{opacity:0;animation:parait .7s ease-out both}
.b{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:pousse .8s cubic-bezier(.2,.7,.2,1) both}
.c{animation:clignote 1.1s steps(1) infinite}
@media (prefers-reduced-motion:reduce){.m,.p,.b,.c{animation:none!important;opacity:1!important;transform:none!important}}
"""
FIGER = ".m,.p,.b,.c{animation:none!important;opacity:1!important;transform:none!important}"


def delai(t):
    return f'style="animation-delay:{t:.2f}s"'


def polices(cles):
    css = ""
    for cle in cles:
        famille, style, graisse, fichier = POLICES[cle]
        with open(os.path.join(RACINE, "fonts", fichier), "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        css += (f"@font-face{{font-family:'{famille}';font-style:{style};font-weight:{graisse};"
                f"src:url(data:font/woff;base64,{b64}) format('woff')}}")
    return css


def enregistrer(nom, l, h, corps, cles, legende, gauche=0, droite=0):
    """Place une carte l x h dans un canevas transparent dont les marges font l'espacement."""
    if gauche:
        corps = f'<g transform="translate({gauche:.3f} 0)">{corps}</g>'
    cl, ch = l + gauche + droite, h + ECART
    css = polices(cles) + ANIMATIONS + (FIGER if FIGE else "")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{cl:.3f}" height="{ch}" '
           f'viewBox="0 0 {cl:.3f} {ch}" role="img" aria-label="{escape(legende)}">'
           f'<title>{escape(legende)}</title><style>{css}</style>{corps}</svg>')
    os.makedirs(CARTES, exist_ok=True)
    with open(os.path.join(CARTES, nom), "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"cards/{nom}  {len(svg) // 1024} Ko")


def couper(texte, largeur):
    lignes, ligne = [], ""
    for mot in texte.split():
        if ligne and len(ligne) + len(mot) + 1 > largeur:
            lignes.append(ligne)
            ligne = mot
        else:
            ligne = f"{ligne} {mot}".strip()
    return lignes + [ligne] if ligne else lignes


def fond(l, h, couleur=PAPIER, bord=True):
    trait = f' stroke="{FILET}"' if bord else ""
    return f'<rect x=".5" y=".5" width="{l - 1}" height="{h - 1}" rx="18" fill="{couleur}"{trait}/>'


def date_courte(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.strftime('%b')} {d.day}, {d.year}"


# ─────────────────────────────── CARTES ───────────────────────────────
def entete(d):
    h = 360
    c = fond(L, h)
    c += (f'<g class="p" {delai(0)}><rect x="44" y="46" width="9" height="9" rx="2" fill="{PRUNE}"/>'
          f'<text x="62" y="55" font-family="{MONO}" font-size="12" letter-spacing="1.6" fill="{GRIS}">'
          f'{escape(PROFIL["surtitre"])}</text></g>')
    c += (f'<text class="m" {delai(.1)} x="40" y="168" font-family="{SERIF}" font-size="108" '
          f'fill="{ENCRE}">{escape(PROFIL["prenom"])}</text>')
    c += (f'<text class="m" {delai(.25)} x="40" y="262" font-family="{SERIF}" font-style="italic" '
          f'font-size="108" fill="{PRUNE}">{escape(PROFIL["nom"])}</text>')
    for i, ligne in enumerate(PROFIL["accroche"]):
        c += (f'<text class="m" {delai(.45 + i * .1)} x="44" y="{304 + i * 24}" font-family="{SANS}" '
              f'font-size="17" fill="{ENCRE_2}">{escape(ligne)}</text>')

    # terminal à droite : la pile technique et le nombre de commits, mis à jour chaque jour
    tx, ty, tl, th = 488, 40, 352, 280
    c += f'<g class="p" {delai(.3)}><rect x="{tx}" y="{ty}" width="{tl}" height="{th}" rx="12" fill="{ENCRE}"/>'
    for i, teinte in enumerate(("#4a2766", PRUNE, LILAS)):
        c += f'<circle cx="{tx + 22 + i * 16}" cy="{ty + 20}" r="5" fill="{teinte}"/>'
    c += f'<line x1="{tx}" x2="{tx + tl}" y1="{ty + 40}" y2="{ty + 40}" stroke="#2a2531"/></g>'
    lignes = [("$ ", "whoami", None), ("", "wissal badri", "sortie"), ("$ ", "cat stack.txt", None)]
    lignes += [("", f"{rub:<7}{tech}", "sortie") for rub, tech in PILE]
    lignes += [("$ ", "git log --oneline | wc -l", None), ("", str(d["commits"]), "chiffre")]
    y = ty + 68
    for i, (invite, texte, genre) in enumerate(lignes):
        teinte = {"sortie": "#b9b2c2", "chiffre": LILAS}.get(genre, "#f2eef6")
        c += (f'<text class="p" {delai(.6 + i * .12)} x="{tx + 22}" y="{y}" font-family="{MONO}" '
              f'font-size="12.5" xml:space="preserve" fill="{teinte}">'
              f'<tspan fill="{LILAS}">{invite}</tspan>{escape(texte)}</text>')
        y += 20
    c += (f'<text x="{tx + 22}" y="{y}" font-family="{MONO}" font-size="12.5" fill="{LILAS}">$ '
          f'<tspan class="c">_</tspan></text>')
    enregistrer("hero.svg", L, h, c, ["serif", "serif-i", "sans", "mono"],
                "Wissal Badri. Software engineering student in Casablanca. "
                "I build full-stack web and mobile apps, from the database to the interface.")


def calendrier(d):
    h = 276
    c = fond(L, h)
    c += (f'<text class="m" x="40" y="58" font-family="{SERIF}" font-size="34" fill="{ENCRE}">'
          f'One year of commits,<tspan fill="{PRUNE}" font-style="italic"> day by day</tspan></text>')
    c += (f'<text x="{L - 40}" y="54" text-anchor="end" font-family="{MONO}" font-size="11" '
          f'letter-spacing="1.4" fill="{GRIS}">UPDATED {escape(date_courte(d["updated"]).upper())}</text>')
    jours = d["days"]
    premier = dt.date.fromisoformat(jours[0]["date"])
    decalage = (premier.weekday() + 1) % 7  # colonne qui commence un dimanche
    maxi = max(j["count"] for j in jours) or 1
    pas, case, x0, y0 = 14.9, 11.6, 44, 88
    cases, mois_vus = "", set()
    for i, j in enumerate(jours):
        col, lig = divmod(i + decalage, 7)
        n = j["count"]
        niveau = 0 if n == 0 else min(5, 1 + int(4 * n / maxi))
        x, y = x0 + col * pas, y0 + lig * pas
        cases += (f'<rect class="p" {delai(.2 + col * .018)} x="{x:.1f}" y="{y:.1f}" width="{case}" '
                  f'height="{case}" rx="3" fill="{CHALEUR[niveau]}"><title>{n} on {j["date"]}</title></rect>')
        mois = j["date"][:7]
        if j["date"].endswith(("-01", "-02", "-03", "-04", "-05", "-06", "-07")) and mois not in mois_vus \
                and lig == 0 and col < 52:
            mois_vus.add(mois)
            nom = dt.date.fromisoformat(j["date"]).strftime("%b")
            cases += (f'<text x="{x:.1f}" y="{y0 + 7 * pas + 20:.1f}" font-family="{MONO}" font-size="11" '
                      f'fill="{GRIS}">{nom}</text>')
    c += cases
    ly = y0 + 7 * pas + 48
    lx = L - 40 - 5 * 15 - 34
    c += f'<text x="{lx - 8}" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{GRIS}">less</text>'
    for i, teinte in enumerate(CHALEUR[:5]):
        c += f'<rect x="{lx + i * 15}" y="{ly - 10}" width="11" height="11" rx="3" fill="{teinte}"/>'
    c += f'<text x="{L - 40}" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{GRIS}">more</text>'
    enregistrer("heatmap.svg", L, h, c, ["serif", "serif-i", "mono"],
                f"Contribution calendar for the last year: {d['total']} contributions")


def activite(d):
    h = 300
    c = fond(L, h)
    c += (f'<text class="m" x="40" y="58" font-family="{SERIF}" font-size="34" fill="{ENCRE}">'
          f'The last <tspan fill="{PRUNE}" font-style="italic">twelve months</tspan></text>')
    meilleur = d["best_day"]
    c += (f'<text class="p" {delai(.2)} x="42" y="84" font-family="{MONO}" font-size="11" fill="{GRIS}">'
          f'BUSIEST DAY  {escape(date_courte(meilleur["date"]).upper())}  /  {meilleur["count"]} CONTRIBUTIONS</text>')
    mois = d["months"][-12:]
    maxi = max(m["total"] for m in mois) or 1
    bas, haut, x0, larg = 252, 120, 44, 520
    pas = larg / len(mois)
    for i, m in enumerate(mois):
        hb = max(2, (bas - haut) * m["total"] / maxi)
        x = x0 + i * pas + 6
        teinte = PRUNE if m["total"] == maxi else LILAS
        c += (f'<rect class="b" {delai(.3 + i * .05)} x="{x:.1f}" y="{bas - hb:.1f}" width="{pas - 12:.1f}" '
              f'height="{hb:.1f}" rx="4" fill="{teinte}"/>')
        if m["total"]:
            c += (f'<text class="p" {delai(.8 + i * .05)} x="{x + (pas - 12) / 2:.1f}" y="{bas - hb - 7:.1f}" '
                  f'text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{ENCRE_2}">{m["total"]}</text>')
        nom = dt.date.fromisoformat(m["month"] + "-01").strftime("%b")
        c += (f'<text x="{x + (pas - 12) / 2:.1f}" y="{bas + 20}" text-anchor="middle" font-family="{MONO}" '
              f'font-size="10.5" fill="{GRIS}">{nom}</text>')
    c += f'<line x1="{x0}" x2="{x0 + larg}" y1="{bas + .5}" y2="{bas + .5}" stroke="{FILET}"/>'

    c += f'<line x1="600" x2="600" y1="40" y2="{h - 40}" stroke="{FILET}"/>'
    chiffres = [("CONTRIBUTIONS", d["total"]), ("COMMITS", d["commits"]),
                ("ACTIVE DAYS", d["active_days"]), ("LONGEST STREAK", f'{d["longest_streak"]}d')]
    for i, (etiquette, valeur) in enumerate(chiffres):
        x, y = 632 + (i % 2) * 112, 108 + (i // 2) * 110
        c += (f'<g class="m" {delai(.3 + i * .1)}><text x="{x}" y="{y}" font-family="{SERIF}" font-size="50" '
              f'fill="{PRUNE if i == 1 else ENCRE}">{valeur}</text>'
              f'<text x="{x + 2}" y="{y + 24}" font-family="{MONO}" font-size="10" letter-spacing="1.2" '
              f'fill="{GRIS}">{etiquette}</text></g>')
    enregistrer("activity.svg", L, h, c, ["serif", "serif-i", "mono"],
                f"Contributions per month over the last twelve months. {d['total']} contributions, "
                f"{d['commits']} commits, {d['active_days']} active days, longest streak {d['longest_streak']} days")


def tuiles(d):
    lt = (L - 2 * ECART) / 3
    for i, (fichier, etiquette, theme, nombre, mot, texte) in enumerate(TUILES):
        h = 250
        bg, txt, num, txt2 = THEMES[theme]
        nombre = nombre.format(repos=d["public_repos"])
        c = fond(lt, h, bg, bord=False)
        c += (f'<text class="p" x="26" y="40" font-family="{MONO}" font-size="11" letter-spacing="1.8" '
              f'fill="{txt2}">{etiquette}</text>')
        c += (f'<text class="m" {delai(.15 + i * .12)} x="22" y="124" font-family="{SERIF}" font-size="80" '
              f'fill="{num}">{escape(nombre)}</text>')
        c += (f'<text class="m" {delai(.25 + i * .12)} x="26" y="152" font-family="{SANS}" font-weight="600" '
              f'font-size="16" fill="{txt}">{escape(mot)}</text>')
        for j, ligne in enumerate(couper(texte, 34)):
            c += (f'<text class="p" {delai(.4 + i * .12)} x="26" y="{184 + j * 19}" font-family="{SANS}" '
                  f'font-size="13.5" fill="{txt2}">{escape(ligne)}</text>')
        # chaque tuile occupe un tiers exact ; le décalage interne crée les deux espaces de 12 px
        enregistrer(f"{fichier}.svg", lt, h, c, ["serif", "sans", "sans-g", "mono"],
                    f"{etiquette}: {nombre} {mot}. {texte}", gauche=i * ECART / 3,
                    droite=TIERS - lt - i * ECART / 3)


def titre_travaux():
    h = 96
    c = fond(L, h)
    c += (f'<text class="m" x="40" y="62" font-family="{SERIF}" font-size="40" fill="{ENCRE}">'
          f'Selected <tspan fill="{PRUNE}" font-style="italic">work</tspan></text>')
    c += (f'<text x="{L - 40}" y="58" text-anchor="end" font-family="{MONO}" font-size="11" '
          f'letter-spacing="1.4" fill="{GRIS}">ALL REPOSITORIES  -&gt;</text>')
    enregistrer("title-work.svg", L, h, c, ["serif", "serif-i", "mono"], "Selected work")


def depots():
    lt = (L - 2 * ECART) / 3
    for i, (nom, description, techno) in enumerate(DEPOTS):
        h = 220
        c = fond(lt, h)
        c += (f'<text x="26" y="40" font-family="{MONO}" font-size="11" letter-spacing="1.8" '
              f'fill="{GRIS}">0{i + 1}  /  REPOSITORY</text>')
        taille = 30 if len(nom) <= 13 else 26
        c += (f'<text class="m" {delai(.1 + i * .1)} x="24" y="84" font-family="{SERIF}" font-size="{taille}" '
              f'fill="{ENCRE}">{escape(nom.replace("_", " "))}</text>')
        for j, ligne in enumerate(couper(description, 37)):
            c += (f'<text class="p" {delai(.3 + i * .1)} x="26" y="{116 + j * 19}" font-family="{SANS}" '
                  f'font-size="13.5" fill="{ENCRE_2}">{escape(ligne)}</text>')
        c += f'<line x1="26" x2="{lt - 26}" y1="{h - 46}" y2="{h - 46}" stroke="{FILET}"/>'
        c += f'<circle cx="31" cy="{h - 25}" r="5" fill="{PRUNE}"/>'
        c += (f'<text x="44" y="{h - 21}" font-family="{MONO}" font-size="11" fill="{GRIS}">'
              f'{escape(techno)}</text>')
        fichier = "repo-" + nom.lower().replace("_", "-") + ".svg"
        enregistrer(fichier, lt, h, c, ["serif", "sans", "mono"], f"{nom}: {description}",
                    gauche=i * ECART / 3, droite=TIERS - lt - i * ECART / 3)


def liens():
    lt = (L - 2 * ECART) / 3
    for i, (fichier, surtitre, texte) in enumerate(LIENS):
        h = 84
        c = fond(lt, h)
        c += (f'<text x="26" y="32" font-family="{MONO}" font-size="10.5" letter-spacing="1.6" '
              f'fill="{GRIS}">{escape(surtitre)}</text>')
        c += (f'<text class="m" {delai(.1 + i * .1)} x="25" y="63" font-family="{SERIF}" font-size="27" '
              f'fill="{ENCRE}">{escape(texte)}</text>')
        # pastille avec une flèche, dessinée en traits pour ne pas dépendre d'un glyphe
        cx, cy = lt - 42, h / 2
        c += (f'<g class="p" {delai(.3 + i * .1)}><circle cx="{cx:.1f}" cy="{cy}" r="17" fill="{PRUNE}"/>'
              f'<path d="M{cx - 6:.1f} {cy + 6} L{cx + 6:.1f} {cy - 6} M{cx - 3:.1f} {cy - 6} H{cx + 6:.1f} V{cy + 3}" '
              f'fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>')
        enregistrer(f"{fichier}.svg", lt, h, c, ["serif", "mono"], f"{texte}",
                    gauche=i * ECART / 3, droite=TIERS - lt - i * ECART / 3)


def main():
    with open(os.path.join(RACINE, "data", "profil.json"), encoding="utf-8") as f:
        d = json.load(f)
    entete(d)
    calendrier(d)
    activite(d)
    tuiles(d)
    titre_travaux()
    depots()
    liens()


if __name__ == "__main__":
    main()
