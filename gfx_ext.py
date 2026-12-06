# -*- coding: utf-8 -*-
"""Gráficos del contenido desbloqueable: personajes nuevos, formas, aspectos, armas nuevas y reliquias."""
import math
import pygame
from data import *
import gfx
from gfx import shade, mix, shadow, pt, epoly, add_glow

TAU = math.tau
WHITE = (255, 255, 255)

# estilos de los personajes nuevos y de los aspectos
gfx.HUMAN_STYLES.update(NEW_STYLES)
gfx.HUMAN_STYLES['titere'] = dict(head=(200, 170, 120), helm='yelmo', cape=None, pauldron=True, strings=True)
for _sid, _sk in SKINS.items():
    _st = dict(gfx.HUMAN_STYLES.get(_sk['char'], {}))
    _st.update(_sk['style'])
    gfx.HUMAN_STYLES['skin:' + _sid] = _st

AURA_COL = {'sombras': (40, 20, 60), 'chispas': (255, 230, 140), 'nieve': (235, 245, 255), 'estrellas': (220, 200, 255), 'hojas': (110, 190, 70),
            'llamas_azules': (110, 180, 255), 'ceniza': (90, 86, 86), 'llamas': (255, 140, 40), 'sangre': (210, 20, 40), 'burbujas': (150, 240, 110),
            'almas': (140, 255, 220), 'petalos': (255, 170, 210), 'plumas': (255, 250, 235), 'engranajes': (230, 190, 90)}


def char_look(char, skin):
    """Colores y estilo de un personaje con su aspecto."""
    c = CHARACTERS[char]
    sk = SKINS.get(skin) if skin else None
    if sk and sk['char'] == char:
        return sk['col'], sk['col2'], 'skin:' + skin, sk['aura']
    return c['col'], c['col2'], char, ''


def draw_char(s, x, y, face, char, skin, t, scale=1.0, wcat=None, wang=None, moving=True, glowc=None, fl=False):
    """Personaje jugable de pie (vista 3/4) con sus adornos propios. (x, y) son los pies."""
    col, col2, style, aura = char_look(char, skin)
    st = gfx.HUMAN_STYLES.get(style, {})
    k = scale
    shy = y - 27 * k
    if st.get('wings_d'):
        flap = math.sin(t * 3) * 4 * k
        for sd in (-1, 1):
            base = (x + sd * 4 * k, shy + 2 * k)
            tip = (x + sd * 30 * k, shy - 18 * k - flap)
            mid = (x + sd * 20 * k, shy + 12 * k)
            low = (x + sd * 26 * k, shy - 2 * k)
            pygame.draw.polygon(s, shade(col, 0.7), [base, tip, low, mid])
            pygame.draw.lines(s, col2, False, [base, tip, low, mid], max(1, int(2 * k)))
    gfx.draw_humanoid(s, x, y, face, col, col2, style, t, scale, wcat, wang, fl, moving, glowc)
    hy = y - 35 * k
    if st.get('clock'):
        cx, cy = x + math.cos(t * 1.5) * 16 * k, hy - 14 * k + math.sin(t * 1.5) * 4 * k
        pygame.draw.circle(s, (240, 225, 170), (cx, cy), int(6 * k))
        pygame.draw.circle(s, (90, 70, 40), (cx, cy), int(6 * k), 1)
        pygame.draw.line(s, (40, 30, 20), (cx, cy), (cx + math.cos(t * 4) * 4 * k, cy + math.sin(t * 4) * 4 * k), 1)
        pygame.draw.line(s, (40, 30, 20), (cx, cy), (cx + math.cos(t * 0.4) * 3 * k, cy + math.sin(t * 0.4) * 3 * k), 1)
    if st.get('strings'):
        for i in range(3):
            fx = x + (i - 1) * 7 * k
            pygame.draw.line(s, (235, 235, 245), (fx, hy - 30 * k), (fx + math.sin(t * 2 + i) * 3, hy - 4 * k + i * 6 * k), 1)
    if st.get('vials'):
        for i, c_ in enumerate(((255, 120, 40), (120, 200, 255), (140, 230, 80))):
            vx = x - 6 * k + i * 6 * k
            pygame.draw.rect(s, c_, (vx - 2 * k, y - 14 * k, 4 * k, 6 * k))
    return aura


