# -*- coding: utf-8 -*-
"""Vista 3/4: el suelo se ve desde arriba y lo que está de pie (árboles, muros, personas) se ve de frente.

Todo lo «alto» se dibuja en una sola pasada ordenada por la y de su base, para que lo de delante tape a lo de detrás.
"""
import math
import random
import pygame
from data import *
from gfx import shade, mix, shadow, TAU, WHITE

WALL_H = 26          # altura visible de un muro (px)
TALL_DECOR = {D_TREE, D_BIGTREE, D_GIANTTREE, D_PINE, D_SNOWPINE, D_DEADTREE, D_PALM, D_CACTUS, D_BOULDER, D_CRYSTAL, D_TOMB,
              D_ICESPIKE, D_OBSIDIAN, D_TENT, D_PILLAR, D_STATUE} | VILLAGE_DECOR

_spr = {}


def _surf(w, h):
    return pygame.Surface((int(w), int(h)), pygame.SRCALPHA)


def _key_rand(*k):
    return random.Random(hash(k) & 0xffffffff)


# =================================================================== decoración alta
def _sick(base, rot):
    """El verde de una copa, enfermo según lo podrido (corrupcion.bucket): amarillea, se pardea y se oscurece."""
    if not base or rot <= 0:
        return base
    tgt, m, dk = ((132, 124, 60), 0.4, 0.95) if rot == 1 else ((104, 84, 52), 0.68, 0.82)
    return tuple(int((base[i] + (tgt[i] - base[i]) * m) * dk) for i in range(3))


def decor_variant(r, d, b, rot=0):
    """Parámetros de una pieza de decoración a partir del azar de su casilla (pocas variantes para poder reutilizarlas).
    rot: lo podrido del sitio (0 sano … 3 muerto; corrupcion.bucket), solo para árboles."""
    v = r.randint(0, 5)
    base = None
    if d in (D_TREE, D_BIGTREE, D_GIANTTREE):
        base = (50, 110, 45) if b != B_FOREST else (36, 88, 40)
        if d == D_GIANTTREE:
            # robles, hayas y castaños viejos: cada uno con su verde
            base = r.choice([(40, 96, 42), (50, 108, 44), (34, 84, 46), (62, 110, 40)]) if b != B_PLAINS else \
                r.choice([(58, 118, 46), (70, 124, 44), (48, 104, 48)])
        if d == D_GIANTTREE and b == B_SWAMP:
            base = None                    # el Árbol de los Zuecos (sitios.py): en la Ciénaga no hay otro árbol gigante
        elif b == B_CURSED:
            base = (60, 60, 50)
        elif r.random() < 0.15 and b == B_PLAINS:
            base = (150, 120, 40)
    elif d == D_DEADTREE:
        base = (90, 76, 66) if b != B_VOLCANO else (40, 34, 32)
    elif d == D_BOULDER:
        base = (124, 118, 110) if b != B_SNOW else (160, 166, 176)
    elif d == D_PILLAR:
        base = (150, 146, 138) if b != B_CURSED else (110, 104, 116)
    elif d == D_TENT:
        base = r.choice([(170, 140, 100), (150, 70, 60), (110, 120, 140)])
    if d in (D_PALM, D_CACTUS) and rot:
        return (d, v, base, b == B_SNOW, b == B_CURSED, rot)
    if d in (D_TREE, D_BIGTREE, D_GIANTTREE, D_PINE, D_SNOWPINE) and rot and base is not None or \
            (d in (D_PINE, D_SNOWPINE) and rot):
        return (d, v, _sick(base, min(rot, 2)), b == B_SNOW, b == B_CURSED, rot)
    return (d, v, base, b == B_SNOW, b == B_CURSED)


def decor_sprite(key):
    """Devuelve (capas, ancla_x, ancla_y). capas = [(superficie, es_copa)]; la copa se mece y se aclara si tapa al jugador."""
    s = _spr.get(key)
    if s is not None:
        return s
    d, v, base, snow, cursed = key[:5]
    rot = key[5] if len(key) > 5 else 0
    r = _key_rand(*key)
    if rot >= 3 and d in (D_TREE, D_BIGTREE, D_GIANTTREE):
        s = _bare(r, d, v)                     # muerto: el tronco y las ramas, sin una hoja (corrupcion.py)
    elif rot >= 3 and d in (D_PINE, D_SNOWPINE):
        s = _bare_pine(r, v)
    elif d == D_GIANTTREE and base is None:
        s = _zuecos(r, v)
    elif d == D_GIANTTREE:
        s = _giant(r, base, v)
    elif d in (D_TREE, D_BIGTREE):
        s = _tree(r, d == D_BIGTREE, base, v, rot)
    elif d in (D_PINE, D_SNOWPINE):
        s = _pine(r, d == D_SNOWPINE or snow, v, rot)
    elif d == D_DEADTREE:
        s = _dead(r, base, v)
    elif d == D_PALM:
        s = _palm(r, v)
    elif d == D_CACTUS:
        s = _cactus(r, v)
    elif d == D_BOULDER:
        s = _boulder(r, base, snow, v)
    elif d == D_CRYSTAL:
        s = _crystal(r, v)
    elif d == D_TOMB:
        s = _tomb(r, v)
    elif d == D_ICESPIKE:
        s = _icespike(r, v)
    elif d == D_OBSIDIAN:
        s = _obsidian(r, v)
    elif d == D_TENT:
        s = _tent(r, base, v)
    elif d == D_PILLAR:
        s = _pillar(r, base, v)
    elif d == D_STATUE:
        s = _statue(r, v)
    elif d in VILLAGE_DECOR:
        import gfx_pueblo
        s = gfx_pueblo.prop(d, r, v)
    if rot and d in (D_PALM, D_CACTUS):
        # (el mundo podrido) palmeras y cactus enfermos: el verde se apaga y se pardea
        k = {1: 0.45, 2: 0.75, 3: 0.92}[min(rot, 3)]
        layers = []
        for (srf, cop) in s[0]:
            out = srf.copy()
            g = pygame.transform.grayscale(srf)                     # el mismo dibujo, en grises, tintado de ocre seco
            g.fill((236, 214, 170, 255), special_flags=pygame.BLEND_RGBA_MULT)
            g.set_alpha(int(255 * k))
            out.blit(g, (0, 0))
            layers.append((out, cop))
        s = (layers, s[1], s[2])
    _spr[key] = s
    return s


