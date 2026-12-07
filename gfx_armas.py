# -*- coding: utf-8 -*-
"""Dibujo de las armas de la historia (armas_historia.WEAPONS[...]['look']).

Todas se dibujan desde la mano (x, y) apuntando en el ángulo a, como gfx.draw_weapon. Cada familia tiene sus piezas
(empuñadura, guarda, hoja, asta, cabeza...) y cada arma las elige y les da sus colores y adornos.
Devuelve la punta del arma.
"""
import math
import pygame

import armas_historia as AH


def _sh(c, k):
    return (max(0, min(255, int(c[0] * k))), max(0, min(255, int(c[1] * k))), max(0, min(255, int(c[2] * k))))


def draw(s, cat, x, y, a, k=1.0):
    w = AH.WEAPONS.get(cat)
    if w is None:
        return (x, y)
    L_ = w['look']
    ca, sa = math.cos(a), math.sin(a)
    P = lambda f, sd=0.0: (x + (f * ca - sd * sa) * k, y + (f * sa + sd * ca) * k)
    W_ = lambda n: max(1, int(round(n * k)))
    t = pygame.time.get_ticks() / 1000.0
    f = L_['f']
    fn = _FAM.get(f)
    if fn is None:
        return (x, y)
    return fn(s, L_, P, W_, t, k)


# ---------------------------------------------------------------- hojas (espadas, dagas, espadones, sables, katanas)
def _blade_pts(L_, P, off=0.0):
    L = L_['L']
    w = L_['w']
    cv = L_.get('curve', 0.0)
    tip = L_.get('tip', 'punta')
    if L_.get('deco') == 'rota':
        L, tip = L * 0.78, 'rota'      # le falta la punta
    left, right, mid = [], [], []
    n = 10
    for i in range(n + 1):
        u = i / n
        fpos = 4 + u * L
        side = off - cv * L * u * u
        if tip == 'aguja':
            ww = w * (1 - 0.85 * u)
        elif tip == 'rota':
            ww = w
        else:
            ww = w if u < 0.78 else w * (1 - (u - 0.78) / 0.22)
        ww = max(0.0, ww)
        left.append(P(fpos, side - ww))
        right.append(P(fpos, side + ww))
        mid.append(P(fpos, side))
    return left, right, mid


def _blade(s, L_, P, W_, t, k):
    blade = L_.get('blade', (200, 204, 214))
    edge = L_.get('edge')
    grip = L_.get('grip', (70, 60, 56))
    gcol = L_.get('gcol', (120, 124, 134))
    pom = L_.get('pommel', gcol)
    dual = L_.get('dual')
    for off in ((7.0, 0.0) if dual else (0.0,)):
        dim = 0.72 if (dual and off) else 1.0
        # empuñadura y pomo
        pygame.draw.line(s, _sh(grip, dim), P(-6, off), P(3, off), W_(3))
        for j in range(3):
            pygame.draw.line(s, _sh(grip, 0.7 * dim), P(-5 + j * 3, off - 1.4), P(-4 + j * 3, off + 1.4), 1)
        pygame.draw.circle(s, _sh(pom, dim), P(-7, off), W_(2.6))
        left, right, mid = _blade_pts(L_, P, off)
        poly = left + right[::-1]
        bc = _sh(blade, dim)
        pygame.draw.polygon(s, bc, poly)
        # filo (claro) y canal central (oscuro) en las hojas rectas largas
        pygame.draw.lines(s, edge or _sh(blade, 1.25 * dim), False, left[1:], 1)
        if not L_.get('curve') and L_['L'] >= 28 and L_['w'] >= 3:
            pygame.draw.lines(s, _sh(blade, 0.72 * dim), False, mid[1:7], 1)
        if L_.get('glass'):
            for i in (2, 5, 8):
                pygame.draw.line(s, (240, 250, 255), mid[i], left[min(10, i + 1)], 1)
        deco = L_.get('deco')
        if deco == 'rota':
            # punta partida en diagonal y una mella
            pygame.draw.polygon(s, bc, [left[-1], right[-1], P(4 + L_['L'] * 0.78 + 5, off - L_['w'])])
            pygame.draw.line(s, (60, 56, 60), right[-1], P(4 + L_['L'] * 0.78 + 5, off - L_['w']), 1)
            pygame.draw.polygon(s, (40, 36, 40), [right[5], right[6], P(4 + L_['L'] * 0.78 * 0.55, off + L_['w'] * 0.2)])
        elif deco == 'oxido':
            for i, r_ in ((2, 2.0), (4, 2.6), (7, 1.8), (8, 2.2)):
                pygame.draw.circle(s, (120, 80, 50), mid[i], W_(r_))
        elif deco == 'brasas':
            for i in (2, 4, 6, 8):
                g = 0.6 + 0.4 * math.sin(t * 5 + i)
                pygame.draw.circle(s, (255, int(110 + 80 * g), 40), mid[i], W_(1.6))
            pygame.draw.lines(s, (255, 140, 60), False, right[1:], 1)
        # guarda
        _guard(s, L_.get('guard', 'cruz'), _sh(gcol, dim), P, W_, t, off, k)
    return _blade_pts(L_, P)[2][-1]