# ------------------------------------------------------------------ formas de transformación
def draw_beast(s, x, y, face, col, col2, t, k=1.0, moving=True, fl=False):
    """Lobo gigante bípedo-cuadrúpedo (forma de la Licántropa)."""
    C = (lambda c: WHITE) if fl else (lambda c: c)
    L, Wd = 18 * k, 10 * k
    shadow(s, x + 5 * k, y + 7 * k, L * 1.2, Wd * 1.4, 100)
    ph = t * 13 if moving else 0
    for fx in (-0.6, 0.55):
        for sd in (-1, 1):
            sw = math.sin(ph + (fx > 0) * math.pi + (sd > 0) * math.pi) * 5 * k
            p = pt(x, y, face, fx * L + sw, sd * (Wd + 2 * k))
            pygame.draw.circle(s, C(shade(col, 0.55)), p, max(2, int(4 * k)))
            for c_ in (-1, 0, 1):
                pygame.draw.line(s, C((235, 230, 220)), p, pt(p[0], p[1], face, 5 * k, c_ * 2 * k), 1)
    tl = pt(x, y, face + math.sin(t * 7) * 0.2, -L - 12 * k, math.sin(t * 6) * 5 * k)
    pygame.draw.line(s, C(shade(col, 0.8)), pt(x, y, face, -L * 0.8, 0), tl, max(2, int(5 * k)))
    pygame.draw.polygon(s, C(shade(col, 0.7)), epoly(x, y, L, Wd, face, 18))
    pygame.draw.polygon(s, C(col), epoly(*pt(x, y, face, 0, -1 * k), L * 0.85, Wd * 0.72, face, 18))
    for i in range(7):
        a = face + math.pi + (i / 6 - 0.5) * 2.4
        hp_ = pt(x, y, face, L * 0.5, 0)
        pygame.draw.line(s, C(shade(col2, 0.85)), hp_, (hp_[0] + math.cos(a) * 12 * k, hp_[1] + math.sin(a) * 12 * k), max(1, int(2 * k)))
    hpos = pt(x, y, face, L * 1.0, 0)
    pygame.draw.polygon(s, C(shade(col, 0.9)), epoly(hpos[0], hpos[1], 9 * k, 7 * k, face, 14))
    pygame.draw.polygon(s, C(shade(col, 0.75)), [pt(hpos[0], hpos[1], face, 4 * k, -4 * k), pt(hpos[0], hpos[1], face, 14 * k, 0),
                                                 pt(hpos[0], hpos[1], face, 4 * k, 4 * k)])
    for sd in (-1, 1):
        ear = pt(hpos[0], hpos[1], face, -4 * k, sd * 6 * k)
        pygame.draw.polygon(s, C(shade(col, 0.5)), [ear, pt(ear[0], ear[1], face, -7 * k, sd * 3 * k), pt(ear[0], ear[1], face, 1 * k, sd * 3 * k)])
        pygame.draw.circle(s, C((255, 230, 90)), pt(hpos[0], hpos[1], face, 5 * k, sd * 3 * k), max(1, int(1.6 * k)))


