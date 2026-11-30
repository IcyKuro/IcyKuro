#!/usr/bin/env python3
"""Génère les SVG pixel art du README de profil, en clair et en sombre.

Usage :  python3 scripts/generate_assets.py

Pour changer les compétences ou les outils, modifie SKILL_GROUPS plus bas,
relance le script et commit le dossier assets/. Les icônes viennent de
scripts/icons.json (voir rasterize_icons.cjs pour en ajouter).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ICONS: dict[str, list[str]] = json.loads((Path(__file__).parent / "icons.json").read_text())

W = 880  # largeur commune à tous les visuels

# Palette reprise du portfolio : crème et bleu électrique.
THEMES = {
    "light": {"bg": "#FFF6E7", "fg": "#1937E8", "shadow": 1.0},
    "dark": {"bg": "#1937E8", "fg": "#FFF6E7", "shadow": 0.35},
}

# ---------------------------------------------------------------------------
# À MODIFIER : ce que tu veux afficher. (libellé de 7 lettres max, icône)
# ---------------------------------------------------------------------------
SKILL_GROUPS = [
    ("row-programmation", "PROGRAMMATION", [
        ("JAVA", "java"), ("C", "c"), ("C#", "csharp"), ("PYTHON", "python"), ("ANDROID", "androidstudio"),
    ]),
    ("row-creation", "CRÉATION NUMÉRIQUE", [
        ("BLENDER", "blender"), ("FIGMA", "figma"), ("UNITY", "unity"),
    ]),
    ("row-front", "FRONT-END", [
        ("HTML", "html5"), ("CSS", "css3"), ("JS", "javascript"), ("VITE", "vite"),
        ("REACT", "react"), ("TS", "typescript"),
    ]),
    ("row-back", "BACK-END", [
        ("PHP", "php"), ("SQL", "sql"), ("NODE", "nodedotjs"), ("MONGODB", "mongodb"),
        ("API", "api"), ("SQLITE", "sqlite"), ("PGSQL", "postgresql"),
    ]),
    ("row-outils", "ENVIRONNEMENT ET OUTILS", [
        ("GIT", "git"), ("GITHUB", "github"), ("JIRA", "jira"), ("GANTT", "gantt"),
        ("XAMPP", "xampp"), ("DOCKER", "docker"),
    ]),
]
# Compétences humaines, affichées en pastilles (pas d'icône).
SOFT_SKILLS = ("row-humaines", "COMPÉTENCES HUMAINES", [
    "AUTONOMIE", "TRAVAIL EN ÉQUIPE", "ADAPTABILITÉ", "GESTION DE PROJET", "FORCE DE PROPOSITION",
])
SECTION_TITLES = [("title-apropos", "À PROPOS"), ("title-skills", "SKILLS"),
                  ("title-outils", "OUTILS"), ("title-stats", "STATS")]
BUTTONS = [("btn-portfolio", "PORTFOLIO"), ("btn-linkedin", "LINKEDIN")]

# Java n'existe plus dans simple-icons, la tasse est dessinée à la main.
ICONS["java"] = [
    ".......#...#........",
    "......#...#.........",
    "......#....#........",
    ".......#....#.......",
    "....................",
    ".###############....",
    ".###############.###",
    ".###############.#.#",
    ".###############.#.#",
    ".###############.###",
    ".###############....",
    "..#############.....",
    "..#############.....",
    "...###########......",
    "....................",
    ".#################..",
    "..###############...",
    "....................",
    "....................",
    "....................",
]

_DISC = ["...##############...", "..################..", "..################..", "...##############..."]
_GAP = ["...................."]
ICONS["sql"] = _GAP * 3 + _DISC + _GAP + _DISC + _GAP + _DISC + _GAP * 3

def _parse(src: str) -> set[tuple[int, int]]:
    return {(x, y) for y, row in enumerate(src.split("/")) for x, c in enumerate(row) if c == "#"}


_B = ["...................."]
ICONS["api"] = _B * 3 + [
    ".....####...####....",
    "....##.........##...",
    "....##.........##...",
    "....##.........##...",
    "....##.........##...",
    "...##...........##..",
    "..##.............##.",
    "..##.............##.",
    "...##...........##..",
    "....##.........##...",
    "....##.........##...",
    "....##.........##...",
    "....##.........##...",
    ".....####...####....",
] + _B * 3


def _grid_from_rects(rects):
    g = [["."] * 20 for _ in range(20)]
    for x0, y0, x1, y1 in rects:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = "#"
    return ["".join(r) for r in g]


# Diagramme de Gantt : axe + trois barres décalées.
ICONS["gantt"] = _grid_from_rects([
    (2, 2, 3, 17), (2, 16, 18, 17),
    (6, 3, 12, 5), (9, 8, 16, 10), (7, 13, 14, 14 + 0),
])

# Android Studio et PostgreSQL : trop fins une fois réduits en 20x20, dessinés à la main.
ICONS["androidstudio"] = _B * 5 + [
    ".....#........#.....",
    "......#......#......",
    "....############....",
    "...##############...",
    "..################..",
    "..####..####..####..",
    "..####..####..####..",
    "..################..",
    "..################..",
    "..################..",
] + _B * 5


def _elephant():
    g = [["."] * 20 for _ in range(20)]

    def ell(cx, cy, rx, ry):
        for y in range(20):
            for x in range(20):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                    g[y][x] = "#"

    ell(3.5, 7, 3.3, 4.8)
    ell(16.5, 7, 3.3, 4.8)
    ell(10, 8, 5.2, 6)
    for y in range(12, 19):
        for x in (8, 9, 10, 11):
            g[y][x] = "#"
    for y in (6, 7):
        for x in (7, 12):
            g[y][x] = "."
    return ["".join(r) for r in g]


ICONS["postgresql"] = _elephant()

# Pas de logo C# dans simple-icons : "C#" composé avec la police pixel.
_C = {(x * 2 + dx, y * 2 + dy + 3) for x, y in _parse(".###./#...#/#..../#..../#..../#...#/.###.") for dx in (0, 1) for dy in (0, 1)}
_H = {(x * 2 + dx + 10, y * 2 + dy + 3) for x, y in _parse(".#.#./#####/.#.#./.#.#./#####/.#.#./.....") for dx in (0, 1) for dy in (0, 1)}
ICONS["csharp"] = ["".join("#" if (x, y) in (_C | _H) else "." for x in range(20)) for y in range(20)]

# ---------------------------------------------------------------------------
# Police pixel 5x7
# ---------------------------------------------------------------------------
_FONT_SRC = {
    "A": ".###./#...#/#...#/#####/#...#/#...#/#...#",
    "B": "####./#...#/#...#/####./#...#/#...#/####.",
    "C": ".###./#...#/#..../#..../#..../#...#/.###.",
    "D": "####./#...#/#...#/#...#/#...#/#...#/####.",
    "E": "#####/#..../#..../####./#..../#..../#####",
    "F": "#####/#..../#..../####./#..../#..../#....",
    "G": ".###./#...#/#..../#.###/#...#/#...#/.###.",
    "H": "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    "I": ".###./..#../..#../..#../..#../..#../.###.",
    "J": "..###/...#./...#./...#./...#./#..#./.##..",
    "K": "#...#/#..#./#.#../##.../#.#../#..#./#...#",
    "L": "#..../#..../#..../#..../#..../#..../#####",
    "M": "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
    "N": "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
    "O": ".###./#...#/#...#/#...#/#...#/#...#/.###.",
    "P": "####./#...#/#...#/####./#..../#..../#....",
    "Q": ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#",
    "R": "####./#...#/#...#/####./#.#../#..#./#...#",
    "S": ".####/#..../#..../.###./....#/....#/####.",
    "T": "#####/..#../..#../..#../..#../..#../..#..",
    "U": "#...#/#...#/#...#/#...#/#...#/#...#/.###.",
    "V": "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
    "W": "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
    "X": "#...#/#...#/.#.#./..#../.#.#./#...#/#...#",
    "Y": "#...#/#...#/.#.#./..#../..#../..#../..#..",
    "Z": "#####/....#/...#./..#../.#.../#..../#####",
    "0": ".###./#...#/#..##/#.#.#/##..#/#...#/.###.",
    "1": "..#../.##../..#../..#../..#../..#../.###.",
    "2": ".###./#...#/....#/...#./..#../.#.../#####",
    "3": "####./....#/....#/.###./....#/....#/####.",
    "4": "...#./..##./.#.#./#..#./#####/...#./...#.",
    "5": "#####/#..../####./....#/....#/#...#/.###.",
    "6": ".###./#..../#..../####./#...#/#...#/.###.",
    "7": "#####/....#/...#./..#../.#.../.#.../.#...",
    "8": ".###./#...#/#...#/.###./#...#/#...#/.###.",
    "9": ".###./#...#/#...#/.####/....#/....#/.###.",
    # minuscules utilisées par le nom "Vibol"
    "b": "#..../#..../####./#...#/#...#/#...#/####.",
    "i": "..#../...../.##../..#../..#../..#../.###.",
    "o": "...../...../.###./#...#/#...#/#...#/.###.",
    "l": ".##../..#../..#../..#../..#../..#../..##.",
    # ponctuation
    "(": "...#./..#../..#../..#../..#../..#../...#.",
    ")": ".#.../..#../..#../..#../..#../..#../.#...",
    "-": "...../...../...../.###./...../...../.....",
    ".": "...../...../...../...../...../...../..#..",
    "!": "..#../..#../..#../..#../..#../...../..#..",
    ">": "#..../.#.../..#../...#./..#../.#.../#....",
    "+": "...../..#../..#../#####/..#../..#../.....",
    "#": ".#.#./#####/.#.#./.#.#./#####/.#.#./.....",
    "'": "..#../..#../...../...../...../...../.....",
    ":": "...../..#../...../...../...../..#../.....",
    "/": "....#/....#/...#./..#../.#.../#..../#....",
}
ACCENTS = {  # lettre de base, cases de l'accent (au-dessus de la ligne 0)
    "À": ("A", [(1, -2), (2, -1)]),
    "É": ("E", [(3, -2), (2, -1)]),
}


FONT = {ch: _parse(src) for ch, src in _FONT_SRC.items()}


def glyph(ch: str) -> set[tuple[int, int]]:
    if ch in ACCENTS:
        base, accent = ACCENTS[ch]
        return FONT[base] | set(accent)
    return FONT[ch]


def embolden(cells: set[tuple[int, int]]) -> set[tuple[int, int]]:
    """Version grasse et large : x2 puis un cran d'épaisseur à droite et en bas."""
    out = set()
    for x, y in cells:
        for dx in range(3):
            for dy in range(3):
                out.add((2 * x + dx, 2 * y + dy))
    return out


