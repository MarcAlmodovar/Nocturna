# -*- coding: utf-8 -*-
"""Piezas grandes de las ciudades (vista 3/4), dibujadas por client_casas.py en las marcas del plano:
el faro del espigón (j), los barcos amarrados (v) y el barco a medio hacer del astillero (d)."""
import math
import random
import pygame


def _sh(c, k):
    return (max(0, min(255, int(c[0] * k))), max(0, min(255, int(c[1] * k))), max(0, min(255, int(c[2] * k))))


def _light(u):
    """Luz de la luna por la izquierda sobre un cilindro (u de -1 a 1 de izquierda a derecha)."""
    return 1.08 - 0.42 * ((u + 0.45) / 1.45) ** 2 if u > -0.45 else 1.08 - 0.15 * (-0.45 - u)


def _front(cx, u, cy, rx, ry):
    return cx + u * rx, cy + ry * math.sqrt(max(0.0, 1 - u * u))


# ---------------------------------------------------------------------------------------------------- el faro
def faro_surface(seed):
    """Torre alta y blanca con dos bandas rojas, balconada de hierro, linterna de cristal y cúpula de cobre.
    Devuelve (surf, ax, ay, linterna): (ax, ay) es el centro de la base por delante."""
    r = random.Random(seed)
    W_, H_ = 200, 470
    s = pygame.Surface((W_, H_), pygame.SRCALPHA)
    ax, ay = W_ // 2, H_ - 6
    cx = ax
    rb, ryb = 62, 36
    rt, ryt = 38, 22
    cyb = ay - ryb
    TH = 300
    cyt = cyb - TH
    sh = pygame.Surface((W_, 100), pygame.SRCALPHA)
    pygame.draw.ellipse(sh, (0, 0, 0, 80), (cx - rb + 14, 6, rb * 2 + 20, ryb * 2 + 8))
    s.blit(sh, (0, cyb - ryb - 4))
    N = 32
    us = [-1 + 2 * i / N for i in range(N + 1)]
    white, red = (214, 210, 200), (150, 52, 44)
    bands = ((0.18, 0.32), (0.55, 0.69))
    # el cuerpo, por franjas horizontales (para las bandas rojas)
    steps = 40
    for k in range(steps):
        k0, k1 = k / steps, (k + 1) / steps
        km = (k0 + k1) / 2
        base = red if any(a <= km < b for a, b in bands) else white
        for i in range(N):
            u0, u1 = us[i], us[i + 1]
            c = _sh(base, _light((u0 + u1) / 2))
            p = [_front(cx, u0, cyt + (cyb - cyt) * k0, rt + (rb - rt) * k0, ryt + (ryb - ryt) * k0),
                 _front(cx, u1, cyt + (cyb - cyt) * k0, rt + (rb - rt) * k0, ryt + (ryb - ryt) * k0),
                 _front(cx, u1, cyt + (cyb - cyt) * k1, rt + (rb - rt) * k1, ryt + (ryb - ryt) * k1),
                 _front(cx, u0, cyt + (cyb - cyt) * k1, rt + (rb - rt) * k1, ryt + (ryb - ryt) * k1)]
            pygame.draw.polygon(s, c, p)
    # salitre: manchas verdosas abajo, del lado del mar
    for _ in range(18):
        u = r.uniform(-0.9, 0.9)
        k = r.uniform(0.75, 1.0)
        x, y = _front(cx, u, cyt + (cyb - cyt) * k, rt + (rb - rt) * k, ryt + (ryb - ryt) * k)
        pygame.draw.circle(s, (96, 116, 92, 120), (int(x), int(y - r.uniform(0, 30))), r.randint(2, 5))
    # contorno
    pygame.draw.line(s, (40, 36, 34), _front(cx, -1, cyt, rt, ryt), _front(cx, -1, cyb, rb, ryb), 2)
    pygame.draw.line(s, (40, 36, 34), _front(cx, 1, cyt, rt, ryt), _front(cx, 1, cyb, rb, ryb), 2)
    pygame.draw.lines(s, (40, 36, 34), False, [_front(cx, u, cyb, rb, ryb) for u in us], 2)
    # zócalo de piedra oscura
    for i in range(N):
        u0, u1 = us[i], us[i + 1]
        a, b = _front(cx, u0, cyb, rb, ryb), _front(cx, u1, cyb, rb, ryb)
        c = _sh((104, 100, 94), _light((u0 + u1) / 2))
        pygame.draw.polygon(s, c, [(a[0], a[1] - 16), (b[0], b[1] - 16), b, a])
    # puerta y ventanucos
    pygame.draw.rect(s, (60, 44, 30), (cx - 10, ay - 40, 20, 36))
    pygame.draw.ellipse(s, (60, 44, 30), (cx - 10, ay - 50, 20, 20))
    pygame.draw.rect(s, (110, 106, 100), (cx - 14, ay - 6, 28, 5))
    for k, u in ((0.42, -0.2), (0.78, 0.25), (0.12, 0.1)):
        x, y = _front(cx, u, cyt + (cyb - cyt) * k, rt + (rb - rt) * k, ryt + (ryb - ryt) * k)
        pygame.draw.rect(s, (24, 22, 26), (x - 4, y - 26, 8, 12))
        pygame.draw.ellipse(s, (24, 22, 26), (x - 4, y - 30, 8, 8))
    # balconada: plataforma y barandilla de hierro
    gy = cyt
    pygame.draw.ellipse(s, (60, 58, 62), (cx - rt - 12, gy - ryt + 2, (rt + 12) * 2, ryt * 2 + 6))
    pygame.draw.ellipse(s, (96, 94, 98), (cx - rt - 12, gy - ryt - 2, (rt + 12) * 2, ryt * 2 + 4))
    # linterna: cristales con montantes y cúpula de cobre
    lr, lry = 22, 13
    lb = gy - 6
    lt = lb - 46
    pygame.draw.ellipse(s, (60, 60, 66), (cx - lr, lb - lry, lr * 2, lry * 2))
    pygame.draw.rect(s, (230, 214, 150), (cx - lr, lt, lr * 2, lb - lt))
    pygame.draw.rect(s, (255, 244, 200), (cx - lr + 8, lt + 4, lr - 4, lb - lt - 8))
    for u in (-0.95, -0.5, 0.0, 0.5, 0.95):
        x = cx + u * lr
        pygame.draw.line(s, (50, 48, 52), (x, lt), (x, lb + lry * math.sqrt(1 - u * u) - 2), 2)
    pygame.draw.ellipse(s, (64, 120, 104), (cx - lr - 4, lt - 8, (lr + 4) * 2, 16))
    pygame.draw.polygon(s, (72, 132, 114), [(cx - lr - 2, lt), (cx, lt - 30), (cx + lr + 2, lt)])
    pygame.draw.polygon(s, (52, 100, 86), [(cx + 2, lt - 30), (cx + lr + 2, lt), (cx + 6, lt + 2)])
    pygame.draw.line(s, (40, 40, 44), (cx, lt - 30), (cx, lt - 44), 2)
    pygame.draw.circle(s, (180, 150, 80), (cx, lt - 45), 3)
    # barandilla por delante
    for u in [i / 8 for i in range(-8, 9)]:
        x, y = _front(cx, u, gy + 2, rt + 12, ryt + 3)
        pygame.draw.line(s, (40, 40, 44), (x, y), (x, y - 14), 2)
    pygame.draw.lines(s, (40, 40, 44), False, [_front(cx, u, gy - 12, rt + 12, ryt + 3) for u in us], 2)
    return s, ax, ay, (cx, (lt + lb) // 2)


# ---------------------------------------------------------------------------------------------------- barcos
SHIPS = [
    # nombre pintado en la popa, color del casco, bandera, velas, palos
    dict(name='La Balanza', hull=(92, 62, 40), trim=(170, 140, 60), flag=((26, 24, 28), (200, 168, 70)), sail=(220, 210, 184), masts=2),
    dict(name='Moza de Brea', hull=(64, 50, 40), trim=(140, 50, 40), flag=((140, 40, 34), (230, 220, 200)), sail=(196, 180, 150), masts=1),
    dict(name='El Cuarto Diezmo', hull=(78, 70, 64), trim=(70, 110, 130), flag=((26, 24, 28), (200, 168, 70)), sail=(214, 206, 190), masts=2),
    dict(name='Golondrina', hull=(110, 78, 50), trim=(210, 200, 170), flag=((60, 90, 140), (230, 220, 200)), sail=(226, 218, 196), masts=1),
]


def ship_surface(i):
    """Barco amarrado visto en 3/4, con la proa al oeste (hacia el mar). Devuelve (surf, ax, ay, flag): (ax, ay) es la
    línea de flotación en el centro; flag, el tope del palo mayor (la bandera se dibuja aparte porque ondea)."""
    sp = SHIPS[i % len(SHIPS)]
    r = random.Random(77 + i)
    L = 300 if sp['masts'] == 2 else 230
    W_, H_ = L + 60, 330
    s = pygame.Surface((W_, H_), pygame.SRCALPHA)
    ax, ay = W_ // 2, H_ - 40
    x0, x1 = ax - L // 2, ax + L // 2
    hull, trim = sp['hull'], sp['trim']
    # sombra y reflejo en el agua
    sh = pygame.Surface((W_, 60), pygame.SRCALPHA)
    pygame.draw.ellipse(sh, (0, 0, 0, 70), (x0 + 10, 8, L, 40))
    s.blit(sh, (0, ay - 22))
    # la cubierta (vista desde arriba, un huso alargado) y el costado de babor (el que mira al sur)
    deck_y = ay - 56
    dh = 46
    bow = x0 - 18
    deck = [(bow, deck_y + dh * 0.45)]
    for k in range(0, 11):
        t = k / 10
        x = x0 + 30 + (x1 - x0 - 30) * t
        deck.append((x, deck_y + 2 - 6 * math.sin(t * math.pi) * 0.4))
    deck.append((x1 + 4, deck_y + 4))
    deck.append((x1 + 4, deck_y + dh))
    for k in range(10, -1, -1):
        t = k / 10
        x = x0 + 30 + (x1 - x0 - 30) * t
        deck.append((x, deck_y + dh + 2))
    # costado: de la borda a la flotación, curvado en la proa
    side = [(bow, deck_y + dh * 0.45), (x0 + 30, deck_y + dh + 2), (x1 + 4, deck_y + dh), (x1 + 2, ay - 6), (x0 + 50, ay),
            (x0 + 6, ay - 14)]
    pygame.draw.polygon(s, _sh(hull, 0.72), side)
    for k in range(1, 6):                     # tracas
        y = deck_y + dh + (ay - deck_y - dh) * k / 6
        pygame.draw.line(s, _sh(hull, 0.55), (x0 + 6 + 30 * (1 - k / 6), y - 2), (x1 + 2, y), 1)
    pygame.draw.line(s, _sh(trim, 1.0), (bow + 6, deck_y + dh * 0.5), (x1 + 4, deck_y + dh + 4), 3)     # cinta de color
    for x in range(x0 + 70, x1 - 30, 38):     # portillas
        pygame.draw.rect(s, (30, 24, 20), (x, deck_y + dh + 10, 8, 7))
    pygame.draw.polygon(s, _sh(hull, 1.12), deck)
    for k in range(1, 5):                     # tablazón de la cubierta
        y = deck_y + 4 + (dh - 4) * k / 5
        pygame.draw.line(s, _sh(hull, 0.92), (x0 + 30, y), (x1, y), 1)
    pygame.draw.lines(s, _sh(hull, 0.5), True, deck, 2)
    # castillo de popa con su ventana y el nombre en la tabla
    px0 = x1 - 60
    pygame.draw.rect(s, _sh(hull, 0.95), (px0, deck_y - 18, 62, dh + 18))
    pygame.draw.rect(s, _sh(hull, 1.2), (px0, deck_y - 22, 62, 10))
    pygame.draw.rect(s, (230, 200, 130), (px0 + 22, deck_y + dh - 12, 14, 9))
    pygame.draw.rect(s, _sh(trim, 1.0), (px0 + 2, deck_y - 22, 58, 3))
    # bauprés
    pygame.draw.line(s, (70, 50, 34), (bow + 4, deck_y + dh * 0.45), (bow - 46, deck_y + dh * 0.45 - 26), 4)
    # palos con las velas recogidas en las vergas, y la jarcia
    mast_x = [x0 + L * 0.42] if sp['masts'] == 1 else [x0 + L * 0.3, x0 + L * 0.6]
    tops = []
    for j, mx in enumerate(mast_x):
        mh = 210 if j == len(mast_x) - 1 or sp['masts'] == 1 else 180
        my = deck_y + dh * 0.5
        top = my - mh
        tops.append((mx, top))
        pygame.draw.line(s, (68, 48, 32), (mx, my), (mx, top), 5)
        pygame.draw.line(s, (104, 78, 52), (mx - 1, my), (mx - 1, top), 1)
        for yy, hw in ((my - mh * 0.45, 56), (my - mh * 0.78, 40)):
            pygame.draw.line(s, (68, 48, 32), (mx - hw, yy), (mx + hw, yy), 4)
            pygame.draw.ellipse(s, _sh(sp['sail'], 0.95), (mx - hw + 2, yy - 3, hw * 2 - 4, 11))
            for k in range(5):
                xx = mx - hw + 8 + k * (hw * 2 - 16) / 4
                pygame.draw.line(s, _sh(sp['sail'], 0.7), (xx, yy - 2), (xx, yy + 7), 1)
        pygame.draw.rect(s, (80, 58, 40), (mx - 9, my - mh * 0.62, 18, 5))     # cofa
        for sd in (-1, 1):                    # obenques
            pygame.draw.line(s, (40, 34, 30), (mx, top + 10), (mx + sd * 34, deck_y + dh), 1)
            pygame.draw.line(s, (40, 34, 30), (mx, top + 10), (mx + sd * 30, deck_y + 4), 1)
    pygame.draw.line(s, (40, 34, 30), (bow - 44, deck_y + dh * 0.45 - 26), tops[0], 1)
    if len(tops) > 1:
        pygame.draw.line(s, (40, 34, 30), tops[0], tops[1], 1)
    pygame.draw.line(s, (40, 34, 30), tops[-1], (x1 - 10, deck_y - 20), 1)
    # cabos de amarre hacia el pantalán (al norte)
    for x in (x0 + 40, x1 - 40):
        pygame.draw.line(s, (120, 100, 70), (x, deck_y + 2), (x - 6, deck_y - 30), 2)
    return s, ax, ay, tops[-1], sp


def ribs_surface(seed):
    """El barco a medio hacer en la grada del astillero: quilla, cuadernas al aire, unas tracas clavadas y andamios.
    Devuelve (surf, ax, ay)."""
    r = random.Random(seed)
    L = 300
    W_, H_ = L + 80, 230
    s = pygame.Surface((W_, H_), pygame.SRCALPHA)
    ax, ay = W_ // 2, H_ - 10
    x0, x1 = ax - L // 2, ax + L // 2
    wood, dark = (150, 112, 70), (96, 70, 44)
    sh = pygame.Surface((W_, 50), pygame.SRCALPHA)
    pygame.draw.ellipse(sh, (0, 0, 0, 70), (x0, 6, L + 20, 34))
    s.blit(sh, (0, ay - 34))
    # picaderos y quilla
    for x in range(x0 + 10, x1, 40):
        pygame.draw.rect(s, (90, 86, 80), (x, ay - 20, 22, 14))
    kl = ay - 22
    pygame.draw.line(s, dark, (x0 - 10, kl - 30), (x0 + 20, kl), 7)
    pygame.draw.line(s, dark, (x0 + 20, kl), (x1, kl), 8)
    pygame.draw.line(s, dark, (x1, kl), (x1 + 8, kl - 70), 7)
    # cuadernas: costillas curvas que suben desde la quilla (las de delante y las de atrás, más bajas)
    for k in range(13):
        t = k / 12
        x = x0 + 26 + (x1 - x0 - 34) * t
        hgt = 96 * math.sin(0.25 + t * 2.6) ** 0.6 if t < 0.95 else 70
        wdt = 46 * math.sin(0.3 + t * 2.4) ** 0.5
        pts_b = [(x - math.sin(a) * wdt * 0.25, kl - hgt * (1 - math.cos(a))) for a in [i / 10 * math.pi / 2 for i in range(11)]]
        pygame.draw.lines(s, _sh(wood, 0.8), False, [(p[0] + 4, p[1] - 6) for p in pts_b], 4)    # la de atrás
        pygame.draw.lines(s, wood, False, pts_b, 5)
        pygame.draw.lines(s, _sh(wood, 1.2), False, [(p[0] - 1, p[1]) for p in pts_b], 1)
    # unas tracas ya clavadas abajo
    for k in range(3):
        y = kl - 8 - k * 11
        pygame.draw.line(s, _sh(wood, 0.95 - k * 0.05), (x0 + 30 + k * 10, y), (x1 - 20 - k * 16, y), 9)
        pygame.draw.line(s, _sh(wood, 0.7), (x0 + 30 + k * 10, y + 4), (x1 - 20 - k * 16, y + 4), 1)
    # andamio y escalera
    for x in (x0 + 60, x0 + 170, x1 - 40):
        pygame.draw.line(s, (110, 86, 56), (x, ay - 6), (x, ay - 130), 3)
    pygame.draw.line(s, (130, 100, 64), (x0 + 50, ay - 110), (x1 - 30, ay - 110), 4)
    for y in range(ay - 100, ay - 6, 14):
        pygame.draw.line(s, (110, 86, 56), (x1 + 20, y), (x1 + 32, y), 2)
    pygame.draw.line(s, (110, 86, 56), (x1 + 20, ay - 6), (x1 + 20, ay - 104), 2)
    pygame.draw.line(s, (110, 86, 56), (x1 + 32, ay - 6), (x1 + 32, ay - 104), 2)
    return s, ax, ay
