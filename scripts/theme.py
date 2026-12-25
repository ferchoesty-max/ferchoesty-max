"""Estilo compartido de todas las tarjetas SVG del perfil: colores, fuente y utilidades."""
import base64
import io
from functools import lru_cache
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = {
    "D": ROOT / "fonts/InterDisplay-SemiBold.ttf",  # titulos
    "M": ROOT / "fonts/Inter-Medium.ttf",           # etiquetas
    "T": ROOT / "fonts/Inter-Regular.ttf",          # texto
}
WIDTH = 1200  # todas las tarjetas anchas comparten escala

THEMES = {
    "dark": dict(
        card="#1a1a1d", border="#2c2c31", text="#f5f5f7", muted="#a1a1a8", faint="#5e5e66",
        accent="#f2797f", accent_strong="#e85d66", tint="#f2797f1f", tint_line="#f2797f40",
        glow=0.22, ramp=["#f8b4b7", "#f2797f", "#d9575f", "#a9434a", "#7a343a", "#4d2629"],
    ),
    "light": dict(
        card="#ffffff", border="#e6e6eb", text="#1d1d1f", muted="#6e6e73", faint="#b4b4ba",
        accent="#d6505a", accent_strong="#c23d47", tint="#d6505a14", tint_line="#d6505a33",
        glow=0.12, ramp=["#c23d47", "#d6505a", "#e57880", "#eea0a5", "#f5c4c7", "#fadfe0"],
    ),
}


@lru_cache(maxsize=None)
def _font(key):
    return TTFont(FONTS[key])


def text_width(text, key, size):
    """Ancho aproximado en px (sin kerning), suficiente para maquetar."""
    font = _font(key)
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    units = sum(hmtx[cmap.get(ord(c), cmap[ord("?")])][0] for c in text)
    return units * size / font["head"].unitsPerEm


def wrap(text, key, size, max_width):
    lines, line = [], ""
    for word in text.split():
        probe = f"{line} {word}".strip()
        if line and text_width(probe, key, size) > max_width:
            lines.append(line)
            line = word
        else:
            line = probe
    return lines + [line] if line else lines


def _font_face(key, chars):
    opts = subset.Options()
    opts.flavor = "woff"
    opts.layout_features = ["kern", "liga", "calt"]
    font = TTFont(FONTS[key])
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(set(chars))))
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:{key};src:url(data:font/woff;base64,{data}) format('woff')}}"


class Svg:
    """Acumula elementos y registra qué letras usa cada fuente para recortarla."""

    def __init__(self, width, height, title, theme):
        self.w, self.h, self.title = width, height, title
        self.t = THEMES[theme]
        self.parts, self.defs, self.css = [], [], []
        self.chars = {k: set() for k in FONTS}

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, font="T", size=16, fill=None, anchor="start", extra=""):
        self.chars[font].update(s)
        fill = fill or self.t["text"]
        tracking = ' letter-spacing="-0.02em"' if font == "D" and size >= 28 else ""
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}, -apple-system, Inter, sans-serif" '
            f'font-size="{size}" fill="{fill}" text-anchor="{anchor}"{tracking} {extra}>{escape(s)}</text>'
        )

    def card(self, x=0.5, y=0.5, w=None, h=None, r=22):
        w = (w or self.w) - 1
        h = (h or self.h) - 1
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
                 f'fill="{self.t["card"]}" stroke="{self.t["border"]}"/>')

    def pill(self, x, y, label, size=15, font="M", pad=16, h=34, fill=None, color=None, dot=False):
        w = text_width(label, font, size) + pad * 2 + (18 if dot else 0)
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" '
                 f'fill="{fill or self.t["tint"]}" stroke="{self.t["tint_line"]}"/>')
        tx = x + pad
        if dot:
            self.add(f'<circle class="pulse" cx="{tx + 4:.1f}" cy="{y + h / 2:.1f}" r="4" fill="{self.t["accent"]}"/>')
            tx += 18
        self.text(tx, y + h / 2 + size * 0.36, label, font, size, color)
        return w

    def render(self):
        faces = "".join(_font_face(k, c) for k, c in self.chars.items() if c)
        css = (
            faces
            + ".pulse{animation:pulse 2.6s ease-in-out infinite}"
            + "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}"
            + "".join(self.css)
            + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" aria-label="{escape(self.title)}">'
            f"<title>{escape(self.title)}</title><style>{css}</style>"
            f'<defs>{"".join(self.defs)}</defs>{"".join(self.parts)}</svg>\n'
        )


def write_pair(out_dir, name, build):
    """Escribe name-dark.svg y name-light.svg usando build(theme) -> Svg."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (out_dir / f"{name}-{theme}.svg").write_text(build(theme).render(), encoding="utf-8")