def draw_dragon_form(s, x, y, face, col, col2, t, k=1.0, fl=False):
    """Dragón volador (forma de la Dracónida)."""
    C = (lambda c: WHITE) if fl else (lambda c: c)
    hover = 8 + math.sin(t * 3) * 3
    shadow(s, x + 10 * k, y + 14 * k, 26 * k, 12 * k, 80)
    y -= hover * k
    flap = math.sin(t * 6) * 0.45
    for sd in (-1, 1):
        root = pt(x, y, face, 2 * k, sd * 6 * k)
        p1 = pt(x, y, face + sd * flap * 0.3, 10 * k, sd * 34 * k)
        p2 = pt(x, y, face, -8 * k, sd * 42 * k)
        p3 = pt(x, y, face, -14 * k, sd * 22 * k)
        pygame.draw.polygon(s, C(shade(col, 0.6)), [root, p1, p2, p3])
        for q in (p1, p2):
            pygame.draw.line(s, C(col2), root, q, max(1, int(2 * k)))
    tail = [pt(x, y, face + math.sin(t * 4 + i) * 0.1, -10 * k - i * 7 * k, math.sin(t * 5 + i) * 4 * k) for i in range(6)]
    for i, q in enumerate(tail):
        pygame.draw.circle(s, C(shade(col, 0.85)), q, max(1, int((6 - i) * k * 0.8)))
    pygame.draw.polygon(s, C(shade(col, 0.75)), epoly(x, y, 15 * k, 8 * k, face, 16))
    pygame.draw.polygon(s, C(col), epoly(*pt(x, y, face, 1 * k, 0), 12 * k, 6 * k, face, 16))
    for i in range(4):
        sp = pt(x, y, face, (-8 + i * 5) * k, 0)
        pygame.draw.circle(s, C(col2), sp, max(1, int(1.6 * k)))
    h = pt(x, y, face, 18 * k, 0)
    pygame.draw.polygon(s, C(shade(col, 0.9)), epoly(h[0], h[1], 8 * k, 5 * k, face, 12))
    for sd in (-1, 1):
        pygame.draw.line(s, C((230, 220, 190)), pt(h[0], h[1], face, -2 * k, sd * 3 * k), pt(h[0], h[1], face, -9 * k, sd * 7 * k),
                         max(1, int(2 * k)))
        pygame.draw.circle(s, C((255, 230, 100)), pt(h[0], h[1], face, 3 * k, sd * 2.5 * k), max(1, int(1.5 * k)))


def draw_specter(s, x, y, face, col, col2, t, k=1.0, fl=False):
    """Espectro encapuchado con guadaña (forma del Segador)."""
    C = (lambda c: WHITE) if fl else (lambda c: c)
    hover = 6 + math.sin(t * 2.5) * 3
    y -= hover
    surf = pygame.Surface((int(80 * k), int(80 * k)), pygame.SRCALPHA)
    cx, cy = surf.get_width() / 2, surf.get_height() / 2
    for i in range(6):
        a = face + math.pi + (i / 5 - 0.5) * 1.6
        L = (20 + 6 * math.sin(t * 5 + i)) * k
        pygame.draw.polygon(surf, (*col2, 90), [(cx, cy), (cx + math.cos(a - 0.15) * L, cy + math.sin(a - 0.15) * L),
                                                (cx + math.cos(a + 0.15) * L, cy + math.sin(a + 0.15) * L)])
    pygame.draw.polygon(surf, (*shade(col, 1.4), 200), epoly(cx, cy, 13 * k, 11 * k, face, 16))
    hx, hy = cx + math.cos(face) * 4 * k, cy + math.sin(face) * 4 * k
    pygame.draw.circle(surf, (10, 10, 16, 240), (hx, hy), int(7 * k))
    for sd in (-1, 1):
        pygame.draw.circle(surf, (*col2, 255), (hx + math.cos(face + sd * 0.6) * 3 * k, hy + math.sin(face + sd * 0.6) * 3 * k), max(1, int(1.5 * k)))
    s.blit(surf, (x - cx, y - cy))