def _tree(r, big, base, v, rot=0):
    R = (r.randint(17, 23) if not big else r.randint(32, 40))
    th = int(R * (1.2 if not big else 1.0)) + 8       # altura del tronco hasta la copa
    W_, H_ = int(R * 2.6) + 8, th + int(R * 2.1) + 10
    ax, ay = W_ // 2, H_ - 8
    trunk = _surf(W_, H_)
    tw = max(5, R // 3)
    bark = (88, 62, 40)
    # raíces
    for sd in (-1, 1):
        pygame.draw.polygon(trunk, shade(bark, 0.8), [(ax + sd * tw * 0.4, ay - 6), (ax + sd * (tw + 5), ay + 2), (ax + sd * tw * 0.3, ay + 1)])
    pygame.draw.rect(trunk, bark, (ax - tw / 2, ay - th - 6, tw, th + 6), border_radius=2)
    pygame.draw.rect(trunk, shade(bark, 0.7), (ax + tw * 0.1, ay - th - 6, tw * 0.4, th + 6))
    pygame.draw.line(trunk, shade(bark, 1.25), (ax - tw * 0.3, ay - th), (ax - tw * 0.3, ay - 2), 1)
    canopy = _surf(W_, H_)
    cy = ay - th - R * 0.55
    if rot >= 2:
        # podrido: la copa rala, con las ramas a la vista entre cuatro manchas de hojas pardas
        for sd in (-1, 0, 1):
            pygame.draw.line(canopy, shade(bark, 0.85), (ax, ay - th), (ax + sd * R * 0.8, cy - R * 0.3 - (sd == 0) * R * 0.5), max(2, tw // 2))
        for k in range(4):
            a = k / 4 * TAU + r.random()
            pygame.draw.circle(canopy, shade(base, r.uniform(0.7, 1.0)), (ax + math.cos(a) * R * 0.6, cy + math.sin(a) * R * 0.35), R * r.uniform(0.3, 0.42))
        return ([(trunk, False), (canopy, True)], ax, ay)
    pygame.draw.ellipse(canopy, shade(base, 0.6), (ax - R * 1.15, cy - R * 0.55, R * 2.3, R * 1.5))
    for k in range(7):
        a = k / 7 * TAU + r.random()
        pygame.draw.circle(canopy, shade(base, r.uniform(0.75, 0.95)), (ax + math.cos(a) * R * 0.6, cy + math.sin(a) * R * 0.38), R * 0.55)
    for k in range(4):
        a = k / 4 * TAU + r.random()
        pygame.draw.circle(canopy, shade(base, r.uniform(0.95, 1.1)), (ax + math.cos(a) * R * 0.35 - R * 0.1, cy - R * 0.25 + math.sin(a) * R * 0.2), R * 0.45)
    pygame.draw.circle(canopy, shade(base, 1.22), (ax - R * 0.3, cy - R * 0.45), R * 0.36)
    pygame.draw.circle(canopy, shade(base, 1.4), (ax - R * 0.4, cy - R * 0.55), max(2, R * 0.15))
    if v == 0 and base[1] > base[0] and not rot:
        fc = (200, 50, 60) if base != (60, 60, 50) else (120, 90, 140)
        for _ in range(5):
            pygame.draw.circle(canopy, fc, (ax + r.randint(-R + 4, R - 4), cy + r.randint(-R // 2, R // 2)), 2)
    return ([(trunk, False), (canopy, True)], ax, ay)


def _giant(r, base, v):
    """Árbol gigante (2026-12-09): tronco ancho con raíces que asoman, ramas que se ven bajo la copa y una copa de cuatro o
    cinco casillas hecha de varias masas de hojas, más oscuras por debajo. Solo el tronco estorba al pasar."""
    R = r.randint(56, 70)
    th = int(R * 0.95) + 12                       # altura del tronco hasta la copa
    W_, H_ = int(R * 2.9) + 16, th + int(R * 2.0) + 18
    ax, ay = W_ // 2, H_ - 10
    trunk = _surf(W_, H_)
    tw = R // 3.4
    bark = r.choice([(82, 60, 42), (96, 78, 60), (74, 64, 54)])
    # raíces
    for sd, ln in ((-1, 1.0), (1, 0.9), (-1, 0.55), (1, 0.6)):
        pygame.draw.polygon(trunk, shade(bark, 0.78), [(ax + sd * tw * 0.3, ay - 14), (ax + sd * (tw * 0.5 + 16 * ln), ay + 3 - (ln < 0.7) * 4),
                                                      (ax + sd * tw * 0.2, ay + 2)])
    pygame.draw.polygon(trunk, bark, [(ax - tw * 0.62, ay), (ax + tw * 0.62, ay), (ax + tw * 0.48, ay - th), (ax - tw * 0.48, ay - th)])
    pygame.draw.polygon(trunk, shade(bark, 0.68), [(ax + tw * 0.12, ay), (ax + tw * 0.62, ay), (ax + tw * 0.48, ay - th), (ax + tw * 0.08, ay - th)])
    for k_ in range(5):                            # corteza
        xx = ax - tw * 0.4 + r.random() * tw * 0.8
        pygame.draw.line(trunk, shade(bark, 0.6), (xx, ay - 4 - r.random() * 10), (xx + r.randint(-2, 2), ay - th * r.uniform(0.4, 0.9)), 1)
    pygame.draw.line(trunk, shade(bark, 1.25), (ax - tw * 0.35, ay - th + 4), (ax - tw * 0.42, ay - 6), 2)
    if r.random() < 0.6:                           # musgo al pie
        pygame.draw.ellipse(trunk, (70, 110, 50), (ax - tw * 0.6, ay - 12, tw * 0.7, 9))
    # ramas que salen bajo la copa
    for sd in (-1, 1):
        bx, by = ax + sd * tw * 0.3, ay - th + 8
        pygame.draw.line(trunk, shade(bark, 0.9), (bx, by), (bx + sd * R * 0.55, by - R * 0.28), max(3, int(tw * 0.35)))
        pygame.draw.line(trunk, shade(bark, 0.9), (bx + sd * R * 0.4, by - R * 0.2), (bx + sd * R * 0.75, by - R * 0.15), 3)
    canopy = _surf(W_, H_)
    cy = ay - th - R * 0.6
    # sombra de la copa: la masa de abajo, más oscura
    pygame.draw.ellipse(canopy, shade(base, 0.52), (ax - R * 1.3, cy - R * 0.35, R * 2.6, R * 1.25))
    lobes = []
    for k_ in range(9):
        a = k_ / 9 * TAU + r.uniform(-0.2, 0.2)
        lobes.append((ax + math.cos(a) * R * 0.78, cy + math.sin(a) * R * 0.42 - R * 0.05, R * r.uniform(0.46, 0.58)))
    for (lx, ly, lr) in lobes:
        pygame.draw.circle(canopy, shade(base, r.uniform(0.66, 0.8)), (lx, ly + lr * 0.15), lr)
    for k_ in range(6):
        a = k_ / 6 * TAU + r.random()
        pygame.draw.circle(canopy, shade(base, r.uniform(0.86, 1.0)), (ax + math.cos(a) * R * 0.48, cy - R * 0.2 + math.sin(a) * R * 0.28),
                           R * r.uniform(0.42, 0.52))
    for k_ in range(4):
        a = k_ / 4 * TAU + r.random()
        pygame.draw.circle(canopy, shade(base, r.uniform(1.04, 1.16)), (ax - R * 0.15 + math.cos(a) * R * 0.3, cy - R * 0.42 + math.sin(a) * R * 0.18),
                           R * r.uniform(0.3, 0.38))
    for k_ in range(14):                           # luz sobre las hojas
        a = r.random() * TAU
        d_ = r.random() * R * 0.8
        pygame.draw.circle(canopy, shade(base, 1.3), (ax - R * 0.2 + math.cos(a) * d_, cy - R * 0.45 + math.sin(a) * d_ * 0.5), r.randint(3, 6))
    if v == 0:                                     # bellotas o flores
        fc = r.choice([(150, 110, 60), (230, 220, 200)])
        for _ in range(8):
            pygame.draw.circle(canopy, fc, (ax + r.randint(-R + 10, R - 10), cy + r.randint(-R // 3, R // 3)), 2)
    return ([(trunk, False), (canopy, True)], ax, ay)


def _pine(r, snow, v, rot=0):
    R = r.randint(15, 21)
    H_ = int(R * 3.4) + 14
    W_ = R * 2 + 10
    ax, ay = W_ // 2, H_ - 6
    s = _surf(W_, H_)
    pygame.draw.rect(s, (80, 56, 36), (ax - 3, ay - 12, 6, 13))
    cols = [(24, 70, 50), (32, 90, 60), (44, 112, 72)]
    if rot:
        cols = [_sick(c, min(rot, 2)) for c in cols]
    top = ay - R * 3.2
    for k in range(3):
        y0 = ay - 8 - k * R * 0.85
        w = R * (1.05 - k * 0.25)
        tip = y0 - R * 1.3
        pygame.draw.polygon(s, cols[k], [(ax - w, y0), (ax + w, y0), (ax, tip)])
        pygame.draw.polygon(s, shade(cols[k], 0.75), [(ax + w * 0.15, y0), (ax + w, y0), (ax, tip)])
        if snow:
            pygame.draw.polygon(s, (236, 242, 252), [(ax - w * 0.5, y0 - R * 0.55), (ax + w * 0.3, y0 - R * 0.6), (ax, tip)])
            pygame.draw.line(s, (236, 242, 252), (ax - w, y0), (ax - w * 0.2, y0 - 2), 2)
    return ([(s, True)], ax, ay)


def _zuecos(r, v):
    """El Árbol de los Zuecos (II-c, sitios.py 'arbol_zuecos'): un árbol enorme y muerto en un islote frente a los
    Palafitos, con cientos de zuecos de niño colgados de las ramas por los cordones, y una cinta de lana nueva."""
    W_, H_ = 210, 230
    ax, ay = W_ // 2, H_ - 10
    trunk, crown = _surf(W_, H_), _surf(W_, H_)
    bark = (82, 74, 66)
    for sd in (-1, 1):                              # raíces que se meten en el barro
        for k in range(2):
            pygame.draw.polygon(trunk, shade(bark, 0.75 + 0.1 * k),
                                [(ax + sd * 6, ay - 18 - k * 6), (ax + sd * (26 + k * 10), ay + 2 - k * 3), (ax + sd * 8, ay)])
    pygame.draw.polygon(trunk, bark, [(ax - 13, ay), (ax + 13, ay), (ax + 8, ay - 96), (ax - 8, ay - 96)])
    pygame.draw.polygon(trunk, shade(bark, 0.7), [(ax + 2, ay), (ax + 13, ay), (ax + 8, ay - 96), (ax + 2, ay - 96)])
    pygame.draw.ellipse(trunk, (30, 24, 22), (ax - 6, ay - 60, 9, 14))           # un hueco en el tronco
    tips = []

    def branch(x, y, a, L, w, depth):
        ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
        pygame.draw.line(crown, shade(bark, 0.9 + 0.05 * depth), (x, y), (ex, ey), w)
        if depth >= 3 or L < 10:
            tips.append((ex, ey))
            return
        for da in (r.uniform(-0.75, -0.25), r.uniform(0.25, 0.75)):
            branch(ex, ey, a + da, L * r.uniform(0.6, 0.72), max(1, w - 2), depth + 1)
        if depth == 1:                              # ramas bajas, casi horizontales: de ahí cuelgan los zuecos
            mid = ((x + ex) / 2, (y + ey) / 2)
            tips.append(mid)
    branch(ax, ay - 94, -math.pi / 2 + r.uniform(-0.15, 0.15), 40, 8, 0)
    branch(ax, ay - 70, -math.pi / 2 - 1.15, 46, 6, 1)
    branch(ax, ay - 76, -math.pi / 2 + 1.15, 46, 6, 1)
    branch(ax, ay - 52, math.pi + 0.15, 34, 4, 2)
    branch(ax, ay - 56, -0.15, 34, 4, 2)
    # los zuecos: pares colgados de un cordón, oscuros de años o todavía con barro claro
    for (tx, ty) in tips:
        for k in range(r.randint(1, 3)):
            hx = tx + r.uniform(-8, 8)
            L = r.randint(6, 16)
            pygame.draw.line(crown, (150, 140, 120), (tx, ty), (hx, ty + L), 1)
            c = r.choice([(70, 50, 36), (96, 70, 48), (120, 96, 66), (54, 40, 30), (140, 116, 84)])
            for dx in (-2, 2):
                pygame.draw.ellipse(crown, c, (hx + dx - 2, ty + L, 4, 6))
                pygame.draw.ellipse(crown, shade(c, 0.6), (hx + dx - 1, ty + L + 1, 2, 2))
    # la cinta de lana nueva, en la rama más baja
    lx, ly = ax - 30, ay - 66
    pygame.draw.line(crown, (190, 60, 60), (lx, ly), (lx - 3, ly + 16), 2)
    pygame.draw.line(crown, (190, 60, 60), (lx + 2, ly), (lx + 5, ly + 13), 2)
    return ([(trunk, False), (crown, True)], ax, ay)


def _bare(r, d, v):
    """(Mundo podrido, corrupcion.py) Un árbol muerto del tamaño del que era: tronco gris, ramas retorcidas, ni una hoja;
    a veces un jirón de musgo seco colgando."""
    big = {D_TREE: 1.0, D_BIGTREE: 1.5, D_GIANTTREE: 2.4}[d]
    W_, H_ = int(90 * big), int(110 * big)
    ax, ay = W_ // 2, H_ - 8
    trunk, crown = _surf(W_, H_), _surf(W_, H_)
    bark = r.choice([(78, 72, 66), (70, 62, 56), (88, 80, 70)])
    tw = 6 * big
    th = 44 * big
    for sd in (-1, 1):
        pygame.draw.polygon(trunk, shade(bark, 0.75), [(ax + sd * tw * 0.3, ay - 8), (ax + sd * (tw + 8 * big), ay + 2), (ax + sd * tw * 0.2, ay + 1)])
    lean = r.uniform(-0.12, 0.12)
    top = (ax + lean * th, ay - th)
    pygame.draw.polygon(trunk, bark, [(ax - tw, ay), (ax + tw, ay), (top[0] + tw * 0.5, top[1]), (top[0] - tw * 0.5, top[1])])
    pygame.draw.polygon(trunk, shade(bark, 0.7), [(ax + tw * 0.2, ay), (ax + tw, ay), (top[0] + tw * 0.5, top[1]), (top[0] + tw * 0.1, top[1])])
    if r.random() < 0.5:
        pygame.draw.ellipse(trunk, (24, 20, 18), (ax - tw * 0.4, ay - th * 0.5, tw * 0.7, tw * 1.1))     # un hueco

    def branch(x, y, a, L, w, depth):
        ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
        pygame.draw.line(crown, shade(bark, 0.95 + 0.05 * depth), (x, y), (ex, ey), max(1, int(w)))
        if depth >= 3 or L < 6:
            return
        for da in (r.uniform(-0.8, -0.25), r.uniform(0.25, 0.8)):
            branch(ex, ey, a + da, L * r.uniform(0.55, 0.72), w * 0.62, depth + 1)
    branch(top[0], top[1] + 2, -math.pi / 2 + r.uniform(-0.25, 0.25), 22 * big, 4 * big, 0)
    branch(ax + lean * th * 0.7, ay - th * 0.7, -math.pi / 2 - r.uniform(0.7, 1.1), 18 * big, 3 * big, 1)
    branch(ax + lean * th * 0.6, ay - th * 0.6, -math.pi / 2 + r.uniform(0.7, 1.1), 18 * big, 3 * big, 1)
    if v < 2:                                       # musgo seco colgando
        mx, my = top[0] + r.uniform(-12, 12) * big, top[1] + 6
        for k in range(3):
            pygame.draw.line(crown, (96, 94, 70), (mx + k * 2, my), (mx + k * 2 + r.randint(-2, 2), my + r.randint(6, 12) * big), 1)
    return ([(trunk, False), (crown, True)], ax, ay)


def _bare_pine(r, v):
    """Un pino muerto: el tronco pelado y ramas cortas caídas hacia abajo."""
    W_, H_ = 50, 96
    ax, ay = W_ // 2, H_ - 6
    s = _surf(W_, H_)
    bark = (84, 74, 64)
    pygame.draw.polygon(s, bark, [(ax - 3, ay), (ax + 3, ay), (ax + 1, ay - 82), (ax - 1, ay - 82)])
    for k in range(7):
        y = ay - 22 - k * 9
        L = 15 - k * 1.5
        for sd in (-1, 1):
            if r.random() < 0.75:
                pygame.draw.line(s, shade(bark, 0.9), (ax, y), (ax + sd * L, y + L * 0.35), 2 if k < 3 else 1)
    return ([(s, False)], ax, ay)


def _dead(r, col, v):
    W_, H_ = 70, 80
    ax, ay = 35, 74
    s = _surf(W_, H_)
    pygame.draw.polygon(s, col, [(ax - 4, ay), (ax + 4, ay), (ax + 2, ay - 40), (ax - 2, ay - 40)])
    def branch(x, y, a, L, w):
        if L < 5 or w < 1:
            return
        ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
        pygame.draw.line(s, col, (x, y), (ex, ey), w)
        branch(ex, ey, a + r.uniform(-0.7, -0.2), L * 0.62, w - 1)
        branch(ex, ey, a + r.uniform(0.2, 0.7), L * 0.62, w - 1)
    branch(ax, ay - 38, -math.pi / 2 + r.uniform(-0.3, 0.3), 20, 3)
    branch(ax, ay - 24, -math.pi / 2 - 0.9, 14, 2)
    branch(ax, ay - 28, -math.pi / 2 + 0.9, 14, 2)
    return ([(s, False)], ax, ay)


def _palm(r, v):
    W_, H_ = 90, 100
    ax, ay = 45, 94
    s = _surf(W_, H_)
    bend = r.choice((-1, 1)) * r.uniform(6, 14)
    pts = [(ax + bend * (i / 8) ** 2, ay - i * 9) for i in range(9)]
    for i in range(8):
        pygame.draw.line(s, (130, 96, 56) if i % 2 else (110, 80, 46), pts[i], pts[i + 1], 6 - i // 3)
    tx_, ty_ = pts[-1]
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.55 + r.uniform(-0.1, 0.1)
        L = r.randint(26, 34)
        mid = (tx_ + math.cos(a) * L * 0.5, ty_ + math.sin(a) * L * 0.5 - 6)
        end = (tx_ + math.cos(a) * L, ty_ + math.sin(a) * L * 0.6 + 12)
        pygame.draw.lines(s, (60, 130, 50), False, [(tx_, ty_), mid, end], 5)
        pygame.draw.lines(s, (100, 180, 70), False, [(tx_, ty_), mid, end], 2)
    pygame.draw.circle(s, (120, 80, 40), (tx_ - 3, ty_ + 4), 4)
    pygame.draw.circle(s, (120, 80, 40), (tx_ + 3, ty_ + 5), 4)
    return ([(s, True)], ax, ay)


def _cactus(r, v):
    W_, H_ = 44, 60
    ax, ay = 22, 56
    s = _surf(W_, H_)
    c = (60, 140, 70)
    h = r.randint(36, 46)
    pygame.draw.rect(s, c, (ax - 6, ay - h, 12, h), border_radius=6)
    pygame.draw.rect(s, shade(c, 0.75), (ax + 1, ay - h + 4, 5, h - 4), border_radius=3)
    for sd, yy, hh in ((-1, r.randint(18, 26), r.randint(10, 14)), (1, r.randint(12, 22), r.randint(10, 16))):
        x0 = ax + sd * 6
        pygame.draw.rect(s, c, (min(x0, x0 + sd * 10), ay - yy - 4, 10, 6), border_radius=3)
        pygame.draw.rect(s, c, (x0 + sd * 10 - 3, ay - yy - hh, 7, hh + 2), border_radius=4)
    for i in range(6):
        pygame.draw.line(s, shade(c, 1.3), (ax - 3, ay - h + 6 + i * 6), (ax - 3, ay - h + 8 + i * 6), 1)
    if v < 2:
        pygame.draw.circle(s, (240, 120, 160), (ax, ay - h + 1), 3)
    return ([(s, False)], ax, ay)


def _boulder(r, col, snow, v):
    R = r.randint(13, 17)
    W_, H_ = R * 2 + 12, R * 2 + 10
    ax, ay = W_ // 2, H_ - 6
    s = _surf(W_, H_)
    pts = [(ax + math.cos(i / 9 * TAU) * R * r.uniform(0.85, 1.1), ay - R * 0.8 + math.sin(i / 9 * TAU) * R * 0.85 * r.uniform(0.85, 1.1)) for i in range(9)]
    pts = [(x, min(y, ay)) for x, y in pts]
    pygame.draw.polygon(s, shade(col, 0.6), pts)
    up = [(x - 1, y - 3) for x, y in pts if y < ay - R * 0.4]
    if len(up) > 2:
        pygame.draw.polygon(s, col, up + [(ax - 2, ay - R * 0.5)])
    pygame.draw.circle(s, shade(col, 1.25), (ax - R // 3, ay - R * 1.15), R // 3)
    pygame.draw.line(s, shade(col, 0.5), (ax + R * 0.2, ay - R * 0.9), (ax + R * 0.45, ay - R * 0.3), 1)
    if snow:
        pygame.draw.ellipse(s, (240, 245, 255), (ax - R + 3, ay - R * 1.75, R * 1.5, R * 0.6))
    return ([(s, False)], ax, ay)


def _crystal(r, v):
    W_, H_ = 48, 64
    ax, ay = 24, 58
    s = _surf(W_, H_)
    cols = [(160, 100, 255), (230, 150, 255), (130, 200, 255)]
    for k in range(r.randint(3, 4)):
        a = -math.pi / 2 + r.uniform(-0.55, 0.55)
        L = r.randint(18, 34)
        w = r.randint(4, 6)
        c = r.choice(cols)
        bx, by = ax + r.randint(-7, 7), ay - r.randint(0, 4)
        tip = (bx + math.cos(a) * L, by + math.sin(a) * L)
        l = (bx + math.cos(a + 1.57) * w, by + math.sin(a + 1.57) * w)
        rr_ = (bx + math.cos(a - 1.57) * w, by + math.sin(a - 1.57) * w)
        pygame.draw.polygon(s, shade(c, 0.65), [l, tip, rr_])
        pygame.draw.polygon(s, c, [l, tip, (bx, by)])
        pygame.draw.line(s, (255, 240, 255), (bx, by), tip, 1)
    return ([(s, False)], ax, ay)


def _tomb(r, v):
    W_, H_ = 30, 40
    ax, ay = 15, 36
    s = _surf(W_, H_)
    col = (116, 112, 120)
    if v % 2 == 0:
        pygame.draw.rect(s, shade(col, 0.65), (ax - 9, ay - 24, 18, 25), border_top_left_radius=9, border_top_right_radius=9)
        pygame.draw.rect(s, col, (ax - 9, ay - 24, 15, 23), border_top_left_radius=9, border_top_right_radius=9)
        pygame.draw.line(s, shade(col, 0.6), (ax - 2, ay - 18), (ax - 2, ay - 8), 2)
        pygame.draw.line(s, shade(col, 0.6), (ax - 6, ay - 15), (ax + 2, ay - 15), 2)
    else:
        pygame.draw.rect(s, shade(col, 0.65), (ax - 3, ay - 30, 7, 31))
        pygame.draw.rect(s, shade(col, 0.65), (ax - 10, ay - 23, 21, 7))
        pygame.draw.rect(s, col, (ax - 3, ay - 30, 5, 30))
        pygame.draw.rect(s, col, (ax - 10, ay - 23, 19, 5))
    pygame.draw.ellipse(s, (70, 90, 60), (ax - 10, ay - 3, 20, 5))
    return ([(s, False)], ax, ay)


def _icespike(r, v):
    W_, H_ = 44, 56
    ax, ay = 22, 52
    s = _surf(W_, H_)
    for k in (0, 2, 1):
        L = r.randint(22, 40) if k == 1 else r.randint(14, 26)
        bx = ax + (k - 1) * 8
        tip = (bx + r.randint(-3, 3), ay - L)
        pygame.draw.polygon(s, (120, 170, 220), [(bx - 5, ay), tip, (bx + 5, ay)])
        pygame.draw.polygon(s, (170, 215, 245), [(bx - 5, ay), tip, (bx, ay)])
        pygame.draw.line(s, (235, 250, 255), (bx - 1, ay - 2), tip, 1)
    return ([(s, False)], ax, ay)


def _obsidian(r, v):
    W_, H_ = 40, 50
    ax, ay = 20, 46
    s = _surf(W_, H_)
    h = r.randint(26, 38)
    pts = [(ax - 10, ay), (ax - 7, ay - h * 0.6), (ax - 1, ay - h), (ax + 6, ay - h * 0.7), (ax + 10, ay)]
    pygame.draw.polygon(s, (22, 18, 28), pts)
    pygame.draw.polygon(s, (40, 32, 52), pts[:3] + [(ax, ay)])
    pygame.draw.line(s, (150, 100, 220), pts[1], pts[2], 2)
    pygame.draw.line(s, (90, 60, 130), pts[2], pts[3], 1)
    return ([(s, False)], ax, ay)


def _tent(r, c, v):
    W_, H_ = 50, 46
    ax, ay = 25, 40
    s = _surf(W_, H_)
    pygame.draw.polygon(s, shade(c, 0.7), [(ax - 20, ay), (ax, ay - 32), (ax + 20, ay)])
    pygame.draw.polygon(s, c, [(ax - 20, ay), (ax, ay - 32), (ax - 2, ay)])
    pygame.draw.polygon(s, (40, 30, 25), [(ax - 6, ay), (ax, ay - 16), (ax + 6, ay)])
    pygame.draw.line(s, shade(c, 0.5), (ax, ay - 36), (ax, ay - 30), 2)
    pygame.draw.line(s, shade(c, 0.5), (ax - 20, ay), (ax - 24, ay + 3), 1)
    pygame.draw.line(s, shade(c, 0.5), (ax + 20, ay), (ax + 24, ay + 3), 1)
    return ([(s, False)], ax, ay)


def _pillar(r, col, v):
    W_, H_ = 36, 84
    ax, ay = 18, 78
    s = _surf(W_, H_)
    h = 64 if v < 4 else r.randint(28, 46)       # algunas columnas están rotas
    pygame.draw.rect(s, shade(col, 0.7), (ax - 14, ay - 8, 28, 9))
    pygame.draw.rect(s, shade(col, 0.95), (ax - 14, ay - 10, 28, 4))
    pygame.draw.rect(s, shade(col, 0.85), (ax - 10, ay - h, 20, h - 8))
    pygame.draw.rect(s, col, (ax - 10, ay - h, 9, h - 8))
    for i in range(3):
        pygame.draw.line(s, shade(col, 0.7), (ax - 5 + i * 5, ay - h + 2), (ax - 5 + i * 5, ay - 10), 1)
    if h == 64:
        pygame.draw.rect(s, shade(col, 0.9), (ax - 14, ay - h - 6, 28, 7))
        pygame.draw.rect(s, shade(col, 1.15), (ax - 14, ay - h - 8, 28, 3))
    else:
        pts = [(ax - 10, ay - h), (ax - 4, ay - h - 5), (ax + 2, ay - h + 2), (ax + 10, ay - h - 3), (ax + 10, ay - h + 4), (ax - 10, ay - h + 4)]
        pygame.draw.polygon(s, shade(col, 1.1), pts)
    if v % 3 == 0:
        pygame.draw.circle(s, (70, 110, 60), (ax + 6, ay - 14), 4)
        pygame.draw.circle(s, (80, 125, 66), (ax + 3, ay - 11), 3)
    return ([(s, False)], ax, ay)


def _statue(r, v):
    W_, H_ = 44, 86
    ax, ay = 22, 80
    s = _surf(W_, H_)
    st = (150, 146, 152)
    pygame.draw.rect(s, (96, 92, 100), (ax - 15, ay - 14, 30, 15))
    pygame.draw.rect(s, (120, 116, 124), (ax - 15, ay - 16, 30, 4))
    # figura de piedra
    pygame.draw.rect(s, shade(st, 0.85), (ax - 7, ay - 34, 6, 18))
    pygame.draw.rect(s, shade(st, 0.85), (ax + 1, ay - 34, 6, 18))
    pygame.draw.polygon(s, st, [(ax - 10, ay - 56), (ax + 10, ay - 56), (ax + 12, ay - 30), (ax - 12, ay - 30)])
    pygame.draw.circle(s, shade(st, 1.08), (ax, ay - 63), 7)
    pygame.draw.line(s, shade(st, 1.15), (ax + 12, ay - 52), (ax + 16, ay - 76), 3)
    pygame.draw.polygon(s, shade(st, 0.8), [(ax - 16, ay - 52), (ax - 9, ay - 52), (ax - 9, ay - 40), (ax - 12, ay - 36), (ax - 16, ay - 40)])
    pygame.draw.line(s, shade(st, 0.7), (ax + 5, ay - 56), (ax + 8, ay - 30), 2)
    return ([(s, False)], ax, ay)


def draw_decor(s, item, ox, oy, t, sway=0.0, fade_pt=None):
    """item = (x, y, key). Dibuja la pieza con la base en (x, y) del mundo."""
    x, y, key = item
    layers, ax, ay = decor_sprite(key)
    sx, sy = x - ox - ax, y - oy - ay
    for surf, top in layers:
        if top:
            dx = sway * 3
            if fade_pt is not None:
                w, h = surf.get_size()
                px_, py_ = fade_pt
                if sx < px_ < sx + w and sy < py_ < sy + h * 0.8 and y > py_ + 4:
                    surf.set_alpha(110)
                    s.blit(surf, (sx + dx, sy))
                    surf.set_alpha(255)
                    continue
            s.blit(surf, (sx + dx, sy))
        else:
            s.blit(surf, (sx, sy))


# =================================================================== muros
_WALL_TOP = None
_WALL_FRONT = None


def _wall_tiles(col):
    top = pygame.Surface((TILE, TILE))
    top.fill(shade(col, 1.18))
    for row in range(4):
        yy = row * 8
        off = 8 if row % 2 else 0
        pygame.draw.line(top, shade(col, 0.95), (0, yy), (TILE, yy), 1)
        for xx in range(off, TILE, 16):
            pygame.draw.line(top, shade(col, 0.95), (xx, yy), (xx, yy + 8), 1)
    front = pygame.Surface((TILE, WALL_H))
    front.fill(shade(col, 0.78))
    for row in range(WALL_H // 7 + 1):
        yy = row * 7
        off = 9 if row % 2 else 0
        pygame.draw.line(front, shade(col, 0.55), (0, yy), (TILE, yy), 1)
        for xx in range(off, TILE, 18):
            pygame.draw.line(front, shade(col, 0.55), (xx, yy), (xx, yy + 7), 1)
    pygame.draw.rect(front, shade(col, 0.5), (0, WALL_H - 4, TILE, 4))
    return top, front


def wall_strips(gm, cx, cy, rnd_fn):
    """Por cada fila del bloque con muros, una tira con sus caras de arriba y de frente. Devuelve [(y_base_mundo, x_mundo, y_mundo, surf)]."""
    global _WALL_TOP, _WALL_FRONT
    if _WALL_TOP is None:
        _WALL_TOP, _WALL_FRONT = _wall_tiles(TILE_COLORS[T_WALL])
    N = CHUNK
    out = []
    col = TILE_COLORS[T_WALL]
    for j in range(N):
        ty = cy * N + j
        row = [i for i in range(N) if gm.tile(cx * N + i, ty) == T_WALL]
        if not row:
            continue
        surf = pygame.Surface((N * TILE, TILE + WALL_H), pygame.SRCALPHA)
        for i in row:
            tx = cx * N + i
            x0 = i * TILE
            below = gm.tile(tx, ty + 1) == T_WALL
            surf.blit(_WALL_TOP, (x0, 0))
            # bordes del techo: más claro arriba, oscuro a los lados abiertos
            if gm.tile(tx, ty - 1) != T_WALL:
                pygame.draw.line(surf, shade(col, 1.45), (x0, 0), (x0 + TILE - 1, 0), 2)
            if gm.tile(tx - 1, ty) != T_WALL:
                pygame.draw.line(surf, shade(col, 0.6), (x0, 0), (x0, TILE - 1), 2)
            if gm.tile(tx + 1, ty) != T_WALL:
                pygame.draw.line(surf, shade(col, 0.6), (x0 + TILE - 2, 0), (x0 + TILE - 2, TILE - 1), 2)
            r = rnd_fn(tx, ty, 11)
            if r.random() < 0.18:
                pygame.draw.circle(surf, (60, 92, 50), (x0 + r.randint(4, 28), r.randint(4, 26)), r.randint(2, 5))
            if not below:
                surf.blit(_WALL_FRONT, (x0, TILE))
                if gm.tile(tx - 1, ty) != T_WALL:
                    pygame.draw.line(surf, shade(col, 0.45), (x0, TILE), (x0, TILE + WALL_H - 1), 2)
                if gm.tile(tx + 1, ty) != T_WALL:
                    pygame.draw.line(surf, shade(col, 0.45), (x0 + TILE - 2, TILE), (x0 + TILE - 2, TILE + WALL_H - 1), 2)
                if r.random() < 0.25:
                    vx = x0 + r.randint(3, 26)
                    pygame.draw.line(surf, (60, 100, 50), (vx, TILE), (vx + r.randint(-2, 2), TILE + r.randint(8, WALL_H - 4)), 2)
        if pygame.display.get_init() and pygame.display.get_surface():
            surf = surf.convert_alpha()
        # la base de la tira es el borde inferior de la fila; se dibuja desplazada hacia arriba la altura del muro
        out.append(((ty + 1) * TILE, cx * N * TILE, ty * TILE - WALL_H, surf))
    return out


# =================================================================== personas de pie
SKIN = (225, 190, 160)
LIFT = 18             # altura a la que vuelan proyectiles y tajos
PROJ_Y = 0.72          # cuánto se aplasta lo que va por el suelo (ángulos de armas, etc.)


def screen_ang(a):
    """Ángulo del suelo pasado a pantalla en la vista 3/4."""
    return math.atan2(math.sin(a) * PROJ_Y, math.cos(a))


def body_top(k=1.0):
    """Altura (px por encima del suelo) de la coronilla de una persona de escala k."""
    return 46 * k


# El gesto de quien se va a dibujar ahora (client_anim.py lo pone antes de draw_humanoid y lo quita después):
#   ph: fase del paso · mang: hacia dónde anda (si no, hacia donde mira) · cape: (x, y) retraso de la capa en unidades
#   ang: ángulo del arma, y la mano va con ella · reach: hasta dónde estira el brazo (1 = normal) · up: 0..1 arma en alto
#   push: cuerpo hacia delante (+) o hacia atrás (-) · crouch: cuánto se agacha
ACT = {}


def set_act(d=None):
    ACT.clear()
    if d:
        ACT.update(d)


def _limb(s, col, a, b, L, hint, w1, w2, kmax):
    """Brazo o pierna de dos huesos de a a b: el codo o la rodilla sale hacia hint (x, y)."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    ex, ey = b[0] - a[0], b[1] - a[1]
    d = math.hypot(ex, ey) or 1.0
    h = min(kmax, math.sqrt(max(0.0, L * L - d * d / 4)))
    nx, ny = -ey / d, ex / d
    if nx * hint[0] + ny * hint[1] < 0:
        nx, ny = -nx, -ny
    j = (mx + nx * h, my + ny * h)
    pygame.draw.line(s, col, a, j, w1)
    pygame.draw.line(s, col, j, b, w2)
    pygame.draw.circle(s, col, j, w2 / 2)
    return j


def draw_humanoid(s, x, y, face, col, col2, style, t, scale=1.0, wpn=None, wang=None, fl=False, moving=True, glowc=None,
                  alpha=255, rarity_col=None, styles=None, extra=None):
    """Persona de pie con la base (los pies) en (x, y). Mira hacia `face` (ángulo en el suelo)."""
    from gfx import draw_weapon, add_glow, HUMAN_STYLES
    st = (styles or HUMAN_STYLES).get(style, {})
    k = scale
    C = (lambda c: WHITE) if fl else (lambda c: c)
    dx, dy = math.cos(face), math.sin(face)
    adx = abs(dx)
    act = ACT
    ph = act.get('ph', t * 10)
    walk = math.sin(ph) if moving else 0.0
    # el cuerpo baja cuando los pies están más separados y sube al pasar uno junto al otro
    bob = abs(math.cos(ph)) * 1.5 * k if moving else 0.0
    breath = 0.0 if moving else math.sin(t * 2) * 0.55 * k
    ma = act.get('mang', face)
    mdx, mdy = math.cos(ma), math.sin(ma)
    push = act.get('push', 0.0)
    shadow(s, x, y + 2 * k, 11 * k, 4.5 * k, 80)
    body = col
    sec = col2 or shade(col, 1.2)
    robe = st.get('robe')
    cr = (st.get('crouch', 0.0) + act.get('crouch', 0.0)) * k   # agacharse
    hipy = y - 11 * k - bob + cr * 0.6
    shy = y - 27 * k - bob + cr - breath + dy * push * 0.5 * k       # hombros
    hy = y - 35 * k - bob + cr - breath * 1.25 + dy * push * 0.6 * k        # centro de la cabeza
    # inclinación: hacia donde corre y hacia donde pega; los pies se quedan en su sitio
    x0 = x                                   # pies
    lean = dx * push * k + (mdx * 1.7 * k if moving and not st.get('hands') else 0.0)
    xh = x + lean * 1.35                     # cabeza
    xhip = x + lean * 0.25
    x = x + lean * 0.8                       # torso, brazos y capa
    tw = (15 - 4 * adx) * k * st.get('bw', 1.0)   # ancho del torso
    back = dy < -0.25                 # de espaldas
    # vectores en pantalla
    fwx, fwy = dx * 7 * k, dy * 3.5 * k
    rpx, rpy = -dy * 8 * k, dx * 4 * k          # derecha del personaje
    if adx > 0.7:
        rpx *= 0.35
    chx, chy = x, y - 20 * k - bob + cr + dy * push * 0.4 * k
    swing_arm = wpn is not None
    rh = (chx + rpx + fwx * (0.8 if swing_arm else 0.15), chy + rpy + fwy * (0.8 if swing_arm else 0.15) + (0 if swing_arm else 5 * k))
    lh = (chx - rpx + fwx * 0.3, chy - rpy + fwy * 0.3 + 4 * k)
    if moving:                                # los brazos, al revés que las piernas
        lh = (lh[0] + mdx * walk * 4.2 * k, lh[1] + mdy * walk * 2 * k - abs(walk) * 0.8 * k)
        g_ = 1.4 if swing_arm else 4.2
        rh = (rh[0] - mdx * walk * g_ * k, rh[1] - mdy * walk * g_ * 0.5 * k)
    rwa = lwa = None
    if swing_arm and 'ang' in act:            # la mano va con el arma: se estira, sube y baja con el golpe
        a_, R_, up_ = act['ang'], 9.5 * act.get('reach', 1.0), act.get('up', 0.0)
        m_ = act.get('mix', 1.0)
        rh = (rh[0] + (chx + math.cos(a_) * R_ * k - rh[0]) * m_,
              rh[1] + (chy + math.sin(a_) * R_ * 0.62 * k - 2 * k - up_ * 13 * k - rh[1]) * m_)
        lh = (lh[0] - dx * push * 1.2 * k, lh[1] - push * 0.4 * k)            # el otro brazo compensa
        if up_ > 0:
            sa_ = screen_ang(a_)
            rwa = sa_ + ((-math.pi / 2 - sa_ + math.pi) % math.tau - math.pi) * up_
    if st.get('hands'):
        # manos y ángulos de las armas puestos desde fuera (poses de los jefes)
        rh, lh, rwa, lwa = st['hands'](x, shy, k, face)
    r_depth = dy * 0.8 + dx
    l_depth = dy * 0.3 - dx * 1.0
    shield = st.get('shield') or wpn == 'rodela'
    cape = st.get('cape', col2)
    if 'cape' in st and st['cape'] is None:
        cape = None
    sway = math.sin(t * 6) * 2 * k + (walk * 2 * k)
    cvx, cvy = act.get('cape') or ((-mdx * 6.0, -mdy * 2.0) if moving else (0.0, 0.0))

    def draw_cape(front):
        if not cape:
            return
        cc = C(shade(cape, 0.8 if not front else 0.95))
        bx = -dx * 6 * k
        L = (24 if not robe else 26) * k
        # tela por tramos: cada uno llega más tarde que el de arriba, y una onda la recorre
        amp = (1.0 + min(3.0, abs(cvx) * 0.22)) * k
        mid, lf, rt = [], [], []
        for i in range(6):
            f = i / 5
            px_ = x + bx * f + cvx * f * f * k + math.sin(t * 5.5 - f * 3.2) * amp * f
            py_ = shy + 1 * k + (L - min(8.0, abs(cvx) * 0.55) * f * k + cvy * f * k) * f
            w_ = tw * (0.48 + 0.16 * f)
            mid.append((px_, py_ + 2 * f * k)); lf.append((px_ - w_, py_)); rt.append((px_ + w_, py_))
        pygame.draw.polygon(s, cc, lf + [mid[-1]] + rt[::-1])
        fold = C(shade(cape, 0.62))
        lw_ = max(1, int(k * 0.9))
        if front:
            pygame.draw.lines(s, fold, False, mid[1:], lw_)
            pygame.draw.lines(s, C(shade(cape, 1.12)), False, [((a_[0] + b_[0]) / 2, a_[1]) for a_, b_ in zip(lf, mid)][1:], 1)
        elif abs(cvx) > 2:
            pygame.draw.lines(s, fold, False, (lf if cvx < 0 else rt)[1:], lw_)

    def draw_wings():
        fl_ = math.sin(t * 3) * 4 * k
        for sd in (-1, 1):
            base = (x + sd * 4 * k, shy + 3 * k)
            pts = [base, (x + sd * 30 * k, shy - 20 * k - fl_), (x + sd * 34 * k, shy - 2 * k), (x + sd * 22 * k, shy + 14 * k), (x + sd * 8 * k, shy + 10 * k)]
            pygame.draw.polygon(s, C((250, 240, 205)), pts)
            pygame.draw.lines(s, C((255, 210, 120)), False, pts[:4], max(1, int(2 * k)))
            for i in range(3):
                pygame.draw.line(s, C((225, 210, 170)), base, (x + sd * (16 + i * 6) * k, shy + (12 - i * 2) * k), 1)

    def draw_arm(hand, sgn):
        sx_ = x + sgn * (rpx * 0.55 if abs(rpx) > 2 * k else tw * 0.3 * (1 if dx < 0 else -1) * sgn * 0)
        w_ = max(2, int(4 * k * st.get('armw', 1.0)))
        _limb(s, C(shade(st.get('armc', body), 0.8)), (sx_, shy + 2.5 * k), hand, 7.6 * k, (-dx * 1.2 + sgn * -dy * 0.5, 1.0),
              w_, max(2, int(w_ * 0.88)), 4.2 * k)
        pygame.draw.circle(s, C(st.get('handc') or (sec if not st.get('pauldron') else (170, 172, 185))), hand, max(2, int(3 * k)))

    def draw_weapon_hand():
        hand = rh
        if st.get('wdraw'):
            draw_arm(hand, 1)
            st['wdraw'](s, 'r', hand, rwa, k, C)
            return
        if wpn:
            wa = face if wang is None else wang
            sa = screen_ang(wa) if rwa is None else rwa
            if glowc:
                add_glow(s, hand[0] + math.cos(sa) * 18 * k, hand[1] + math.sin(sa) * 18 * k, int(16 * k), glowc)
            draw_weapon(s, wpn, hand[0], hand[1], sa, k * 0.9)
        draw_arm(hand, 1)

    def draw_shield_hand():
        hand = lh
        draw_arm(hand, -1)
        if st.get('wdraw'):
            st['wdraw'](s, 'l', hand, lwa, k, C)
            return
        if shield:
            sx_, sy_ = hand[0] - dx * 2 * k, hand[1] - 2 * k
            w_ = (9 - 5 * adx) * k
            pts = [(sx_ - w_, sy_ - 9 * k), (sx_ + w_, sy_ - 9 * k), (sx_ + w_, sy_ + 3 * k), (sx_, sy_ + 10 * k), (sx_ - w_, sy_ + 3 * k)]
            pygame.draw.polygon(s, C((60, 90, 170) if not back else (90, 70, 50)), pts)
            pygame.draw.polygon(s, C((220, 200, 120)), pts, max(1, int(2 * k)))
            if not back and w_ > 5 * k:
                pygame.draw.line(s, C((220, 200, 120)), (sx_, sy_ - 7 * k), (sx_, sy_ + 6 * k), max(1, int(k)))

    # ---- lo que queda detrás del cuerpo
    if st.get('wings'):
        draw_wings()
    if not back:
        draw_cape(False)
    if st.get('scarf') and not back:
        pygame.draw.line(s, C(st['scarf']), (x, shy), (x - dx * 16 * k + sway, shy + 3 * k + walk * 2 * k), max(2, int(3 * k)))
    if st.get('quiver') and not back:
        pygame.draw.line(s, C((110, 70, 40)), (x + 6 * k, shy - 6 * k), (x - 2 * k, shy + 14 * k), max(2, int(4 * k)))
        for i in range(3):
            pygame.draw.circle(s, C((230, 230, 220)), (x + (5 + i * 2) * k, shy - (7 + i) * k), max(1, int(1.5 * k)))
    if r_depth < 0:
        draw_weapon_hand()
    if l_depth < 0:
        draw_shield_hand()
    # ---- piernas
    legc = C(st.get('legc') or shade(body, 0.55))
    bootc = C(st.get('bootc') or (52, 42, 36))
    lx = 3.6 * k * (1 - 0.55 * adx)
    legs = [(-1, ph), (1, ph + math.pi)]
    if dx * 1 > 0.3:
        legs.reverse()                        # la pierna del fondo, primero
    for n_, (sd, ph_) in enumerate(legs):
        lc_ = legc if n_ or adx < 0.5 or fl else shade(legc, 0.78)
        if moving:
            st_, up_ = math.sin(ph_), max(0.0, math.cos(ph_))       # zancada; el pie se levanta mientras avanza
        else:
            st_, up_ = push * 0.10 * (-1 if sd * (1 if dx >= 0 else -1) > 0 else 1), 0.0      # al pegar abre las piernas
        fx_ = x0 + sd * lx + (mdx if moving else dx) * st_ * 5.6 * k
        fy_ = y + 1 * k + (mdy if moving else dy) * st_ * 2.4 * k - up_ * 3.6 * k
        if not robe:
            _limb(s, lc_, (xhip + sd * lx, hipy), (fx_, fy_ - 2 * k), 5.6 * k + bob * 0.5, (mdx if moving else dx * 0.6 + 0.01, -0.25),
                  max(2, int(5 * k)), max(2, int(4.3 * k)), (2.6 + up_ * 1.6) * k)
        pygame.draw.ellipse(s, bootc, (fx_ - 3 * k + dx * 1 * k - adx * k, fy_ - 3 * k, 6 * k + adx * 2 * k, 4 * k))
    # ---- torso
    if robe:
        rb = C(shade(body, 0.85))
        pygame.draw.polygon(s, rb, [(x - tw * 0.5, shy + 2 * k), (x + tw * 0.5, shy + 2 * k), (x + tw * 0.72, y - 1 * k), (x - tw * 0.72, y - 1 * k)])
        pygame.draw.line(s, C(shade(body, 0.65)), (x + dx * 3 * k, hipy), (x + dx * 3 * k, y - 2 * k), max(1, int(k)))
    shw = st.get('shw')
    if shw and shw > 1.0:
        sw_ = tw * shw
        pygame.draw.ellipse(s, C(shade(body, 0.75)), (x - sw_ / 2, shy - 1 * k, sw_, 7 * k))
    pygame.draw.rect(s, C(shade(body, 0.75)), (x - tw / 2, shy, tw, hipy - shy + 2 * k), border_radius=int(4 * k))
    pygame.draw.rect(s, C(body), (x - tw / 2 + (1.5 * k if not back else 0), shy, tw - 3 * k, hipy - shy - 1 * k), border_radius=int(4 * k))
    if not back:
        pygame.draw.line(s, C(shade(body, 1.25)), (x - tw * 0.3 + dx * 2 * k, shy + 3 * k), (x - tw * 0.3 + dx * 2 * k, hipy - 3 * k), 1)
    # cinturón
    pygame.draw.line(s, C(shade(sec, 0.55)), (x - tw / 2, hipy - 1 * k), (x + tw / 2 - 1, hipy - 1 * k), max(1, int(2 * k)))
    if st.get('sash'):
        pygame.draw.line(s, C(st['sash']), (x - tw * 0.45, shy + 2 * k), (x + tw * 0.45, hipy - 2 * k), max(2, int(3 * k)))
    if st.get('fur'):
        for i in range(-2, 3):
            pygame.draw.circle(s, C((150, 130, 100)), (x + i * 3.5 * k, shy + 1 * k - abs(i) * 0.6 * k), max(2, int(3.5 * k)))
    if st.get('pauldron'):
        for sd in (-1, 1):
            px_ = x + sd * (tw * 0.5)
            pc_ = st.get('pauldc', (165, 168, 182))
            pygame.draw.ellipse(s, C(pc_), (px_ - 5 * k, shy - 2 * k, 10 * k, 7 * k))
            pygame.draw.ellipse(s, C(shade(pc_, 1.3)), (px_ - 3 * k, shy - 1.5 * k, 5 * k, 3 * k))
    if back:
        draw_cape(True)
        if st.get('quiver'):
            pygame.draw.line(s, C((110, 70, 40)), (x + 5 * k, shy - 4 * k), (x - 3 * k, hipy), max(2, int(4 * k)))
            for i in range(3):
                pygame.draw.circle(s, C((230, 230, 220)), (x + (4 + i * 2) * k, shy - (5 + i) * k), max(1, int(1.5 * k)))
        if st.get('scarf'):
            pygame.draw.line(s, C(st['scarf']), (x, shy), (x - dx * 10 * k + sway, shy + 14 * k), max(2, int(3 * k)))
    # ---- cabeza
    draw_head(s, xh, hy, dx, dy, st, style, col, col2, k, C, t)
    if extra:
        extra(s, xh, y, hy, shy, dx, dy, k, C)
    # ---- lo que queda delante
    if l_depth >= 0:
        draw_shield_hand()
    if r_depth >= 0:
        draw_weapon_hand()


def draw_head(s, x, hy, dx, dy, st, style, col, col2, k, C, t):
    helm = st.get('helm')
    head = st.get('head', col2 if col2 else shade(col, 1.2))
    skin = st.get('skin', SKIN)
    if helm == 'calavera':
        skin = (230, 225, 210)
    elif helm == 'vendas':
        skin = (210, 200, 160)
    elif style == 'zombi':
        skin = (140, 170, 150)
    hr = 7 * k
    adx = abs(dx)
    back = dy < -0.25
    ex = x + dx * 3.2 * k                     # centro de la cara
    eye_sp = 2.6 * k * (1 - 0.6 * adx)
    lw = max(1, int(k))

    def eyes(c=(30, 22, 20), r_=1.2, yo=0.0):
        if back:
            return
        rr = max(1, int(r_ * k))
        if adx < 0.75:
            pygame.draw.circle(s, C(c), (ex - eye_sp, hy + yo * k), rr)
            pygame.draw.circle(s, C(c), (ex + eye_sp, hy + yo * k), rr)
        else:
            pygame.draw.circle(s, C(c), (x + dx * 4.2 * k, hy + yo * k), rr)

    if _extra_helms(s, x, hy, dx, dy, helm, k, C, t, hr, ex, back):
        return

    def skin_head(c=skin):
        pygame.draw.circle(s, C(shade(c, 0.85)), (x, hy), hr)
        pygame.draw.circle(s, C(c), (x - 1 * k, hy - 1 * k), hr - 1 * k)

    if helm == 'capucha':
        pygame.draw.circle(s, C(shade(head, 0.75)), (x, hy - 1 * k), hr + 2 * k)
        pygame.draw.polygon(s, C(shade(head, 0.75)), [(x - hr - 1 * k, hy + 2 * k), (x + hr + 1 * k, hy + 2 * k), (x - dx * 4 * k, hy + 11 * k)])
        if not back:
            pygame.draw.ellipse(s, C((26, 20, 22)), (ex - 4.5 * k, hy - 3 * k, 9 * k * (1 - 0.35 * adx), 8 * k))
            eyes((230, 220, 200), 0.9, 0.5)
        pygame.draw.arc(s, C(shade(head, 1.15)), (x - hr - 2 * k, hy - hr - 3 * k, (hr + 2 * k) * 2, (hr + 2 * k) * 2), 0.6, 2.6, lw)
    elif helm == 'yelmo':
        mc = (150, 152, 165)
        pygame.draw.circle(s, C(shade(mc, 0.8)), (x, hy), hr + 1 * k)
        pygame.draw.circle(s, C(mc), (x - 1 * k, hy - 1 * k), hr)
        pygame.draw.circle(s, C((205, 207, 220)), (x - 3 * k, hy - 4 * k), hr * 0.35)
        if not back:
            vw = 5 * k * (1 - 0.4 * adx)
            pygame.draw.line(s, C((30, 30, 40)), (ex - vw, hy - 0.5 * k), (ex + vw, hy - 0.5 * k), max(1, int(2 * k)))
            if adx < 0.7:
                pygame.draw.line(s, C((30, 30, 40)), (ex, hy), (ex, hy + 4 * k), lw)
        # cresta
        pygame.draw.polygon(s, C((200, 40, 40)), [(x - dx * 1 * k, hy - hr), (x - dx * 9 * k, hy - hr - 4 * k), (x - dx * 11 * k, hy - hr + 2 * k), (x - dx * 3 * k, hy - hr + 3 * k)]
                            if adx > 0.3 else [(x - 1.5 * k, hy - hr - 1 * k), (x + 1.5 * k, hy - hr - 1 * k), (x + 1.5 * k, hy - hr - 7 * k), (x - 1.5 * k, hy - hr - 7 * k)])
    elif helm == 'sombrero':
        skin_head()
        eyes()
        pygame.draw.ellipse(s, C(shade(head, 0.7)), (x - hr * 1.9, hy - 4 * k, hr * 3.8, 5 * k))
        tip = (x - dx * 6 * k + math.sin(t * 2) * 1.5 * k, hy - 20 * k)
        pygame.draw.polygon(s, C(head), [(x - hr * 0.95, hy - 2 * k), (x + hr * 0.95, hy - 2 * k), tip])
        pygame.draw.polygon(s, C(shade(head, 1.25)), [(x - hr * 0.6, hy - 3 * k), (x - hr * 0.1, hy - 3 * k), tip])
        pygame.draw.line(s, C(shade(head, 0.5)), (x - hr * 0.95, hy - 3 * k), (x + hr * 0.95, hy - 3 * k), max(1, int(2 * k)))
    elif helm == 'cuernos':
        mc = (140, 140, 150)
        pygame.draw.circle(s, C(shade(mc, 0.8)), (x, hy), hr + 1 * k)
        pygame.draw.circle(s, C(mc), (x - 1 * k, hy - 1 * k), hr)
        if not back:
            pygame.draw.line(s, C((30, 30, 40)), (ex - 4 * k, hy), (ex + 4 * k, hy), max(1, int(2 * k)))
        for sd in (-1, 1):
            b = (x + sd * hr * 0.8, hy - 3 * k)
            pygame.draw.polygon(s, C((232, 222, 192)), [b, (x + sd * hr * 2.0, hy - 6 * k), (x + sd * hr * 2.1, hy - 15 * k), (x + sd * hr * 1.5, hy - 7 * k), (x + sd * hr * 0.5, hy - 6 * k)])
    elif helm == 'velo':
        pygame.draw.circle(s, C(head), (x, hy), hr + 1 * k)
        pygame.draw.polygon(s, C(shade(head, 0.8)), [(x - hr - 1 * k, hy), (x + hr + 1 * k, hy), (x + hr + 2 * k, hy + 10 * k), (x - hr - 2 * k, hy + 10 * k)])
        if not back:
            pygame.draw.circle(s, C((200, 255, 250)), (ex, hy - 1 * k), max(1, int(2.2 * k)))
    elif helm == 'halo':
        skin_head()
        pygame.draw.ellipse(s, C((240, 205, 110)), (x - hr - 1 * k, hy - hr - 1 * k, (hr + 1 * k) * 2, hr * 1.3 if not back else hr * 2))
        eyes()
        pygame.draw.ellipse(s, C((255, 230, 140)), (x - 9 * k, hy - hr - 8 * k, 18 * k, 5 * k), max(1, int(2 * k)))
    elif helm == 'corona':
        skin_head((220, 220, 200))
        if not back:
            eyes((120, 255, 170), 1.4)
        for i in range(5):
            cx_ = x - 6 * k + i * 3 * k
            pygame.draw.polygon(s, C((240, 200, 70)), [(cx_ - 1.5 * k, hy - hr + 1 * k), (cx_ + 1.5 * k, hy - hr + 1 * k), (cx_, hy - hr - 5 * k)])
        pygame.draw.line(s, C((240, 200, 70)), (x - 7 * k, hy - hr + 1 * k), (x + 7 * k, hy - hr + 1 * k), max(1, int(2 * k)))
    elif helm == 'nemes':
        skin_head((180, 140, 90))
        eyes()
        pygame.draw.ellipse(s, C((230, 190, 70)), (x - hr - 1 * k, hy - hr - 1 * k, (hr + 1 * k) * 2, hr * 1.2))
        for sd in (-1, 1):
            pygame.draw.polygon(s, C((40, 90, 160)), [(x + sd * hr * 0.8, hy - 3 * k), (x + sd * (hr + 3 * k), hy - 1 * k), (x + sd * (hr + 3 * k), hy + 10 * k), (x + sd * hr * 0.7, hy + 10 * k)])
            for j in range(3):
                pygame.draw.line(s, C((230, 190, 70)), (x + sd * hr * 0.8, hy + j * 4 * k), (x + sd * (hr + 3 * k), hy + j * 4 * k), lw)
    elif helm == 'turbante':
        skin_head((200, 160, 120))
        eyes()
        pygame.draw.ellipse(s, C((230, 215, 180)), (x - hr - 1.5 * k, hy - hr - 4 * k, (hr + 1.5 * k) * 2, hr * 1.4))
        pygame.draw.arc(s, C((200, 180, 140)), (x - hr, hy - hr - 3 * k, hr * 2, hr * 1.2), 0.3, 2.8, max(1, int(2 * k)))
    elif helm == 'mitra':
        skin_head()
        eyes()
        pygame.draw.polygon(s, C((240, 230, 200)), [(x - hr * 0.9, hy - 3 * k), (x + hr * 0.9, hy - 3 * k), (x + hr * 0.6, hy - 17 * k), (x, hy - 21 * k), (x - hr * 0.6, hy - 17 * k)])
        pygame.draw.line(s, C((240, 200, 70)), (x, hy - 4 * k), (x, hy - 19 * k), max(1, int(2 * k)))
        pygame.draw.line(s, C((240, 200, 70)), (x - hr * 0.9, hy - 4 * k), (x + hr * 0.9, hy - 4 * k), max(1, int(2 * k)))
    elif helm == 'astas':
        skin_head()
        eyes()
        pygame.draw.ellipse(s, C(head), (x - hr, hy - hr - 1 * k, hr * 2, hr * 1.1))
        for sd in (-1, 1):
            b = (x + sd * 4 * k, hy - hr + 1 * k)
            e = (x + sd * 13 * k, hy - hr - 12 * k)
            pygame.draw.line(s, C((120, 90, 60)), b, e, max(1, int(2 * k)))
            pygame.draw.line(s, C((120, 90, 60)), (x + sd * 8 * k, hy - hr - 5 * k), (x + sd * 6 * k, hy - hr - 13 * k), max(1, int(2 * k)))
            pygame.draw.line(s, C((120, 90, 60)), (x + sd * 11 * k, hy - hr - 9 * k), (x + sd * 16 * k, hy - hr - 10 * k), lw)
    elif helm == 'orejas':
        for sd in (-1, 1):
            pygame.draw.polygon(s, C(col), [(x + sd * hr * 0.7, hy - 2 * k), (x + sd * (hr + 9 * k), hy - 7 * k), (x + sd * hr * 0.8, hy + 2 * k)])
        skin_head(col)
        eyes((255, 230, 80), 1.4)
    elif helm == 'calavera':
        skin_head(skin)
        if not back:
            for sd in (-1, 1):
                pygame.draw.circle(s, C((30, 20, 20)), (ex + sd * eye_sp * 1.1, hy - 0.5 * k), max(1, int(2 * k)))
            pygame.draw.line(s, C((90, 80, 70)), (ex - 3 * k, hy + 4 * k), (ex + 3 * k, hy + 4 * k), lw)
    elif helm == 'vendas':
        skin_head(skin)
        for i in range(3):
            yy = hy - 4 * k + i * 3.5 * k
            pygame.draw.line(s, C(shade(skin, 0.75)), (x - hr + 1 * k, yy), (x + hr - 1 * k, yy + 1.5 * k), lw)
        if not back:
            pygame.draw.circle(s, C((255, 200, 60)), (ex + eye_sp, hy - 1 * k), max(1, int(1.5 * k)))
    elif helm == 'calvo':
        skin_head()
        eyes()
        pygame.draw.circle(s, C(shade(skin, 1.12)), (x - 2 * k, hy - 3 * k), hr * 0.35)
    elif st.get('hair_fn'):
        skin_head()
        eyes(st.get('eyes', (30, 22, 20)))
        st['hair_fn'](s, x, hy, dx, dy, back, ex, hr, k, C)
    else:
        skin_head()
        eyes()
        # pelo
        if back:
            pygame.draw.circle(s, C(head), (x, hy - 0.5 * k), hr)
        else:
            pygame.draw.ellipse(s, C(head), (x - hr, hy - hr - 1 * k, hr * 2, hr * 1.15))
            pygame.draw.polygon(s, C(head), [(x - dx * hr, hy - hr * 0.3), (x - dx * hr * 1.2, hy + 3 * k), (x - dx * hr * 0.2, hy - hr * 0.5)])


# =================================================================== criaturas: dibujo cenital inclinado
SQUASH = 0.74
LIFT_BY_SHAPE = {'quad': 0.55, 'spider': 0.45, 'scorpion': 0.4, 'blob': 0.25, 'swarm': 1.3, 'worm': 0.2, 'big': 0.6, 'mushroom': 0.45,
                 'ghost': 1.0, 'flyer': 1.5, 'turret': 0.35, 'hydra': 0.5, 'dragon': 0.6, 'nightlord': 0.7}
_tmp = {}


class Tilt:
    """Lienzo temporal: se dibuja la criatura como antes (vista cenital) y luego se aplasta y se levanta del suelo."""

    def __init__(self, R, pad=3.2):
        self.size = n = max(24, int(R * pad * 2) // 8 * 8 + 8)
        surf = _tmp.get(n)
        if surf is None:
            surf = _tmp[n] = pygame.Surface((n, n), pygame.SRCALPHA)
        surf.fill((0, 0, 0, 0))
        self.surf = surf
        self.c = n / 2

    def put(self, s, sx, sy, R, lift, alpha=None, shadow_k=1.0):
        n = self.size
        h = int(n * SQUASH)
        img = pygame.transform.scale(self.surf, (n, h))
        if alpha is not None:
            img.set_alpha(alpha)
        if shadow_k > 0:
            shadow(s, sx, sy + R * 0.15, R * 1.05 * shadow_k, R * 0.42 * shadow_k, 80)
        s.blit(img, (sx - n / 2, sy - h / 2 - R * lift))


def no_shadows(on):
    import gfx
    gfx.NO_SHADOW = on


# =================================================================== cuadrúpedos de perfil
def _dir(face):
    dx, dy = math.cos(face), math.sin(face)
    d = 1 if dx >= 0 else -1
    lf = 0.55 + 0.45 * abs(dx)           # escorzo cuando va hacia arriba/abajo
    return d, dx, dy, lf


CRITTERS = ('ciervo', 'conejo', 'zorro', 'oveja', 'cabra')


def draw_critter(s, x, y, face, col, col2, style, t, k=1.0, fl=False, moving=True):
    """La fauna que huye (2026-12-09): ciervo, conejo, zorro, oveja y cabra, de perfil, con la base en (x, y)."""
    C = (lambda c: WHITE) if fl else (lambda c: c)
    d, dx, dy, lf = _dir(face)
    ph = t * (14 if style != 'oveja' else 8) if moving else 0
    dims = {'ciervo': (30, 12, 17), 'conejo': (12, 8, 3), 'zorro': (24, 9, 7), 'oveja': (24, 16, 7), 'cabra': (24, 12, 11)}
    L, Hb, leg = (v * k for v in dims[style])
    L *= lf
    hop = abs(math.sin(t * 9)) * 5 * k if style == 'conejo' and moving else 0
    by = y - leg - Hb * 0.5 - hop
    shadow(s, x, y + 1 * k, L * 0.6, 4 * k, 70)
    dark = C(shade(col, 0.6))
    back = dy < -0.35
    grazing = not moving and style in ('ciervo', 'oveja', 'cabra') and math.sin(t * 0.7 + x * 0.01) > 0.2

    def legs(side):
        if style == 'conejo':
            pygame.draw.ellipse(s, C(shade(col, 0.8 if side > 0 else 0.6)), (x - d * L * 0.4 - 5 * k, y - 4 * k - hop, 10 * k, 4 * k))
            return
        for fx_ in (-0.33, 0.33):
            sw = math.sin(ph + (fx_ > 0) * math.pi + (side > 0) * math.pi) * (5 if style == 'ciervo' else 3) * k
            lx = x + d * fx_ * L + side * 1.5 * k
            top = (lx, by + Hb * 0.25)
            foot = (lx + d * sw, y)
            c = dark if side < 0 else C(shade(col, 0.78))
            pygame.draw.line(s, c, top, foot, max(1, int((2.4 if style in ('ciervo', 'cabra') else 3) * k)))
            pygame.draw.circle(s, C((40, 32, 28)), foot, max(1, int(1.4 * k)))

    def head():
        neck = {'ciervo': 13, 'cabra': 8, 'oveja': 3, 'zorro': 3, 'conejo': 2}[style] * k
        hx = x + d * L * 0.5
        hy = by - Hb * 0.3 - neck
        if grazing:
            hx, hy = x + d * L * 0.62, y - 5 * k
        if style in ('ciervo', 'cabra'):                     # cuello
            pygame.draw.line(s, C(shade(col, 0.9)), (x + d * L * 0.34, by - Hb * 0.2), (hx, hy + 2 * k), max(2, int(5 * k)))
        hr = {'ciervo': 5, 'cabra': 5, 'oveja': 5.5, 'zorro': 5.5, 'conejo': 4.5}[style] * k
        hc = C((44, 40, 40)) if style == 'oveja' else C(shade(col, 1.0))
        pygame.draw.circle(s, hc, (hx, hy), hr)
        sn = (hx + d * hr * 1.0, hy + 1.5 * k)
        if style in ('zorro', 'ciervo', 'cabra'):
            pygame.draw.ellipse(s, hc, (sn[0] - 4 * k, sn[1] - 2 * k, 8 * k, 4 * k))
        pygame.draw.circle(s, C((20, 16, 16)), (sn[0] + d * 3 * k, sn[1] - 0.5 * k), max(1, int(1.2 * k)))
        if not back:
            pygame.draw.circle(s, C((16, 12, 12)), (hx + d * 2 * k, hy - 1.5 * k), max(1, int(1.2 * k)))
        if style == 'ciervo' and col2 != col:                # cuerna (solo los machos: las ciervas no llevan col2)
            for sd in (-1, 1):
                bx = hx - d * 1 * k + sd * 2 * k
                pts = [(bx, hy - hr), (bx - d * 3 * k + sd * 2 * k, hy - hr - 9 * k), (bx - d * 1 * k + sd * 5 * k, hy - hr - 16 * k)]
                pygame.draw.lines(s, C(col2), False, pts, max(1, int(1.6 * k)))
                pygame.draw.line(s, C(col2), pts[1], (pts[1][0] + d * 4 * k, pts[1][1] - 4 * k), max(1, int(1.2 * k)))
        elif style == 'cabra':                              # cuernos curvos y barba
            pygame.draw.arc(s, C((90, 80, 66)), (hx - d * 6 * k - 4 * k, hy - hr - 8 * k, 10 * k, 12 * k),
                            0.6 if d > 0 else 1.6, 2.6 if d > 0 else 3.6, max(1, int(2 * k)))
            pygame.draw.line(s, C(shade(col, 0.7)), (sn[0] - d * 2 * k, sn[1] + 2 * k), (sn[0] - d * 3 * k, sn[1] + 6 * k), max(1, int(1.5 * k)))
        elif style in ('zorro',):
            for sd in (-1, 1):
                ex = hx - d * 1 * k + sd * 2 * k
                pygame.draw.polygon(s, hc, [(ex - 2.5 * k, hy - hr * 0.5), (ex + 2.5 * k, hy - hr * 0.5), (ex, hy - hr - 6 * k)])
        elif style == 'conejo':
            for sd in (0, 1):
                ex = hx - d * (1 + sd * 2) * k
                pygame.draw.ellipse(s, hc, (ex - 1.5 * k, hy - hr - 9 * k, 3.5 * k, 11 * k))
        elif style == 'oveja':
            pygame.draw.ellipse(s, C((44, 40, 40)), (hx - d * 3 * k - 3 * k, hy - 2 * k, 6 * k, 3 * k))

    if back:
        head()
    legs(-1)
    # cola
    tb = (x - d * L * 0.48, by - Hb * 0.2)
    if style == 'zorro':
        wag = math.sin(t * 6) * 2 * k
        te = (tb[0] - d * 12 * k, tb[1] + 2 * k + wag)
        pygame.draw.line(s, C(col), tb, te, max(3, int(6 * k)))
        pygame.draw.circle(s, C((236, 230, 220)), te, max(2, int(3 * k)))
    elif style in ('ciervo', 'conejo', 'cabra'):
        pygame.draw.circle(s, C((236, 232, 222)), tb, max(1, int((2.5 if style != 'conejo' else 3) * k)))
    # cuerpo
    if style == 'oveja':
        for i in range(6):                                  # lana: bolas
            bx_ = x - L * 0.38 + i * L * 0.15
            pygame.draw.circle(s, C(shade(col, 0.85 + 0.05 * (i % 2))), (bx_, by + (i % 2) * 2 * k), Hb * 0.48)
        pygame.draw.ellipse(s, C(shade(col, 1.05)), (x - L / 2 + 2 * k, by - Hb / 2, L - 4 * k, Hb * 0.7))
    else:
        pygame.draw.ellipse(s, C(shade(col, 0.75)), (x - L / 2, by - Hb / 2, L, Hb))
        pygame.draw.ellipse(s, C(col), (x - L / 2 + 1 * k, by - Hb / 2, L - 2 * k, Hb * 0.7))
        if style in ('ciervo',):                            # vientre claro y manchas de cría
            pygame.draw.ellipse(s, C(shade(col, 1.35)), (x - L * 0.3, by + Hb * 0.05, L * 0.6, Hb * 0.4))
        if style == 'zorro':
            pygame.draw.ellipse(s, C((236, 230, 220)), (x - L * 0.1 + d * L * 0.2, by, L * 0.3, Hb * 0.45))
    legs(1)
    if not back:
        head()


def draw_quad(s, x, y, face, col, col2, style, t, k=1.0, fl=False, moving=True):
    """Lobo, jabalí, oso, sapo, salamandra... de perfil, con la base en (x, y)."""
    if style in CRITTERS:
        return draw_critter(s, x, y, face, col, col2, style, t, k, fl, moving)
    C = (lambda c: WHITE) if fl else (lambda c: c)
    d, dx, dy, lf = _dir(face)
    L, Hb, leg = 30 * k, 12 * k, 9 * k
    if style == 'jabali':
        L, Hb, leg = 30 * k, 17 * k, 7 * k
    elif style == 'sapo':
        L, Hb, leg = 24 * k, 17 * k, 3 * k
    elif style == 'salamandra':
        L, Hb, leg = 34 * k, 9 * k, 5 * k
    elif style == 'lobo_rey':
        L, Hb, leg = 34 * k, 14 * k, 11 * k
    L *= lf
    ph = t * 12 if moving else 0
    hop = abs(math.sin(t * 6)) * 6 * k if style == 'sapo' and moving else 0
    act = ACT
    push, low = act.get('push', 0.0), act.get('crouch', 0.0)
    x0 = x                                   # las patas pisan aquí; el cuerpo se adelanta o se recoge
    x = x + d * push * 1.1 * k * max(0.35, abs(dx))
    run = moving and style != 'sapo'
    rise = math.sin(ph) * 1.5 * k if run else -math.sin(t * 2.2) * 0.35 * k
    pit = math.cos(ph) * 1.7 * k if run else 0.0          # galope: sube el pecho cuando baja la grupa
    if push < 0:
        pit += -push * 0.5 * k                            # agazapado: el pecho, al suelo
    by = y - leg - Hb * 0.5 - hop - rise + min(leg * 0.6, low * 0.9 * k)            # centro del cuerpo
    shadow(s, x, y + 1 * k, L * 0.62, 5 * k, 80)
    dark = C(shade(col, 0.55))
    head_back = dy < -0.35
    heads = [0] if style != 'bicefala' else [-1, 1]

    def head(ho):
        hr = (7 if style not in ('sapo', 'jabali') else 9) * k
        if style == 'lobo_rey':
            hr = 8.5 * k
        hx = x + d * (L * 0.52) + ho * 5 * k
        hy = by - Hb * 0.35 + dy * 3 * k - ho * 3 * k + pit * 1.25
        if style == 'sapo':
            hx, hy = x + d * L * 0.35, by - Hb * 0.15
        pygame.draw.circle(s, C(shade(col, 0.95)), (hx, hy), hr)
        if style in ('lobo', 'lobo_rey', 'bicefala'):
            sn = (hx + d * hr * 0.95, hy + 2 * k)
            pygame.draw.ellipse(s, C(shade(col, 1.08)), (sn[0] - 5 * k, sn[1] - 3 * k, 10 * k, 6 * k))
            pygame.draw.circle(s, C((25, 20, 20)), (sn[0] + d * 4 * k, sn[1] - 1 * k), max(1, int(1.5 * k)))
            for e_ in (-1, 1):
                ex = hx - d * 2 * k + e_ * 2.5 * k * (1 - abs(dx) * 0.6)
                pygame.draw.polygon(s, C(shade(col, 0.7)), [(ex - 2.5 * k, hy - hr * 0.6), (ex + 2.5 * k, hy - hr * 0.6), (ex - d * 1 * k, hy - hr - 6 * k)])
            eye = (255, 60, 40) if style != 'lobo' or col[0] > 200 else (255, 210, 80)
            if col[2] > 220:
                eye = (120, 220, 255)
            if not head_back:
                pygame.draw.circle(s, C(eye), (hx + d * 3 * k, hy - 2 * k), max(1, int(1.6 * k)))
            if moving and math.sin(t * 3) > 0.6:
                pygame.draw.line(s, C((240, 235, 225)), (sn[0] - d * 2 * k, sn[1] + 3 * k), (sn[0] + d * 3 * k, sn[1] + 3 * k), 1)
        elif style == 'jabali':
            sn = (hx + d * hr * 0.9, hy + 3 * k)
            pygame.draw.ellipse(s, C((150, 110, 100)), (sn[0] - 4 * k, sn[1] - 3.5 * k, 8 * k, 7 * k))
            pygame.draw.line(s, C((240, 235, 220)), (sn[0] - d * 2 * k, sn[1] + 2 * k), (sn[0] + d * 3 * k, sn[1] - 6 * k), max(1, int(2 * k)))
            pygame.draw.polygon(s, C(shade(col, 0.7)), [(hx - d * 2 * k, hy - hr * 0.7), (hx - d * 6 * k, hy - hr - 4 * k), (hx + d * 1 * k, hy - hr * 0.8)])
            if not head_back:
                pygame.draw.circle(s, C((255, 80, 40)), (hx + d * 3 * k, hy - 3 * k), max(1, int(1.5 * k)))
        elif style == 'sapo':
            for e_ in (-1, 1):
                ep = (hx + e_ * 5 * k * (1 - abs(dx) * 0.5) + d * 2 * k, hy - hr * 0.9)
                pygame.draw.circle(s, C((230, 220, 90)), ep, max(2, int(3.5 * k)))
                pygame.draw.circle(s, C((20, 20, 20)), ep, max(1, int(1.8 * k)))
            pygame.draw.line(s, C(shade(col, 0.5)), (hx - d * 4 * k, hy + 3 * k), (hx + d * hr, hy + 2 * k), max(1, int(2 * k)))
        elif style == 'salamandra':
            pygame.draw.ellipse(s, C(shade(col, 0.95)), (hx - 2 * k + min(0, d) * 6 * k, hy - 3 * k, 12 * k, 7 * k))
            if not head_back:
                pygame.draw.circle(s, C((255, 230, 80)), (hx + d * 3 * k, hy - 2 * k), max(1, int(1.6 * k)))

    if head_back:
        for ho in heads:
            head(ho)
    # patas del lado de atrás
    def legs(side):
        for fx_ in (-0.32, 0.32):
            # galope: las dos de atrás empujan casi a la vez y las de delante recogen después
            pl = ph + (2.5 if fx_ > 0 else 0.0) + (0.7 if side > 0 else 0.0)
            sw = math.sin(pl) * min(6.5, leg / k * 0.7) * k if moving else side * 0.8 * k
            up_ = max(0.0, math.cos(pl)) * min(4.0, leg / k * 0.42) * k if moving else 0.0
            top = (x + d * fx_ * L + side * 2 * k, by + Hb * 0.2 + (pit if fx_ > 0 else -pit) * 0.7)
            foot = (x0 + d * fx_ * L + side * 2 * k + d * sw, y - up_)
            c = dark if side < 0 else C(shade(col, 0.7))
            w_ = max(2, int((4 if style != 'jabali' else 5) * k))
            _limb(s, c, top, foot, leg + Hb * 0.36, (d if fx_ > 0 else -d, 0.0), w_, max(2, int(w_ * 0.8)), 3.4 * k)
            pygame.draw.circle(s, C(shade(col, 0.4)), foot, max(1, int(2.2 * k)))
    if style != 'sapo':
        legs(-1)
    # cola
    if style == 'salamandra':
        pts = [(x - d * (L * 0.45 + i * 6 * k), by + i * 1.5 * k + math.sin(t * 8 + i) * 2 * k) for i in range(6)]
        pygame.draw.lines(s, C(col), False, pts, max(2, int(5 * k)))
    elif style not in ('sapo',):
        tb = (x - d * L * 0.45, by - Hb * 0.25 - pit)
        wag = math.sin(t * 7) * 3 * k + (pit * 1.6 if run else 0.0)
        bushy = style in ('lobo', 'lobo_rey', 'bicefala')
        te = (tb[0] - d * (11 if bushy else 6) * k, tb[1] - (2 if bushy else -4) * k + wag)
        if bushy:                             # peluda: gruesa en medio, y la punta llega tarde
            tm = ((tb[0] + te[0]) / 2, (tb[1] + te[1]) / 2 - wag * 0.45)
            pygame.draw.line(s, C(shade(col, 0.8)), tb, tm, max(2, int(5 * k)))
            pygame.draw.circle(s, C(shade(col, 0.8)), tm, 3 * k)
            pygame.draw.line(s, C(shade(col, 0.88)), tm, te, max(2, int(4 * k)))
        else:
            pygame.draw.line(s, C(shade(col, 0.8)), tb, te, max(2, int(2 * k)))
    # cuerpo
    if style == 'sapo' or L < 16 * k:
        pygame.draw.ellipse(s, C(shade(col, 0.72)), (x - L / 2, by - Hb / 2, L, Hb))
        pygame.draw.ellipse(s, C(col), (x - L / 2 + 1 * k, by - Hb / 2, L - 2 * k, Hb * 0.72))
    else:                                     # grupa, lomo y pecho: cada uno sube y baja a su tiempo
        for sh_, h_, ins in ((0.72, 1.0, 0.0), (1.0, 0.72, 1.0)):
            for cx_, cy_, w_, hh in ((-0.19, -pit, 0.62, 0.96), (0.0, 0.0, 0.7, 0.9), (0.19, pit, 0.62, 1.0)):
                ww = L * w_ - ins * 2 * k
                pygame.draw.ellipse(s, C(shade(col, sh_)), (x + d * cx_ * L - ww / 2, by + cy_ - Hb * hh / 2, ww, Hb * hh * h_))
    if style in ('lobo', 'lobo_rey', 'bicefala'):
        for i in range(4):
            pygame.draw.line(s, C(shade(col, 0.6)), (x - d * L * 0.25 + d * i * 4 * k, by - Hb * 0.45), (x - d * L * 0.25 + d * i * 4 * k - d * 2 * k, by - Hb * 0.2), max(1, int(k)))
    elif style == 'jabali':
        for i in range(6):
            bx_ = x - d * L * 0.3 + d * i * 4 * k
            pygame.draw.line(s, C(shade(col, 0.5)), (bx_, by - Hb * 0.48), (bx_ - d * 2 * k, by - Hb * 0.48 - 4 * k), max(1, int(2 * k)))
    elif style == 'salamandra':
        for i in range(4):
            pygame.draw.circle(s, C((255, 220, 60)), (x - d * L * 0.3 + d * i * 6 * k, by - Hb * 0.2), max(1, int(2 * k)))
    elif style == 'sapo':
        for i in range(5):
            pygame.draw.circle(s, C(shade(col, 0.65)), (x + (i - 2) * 4 * k, by - Hb * 0.2 + ((i * 7) % 3) * 2 * k), max(1, int(2 * k)))
        for sd in (-1, 1):
            pygame.draw.ellipse(s, C(shade(col, 0.6)), (x + sd * L * 0.3 - 6 * k, y - 6 * k - hop, 12 * k, 6 * k))
    if style == 'lobo_rey':
        for i in range(5):
            mx = x + d * L * 0.18 - d * i * 3 * k
            pygame.draw.polygon(s, C(col2), [(mx - 3 * k, by - Hb * 0.3), (mx + 3 * k, by - Hb * 0.3), (mx - d * 2 * k, by - Hb * 0.5 - (8 - i) * k)])
    if style != 'sapo':
        legs(1)
    if not head_back:
        for ho in heads:
            head(ho)


# =================================================================== gigantes de pie
def draw_big(s, x, y, face, col, col2, style, t, k=1.0, fl=False, moving=True):
    """Ent, yeti, gólems: un gigante de pie con la base en (x, y). k ≈ r/20."""
    C = (lambda c: WHITE) if fl else (lambda c: c)
    dx, dy = math.cos(face), math.sin(face)
    adx = abs(dx)
    back = dy < -0.3
    ph = t * 6
    walk = math.sin(ph) if moving else 0
    bob = abs(math.cos(ph)) * 2.4 * k if moving else 0.0
    push, low, up = ACT.get('push', 0.0), ACT.get('crouch', 0.0), ACT.get('up', 0.0)
    x0 = x
    sway = math.sin(ph) * 1.8 * k if moving else math.sin(t * 1.3) * 0.7 * k      # el peso, de un pie al otro
    x = x + dx * push * 1.6 * k + sway
    shadow(s, x0, y + 2 * k, 26 * k, 8 * k, 90)
    tw = (34 - 8 * adx) * k
    hipy = y - 18 * k - bob + low * 0.8 * k
    shy = y - 52 * k - bob + low * 1.8 * k + (0.0 if moving else math.sin(t * 1.8) * 0.8 * k) + max(0.0, push) * 0.9 * k
    hy = shy - 8 * k + max(0.0, push) * 0.6 * k
    lc = C(shade(col, 0.6))
    # piernas
    for sd, w_ in ((-1, walk), (1, -walk)):
        lx = x0 + sd * 9 * k * (1 - 0.5 * adx)
        lift = max(0.0, math.cos(ph) * (-sd)) * 5 * k if moving else 0.0
        foot = (lx + dx * w_ * 7 * k, y - lift)
        _limb(s, lc, (lx + (x - x0) * 0.5, hipy), foot, 19 * k, (dx + 0.01, -0.2), max(4, int(11 * k)), max(4, int(10 * k)), 4 * k)
        pygame.draw.ellipse(s, C(shade(col, 0.45)), (foot[0] - 7 * k, foot[1] - 4 * k, 14 * k, 6 * k))

    def arm(sd, front):
        sx_ = x + sd * tw * 0.5
        swing = -walk * sd * 6 * k
        hand = (sx_ + sd * 5 * k + dx * swing + dx * max(0.0, push) * 3.2 * k,
                hipy + 6 * k - abs(swing) * 0.4 + dy * max(0.0, push) * 1.6 * k)
        if up > 0:                            # los dos puños en alto antes de caer
            hand = (hand[0] + (x + sd * 9 * k - dx * 4 * k - hand[0]) * up, hand[1] + (shy - 26 * k - hand[1]) * up)
        _limb(s, C(shade(col, 0.7 if not front else 0.85)), (sx_, shy + 6 * k), hand, 42 * k, (sd - dx * 0.8, 0.4),
              max(4, int(10 * k)), max(4, int(9 * k)), 7 * k)
        pygame.draw.circle(s, C(shade(col, 0.6 if not front else 0.8)), hand, max(3, int(7 * k)))
        if style == 'treant':
            for j in range(3):
                a = math.pi / 2 + (j - 1) * 0.5
                pygame.draw.line(s, C(col), hand, (hand[0] + math.cos(a) * 8 * k, hand[1] + math.sin(a) * 8 * k), max(1, int(2 * k)))
    # brazo del fondo
    far = 1 if dx < 0 else -1
    if adx > 0.4:
        arm(far, False)
    # torso
    pts = [(x - tw / 2, shy), (x + tw / 2, shy), (x + tw * 0.38, hipy), (x - tw * 0.38, hipy)]
    pygame.draw.polygon(s, C(shade(col, 0.75)), pts)
    pygame.draw.polygon(s, C(col), [(x - tw / 2 + 2 * k, shy + 2 * k), (x + tw * 0.2, shy + 2 * k), (x + tw * 0.1, hipy - 4 * k), (x - tw * 0.34, hipy - 4 * k)])
    if style == 'treant':
        for i in range(4):
            yy = shy + 6 * k + i * 8 * k
            pygame.draw.line(s, C(shade(col, 0.55)), (x - tw * 0.3, yy), (x + tw * 0.3, yy + 3 * k), max(1, int(k)))
        for i in range(7):
            a = i / 7 * TAU
            pygame.draw.circle(s, C(col2 if col2 else (60, 120, 50)), (x + math.cos(a) * tw * 0.5, shy - 2 * k + math.sin(a) * 6 * k), 7 * k)
    elif style == 'yeti':
        for i in range(8):
            pygame.draw.circle(s, C(shade(col, 1.08)), (x - tw * 0.4 + i * tw * 0.11, shy + 2 * k + (i % 2) * 3 * k), 5 * k)
    elif style in ('magma', 'cristal'):
        glow_c = (255, 150, 50) if style == 'magma' else (230, 160, 255)
        for i in range(5):
            a0 = (i * 1.7) % TAU
            px_, py_ = x + math.cos(a0) * tw * 0.3, (shy + hipy) / 2 + math.sin(a0) * 10 * k
            if style == 'magma':
                pygame.draw.line(s, C(glow_c), (px_, py_), (px_ + 6 * k, py_ + 4 * k), max(1, int(2 * k)))
            else:
                pygame.draw.polygon(s, C(glow_c), [(px_ - 3 * k, py_ + 3 * k), (px_, py_ - 9 * k), (px_ + 3 * k, py_ + 3 * k)])
        if style == 'cristal':
            for sd in (-1, 1):
                pygame.draw.polygon(s, C((200, 140, 255)), [(x + sd * tw * 0.35, shy + 2 * k), (x + sd * tw * 0.55, shy - 16 * k), (x + sd * tw * 0.2, shy)])
    # cabeza (pequeña, hundida entre los hombros)
    hr = 9 * k
    hx = x + dx * 4 * k
    if style == 'treant':
        pygame.draw.circle(s, C(shade(col, 0.85)), (hx, hy + 2 * k), hr)
        for sd in (-1, 1):
            pygame.draw.line(s, C(col), (hx + sd * 4 * k, hy - 4 * k), (hx + sd * 12 * k, hy - 18 * k), max(1, int(3 * k)))
            pygame.draw.line(s, C(col), (hx + sd * 9 * k, hy - 12 * k), (hx + sd * 15 * k, hy - 12 * k), max(1, int(2 * k)))
        eye = (180, 255, 120)
    elif style == 'yeti':
        pygame.draw.circle(s, C(shade(col, 1.05)), (hx, hy), hr + 2 * k)
        if not back:
            pygame.draw.ellipse(s, C((120, 160, 200)), (hx - 6 * k + dx * 3 * k, hy - 3 * k, 12 * k, 10 * k))
        eye = (30, 30, 50)
    else:
        pygame.draw.circle(s, C(shade(col, 0.9)), (hx, hy + 2 * k), hr)
        eye = (255, 220, 120) if style == 'magma' else (255, 230, 255)
    if not back:
        for sd in (-1, 1):
            if adx < 0.7 or sd == (1 if dx > 0 else -1):
                pygame.draw.circle(s, C(eye), (hx + dx * 3 * k + sd * 3.5 * k * (1 - 0.6 * adx), hy + 1 * k), max(1, int(2 * k)))
    arm(-far if adx > 0.4 else -1, True)
    if adx <= 0.4:
        arm(1, True)


# =================================================================== caballo de perfil
# pelajes: cuerpo, sombra, crin, luz, hocico, cascos, manta de la silla, cuero
HORSE_COATS = {
    # el corcel espectral de Expedición
    'espectral': ((96, 86, 112), (44, 38, 54), (90, 235, 225), (140, 130, 160), (60, 52, 74), (180, 255, 250),
                  (120, 40, 44), (210, 180, 100)),
    # Ceniza, el caballo que te regala el caballero sin blasón: tordo rodado, crin oscura, manta gris de viaje
    'ceniza': ((156, 154, 158), (98, 96, 104), (58, 56, 62), (200, 198, 200), (74, 70, 74), (44, 40, 38),
               (92, 84, 74), (112, 74, 44)),
    # la yegua de Zahir: color de duna, la crin casi blanca de sol y la manta añil de los guías de caravanas
    'simun': ((190, 152, 100), (134, 98, 60), (236, 218, 176), (222, 190, 138), (120, 84, 60), (60, 46, 36),
              (44, 58, 104), (120, 56, 36)),
}


def draw_horse(s, x, y, ang, t, moving=True, k=1.35, coat='espectral', speed=1.0):
    """Caballo de perfil (escorzado si va hacia arriba o abajo). Devuelve la y del lomo (donde se sienta el jinete).
    `speed` < 0.6 = al paso; si no, al galope."""
    body, dark, mane, light, muzzle, hoof, blanket, leather = HORSE_COATS.get(coat, HORSE_COATS['espectral'])
    spectral = coat == 'espectral'
    d, dx, dy, lf = _dir(ang)
    gallop = moving and speed >= 0.6
    ph = t * (13 if gallop else 7) if moving else 0.0
    L = 46 * k * lf                    # largo del tronco
    leg = 17 * k
    bob = (math.sin(ph * 2) * 1.6 * k if gallop else math.sin(ph * 2) * 0.6 * k) if moving else math.sin(t * 1.6) * 0.4 * k
    by = y - leg - 7 * k + bob         # línea media del tronco
    shadow(s, x, y + 1 * k, L * 0.62, 6 * k, 90)
    lw = lambda w: max(1, int(w * k))
    # cuatro patas: (delante/detrás, lado, fase)
    if gallop:
        phases = {('f', 1): 0.0, ('f', -1): 0.7, ('h', 1): 2.6, ('h', -1): 3.3}
        stride = 10 * k
    else:
        phases = {('f', 1): 0.0, ('f', -1): math.pi, ('h', 1): math.pi * 1.5, ('h', -1): math.pi * 0.5}
        stride = 6 * k

    def leg_(fh, side):
        c = shade(body, 0.72) if side < 0 else body
        cl = shade(dark, 0.85) if side < 0 else dark
        hx_ = x + d * (0.33 if fh == 'f' else -0.3) * L + side * 1.5 * k
        top = (hx_, by + 3 * k)
        a = ph + phases[(fh, side)]
        sw = math.sin(a) * stride if moving else 0.0
        lift = max(0.0, math.cos(a)) * (6 if gallop else 3.5) * k if moving else 0.0
        foot = (hx_ + d * sw, y - lift)
        mid = ((top[0] + foot[0]) / 2, (top[1] + foot[1]) / 2)
        # la rodilla de delante se dobla hacia delante; el corvejón de atrás sale hacia atrás
        bend = (lift * 0.9 + 1.5 * k) * (d if fh == 'f' else -d)
        knee = (mid[0] + bend, mid[1] - 1 * k)
        if fh == 'h':
            thigh = (hx_ - d * 2 * k, by + 8 * k)
            pygame.draw.polygon(s, c, [(top[0] - 5 * k, top[1] - 4 * k), (top[0] + 5 * k, top[1] - 4 * k), (thigh[0] + d * 2 * k, thigh[1]),
                                       knee, (thigh[0] - d * 3 * k, thigh[1])])
        else:
            pygame.draw.polygon(s, c, [(top[0] - 4 * k, top[1] - 3 * k), (top[0] + 4 * k, top[1] - 3 * k), (knee[0] + 2 * k, knee[1]),
                                       (knee[0] - 2 * k, knee[1])])
        pygame.draw.line(s, c, knee, foot, lw(3.2))
        pygame.draw.line(s, cl, (knee[0] - d * 1.2 * k, knee[1] + 1 * k), (foot[0] - d * 1.2 * k, foot[1] - 2 * k), lw(1))
        # cuartilla y casco
        pygame.draw.circle(s, cl if not spectral else c, (int(foot[0]), int(foot[1] - 2.5 * k)), lw(1.9))
        pygame.draw.ellipse(s, hoof, (foot[0] - 2.6 * k, foot[1] - 2.2 * k, 5.2 * k, 3 * k))

    # la cabeza: cuello alto y arqueado; al galope, más estirada hacia delante
    head_back = dy < -0.4
    reach = 0.6 if gallop else (0.3 if moving else 0.0)
    nod = math.sin(ph * 2) * 1.2 * k if moving else math.sin(t * 0.9) * 0.8 * k
    wx_, wy_ = x + d * L * 0.26, by - 8 * k                           # cruz (donde acaba la crin)
    px_, py_ = x + d * (L * 0.52 + (4 + reach * 6) * k), by - (24 - reach * 7) * k + nod + dy * 2 * k     # nuca
    mx_, my_ = px_ + d * (11 + reach * 3) * k, py_ + (11 - reach * 3) * k                                   # hocico

    def head():
        # cuello
        pygame.draw.polygon(s, body, [(wx_ - d * 5 * k, wy_ + 2 * k), (px_ - d * 2 * k, py_ - 1 * k), (px_ + d * 3.5 * k, py_ + 6 * k),
                                      (x + d * L * 0.52, by + 4 * k), (x + d * L * 0.36, by + 7 * k)])
        pygame.draw.line(s, shade(body, 0.82), (px_ + d * 3 * k, py_ + 5 * k), (x + d * L * 0.5, by + 4 * k), lw(1.4))
        # cabeza: frente ancha que se estrecha hacia el hocico
        pygame.draw.polygon(s, body, [(px_ - d * 2 * k, py_ - 2 * k), (px_ + d * 3 * k, py_ - 3 * k), (mx_ + d * 1 * k, my_ - 2 * k),
                                      (mx_, my_ + 2 * k), (px_ + d * 3 * k, py_ + 6 * k)])
        pygame.draw.ellipse(s, muzzle, (mx_ - 4 * k, my_ - 2.6 * k, 6 * k, 5 * k))
        pygame.draw.circle(s, shade(muzzle, 0.6), (int(mx_ + d * 0.5 * k), int(my_ - 0.5 * k)), lw(0.8))
        # orejas
        for o in (0, 1.6):
            e0 = (px_ - d * (1 + o) * k, py_ - 2 * k)
            pygame.draw.polygon(s, shade(body, 0.9 if o else 1.0), [e0, (e0[0] + d * 2.4 * k, e0[1] + 0.5 * k),
                                                                     (e0[0] - d * 0.6 * k, e0[1] - 5 * k)])
        if not head_back:
            ex_, ey_ = px_ + d * 3.5 * k, py_ + 0.5 * k
            pygame.draw.circle(s, (20, 16, 18) if not spectral else (180, 255, 250), (int(ex_), int(ey_)), lw(1.2))
            if not spectral:
                pygame.draw.circle(s, (220, 220, 220), (int(ex_ + d * 0.4 * k), int(ey_ - 0.4 * k)), max(1, int(0.5 * k)))
        # bridas y riendas
        pygame.draw.line(s, leather, (px_ - d * 0.5 * k, py_ - 1 * k), (px_ + d * 1.5 * k, py_ + 5 * k), lw(1))
        pygame.draw.line(s, leather, (px_ + d * 3 * k, py_ - 1.5 * k), (mx_ - d * 1.5 * k, my_ - 1.5 * k), lw(0.9))
        pygame.draw.line(s, leather, (mx_ - d * 2 * k, my_ + 1 * k), (px_ + d * 1.5 * k, py_ + 5 * k), lw(0.9))
        pygame.draw.lines(s, leather, False, [(mx_ - d * 2 * k, my_ + 1 * k), (px_ - d * 1 * k, py_ + 12 * k),
                                              (x + d * 6 * k, by - 9 * k)], lw(0.9))
        # crin: mechones que caen hacia el lado y ondean
        n = 7
        for i in range(n + 1):
            u = i / n
            cx_ = px_ + (wx_ - px_) * u - d * 1.5 * k
            cy_ = py_ + (wy_ - py_) * u - 1.5 * k
            flow = (2.5 + (3.5 if moving else 1.0) * (0.5 + 0.5 * math.sin(t * (9 if moving else 2.5) + i * 0.9))) * k
            pygame.draw.line(s, mane, (cx_ + d * 1.5 * k, cy_ - 0.5 * k), (cx_ - d * flow, cy_ + 4.5 * k), lw(3.2))
            if not spectral and i % 2:
                pygame.draw.line(s, shade(mane, 1.4), (cx_, cy_), (cx_ - d * flow * 0.8, cy_ + 3.5 * k), max(1, int(0.7 * k)))
        pygame.draw.line(s, mane, (px_ + d * 1 * k, py_ - 1 * k), (px_ + d * 3.5 * k, py_ + 2.5 * k), lw(1.6))      # copete
    if head_back:
        head()
    for fh in ('h', 'f'):
        leg_(fh, -1)
    # cola: nace alta en la grupa y cae ondeando; al galope sale hacia atrás
    tx0, ty0 = x - d * L * 0.47, by - 5 * k
    for i in range(9):
        u = i / 8
        back_ = (2 + (11 if gallop else 4 if moving else 1.5) * u) * k
        down = (2 + (12 if gallop else 18) * u) * k
        wav = math.sin(t * (10 if moving else 2.2) - i * 0.8) * (1.0 + 2.2 * u) * k
        r = (3.2 - 1.2 * u + (0.8 if 0.3 < u < 0.8 else 0)) * k
        pygame.draw.circle(s, mane, (int(tx0 - d * back_ + wav * 0.5 * d), int(ty0 + down + wav)), max(1, int(r)))
        if not spectral and i % 2:
            pygame.draw.line(s, shade(mane, 1.35), (tx0 - d * back_, ty0 + down - r * 0.5), (tx0 - d * (back_ + 2 * k), ty0 + down + r),
                             max(1, int(0.7 * k)))
    # tronco: pecho, barriga y grupa
    pygame.draw.circle(s, body, (int(x - d * L * 0.33), int(by - 1 * k)), int(9.5 * k))        # grupa
    pygame.draw.circle(s, body, (int(x + d * L * 0.34), int(by + 0.5 * k)), int(8.8 * k))      # pecho
    pygame.draw.ellipse(s, body, (x - L * 0.42, by - 8.5 * k, L * 0.84, 17 * k))
    pygame.draw.ellipse(s, shade(body, 0.82), (x - L * 0.3, by + 2.5 * k, L * 0.6, 6 * k))      # barriga en sombra
    pygame.draw.ellipse(s, light, (x - L * 0.3, by - 8 * k, L * 0.55, 4 * k))                  # luz del lomo
    if not spectral:
        for (ox, oy, r) in ((-0.36, -2, 2.2), (-0.28, 2, 1.8), (-0.4, 3, 1.4), (-0.2, -3, 1.6), (0.05, 0, 1.6), (0.2, -2, 1.3)):
            pygame.draw.circle(s, shade(light, 0.97), (int(x + d * L * ox), int(by + oy * k)), max(1, int(r * k)), max(1, int(0.8 * k)))
    # silla: manta, asiento, borrén, cincha y estribo
    pygame.draw.polygon(s, blanket, [(x - d * 10 * k, by - 7 * k), (x + d * 7 * k, by - 7 * k), (x + d * 8 * k, by + 3 * k),
                                     (x - d * 11 * k, by + 3 * k)])
    pygame.draw.line(s, shade(blanket, 0.7), (x - d * 11 * k, by + 3 * k), (x + d * 8 * k, by + 3 * k), lw(1))
    pygame.draw.ellipse(s, leather, (x - 8 * k, by - 11 * k, 16 * k, 7 * k))
    pygame.draw.circle(s, shade(leather, 1.2), (int(x + d * 6 * k), int(by - 10 * k)), lw(2))            # borrén delantero
    pygame.draw.line(s, shade(leather, 0.8), (x + d * 1 * k, by - 5 * k), (x + d * 2 * k, by + 8 * k), lw(1.6))   # cincha
    pygame.draw.line(s, (150, 150, 150), (x - d * 1 * k, by - 4 * k), (x - d * 1 * k, by + 6 * k), lw(0.8))
    pygame.draw.rect(s, (170, 170, 170), (x - d * 1 * k - 1.5 * k, by + 6 * k, 3 * k, 1.5 * k))
    for fh in ('h', 'f'):
        leg_(fh, 1)
    if not head_back:
        head()
    return by - 9 * k


# =================================================================== jefes con forma humana, de pie
BOSS_STYLES = {
    'rey_ceniza': dict(helm='sol_negro', pauldron=True, cape=(70, 20, 14), head=(40, 30, 30)),
    'kagetsu': dict(helm='kabuto', cape=None, sash=(170, 200, 255), scarf=(200, 210, 255)),
    'reina_glacial': dict(helm='tiara', robe=True, cape=(150, 210, 250), head=(225, 240, 255)),
    'conde_carmesi': dict(helm='vampiro', cape=(120, 10, 30), sash=(200, 30, 50), head=(30, 20, 26)),
    'astrologo': dict(helm='estrellas', robe=True, cape=(30, 30, 90), head=(40, 40, 110)),
}
BOSS_WPN = {'rey_ceniza': 'u_solnegro', 'kagetsu': 'u_luna', 'reina_glacial': 'u_glaciar', 'conde_carmesi': 'u_carmesi', 'astrologo': 'u_cometa'}


def make_boss_drawer(kind, kscale):
    def draw(s, x, y, face, col, col2, t, k, fl, stage, P):
        ks = k * kscale / 15
        wa = face + 0.7 + math.sin(t * 2) * 0.15
        if P.get('sword', 1.0) < 0.5 or P.get('sit', 0) > 0.5:
            wa = math.pi / 2 + 0.2
        if kind == 'reina_glacial' or kind == 'astrologo':
            # flotan un poco
            y2 = y - (4 + math.sin(t * 2) * 3) * ks
            shadow(s, x, y + 2 * ks, 12 * ks, 5 * ks, 90)
        else:
            y2 = y
        draw_humanoid(s, x, y2, face, col, col2, kind, t, ks, BOSS_WPN[kind], wa, fl, True, None, styles=BOSS_STYLES)
        if stage:
            pygame.draw.circle(s, col2, (x, y2 - 35 * ks), int(11 * ks), max(1, int(ks)))
    return draw


def _extra_helms(s, x, hy, dx, dy, helm, k, C, t, hr, ex, back):
    """Cascos de los jefes de mazmorra. Devuelve True si lo ha dibujado."""
    lw = max(1, int(k))
    if helm == 'sol_negro':
        pygame.draw.circle(s, C((30, 24, 26)), (x, hy), hr + 1 * k)
        if not back:
            pygame.draw.line(s, C((255, 140, 40)), (ex - 4 * k, hy), (ex + 4 * k, hy), max(1, int(2 * k)))
        for i in range(7):
            a = math.pi + i / 6 * math.pi
            L = (8 + 3 * math.sin(t * 6 + i)) * k
            b = (x + math.cos(a) * hr, hy + math.sin(a) * hr)
            pygame.draw.polygon(s, C((255, 120 + i * 12, 40)), [(b[0] - 2 * k, b[1]), (b[0] + 2 * k, b[1]), (x + math.cos(a) * (hr + L), hy + math.sin(a) * (hr + L))])
        return True
    if helm == 'kabuto':
        pygame.draw.circle(s, C((40, 44, 70)), (x, hy), hr + 1 * k)
        pygame.draw.ellipse(s, C((30, 34, 56)), (x - hr - 4 * k, hy - 2 * k, (hr + 4 * k) * 2, 6 * k))
        if not back:
            pygame.draw.rect(s, C((20, 20, 30)), (ex - 4 * k, hy - 1 * k, 8 * k, 5 * k))
            pygame.draw.circle(s, C((170, 200, 255)), (ex - 2 * k, hy + 1 * k), max(1, int(k)))
            pygame.draw.circle(s, C((170, 200, 255)), (ex + 2 * k, hy + 1 * k), max(1, int(k)))
        pygame.draw.arc(s, C((230, 220, 150)), (x - 10 * k, hy - hr - 12 * k, 20 * k, 16 * k), math.pi * 1.05, math.pi * 1.95, max(1, int(2 * k)))
        return True
    if helm == 'tiara':
        pygame.draw.circle(s, C((215, 230, 245)), (x, hy), hr)
        pygame.draw.ellipse(s, C((235, 245, 255)), (x - hr - 1 * k, hy - hr - 1 * k, (hr + 1 * k) * 2, hr * (1.3 if not back else 2.1)))
        if not back:
            pygame.draw.circle(s, C((90, 160, 230)), (ex - 2.5 * k, hy + 1 * k), max(1, int(1.3 * k)))
            pygame.draw.circle(s, C((90, 160, 230)), (ex + 2.5 * k, hy + 1 * k), max(1, int(1.3 * k)))
        for i in range(5):
            cx_ = x - 6 * k + i * 3 * k
            h_ = (6 if i == 2 else 4) * k
            pygame.draw.polygon(s, C((180, 230, 255)), [(cx_ - 1.5 * k, hy - hr + 1 * k), (cx_ + 1.5 * k, hy - hr + 1 * k), (cx_, hy - hr - h_)])
        return True
    if helm == 'vampiro':
        pygame.draw.circle(s, C((235, 225, 225)), (x, hy), hr)
        pygame.draw.ellipse(s, C((30, 20, 26)), (x - hr, hy - hr - 1 * k, hr * 2, hr * (1.1 if not back else 2)))
        if not back:
            pygame.draw.polygon(s, C((30, 20, 26)), [(ex - 1.5 * k, hy - hr * 0.4), (ex + 1.5 * k, hy - hr * 0.4), (ex, hy - 1 * k)])
            pygame.draw.circle(s, C((255, 40, 50)), (ex - 2.5 * k, hy + 0.5 * k), max(1, int(1.3 * k)))
            pygame.draw.circle(s, C((255, 40, 50)), (ex + 2.5 * k, hy + 0.5 * k), max(1, int(1.3 * k)))
        for sd in (-1, 1):
            pygame.draw.polygon(s, C((120, 10, 30)), [(x + sd * 4 * k, hy + 6 * k), (x + sd * 12 * k, hy - 4 * k), (x + sd * 11 * k, hy + 8 * k)])
        return True
    if helm == 'estrellas':
        pygame.draw.circle(s, C((40, 40, 110)), (x, hy - 1 * k), hr + 2 * k)
        if not back:
            pygame.draw.ellipse(s, C((14, 12, 30)), (ex - 4.5 * k, hy - 3 * k, 9 * k, 8 * k))
            pygame.draw.circle(s, C((150, 170, 255)), (ex - 2 * k, hy + 0.5 * k), max(1, int(k)))
            pygame.draw.circle(s, C((150, 170, 255)), (ex + 2 * k, hy + 0.5 * k), max(1, int(k)))
        tip = (x - dx * 5 * k, hy - 22 * k)
        pygame.draw.polygon(s, C((40, 40, 110)), [(x - hr, hy - 3 * k), (x + hr, hy - 3 * k), tip])
        for i in range(4):
            a = t * 2 + i * 1.6
            pygame.draw.circle(s, C((255, 240, 170)), (x + math.cos(a) * 14 * k, hy - 12 * k + math.sin(a) * 4 * k), max(1, int(1.5 * k)))
        return True
    return False


# =================================================================== montañas con acantilado
ROCK_H = 28


def rock_strips(gm, cx, cy, rnd_fn, col_fn):
    """Como los muros, pero rocas orgánicas: techo de peñascos levantado ROCK_H y acantilado delante."""
    N = CHUNK
    out = []
    for j in range(N):
        ty = cy * N + j
        row = [i for i in range(-1, N + 1) if gm.tile(cx * N + i, ty) == T_ROCK]
        if not any(0 <= i < N for i in row):
            continue
        H_ = TILE + ROCK_H + 30
        surf = pygame.Surface((N * TILE + 2 * TILE, H_), pygame.SRCALPHA)
        top0 = 22                                   # y del techo dentro de la tira
        # acantilados (solo en el borde de delante)
        for i in row:
            tx = cx * N + i
            if gm.tile(tx, ty + 1) == T_ROCK:
                continue
            c0 = col_fn(tx, ty)
            r = rnd_fn(tx, ty, 21)
            x0 = (i + 1) * TILE
            fy0 = top0 + TILE - 6
            fy1 = top0 + TILE + ROCK_H - 4 + r.randint(-3, 3)
            pts = [(x0 - 3, fy0), (x0 + TILE + 3, fy0), (x0 + TILE + 2, fy1 + r.randint(-3, 3)), (x0 + TILE * 0.6, fy1 + r.randint(0, 5)),
                   (x0 + TILE * 0.25, fy1 + r.randint(-2, 4)), (x0 - 2, fy1)]
            pygame.draw.polygon(surf, shade(c0, 0.5), pts)
            for k_ in range(4):
                xx = x0 + 4 + k_ * 8 + r.randint(-2, 2)
                pygame.draw.line(surf, shade(c0, 0.38), (xx, fy0 + 3), (xx + r.randint(-3, 3), fy1 - 3), 2)
            pygame.draw.line(surf, shade(c0, 0.7), (x0, fy0 + 1), (x0 + TILE, fy0 + 1), 2)
        # techo: peñascos
        for i in row:
            tx = cx * N + i
            c0 = col_fn(tx, ty)
            r = rnd_fn(tx, ty, 3)
            x = (i + 1) * TILE + 16 + r.randint(-3, 3)
            y = top0 + 14 + r.randint(-3, 3)
            rr = r.randint(21, 25)
            pts = [(x + math.cos(a_ / 7 * TAU + 0.3) * rr * r.uniform(0.8, 1.08), y + math.sin(a_ / 7 * TAU + 0.3) * rr * 0.9 * r.uniform(0.8, 1.08)) for a_ in range(7)]
            pygame.draw.polygon(surf, shade(c0, 0.8 + r.random() * 0.06), pts)
        for i in row:
            tx = cx * N + i
            c0 = col_fn(tx, ty)
            r = rnd_fn(tx, ty, 3)
            x = (i + 1) * TILE + 16 + r.randint(-3, 3)
            y = top0 + 14 + r.randint(-3, 3)
            rr = r.randint(21, 25)
            r.random(); r.random()
            pts = [(x - 3 + math.cos(a_ / 6 * TAU + 0.5) * (rr - 7) * r.uniform(0.75, 1.1), y - 4 + math.sin(a_ / 6 * TAU + 0.5) * (rr - 8) * r.uniform(0.75, 1.1)) for a_ in range(6)]
            pygame.draw.polygon(surf, shade(c0, 0.97 + r.random() * 0.06), pts)
            if gm.tile(tx, ty - 1) != T_ROCK:
                pygame.draw.polygon(surf, shade(c0, 1.14), [(px_, py_ - 4) for px_, py_ in pts[3:]] + [(x - 3, y - 6)])
            if r.random() < 0.5:
                a = r.random() * math.tau
                pygame.draw.line(surf, shade(c0, 0.8), (x + math.cos(a) * 4, y + math.sin(a) * 4), (x + math.cos(a) * 13, y + math.sin(a) * 13), 1)
            if c0[2] > 155 and r.random() < 0.35:
                pygame.draw.ellipse(surf, (232, 236, 244), (x - 10, y - 12, 18, 9))
        if pygame.display.get_init() and pygame.display.get_surface():
            surf = surf.convert_alpha()
        out.append(((ty + 1) * TILE, (cx * N - 1) * TILE, ty * TILE - ROCK_H - top0 + (TILE - TILE), surf))
    return out