def text_cells(s: str, bold: bool = False) -> tuple[set[tuple[int, int]], int]:
    cells: set[tuple[int, int]] = set()
    x = 0
    adv, space = (13, 8) if bold else (6, 3)
    for ch in s:
        if ch == " ":
            x += space
            continue
        g = glyph(ch)
        if bold:
            g = embolden(g)
        cells |= {(cx + x, cy) for cx, cy in g}
        x += adv
    return cells, x - (2 if bold else 1)


# ---------------------------------------------------------------------------
# Petites briques de dessin
# ---------------------------------------------------------------------------
def n(v: float) -> str:
    return f"{v:g}"


def path(cells, px: float, ox: float = 0, oy: float = 0) -> str:
    rows: dict[int, list[int]] = {}
    for x, y in cells:
        rows.setdefault(y, []).append(x)
    d = []
    for y in sorted(rows):
        xs = sorted(rows[y])
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == prev + 1:
                prev = x
                continue
            w = (prev - start + 1) * px
            d.append(f"M{n(ox + start * px)} {n(oy + y * px)}h{n(w)}v{n(px)}h-{n(w)}z")
            if x is not None:
                start = prev = x
    return "".join(d)


def sparkle(r: int = 5) -> set[tuple[int, int]]:
    """Étoile à quatre branches, comme dans le portfolio. Centrée sur (r, r)."""
    return {
        (x + r, y + r)
        for x in range(-r, r + 1)
        for y in range(-r, r + 1)
        if abs(x) ** 0.7 + abs(y) ** 0.7 <= r ** 0.7 + 0.15
    }