def _guard(s, g, c, P, W_, t, off, k):
    if g == 'cruz':
        pygame.draw.line(s, c, P(3, off - 6), P(3, off + 6), W_(3))
        pygame.draw.circle(s, c, P(3, off - 6), W_(1.5))
        pygame.draw.circle(s, c, P(3, off + 6), W_(1.5))
    elif g == 'alas':
        pygame.draw.polygon(s, c, [P(2, off - 10), P(6, off - 3), P(6, off + 3), P(2, off + 10), P(4, off)])
        pygame.draw.circle(s, _sh(c, 1.3), P(4, off), W_(2))
    elif g == 'concha':
        pts = [P(4 - 7 * math.cos(u / 6 * math.pi) * 0.6, off + 7 * math.sin(u / 6 * math.pi) * -1) for u in range(7)]
        pygame.draw.polygon(s, c, pts + [P(4, off)])
        pygame.draw.lines(s, _sh(c, 1.3), False, pts, 1)
    elif g == 'lazo':
        pygame.draw.line(s, c, P(3, off - 7), P(3, off + 7), W_(2))
        pts = [P(3 - 9 * math.sin(u / 8 * math.pi), off + 7 * math.cos(u / 8 * math.pi)) for u in range(9)]
        pygame.draw.lines(s, c, False, pts, W_(1.5))
    elif g == 'disco':
        pygame.draw.circle(s, c, P(3, off), W_(4.5))
        pygame.draw.circle(s, _sh(c, 0.7), P(3, off), W_(4.5), 1)
    elif g == 'sol':
        pygame.draw.line(s, c, P(3, off - 7), P(3, off + 7), W_(3))
        cc = P(3, off)
        pygame.draw.circle(s, c, cc, W_(4))
        for i in range(8):
            aa = i * math.pi / 4 + t * 0.6
            pygame.draw.line(s, (255, 236, 160), cc, (cc[0] + math.cos(aa) * 6.5 * k, cc[1] + math.sin(aa) * 6.5 * k), 1)
        pygame.draw.circle(s, (255, 250, 220), cc, W_(1.8))
    else:
        pygame.draw.circle(s, c, P(3, off), W_(2))