# ------------------------------------------------------------------ armas nuevas
def draw_ext_weapon(s, cat, x, y, a, k=1.0):
    ca, sa = math.cos(a), math.sin(a)
    P = lambda f, sd=0: (x + (f * ca - sd * sa) * k, y + (f * sa + sd * ca) * k)
    W_ = lambda n: max(1, int(n * k))
    steel, dark, wood, gold = (215, 220, 230), (90, 92, 100), (110, 76, 46), (230, 190, 80)
    t = pygame.time.get_ticks() / 1000.0
    if cat == 'alabarda':
        pygame.draw.line(s, wood, P(-18), P(46), W_(3))
        pygame.draw.polygon(s, steel, [P(36, 0), P(38, -13), P(46, -11), P(44, 0)])
        pygame.draw.polygon(s, steel, [P(44, -2), P(56, 0), P(44, 2)])
        pygame.draw.line(s, dark, P(38, 2), P(42, 7), W_(2))
        return P(56)
    if cat == 'nunchaku':
        sw = math.sin(t * 12) * 6
        pygame.draw.line(s, (60, 40, 30), P(-2), P(12), W_(4))
        pygame.draw.line(s, (150, 150, 160), P(12), P(16, sw * 0.5), 1)
        pygame.draw.line(s, (60, 40, 30), P(16, sw * 0.5), P(30, sw), W_(4))
        return P(30, sw)
    if cat == 'bumeran':
        pygame.draw.lines(s, (180, 120, 60), False, [P(2, -10), P(10, 0), P(2, 10)], W_(4))
        pygame.draw.lines(s, (230, 200, 120), False, [P(3, -8), P(9, 0), P(3, 8)], 1)
        return P(10)
    if cat == 'arpon':
        pygame.draw.line(s, (90, 80, 70), P(-14), P(40), W_(3))
        pygame.draw.polygon(s, steel, [P(38, -4), P(50, 0), P(38, 4)])
        pygame.draw.line(s, steel, P(42, 0), P(38, -7), W_(2))
        pygame.draw.line(s, steel, P(42, 0), P(38, 7), W_(2))
        pygame.draw.line(s, (200, 190, 160), P(-14), P(-20, 6), 1)
        return P(50)
    if cat == 'paves':
        pts = [P(2, -14), P(10, -16), P(14, 0), P(10, 16), P(2, 14)]
        pygame.draw.polygon(s, (120, 90, 60), pts)
        pygame.draw.polygon(s, gold, pts, W_(2))
        pygame.draw.line(s, (180, 40, 40), P(8, -10), P(8, 10), W_(3))
        return P(14)
    if cat == 'abanicos':
        for sd in (-1, 1):
            c = P(8, sd * 6)
            for i in range(5):
                aa = a + sd * 0.2 + (i - 2) * 0.28
                pygame.draw.line(s, (180, 40, 60) if i % 2 else (240, 220, 200), c, (c[0] + math.cos(aa) * 12 * k, c[1] + math.sin(aa) * 12 * k),
                                 W_(2))
        return P(18)
    if cat == 'arcabuz':
        pygame.draw.line(s, wood, P(-8, 2), P(12, 2), W_(5))
        pygame.draw.line(s, dark, P(6), P(34), W_(4))
        pygame.draw.circle(s, (40, 40, 44), P(34), W_(3))
        return P(36)
    if cat == 'campana':
        pygame.draw.line(s, wood, P(-6), P(18), W_(3))
        pts = [P(18, -6), P(32, -11), P(34, 0), P(32, 11), P(18, 6)]
        pygame.draw.polygon(s, (200, 170, 80), pts)
        pygame.draw.polygon(s, (255, 230, 150), pts, 1)
        pygame.draw.circle(s, (120, 90, 40), P(35), W_(3))
        return P(34)
    if cat == 'serpentina':
        pygame.draw.line(s, wood, P(-5), P(3), W_(3))
        pts = [P(3 + i * 5, math.sin(t * 8 + i * 0.9) * 3 * (i / 7)) for i in range(8)]
        pygame.draw.lines(s, (160, 220, 130), False, pts, W_(3))
        pygame.draw.lines(s, (240, 255, 230), False, pts, 1)
        return pts[-1]
    if cat == 'orbes':
        c = P(12)
        for i in range(3):
            aa = t * 3 + i / 3 * TAU
            q = (c[0] + math.cos(aa) * 8 * k, c[1] + math.sin(aa) * 8 * k)
            pygame.draw.circle(s, (150, 120, 255), q, W_(4))
            pygame.draw.circle(s, (240, 230, 255), q, W_(1.5))
        return c
    if cat == 'guanteletes':
        for sd in (-4, 4):
            pygame.draw.circle(s, (70, 50, 40), P(8, sd), W_(5))
            pygame.draw.circle(s, (255, 120, 30), P(10, sd), W_(2.5))
        return P(12)
    if cat == 'hoces':
        for sd in (-1, 1):
            pygame.draw.line(s, wood, P(-3, sd * 5), P(8, sd * 5), W_(3))
            pts = [P(8, sd * 5), P(14, sd * 1), P(18, sd * 6), P(14, sd * 12)]
            pygame.draw.lines(s, steel, False, pts, W_(2))
        return P(18)
    if cat == 'tridente':
        pygame.draw.line(s, (70, 90, 110), P(-14), P(40), W_(3))
        pygame.draw.line(s, (120, 200, 230), P(40, -7), P(40, 7), W_(2))
        for sd in (-7, 0, 7):
            pygame.draw.polygon(s, (170, 230, 255), [P(40, sd - 2), P(52, sd), P(40, sd + 2)])
        return P(52)
    if cat == 'baraja':
        for i in range(3):
            aa = a + (i - 1) * 0.35
            c = (x + math.cos(aa) * 10 * k, y + math.sin(aa) * 10 * k)
            r = pygame.Rect(0, 0, int(8 * k), int(11 * k))
            r.center = (int(c[0]), int(c[1]))
            pygame.draw.rect(s, (245, 240, 230), r, border_radius=1)
            pygame.draw.rect(s, (200, 40, 50) if i != 1 else (30, 30, 30), r, 1, border_radius=1)
        return P(12)
    return P(10)


