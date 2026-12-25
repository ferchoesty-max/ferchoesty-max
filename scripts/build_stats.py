"""Genera stats-*.svg y languages-*.svg con datos reales de la API de GitHub.

Uso: GITHUB_TOKEN=... python scripts/build_stats.py [carpeta_salida]
Lo ejecuta la Action del perfil con el token automático del workflow (solo lectura de datos públicos).
"""
import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

from theme import Svg, write_pair

USER = os.environ.get("PROFILE_USER", "ferchoesty-max")
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
W, H = 590, 320

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar { totalContributions weeks { contributionDays { contributionCount } } }
    }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        isFork
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
      }
    }
  }
}
"""


def fetch():
    token = os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        raise SystemExit(f"Error de la API: {body['errors']}")
    return body["data"]["user"]


def fmt(n):
    return f"{n:,}".replace(",", " ")


def stats_card(user):
    cc = user["contributionsCollection"]
    days = [d["contributionCount"] for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cc["contributionCalendar"]["weeks"]]
    items = [
        ("Commits", cc["totalCommitContributions"]),
        ("Pull requests", cc["totalPullRequestContributions"]),
        ("Repos públicos", user["repositories"]["totalCount"]),
        ("Días activos", sum(1 for d in days if d)),
    ]

    def build(theme):
        s = Svg(W, H, "Estadísticas de GitHub del último año", theme)
        t = s.t
        s.card()
        s.text(36, 56, "Contribuciones en el último año", "M", 15, t["muted"])
        s.text(34, 116, fmt(cc["contributionCalendar"]["totalContributions"]), "D", 52)
        # Barras por semana
        top, base, span = max(weeks) or 1, 196, 518
        step = span / len(weeks)
        s.css.append(".bar{transform-box:fill-box;transform-origin:bottom;animation:grow .9s ease-out both}"
                     "@keyframes grow{from{transform:scaleY(0)}}")
        for i, v in enumerate(weeks):
            h = max(3, 58 * v / top)
            op = 0.25 + 0.75 * v / top if v else 0.12
            s.add(f'<rect class="bar" style="animation-delay:{i * 12}ms" x="{36 + i * step:.1f}" y="{base - h:.1f}" '
                  f'width="{step - 3:.1f}" height="{h:.1f}" rx="2" fill="{t["accent"]}" fill-opacity="{op:.2f}"/>')
        s.add(f'<line x1="36" x2="554" y1="236" y2="236" stroke="{t["border"]}"/>')
        for i, (label, value) in enumerate(items):
            x = 36 + i * 132
            s.text(x, 266, label, "M", 14, t["muted"])
            s.text(x, 298, fmt(value), "D", 26)
        return s
    return build


def languages_card(user):
    sizes = {}
    for repo in user["repositories"]["nodes"]:
        if repo["isFork"]:
            continue
        for edge in repo["languages"]["edges"]:
            sizes[edge["node"]["name"]] = sizes.get(edge["node"]["name"], 0) + edge["size"]
    total = sum(sizes.values()) or 1
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:6]
    updated = date.today().strftime("%d/%m/%Y")

    def build(theme):
        s = Svg(W, H, "Lenguajes más usados en mis repos públicos", theme)
        t = s.t
        s.card()
        s.text(36, 56, "Lenguajes más usados", "M", 15, t["muted"])
        s.add('<clipPath id="bar"><rect x="36" y="80" width="518" height="12" rx="6"/></clipPath><g clip-path="url(#bar)">')
        x = 36
        for i, (_, size) in enumerate(top):
            w = 518 * size / total
            s.add(f'<rect x="{x:.1f}" y="80" width="{w + 0.5:.1f}" height="12" fill="{t["ramp"][i]}"/>')
            x += w
        s.add(f'<rect x="{x:.1f}" y="80" width="{max(0, 554 - x):.1f}" height="12" fill="{t["border"]}"/></g>')
        for i, (name, size) in enumerate(top):
            col, row = divmod(i, 3)
            x, y = 36 + col * 275, 140 + row * 46
            s.add(f'<circle cx="{x + 6}" cy="{y - 6}" r="6" fill="{t["ramp"][i]}"/>')
            s.text(x + 22, y, name, "M", 17)
            s.text(x + 245, y, f"{100 * size / total:.1f} %", "T", 16, t["muted"], anchor="end")
        s.text(36, 294, f"Por tamaño de código en repos públicos propios · {updated}", "T", 13, t["faint"])
        return s
    return build


if __name__ == "__main__":
    data = fetch()
    write_pair(OUT, "stats", stats_card(data))
    write_pair(OUT, "languages", languages_card(data))
    print("listo:", sorted(p.name for p in OUT.glob("*.svg")))