# ---------------------------------------------------------------- armas de asta
def _polearm(s, L_, P, W_, t, k):
    head = L_['head']
    hc = L_['hcol']
    shaft = L_.get('shaft', (90, 70, 50))
    band = L_.get('band', (110, 114, 124))
    L0 = 40
    pygame.draw.line(s, shaft, P(-16), P(L0), W_(3))
    pygame.draw.line(s, _sh(shaft, 1.25), P(-16, -1), P(L0, -1), 1)
    pygame.draw.line(s, band, P(L0 - 4, -2.5), P(L0 - 4, 2.5), W_(2))
    pygame.draw.line(s, band, P(-14, -2.2), P(-14, 2.2), W_(2))
    if L_.get('flag'):
        fc = L_['flag']
        pygame.draw.polygon(s, fc, [P(L0 - 10, 1), P(L0 - 2, 1), P(L0 - 5, 10 + 1.5 * math.sin(t * 4)), P(L0 - 10, 8)])
    if L_.get('rope'):
        rc = L_['rope']
        pts = [P(L0 - 6 - u * 5, 3 + 4 * math.sin(u * 1.4 + t * 2)) for u in range(7)]
        pygame.draw.lines(s, rc, False, pts, 1)
    if head == 'hoja':
        pygame.draw.polygon(s, hc, [P(L0, -4), P(L0 + 6, -5), P(L0 + 16, 0), P(L0 + 6, 5), P(L0, 4)])
        pygame.draw.line(s, _sh(hc, 1.25), P(L0 + 1), P(L0 + 15), 1)
        return P(L0 + 16)
    if head == 'horca':
        pygame.draw.line(s, hc, P(L0, -7), P(L0, 7), W_(2))
        for sd in (-7, 0, 7):
            pts = [P(L0 + u * 3, sd * (1 - u * 0.06)) for u in range(5)]
            pygame.draw.lines(s, hc, False, pts, W_(2))
        return P(L0 + 12)
    if head == 'arpon':
        pygame.draw.polygon(s, hc, [P(L0, -3), P(L0 + 16, 0), P(L0, 3)])
        pygame.draw.polygon(s, hc, [P(L0 + 6, -2), P(L0 + 2, -7), P(L0 + 9, -2)])
        pygame.draw.polygon(s, hc, [P(L0 + 6, 2), P(L0 + 2, 7), P(L0 + 9, 2)])
        return P(L0 + 16)
    if head == 'tridente':
        pygame.draw.line(s, hc, P(L0, -7), P(L0, 7), W_(2))
        for sd, ln in ((-7, 11), (0, 15), (7, 11)):
            pygame.draw.line(s, hc, P(L0, sd), P(L0 + ln, sd), W_(2))
            pygame.draw.polygon(s, hc, [P(L0 + ln, sd - 2.5), P(L0 + ln + 4, sd), P(L0 + ln, sd + 2.5)])
        return P(L0 + 19)
    if head == 'alabarda':
        pygame.draw.polygon(s, hc, [P(L0 + 4, -2), P(L0 + 20, 0), P(L0 + 4, 2)])
        pygame.draw.polygon(s, hc, [P(L0 - 4, -2), P(L0 - 6, -14), P(L0 + 6, -16), P(L0 + 8, -2)])
        pygame.draw.lines(s, _sh(hc, 1.3), False, [P(L0 - 6, -14), P(L0 + 6, -16)], 1)
        pygame.draw.polygon(s, _sh(hc, 0.85), [P(L0 - 2, 2), P(L0 + 4, 9), P(L0 + 4, 2)])
        return P(L0 + 20)
    if head == 'piedra':
        pts = [P(L0, -5), P(L0 + 8, -6), P(L0 + 18, 0), P(L0 + 8, 6), P(L0, 5)]
        pygame.draw.polygon(s, hc, pts)
        pygame.draw.polygon(s, _sh(hc, 0.7), pts, 1)
        gc = L_.get('glow', (120, 220, 160))
        g = 0.55 + 0.45 * math.sin(t * 2.2)
        pygame.draw.lines(s, _sh(gc, g + 0.3), False, [P(L0 + 3, 0), P(L0 + 8, -2), P(L0 + 12, 1), P(L0 + 16, 0)], 1)
        return P(L0 + 18)
    return P(L0)