# ------------------------------------------------------------------ reliquias
_relic_cache = {}


def relic_icon(key, size=44):
    ck = (key, size)
    if ck in _relic_cache:
        return _relic_cache[ck]
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    r = RELICS[key]
    col = r['col']
    c = size / 2
    k = size / 44
    g = gfx.glow(int(size * 0.45), col)
    g2 = pygame.Surface((size, size))
    g2.blit(g, (c - g.get_width() / 2, c - g.get_height() / 2))
    g2.set_colorkey((0, 0, 0))
    g2.set_alpha(110)
    s.blit(g2, (0, 0))
    dk = shade(col, 0.5)
    if key == 'fenix':
        for i in range(5):
            a = -math.pi / 2 + (i - 2) * 0.35
            pygame.draw.line(s, col, (c, c + 12 * k), (c + math.cos(a) * 16 * k, c + 4 * k + math.sin(a) * 16 * k), int(3 * k))
    elif key == 'reloj':
        pygame.draw.polygon(s, col, [(c - 9 * k, c - 14 * k), (c + 9 * k, c - 14 * k), (c - 9 * k, c + 14 * k), (c + 9 * k, c + 14 * k)], int(2 * k))
        pygame.draw.line(s, (255, 255, 255), (c - 4 * k, c + 8 * k), (c + 5 * k, c - 2 * k), 1)
    elif key == 'pacto':
        pygame.draw.circle(s, col, (c, c + 4 * k), int(9 * k))
        pygame.draw.polygon(s, col, [(c - 9 * k, c + 2 * k), (c, c - 14 * k), (c + 9 * k, c + 2 * k)])
    elif key == 'espejo':
        pygame.draw.ellipse(s, dk, (c - 10 * k, c - 14 * k, 20 * k, 28 * k))
        pygame.draw.ellipse(s, col, (c - 10 * k, c - 14 * k, 20 * k, 28 * k), int(2 * k))
        pygame.draw.line(s, WHITE, (c - 4 * k, c - 8 * k), (c + 3 * k, c - 1 * k), 1)
    elif key == 'semilla':
        pygame.draw.polygon(s, col, [(c + 2 * k, c - 15 * k), (c - 8 * k, c + 2 * k), (c, c + 2 * k), (c - 4 * k, c + 15 * k), (c + 9 * k, c - 4 * k),
                                     (c + 2 * k, c - 4 * k)])
    elif key == 'totem':
        pygame.draw.rect(s, (120, 90, 60), (c - 7 * k, c - 14 * k, 14 * k, 28 * k))
        for sd in (-1, 1):
            pygame.draw.circle(s, col, (c + sd * 3 * k, c - 7 * k), int(2 * k))
        pygame.draw.polygon(s, col, [(c - 9 * k, c - 14 * k), (c - 3 * k, c - 20 * k), (c - 3 * k, c - 14 * k)])
        pygame.draw.polygon(s, col, [(c + 9 * k, c - 14 * k), (c + 3 * k, c - 20 * k), (c + 3 * k, c - 14 * k)])
    elif key == 'cadenas':
        for i in range(4):
            pygame.draw.ellipse(s, col, (c - 14 * k + i * 6 * k, c - 4 * k + (i % 2) * 2 * k, 10 * k, 7 * k), int(2 * k))
    elif key == 'brujula':
        pygame.draw.circle(s, dk, (c, c), int(13 * k))
        pygame.draw.circle(s, col, (c, c), int(13 * k), int(2 * k))
        pygame.draw.polygon(s, WHITE, [(c, c - 10 * k), (c + 3 * k, c), (c, c + 10 * k), (c - 3 * k, c)])
    elif key == 'moneda':
        pygame.draw.circle(s, col, (c, c), int(13 * k))
        pygame.draw.circle(s, dk, (c, c), int(9 * k), int(2 * k))
    elif key == 'lagrima':
        pygame.draw.circle(s, col, (c, c + 5 * k), int(9 * k))
        pygame.draw.polygon(s, col, [(c - 8 * k, c + 2 * k), (c, c - 15 * k), (c + 8 * k, c + 2 * k)])
        pygame.draw.circle(s, WHITE, (c - 3 * k, c + 3 * k), int(2 * k))
    elif key == 'calavera':
        pygame.draw.circle(s, (230, 225, 210), (c, c - 2 * k), int(11 * k))
        pygame.draw.rect(s, (230, 225, 210), (c - 6 * k, c + 5 * k, 12 * k, 7 * k))
        for sd in (-1, 1):
            pygame.draw.circle(s, col, (c + sd * 4 * k, c - 2 * k), int(3 * k))
    elif key == 'pluma':
        pygame.draw.line(s, col, (c - 10 * k, c + 12 * k), (c + 10 * k, c - 12 * k), int(2 * k))
        for i in range(6):
            f = i / 6
            px_, py_ = c - 8 * k + 16 * k * f, c + 10 * k - 20 * k * f
            pygame.draw.line(s, col, (px_, py_), (px_ + 6 * k, py_ + 2 * k), int(2 * k))
    elif key == 'grimorio':
        pygame.draw.rect(s, dk, (c - 10 * k, c - 13 * k, 20 * k, 26 * k), border_radius=2)
        pygame.draw.rect(s, col, (c - 10 * k, c - 13 * k, 20 * k, 26 * k), int(2 * k), border_radius=2)
        pygame.draw.circle(s, (255, 80, 80), (c, c), int(4 * k))
    elif key == 'ancla':
        pygame.draw.line(s, col, (c, c - 14 * k), (c, c + 12 * k), int(3 * k))
        pygame.draw.arc(s, col, (c - 12 * k, c - 4 * k, 24 * k, 18 * k), math.pi, TAU, int(3 * k))
        pygame.draw.circle(s, col, (c, c - 14 * k), int(3 * k), int(2 * k))
    elif key == 'corona':
        pygame.draw.polygon(s, col, [(c - 13 * k, c + 8 * k), (c - 13 * k, c - 8 * k), (c - 6 * k, c), (c, c - 12 * k), (c + 6 * k, c),
                                     (c + 13 * k, c - 8 * k), (c + 13 * k, c + 8 * k)])
    elif key == 'ojo':
        pygame.draw.ellipse(s, (230, 235, 220), (c - 13 * k, c - 8 * k, 26 * k, 16 * k))
        pygame.draw.circle(s, col, (c, c), int(6 * k))
        pygame.draw.ellipse(s, (0, 0, 0), (c - 1.5 * k, c - 5 * k, 3 * k, 10 * k))
    elif key == 'cristal':
        pygame.draw.polygon(s, col, [(c, c - 15 * k), (c + 11 * k, c - 2 * k), (c, c + 15 * k), (c - 11 * k, c - 2 * k)])
        pygame.draw.polygon(s, WHITE, [(c, c - 15 * k), (c + 11 * k, c - 2 * k), (c, c + 15 * k), (c - 11 * k, c - 2 * k)], 1)
    elif key == 'dado':
        pygame.draw.rect(s, (240, 240, 245), (c - 11 * k, c - 11 * k, 22 * k, 22 * k), border_radius=int(4 * k))
        for (dx, dy) in ((-5, -5), (5, 5), (0, 0), (5, -5), (-5, 5)):
            pygame.draw.circle(s, (30, 30, 30), (c + dx * k, c + dy * k), max(1, int(2 * k)))
    _relic_cache[ck] = s
    return s


