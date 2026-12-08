#!/usr/bin/env python3
"""Lit les données publiques du profil GitHub et les écrit dans data/profil.json.

Sources, toutes publiques :
- le calendrier de contributions (le fragment HTML que charge la page de profil) ;
- l'API REST : nombre de dépôts publics et nombre total de commits.

Aucune dépendance hors bibliothèque standard. GITHUB_TOKEN est utilisé s'il existe
(dans l'action GitHub) pour éviter la limite d'appels anonymes.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from collections import OrderedDict

UTILISATRICE = os.environ.get("GH_USER", "Wissal-badri")
RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SORTIE = os.path.join(RACINE, "data", "profil.json")


def lire(url, api=False):
    entetes = {"User-Agent": "profil-cartes"}
    if api:
        entetes["Accept"] = "application/vnd.github+json"
        jeton = os.environ.get("GITHUB_TOKEN")
        if jeton:
            entetes["Authorization"] = f"Bearer {jeton}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=entetes), timeout=30) as r:
        return r.read().decode("utf-8")


def calendrier():
    html = lire(f"https://github.com/users/{UTILISATRICE}/contributions")
    # chaque case : <td ... data-date="AAAA-MM-JJ" ... id="contribution-day-component-x-y">
    dates = {}
    for balise in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
        d = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', balise)
        i = re.search(r'id="([^"]+)"', balise)
        if d and i:
            dates[i.group(1)] = d.group(1)
    # le nombre exact est dans l'infobulle liée à la case : « 3 contributions on ... »
    nombres = {}
    for cible, texte in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        m = re.match(r"\s*(\d+)", texte)
        nombres[cible] = int(m.group(1)) if m else 0
    jours = sorted(({"date": d, "count": nombres.get(i, 0)} for i, d in dates.items()),
                   key=lambda j: j["date"])
    if not jours:
        sys.exit("Calendrier introuvable : le balisage de GitHub a peut-être changé.")
    return jours


def series(jours):
    plus_longue = courante = 0
    for j in jours:
        courante = courante + 1 if j["count"] else 0
        plus_longue = max(plus_longue, courante)
    # la série en cours : si aujourd'hui est encore vide, on compte à partir d'hier
    i = len(jours) - 1
    if jours[i]["count"] == 0:
        i -= 1
    en_cours = 0
    while i >= 0 and jours[i]["count"]:
        en_cours += 1
        i -= 1
    return en_cours, plus_longue


def main():
    jours = calendrier()
    mois = OrderedDict()
    for j in jours:
        mois[j["date"][:7]] = mois.get(j["date"][:7], 0) + j["count"]
    en_cours, plus_longue = series(jours)

    profil = json.loads(lire(f"https://api.github.com/users/{UTILISATRICE}", api=True))
    commits = json.loads(lire(
        f"https://api.github.com/search/commits?q=author:{UTILISATRICE}&per_page=1", api=True))

    donnees = {
        "user": UTILISATRICE,
        "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
        "total": sum(j["count"] for j in jours),
        "active_days": sum(1 for j in jours if j["count"]),
        "current_streak": en_cours,
        "longest_streak": plus_longue,
        "best_day": max(jours, key=lambda j: j["count"]),
        "commits": commits.get("total_count", 0),
        "public_repos": profil.get("public_repos", 0),
        "months": [{"month": k, "total": v} for k, v in mois.items()],
        "days": jours,
    }
    os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8") as f:
        json.dump(donnees, f, indent=1)
    print(f"{donnees['total']} contributions, {donnees['commits']} commits, "
          f"série {en_cours}, record {plus_longue}")


if __name__ == "__main__":
    main()