# ---------------------------------------------------------------- martillos, mazas y hachas
def _hammer(s, L_, P, W_, t, k):
    head = L_['head']
    hc = L_['hcol']
    shaft = L_.get('shaft', (90, 70, 50))
    band = L_.get('band', (200, 180, 110))
    pygame.draw.line(s, shaft, P(-6), P(26), W_(4))
    pygame.draw.line(s, band, P(-4, -2.5), P(-4, 2.5), W_(2))
    if head == 'bloque':
        pygame.draw.polygon(s, _sh(hc, 0.75), [P(21, -10), P(35, -10), P(35, 10), P(21, 10)])
        pygame.draw.polygon(s, hc, [P(22, -9), P(34, -9), P(34, 0), P(22, 0)])
        pygame.draw.line(s, band, P(28, -10), P(28, 10), W_(2))
        return P(34)
    if head == 'estrella':
        c = P(30)
        pygame.draw.circle(s, hc, c, W_(7))
        for i in range(8):
            aa = i * math.pi / 4
            pygame.draw.polygon(s, _sh(hc, 1.15), [P(30 + 6 * math.cos(aa - 0.25), 6 * math.sin(aa - 0.25)),
                                                    P(30 + 11 * math.cos(aa), 11 * math.sin(aa)),
                                                    P(30 + 6 * math.cos(aa + 0.25), 6 * math.sin(aa + 0.25))])
        pygame.draw.circle(s, band, P(24), W_(2.5))
        return P(41)
    if head == 'yunque':
        pygame.draw.polygon(s, hc, [P(22, -8), P(32, -8), P(32, -4), P(38, -2), P(38, 2), P(32, 4), P(32, 8), P(22, 8)])
        pygame.draw.lines(s, _sh(hc, 1.6), False, [P(22, -8), P(32, -8)], 1)
        g = 0.6 + 0.4 * math.sin(t * 3)
        pygame.draw.line(s, (255, int(120 + 60 * g), 40), P(23, 8), P(31, 8), 1)
        return P(38)
    return P(30)


def _axe(s, L_, P, W_, t, k):
    head = L_['head']
    hc = L_['hcol']
    shaft = L_.get('shaft', (100, 72, 46))
    band = L_.get('band', (150, 40, 36))
    pygame.draw.line(s, shaft, P(-6), P(30), W_(3))
    pygame.draw.line(s, band, P(-3, -2.4), P(-3, 2.4), W_(2))
    if head == 'barba':
        pts = [P(20, -2), P(20, -9), P(26, -15), P(33, -16), P(31, -6), P(28, 3), P(25, 6), P(23, 2)]
        pygame.draw.polygon(s, hc, pts)
        pygame.draw.lines(s, _sh(hc, 1.3), False, [P(26, -15), P(33, -16), P(31, -6)], 1)
        return P(32, -12)
    if head == 'lenador':
        pts = [P(21, -2), P(23, -12), P(31, -13), P(30, -2)]
        pygame.draw.polygon(s, hc, pts)
        pygame.draw.line(s, _sh(hc, 1.35), P(23, -12), P(31, -13), 1)
        return P(30, -10)
    if head == 'doble':
        for sg in (-1, 1):
            pts = [P(22, 0), P(21, 9 * sg), P(27, 12 * sg), P(32, 9 * sg), P(31, 0)]
            pygame.draw.polygon(s, hc, pts)
            pygame.draw.lines(s, (230, 245, 255), False, [P(21, 9 * sg), P(27, 12 * sg), P(32, 9 * sg)], 1)
        pygame.draw.circle(s, band, P(26), W_(2.5))
        return P(33)
    return P(30)


def _sickle(s, L_, P, W_, t, k):
    hc = L_['hcol']
    pygame.draw.line(s, L_.get('shaft', (110, 90, 60)), P(-5), P(10), W_(3))
    pygame.draw.line(s, L_.get('band', (90, 140, 70)), P(-2, -2), P(-2, 2), W_(2))
    outer = [P(9 + 14 * math.sin(u / 10 * 2.8), -16 * (1 - math.cos(u / 10 * 2.8)) * 0.85) for u in range(11)]
    inner = [P(10 + 10 * math.sin(u / 10 * 2.8), -2 - 12 * (1 - math.cos(u / 10 * 2.8)) * 0.85) for u in range(11)]
    pygame.draw.polygon(s, hc, outer + inner[::-1])
    pygame.draw.lines(s, _sh(hc, 1.15), False, inner, 1)
    return outer[5]