def ability_icon(s, icon, cx, cy, col, t):
    """Iconos de habilidad de los personajes nuevos."""
    if icon == 'lobo':
        pygame.draw.polygon(s, col, [(cx - 12, cy + 10), (cx - 10, cy - 12), (cx - 3, cy - 4), (cx + 3, cy - 4), (cx + 10, cy - 12), (cx + 12, cy + 10),
                                     (cx, cy + 15)])
        for sd in (-1, 1):
            pygame.draw.circle(s, (255, 230, 90), (cx + sd * 5, cy + 2), 2)
    elif icon == 'dragon':
        pygame.draw.polygon(s, col, [(cx, cy - 14), (cx + 14, cy + 4), (cx + 4, cy + 2), (cx, cy + 14), (cx - 4, cy + 2), (cx - 14, cy + 4)])
    elif icon == 'reloj':
        pygame.draw.circle(s, col, (cx, cy), 13, 2)
        pygame.draw.line(s, (255, 255, 255), (cx, cy), (cx + math.cos(t * 2) * 10, cy + math.sin(t * 2) * 10), 2)
        pygame.draw.line(s, (255, 255, 255), (cx, cy), (cx, cy - 7), 2)
    elif icon == 'hilos':
        for i in range(3):
            pygame.draw.line(s, (240, 240, 250), (cx - 8 + i * 8, cy - 14), (cx - 8 + i * 8, cy + 2), 1)
        pygame.draw.circle(s, col, (cx, cy + 6), 7)
        pygame.draw.line(s, col, (cx - 12, cy - 14), (cx + 12, cy - 14), 3)
    elif icon == 'matraz':
        pygame.draw.polygon(s, col, [(cx - 4, cy - 14), (cx + 4, cy - 14), (cx + 4, cy - 4), (cx + 12, cy + 12), (cx - 12, cy + 12), (cx - 4, cy - 4)])
        pygame.draw.polygon(s, (140, 230, 80), [(cx - 9, cy + 6), (cx + 9, cy + 6), (cx + 12, cy + 12), (cx - 12, cy + 12)])
    elif icon == 'calavera':
        pygame.draw.circle(s, (235, 230, 220), (cx, cy - 2), 11)
        pygame.draw.rect(s, (235, 230, 220), (cx - 6, cy + 5, 12, 7))
        for sd in (-1, 1):
            pygame.draw.circle(s, col, (cx + sd * 4, cy - 2), 3)
    elif icon == 'nota':
        pygame.draw.line(s, col, (cx + 6, cy - 14), (cx + 6, cy + 8), 3)
        pygame.draw.line(s, col, (cx + 6, cy - 14), (cx + 14, cy - 8), 3)
        pygame.draw.circle(s, col, (cx + 1, cy + 9), 6)