def ring(r: float, thick: float = 1.3) -> set[tuple[int, int]]:
    size = math.ceil(r + 1)
    return {
        (x + size, y + size)
        for x in range(-size, size + 1)
        for y in range(-size, size + 1)
        if r - thick <= math.hypot(x, y) <= r + 0.4
    }


def smiley() -> set[tuple[int, int]]:
    """Visage dans un cercle. Le centre est la case (7, 7)."""
    cells = ring(5.2)
    c = 7
    cells |= {(c - 2, c - 2), (c - 2, c - 1), (c + 2, c - 2), (c + 2, c - 1)}
    cells |= {(c - 2, c + 1), (c - 1, c + 2), (c, c + 2), (c + 1, c + 2), (c + 2, c + 1)}
    return cells


def heart() -> set[tuple[int, int]]:
    rows = [".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."]
    return {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#"}


def sun() -> set[tuple[int, int]]:
    cells = {(x + 4, y + 4) for x in (-1, 0, 1) for y in (-1, 0, 1)}
    cells |= {(4, 0), (4, 8), (0, 4), (8, 4), (1, 1), (7, 1), (1, 7), (7, 7)}
    return cells


def stepped(w: float, h: float, s: float) -> str:
    """Rectangle aux coins en escalier."""
    return (f"M{2*s:g},0H{w-2*s:g}V{s:g}H{w-s:g}V{2*s:g}H{w:g}V{h-2*s:g}H{w-s:g}V{h-s:g}H{w-2*s:g}"
            f"V{h:g}H{2*s:g}V{h-s:g}H{s:g}V{h-2*s:g}H0V{2*s:g}H{s:g}V{s:g}H{2*s:g}Z")


def dotted(x0: float, x1: float, y: float, px: float = 4, step: float = 12) -> str:
    d, x = [], x0
    while x + px <= x1:
        d.append(f"M{n(x)} {n(y)}h{n(px)}v{n(px)}h-{n(px)}z")
        x += step
    return "".join(d)


CSS = (
    ".k{animation:k 1.2s steps(1,end) infinite}"
    ".t1{animation:k 1.8s steps(1,end) infinite}"
    ".t2{animation:k 1.8s steps(1,end) .9s infinite}"
    ".t3{animation:k 2.4s steps(1,end) .4s infinite}"
    ".up{animation:up 2.4s steps(1,end) infinite}"
    "@keyframes k{50%{opacity:0}}"
    "@keyframes up{50%{transform:translateY(-6px)}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def svg(w: float, h: float, body: str, label: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(w)}" height="{n(h)}" '
            f'viewBox="0 0 {n(w)} {n(h)}" role="img" aria-label="{label}" shape-rendering="crispEdges">'
            f"<title>{label}</title><style>{CSS}</style>{body}</svg>\n")


def P(d: str, fill: str, cls: str = "", extra: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return f'<path{c} fill="{fill}" {extra}d="{d}"/>'


def centered_text(s, px, cx, y, fill, bold=False, cls=""):
    cells, cols = text_cells(s, bold)
    return P(path(cells, px, cx - cols * px / 2, y), fill, cls)


# ---------------------------------------------------------------------------
# Visuels
# ---------------------------------------------------------------------------
def banner(t) -> str:
    bg, fg = t["bg"], t["fg"]
    h, px = 280, 5
    out = [P(stepped(W, h, 6), bg)]
    out.append(centered_text("MON PROFIL GITHUB", 2, W / 2, 28, fg))

    # le nom
    name_cells, cols = text_cells("Vibol HING", bold=True)
    nx, ny = (W - cols * px) / 2, 108
    name_w = cols * px
    out.append(P(path(name_cells, px, nx, ny), fg))

    # étoiles à gauche et sourire à droite, un peu à l'écart du nom
    big, small, face = sparkle(5), sparkle(3), smiley()
    out.append(P(path(big, 4, nx - 44 - 22, ny - 28 - 22), fg))
    out.append(P(path(small, 3, nx - 20 - 10.5, ny - 62 - 10.5), fg))
    out.append(P(path(face, 3, nx + name_w + 20 - 22.5, ny - 46 - 22.5), fg))

    # sous-titre
    out.append(centered_text("ÉTUDIANT EN BUT INFORMATIQUE 2", 2, W / 2, ny + 15 * px + 26, fg))
    return svg(W, h, "".join(out), "Vibol HING, étudiant en BUT informatique 2")


def title(t, label: str) -> str:
    fg = t["fg"]
    h, px = 72, 4
    cells, cols = text_cells(label)
    tx, ty = 44, 26
    out = [
        P(path(sparkle(3), 3, 8, ty), fg),
        P(path(cells, px, tx, ty), fg),
        P(dotted(tx + cols * px + 20, W - 12, ty + 12), fg),
    ]
    return svg(W, h, "".join(out), label.title())


def button(t, label: str) -> str:
    bg, fg = t["bg"], t["fg"]
    w, h, sh, b = 260, 64, 6, 4
    cells, cols = text_cells(label + " >")
    px = 3
    out = [
        f'<g opacity="{t["shadow"]}"><path fill="{fg}" transform="translate({sh} {sh})" d="{stepped(w, h, 4)}"/></g>',
        P(stepped(w, h, 4), fg),
        f'<path fill="{bg}" transform="translate({b} {b})" d="{stepped(w - 2*b, h - 2*b, 3)}"/>',
        P(path(cells, px, (w - cols * px) / 2, (h - 7 * px) / 2), fg),
    ]
    return svg(w + sh, h + sh, "".join(out), label.title())


def tiles(t, group_label: str, items) -> str:
    bg, fg = t["bg"], t["fg"]
    tw, th, gap, sh, per_row, left = 96, 114, 10, 5, 8, 28
    px_icon, px_lab = 3, 2
    head_h = 56
    rows = [items[i:i + per_row] for i in range(0, len(items), per_row)]
    h = head_h + len(rows) * (th + gap + sh) + 4

    cells, cols = text_cells(group_label)
    out = [
        P(path(cells, 3, left, 14), fg),
    ]
    for r, row in enumerate(rows):
        y = head_h + r * (th + gap + sh)
        for i, (lab, slug) in enumerate(row):
            x = left + i * (tw + gap)
            out.append(f'<g opacity="{t["shadow"]}"><path fill="{fg}" transform="translate({x+sh} {y+sh})" d="{stepped(tw, th, 4)}"/></g>')
            out.append(f'<path fill="{fg}" transform="translate({x} {y})" d="{stepped(tw, th, 4)}"/>')
            out.append(f'<path fill="{bg}" transform="translate({x+3} {y+3})" d="{stepped(tw-6, th-6, 3)}"/>')
            icon = {(cx, cy) for cy, line in enumerate(ICONS[slug]) for cx, c in enumerate(line) if c == "#"}
            out.append(P(path(icon, px_icon, x + (tw - 20 * px_icon) / 2, y + 14), fg))
            out.append(centered_text(lab, px_lab, x + tw / 2, y + th - 14 - 14, fg))
    return svg(W, h, "".join(out), group_label.title())


def chips(t, group_label: str, items) -> str:
    bg, fg = t["bg"], t["fg"]
    left, gap, ch, sh, px = 28, 12, 38, 5, 2
    head_h = 56
    sizes = [(lab, text_cells(lab)) for lab in items]
    rows, cur, x = [], [], left
    for lab, (cells, cols) in sizes:
        w = cols * px + 36
        if x + w > W - 28 and cur:
            rows.append(cur)
            cur, x = [], left
        cur.append((lab, cells, cols, w, x))
        x += w + gap
    rows.append(cur)
    h = head_h + len(rows) * (ch + gap + sh) + 4

    head, _ = text_cells(group_label)
    out = [P(path(head, 3, left, 14), fg)]
    for r, row in enumerate(rows):
        y = head_h + r * (ch + gap + sh)
        for lab, cells, cols, w, x in row:
            out.append(f'<g opacity="{t["shadow"]}"><path fill="{fg}" transform="translate({x+sh} {y+sh})" d="{stepped(w, ch, 3)}"/></g>')
            out.append(f'<path fill="{fg}" transform="translate({x} {y})" d="{stepped(w, ch, 3)}"/>')
            out.append(f'<path fill="{bg}" transform="translate({x+3} {y+3})" d="{stepped(w-6, ch-6, 2)}"/>')
            out.append(P(path(cells, px, x + 18, y + (ch - 7 * px) / 2), fg))
    return svg(W, h, "".join(out), group_label.title())


def footer(t) -> str:
    fg = t["fg"]
    h = 96
    cells, cols = text_cells("N'HÉSITEZ PAS À ME CONTACTER :)")
    px = 3
    total = 7 * 5 + 16 + cols * px
    x0 = (W - total) / 2
    out = [
        P(dotted(28, W - 28, 16), fg),
        P(path(heart(), 5, x0, 44), fg, "k"),
        P(path(cells, px, x0 + 7 * 5 + 16, 44 + 4), fg),
    ]
    return svg(W, h, "".join(out), "N'hésitez pas à me contacter")


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    jobs = [("banner", lambda t: banner(t))]
    jobs += [(name, (lambda lab: lambda t: title(t, lab))(lab)) for name, lab in SECTION_TITLES]
    jobs += [(name, (lambda lab: lambda t: button(t, lab))(lab)) for name, lab in BUTTONS]
    jobs += [(name, (lambda lab, its: lambda t: tiles(t, lab, its))(lab, its)) for name, lab, its in SKILL_GROUPS]
    jobs += [(SOFT_SKILLS[0], lambda t: chips(t, SOFT_SKILLS[1], SOFT_SKILLS[2]))]
    jobs += [("footer", lambda t: footer(t))]
    for name, fn in jobs:
        for tname, theme in THEMES.items():
            (ASSETS / f"{name}-{tname}.svg").write_text(fn(theme), encoding="utf-8")
    print(f"{len(jobs) * len(THEMES)} fichiers écrits dans {ASSETS}")


if __name__ == "__main__":
    main()