# ---------------------------------------------------------------- manguales y látigos
def _flail(s, L_, P, W_, t, k):
    hc = L_['hcol']
    pygame.draw.line(s, L_.get('shaft', (70, 56, 46)), P(-5), P(13), W_(3))
    sw_ = 3 * math.sin(t * 3)
    bx, by = 30, 4 + sw_
    for i in range(1, 6):
        u = i / 6
        pygame.draw.circle(s, L_.get('chain', (120, 120, 126)), P(13 + (bx - 13) * u, by * u * u), W_(1.3))
    ball = L_.get('ball', 'pinchos')
    c = P(bx, by)
    if ball == 'ancla':
        pygame.draw.line(s, hc, P(bx - 2, by), P(bx + 12, by), W_(3))
        pygame.draw.circle(s, hc, P(bx - 3, by), W_(3), W_(1))
        pygame.draw.line(s, hc, P(bx + 1, by - 5), P(bx + 1, by + 5), W_(2))
        arc = [P(bx + 12 - 7 * (1 - math.cos(u / 8 * math.pi)), by + 8 * math.sin(u / 8 * math.pi - math.pi / 2)) for u in range(9)]
        pygame.draw.lines(s, hc, False, arc, W_(3))
        for e_ in (arc[0], arc[-1]):
            pygame.draw.circle(s, _sh(hc, 1.2), e_, W_(2))
        return P(bx + 12, by)
    if ball == 'incensario':
        pygame.draw.circle(s, hc, c, W_(7))
        pygame.draw.circle(s, _sh(hc, 0.6), c, W_(7), 1)
        gc = L_.get('glow', (255, 140, 60))
        g = 0.6 + 0.4 * math.sin(t * 6)
        for i in range(4):
            aa = i * math.pi / 2 + 0.4
            pygame.draw.circle(s, _sh(gc, g), (c[0] + math.cos(aa) * 3.5 * k, c[1] + math.sin(aa) * 3.5 * k), W_(1.5))
        pygame.draw.circle(s, _sh(hc, 1.2), P(bx - 7, by), W_(2))
        return c
    pygame.draw.circle(s, hc, c, W_(6))
    for i in range(6):
        aa = i * math.pi / 3
        pygame.draw.line(s, _sh(hc, 1.2), c, (c[0] + math.cos(aa) * 9 * k, c[1] + math.sin(aa) * 9 * k), W_(2))
    return c


def _whip(s, L_, P, W_, t, k):
    pygame.draw.line(s, L_.get('grip', (80, 40, 36)), P(-5), P(6), W_(3))
    lash = L_.get('lash', (110, 70, 50))
    pts = [P(6 + u * 4.2, 5 * math.sin(u * 0.7 + t * 5) * (u / 10)) for u in range(11)]
    pygame.draw.lines(s, lash, False, pts, W_(2))
    for i in (3, 6, 9):
        pygame.draw.circle(s, L_.get('knots', (140, 140, 150)), pts[i], W_(1.8))
    return pts[-1]


# ---------------------------------------------------------------- puños, arcos, ballestas, chakrams, cuchillos, rodela
def _fists(s, L_, P, W_, t, k):
    c = P(2)
    wr = L_.get('wrap', (200, 190, 170))
    pygame.draw.circle(s, wr, c, W_(5))
    for i in (-2, 0, 2):
        pygame.draw.line(s, _sh(wr, 0.7), P(-1 + i * 0.5, -4.5), P(1 + i * 0.5, 4.5), 1)
    for sd in (-3, 0, 3):
        pygame.draw.circle(s, L_.get('studs', (120, 124, 134)), P(5, sd), W_(1.5))
    return P(6)


