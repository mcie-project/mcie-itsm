#!/usr/bin/env python3
"""Génère l'habillage graphique original de MCIE ITSM (fond d'écran, bandeau, menus de démarrage).
Même thème « high-tech » que MCIE Mail et MCIE Server. Dépendance : pip install cairocffi"""
import math
import random
import sys
from pathlib import Path

import cairocffi as cairo

ICI = Path(__file__).resolve().parents[2]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ICI / "docs/images/artwork"
OUT.mkdir(parents=True, exist_ok=True)
CYAN, BLEU, ROUGE = (0, .83, 1), (.12, .42, 1), (.84, .04, .33)


def fond(c, W, H):
    c.set_source_rgb(.024, .047, .094); c.paint()
    for x, y, r, col, a in ((.78, -.05, .75, BLEU, .42), (0, 1.1, .6, CYAN, .18)):
        g = cairo.RadialGradient(x * W, y * H, 0, x * W, y * H, r * W)
        g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.paint()
    p = max(20, H / 30); c.set_line_width(1); c.set_source_rgba(*BLEU, .10)
    for i in range(int(W / p) + 1):
        c.move_to(i * p, 0); c.line_to(i * p, H)
    for i in range(int(H / p) + 1):
        c.move_to(0, i * p); c.line_to(W, i * p)
    c.stroke()
    h = random.Random(13); c.set_line_width(max(1, H / 700))
    for _ in range(26):                       # pistes de circuit imprimé
        x, y = round(h.random() * W / p) * p, round(h.random() * H / p) * p
        c.set_source_rgba(*CYAN, h.uniform(.08, .26)); c.move_to(x, y)
        for _ in range(h.randint(2, 4)):
            d, n = h.choice([(1, 0), (0, 1), (1, 1), (1, -1)]), h.randint(2, 6)
            x, y = x + d[0] * n * p, y + d[1] * n * p; c.line_to(x, y)
        c.stroke(); c.arc(x, y, max(2, H / 260), 0, 7); c.fill()


def embleme(c, cx, cy, t):
    c.save(); c.translate(cx - t / 2, cy - t / 2); c.scale(t / 100, t / 100)
    def poly(pts):
        c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.close_path()
    ext = [(50, 4), (90, 27), (90, 73), (50, 96), (10, 73), (10, 27)]
    for w, a in ((16, .06), (11, .12), (5, 1)):
        poly(ext); c.set_line_width(w)
        if a == 1: c.set_source_rgb(.027, .078, .17); c.fill_preserve()
        c.set_source_rgba(*CYAN, a); c.stroke()
    poly([(50, 14), (81, 32), (81, 68), (50, 86), (19, 68), (19, 32)]); c.set_line_width(2); c.set_source_rgba(.35, .47, 1, .7); c.stroke()
    c.set_source_rgb(1, 1, 1); c.set_line_width(4.5); c.move_to(29, 54); c.line_to(29, 49); c.arc(50, 49, 21, math.pi, 2 * math.pi); c.line_to(71, 54); c.stroke()
    c.rectangle(24, 51, 10, 16); c.rectangle(66, 51, 10, 16); c.fill()
    c.set_line_width(4); c.move_to(71, 67); c.curve_to(71, 74, 65, 76, 57, 76); c.stroke()
    c.arc(54, 76, 4.5, 0, 7); c.set_source_rgb(*ROUGE); c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*CYAN); c.set_line_width(5); c.move_to(42, 52); c.line_to(48, 58); c.line_to(59, 45); c.stroke()
    c.restore()


def texte(c, s, x, y, t, col=(1, 1, 1), gras=True, centre=False):
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if gras else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(t); c.set_source_rgb(*col)
    if centre: x -= c.text_extents(s)[2] / 2
    c.move_to(x, y); c.show_text(s)


def image(nom, W, H, f):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); fond(c, W, H); f(c, W, H); s.write_to_png(str(nom)); print(nom)


CLAIR = (.56, .84, 1)


def mur(c, W, H):
    embleme(c, W / 2, H * .36, H * .3)
    texte(c, "MCIE ITSM", W / 2, H * .62, H * .085, centre=True)
    texte(c, "Assistance, parc et gestion informatique", W / 2, H * .68, H * .03, CLAIR, False, True)
    texte(c, "Debian 13 « trixie »  ·  Martins & Cie  ·  inframcie.fr", W / 2, H * .74, H * .021, (.55, .65, .8), False, True)


def bandeau(c, W, H):
    embleme(c, H * .55, H / 2, H * .7)
    texte(c, "MCIE ITSM", H * 1.05, H * .5, H * .24)
    texte(c, "Tickets, parc, contrats et base de connaissances pour Debian 13", H * 1.05, H * .68, H * .075, CLAIR, False)


def menu(c, W, H):          # le menu de démarrage occupe le bas de l'image
    embleme(c, W * .13, H * .15, H * .2)
    texte(c, "MCIE ITSM", W * .24, H * .155, H * .075)
    texte(c, "Debian 13 · installation", W * .24, H * .21, H * .032, CLAIR, False)


image(OUT / "wallpaper-1920x1080.png", 1920, 1080, mur)
image(OUT / "wallpaper-notext-1920x1080.png", 1920, 1080, lambda c, W, H: None)
image(OUT / "banner-1600x420.png", 1600, 420, bandeau)
image(OUT / "splash-1024x768.png", 1024, 768, menu)
image(OUT / "splash-640x480.png", 640, 480, menu)
if OUT == ICI / "docs/images/artwork":
    for n in ("splash-1024x768.png", "splash-640x480.png"):
        (ICI / "iso/mcie/theme" / n).write_bytes((OUT / n).read_bytes())