def _bow(s, L_, P, W_, t, k):
    m = L_.get('L', 1.0)
    wood = L_.get('wood', (120, 84, 48))
    R = 18 * m
    pts = [P(4 + 7 * math.cos(u / 10 * math.pi - math.pi / 2) * m, R * math.sin(u / 10 * math.pi - math.pi / 2)) for u in range(11)]
    pygame.draw.lines(s, wood, False, pts, W_(3))
    pygame.draw.line(s, L_.get('string', (230, 225, 210)), pts[0], pts[-1], 1)
    for e_ in (pts[0], pts[-1]):
        pygame.draw.circle(s, L_.get('tips', (220, 210, 190)), e_, W_(1.8))
    return P(11 * m)


def _crossbow(s, L_, P, W_, t, k):
    pygame.draw.line(s, L_.get('stock', (84, 70, 58)), P(-6), P(22), W_(5))
    bc = L_.get('bow', (120, 124, 134))
    arc = [P(16 + 3 * math.cos(u / 6 * math.pi - math.pi / 2), 14 * math.sin(u / 6 * math.pi - math.pi / 2)) for u in range(7)]
    pygame.draw.lines(s, bc, False, arc, W_(3))
    st_ = L_.get('string', (220, 215, 200))
    pygame.draw.line(s, st_, arc[0], P(6), 1)
    pygame.draw.line(s, st_, arc[-1], P(6), 1)
    pygame.draw.line(s, (200, 200, 205), P(8), P(24), 1)
    return P(24)


def _chakram(s, L_, P, W_, t, k):
    c = P(10)
    rc = L_.get('ring', (170, 176, 160))
    pygame.draw.circle(s, rc, c, W_(8), W_(3))
    for i in range(6):
        aa = i * math.pi / 3 + t * 2
        pygame.draw.circle(s, _sh(rc, 1.2), (c[0] + math.cos(aa) * 8 * k, c[1] + math.sin(aa) * 8 * k), W_(1.4))
    g = 0.5 + 0.5 * math.sin(t * 2)
    pygame.draw.circle(s, _sh(L_.get('inner', (120, 220, 160)), 0.6 + 0.4 * g), c, W_(3), 1)
    return c


def _knives(s, L_, P, W_, t, k):
    bc = L_.get('blade', (190, 190, 196))
    for sd, dd in ((-5, -0.25), (0, 0.0), (5, 0.25)):
        pygame.draw.line(s, L_.get('wrap', (200, 120, 60)), P(-2, sd), P(3, sd + dd * 6), W_(2))
        pygame.draw.polygon(s, bc, [P(3, sd + dd * 6 - 1.6), P(15, sd + dd * 20), P(3, sd + dd * 6 + 1.6)])
    return P(15)


def _shield(s, L_, P, W_, t, k):
    bl = L_.get('blade', (196, 200, 210))
    pygame.draw.line(s, (70, 56, 46), P(-5), P(3), W_(3))
    pygame.draw.line(s, (120, 124, 134), P(3, -5), P(3, 5), W_(2))
    pygame.draw.polygon(s, bl, [P(4, -2.5), P(24, -1.5), P(28, 0), P(24, 1.5), P(4, 2.5)])
    c = P(-2, 10)
    sc = L_.get('shield', (110, 120, 130))
    pygame.draw.circle(s, sc, c, W_(9))
    pygame.draw.circle(s, _sh(sc, 1.4), c, W_(9), W_(1.5))
    em = L_.get('emblem', (150, 200, 230))
    pygame.draw.circle(s, em, c, W_(3))
    for i in range(4):
        aa = i * math.pi / 2 + math.pi / 4
        pygame.draw.circle(s, _sh(sc, 1.5), (c[0] + math.cos(aa) * 6 * k, c[1] + math.sin(aa) * 6 * k), W_(1.2))
    return P(28)


_FAM = {'espada': _blade, 'daga': _blade, 'lanza': _polearm, 'martillo': _hammer, 'hacha': _axe, 'hoz': _sickle, 'mangual': _flail,
        'latigo': _whip, 'punos': _fists, 'arco': _bow, 'ballesta': _crossbow, 'chakram': _chakram, 'cuchillos': _knives, 'rodela': _shield}
