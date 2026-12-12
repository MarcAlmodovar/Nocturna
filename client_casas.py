# -*- coding: utf-8 -*-
"""Modo historia: tejados para las casas de los sitios habitados (planos.ROOFS), para que no sean cajas de piedra.

Cada casa (planos.houses) lleva un tejado a dos aguas visto desde arriba en 3/4: la vertiente de atrás, más oscura, la
cumbrera y la vertiente de delante con su alero. Paja en las aldeas (con musgo, a veces remendada), pizarra en el
cuartel. Algunas tienen chimenea con humo, y en la fachada de delante salen ventanas con luz. El tejado entra en el
mismo orden de dibujo que las criaturas (tapa lo que hay detrás) y se vuelve casi transparente si entras.
"""
import math
import random
import pygame
import mundo
import planos
from data import TILE, T_WALL
from gfx34 import WALL_H

PAJA = [(178, 140, 74), (168, 128, 66), (186, 150, 86), (160, 124, 70)]
PIZARRA = [(80, 86, 102), (74, 78, 96), (88, 92, 108)]
JUNCO = [(124, 116, 72), (112, 106, 66), (132, 122, 80)]        # techos de junco de la ciénaga
TEJA = [(170, 82, 52), (160, 76, 50), (180, 96, 62), (152, 84, 58)]   # tejas de barro del Puerto
ADOBE = [(206, 180, 136), (198, 170, 128), (214, 190, 146), (190, 160, 120)]   # azoteas de Arena Eterna


def _shade(c, k):
    return (max(0, min(255, int(c[0] * k))), max(0, min(255, int(c[1] * k))), max(0, min(255, int(c[2] * k))))


def flat_roof(w, h, seed):
    """Azotea del desierto: terrado plano con pretil, y lo que la gente sube arriba (tinajas, alfombras tendidas, la
    trampilla de la escalera, una parra seca, ropa al sol)."""
    r = random.Random(seed)
    RW, RH = w + 8, h + 6
    s = pygame.Surface((RW, RH), pygame.SRCALPHA)
    base = r.choice(ADOBE)
    pygame.draw.rect(s, _shade(base, 0.82), (0, 0, RW, RH))                       # el pretil
    pygame.draw.rect(s, _shade(base, 1.08), (0, 0, RW, 3))
    pygame.draw.rect(s, _shade(base, 0.62), (0, RH - 4, RW, 4))
    pygame.draw.rect(s, base, (6, 6, RW - 12, RH - 14))                            # el terrado
    pygame.draw.rect(s, _shade(base, 0.7), (6, 6, RW - 12, 3))                     # sombra del pretil
    pygame.draw.rect(s, _shade(base, 0.85), (6, 6, 3, RH - 14))
    for _ in range(int(RW * RH / 260)):                                            # grietas y remiendos de cal
        x, y = r.uniform(10, RW - 14), r.uniform(10, RH - 14)
        if r.random() < 0.5:
            pygame.draw.line(s, _shade(base, 0.8), (x, y), (x + r.uniform(-6, 6), y + r.uniform(2, 7)), 1)
        else:
            pygame.draw.rect(s, _shade(base, 1.1), (x, y, r.randint(4, 10), r.randint(3, 6)))
    if r.random() < 0.7:                                                           # trampilla de la escalera
        x, y = r.uniform(10, RW - 28), r.uniform(10, RH - 26)
        pygame.draw.rect(s, (60, 48, 36), (x, y, 14, 12))
        pygame.draw.rect(s, (110, 84, 56), (x, y, 14, 12), 2)
    if r.random() < 0.55 and RW > 120:                                             # alfombra tendida
        x, y = r.uniform(14, RW - 60), r.uniform(12, RH - 34)
        c1, c2 = r.choice((((150, 40, 40), (220, 180, 90)), ((40, 70, 120), (210, 190, 150)), ((120, 60, 30), (60, 100, 80))))
        pygame.draw.rect(s, c1, (x, y, 40, 22))
        pygame.draw.rect(s, c2, (x + 4, y + 4, 32, 14), 2)
        pygame.draw.rect(s, c2, (x + 16, y + 8, 8, 6))
    for _ in range(r.randint(0, 3)):                                               # tinajas
        x, y = r.uniform(12, RW - 16), r.uniform(12, RH - 20)
        c = (176, 104, 64)
        pygame.draw.circle(s, _shade(c, 0.7), (int(x) + 1, int(y) + 2), 6)
        pygame.draw.circle(s, c, (int(x), int(y)), 6)
        pygame.draw.circle(s, _shade(c, 0.5), (int(x), int(y)), 3)
    if r.random() < 0.35:                                                          # ropa tendida
        y = r.uniform(14, RH - 20)
        pygame.draw.line(s, (90, 80, 70), (10, y), (RW - 10, y + 3), 1)
        for x in range(16, RW - 16, r.randint(14, 22)):
            pygame.draw.rect(s, r.choice(((220, 210, 190), (170, 60, 50), (70, 100, 150), (200, 170, 90))),
                             (x, y + (x - 10) / (RW - 20) * 3, 8, r.randint(8, 12)))
    pygame.draw.rect(s, (40, 32, 26), (0, 0, RW, RH), 1)
    return s, RH // 2, None


def roof_surface(w, h, style, seed):
    """Tejado para una casa de w × h píxeles (muros incluidos). Devuelve (surf, alto_cumbrera, chimenea_x o None)."""
    if style == 'azotea':
        return flat_roof(w, h, seed)
    r = random.Random(seed)
    RW, RH = w + 16, h + 14
    s = pygame.Surface((RW, RH), pygame.SRCALPHA)
    ridge = int(RH * 0.34)
    if style == 'pizarra':
        base = r.choice(PIZARRA)
    elif style == 'junco':
        base = r.choice(JUNCO)
    elif style == 'teja':
        base = r.choice(TEJA)
    else:
        base = r.choice(PAJA)
    back, front = _shade(base, 0.72), base
    # vertiente de atrás
    pygame.draw.polygon(s, back, [(7, 2), (RW - 7, 2), (RW - 3, ridge), (3, ridge)])
    # vertiente de delante
    pygame.draw.rect(s, front, (0, ridge, RW, RH - ridge - 3))
    if style == 'teja':
        # tejas árabes: canales que bajan por la vertiente, con su sombra, en hileras
        for xx in range(2, RW - 4, 8):
            c = _shade(base, r.uniform(0.9, 1.08))
            pygame.draw.rect(s, c, (xx, ridge + 2, 6, RH - ridge - 8), border_radius=3)
            pygame.draw.line(s, _shade(c, 1.2), (xx + 1, ridge + 3), (xx + 1, RH - 8), 1)
            pygame.draw.line(s, _shade(base, 0.62), (xx + 6, ridge + 3), (xx + 6, RH - 7), 2)
        for yy in range(ridge + 10, RH - 6, 9):
            pygame.draw.line(s, _shade(base, 0.7), (0, yy), (RW, yy), 1)
        for xx in range(4, RW - 4, 8):
            pygame.draw.line(s, _shade(back, 0.85), (xx, 4), (xx, ridge - 2), 2)
        for _ in range(r.randint(0, 4)):     # tejas cambiadas, más claras o más oscuras
            pygame.draw.rect(s, _shade(base, r.choice((0.75, 1.25))), (r.randrange(2, RW - 8, 8), r.randint(ridge + 6, RH - 16), 6, 8),
                             border_radius=2)
    elif style == 'pizarra':
        # hileras de lajas, a tresbolillo
        for row, yy in enumerate(range(ridge + 2, RH - 4, 7)):
            off = 6 if row % 2 else 0
            for xx in range(-off, RW, 12):
                c = _shade(base, r.uniform(0.86, 1.12) * (0.92 + 0.1 * (yy - ridge) / max(1, RH - ridge)))
                pygame.draw.rect(s, c, (xx + 1, yy, 11, 6))
                pygame.draw.line(s, _shade(base, 0.6), (xx, yy + 6), (xx + 12, yy + 6), 1)
        for yy in range(4, ridge - 1, 5):
            pygame.draw.line(s, _shade(back, 0.82), (6, yy), (RW - 6, yy), 1)
    else:
        # paja: capas horizontales y briznas que bajan por la vertiente
        for yy in range(ridge + 6, RH - 4, 8):
            pts = [(x, yy + math.sin(x * 0.3 + yy) * 1.2) for x in range(0, RW + 4, 4)]
            pygame.draw.lines(s, _shade(base, 0.8), False, pts, 2)
        for _ in range(int(RW * (RH - ridge) / 22)):
            x = r.uniform(1, RW - 2)
            y = r.uniform(ridge + 2, RH - 8)
            ln = r.uniform(4, 9)
            pygame.draw.line(s, _shade(base, r.choice((0.78, 0.88, 1.12, 1.2))), (x, y), (x + r.uniform(-1, 1), y + ln), 1)
        for _ in range(int(RW * ridge / 30)):
            x = r.uniform(6, RW - 6)
            y = r.uniform(3, ridge - 3)
            pygame.draw.line(s, _shade(back, r.choice((0.8, 1.15))), (x, y), (x, y - 3), 1)
        # flecos del alero
        for x in range(0, RW, 3):
            pygame.draw.line(s, _shade(base, r.choice((0.7, 0.85, 1.0))), (x, RH - 6), (x + r.uniform(-1, 1), RH - 2 - r.uniform(0, 3)), 2)
        # musgo y remiendos (las casas viejas)
        for _ in range(r.randint(0, 3)):
            mx, my = r.uniform(10, RW - 20), r.uniform(ridge + 6, RH - 14)
            m = pygame.Surface((22, 12), pygame.SRCALPHA)
            pygame.draw.ellipse(m, (82, 110, 56, 110), (0, 0, 22, 12))
            s.blit(m, (mx, my))
        if r.random() < 0.4:
            px_, py_ = r.uniform(12, RW - 30), r.uniform(ridge + 6, RH - 20)
            pygame.draw.rect(s, _shade(base, 1.22), (px_, py_, r.randint(12, 20), r.randint(8, 12)))
    # cumbrera
    pygame.draw.rect(s, _shade(base, 0.55), (2, ridge - 2, RW - 4, 5))
    pygame.draw.line(s, _shade(base, 1.25), (3, ridge - 2), (RW - 4, ridge - 2), 1)
    if style not in ('pizarra', 'teja'):
        for x in range(10, RW - 8, 18):          # atados de la paja en la cumbrera
            pygame.draw.line(s, _shade(base, 0.4), (x, ridge - 3), (x, ridge + 3), 2)
    # alero: sombra y borde
    pygame.draw.line(s, _shade(base, 0.45), (0, RH - 3), (RW, RH - 3), 2)
    pygame.draw.lines(s, (30, 24, 20), True, [(7, 1), (RW - 7, 1), (RW - 2, ridge), (RW - 1, RH - 2), (0, RH - 2), (1, ridge)], 1)
    # chimenea de piedra en la vertiente de atrás
    chim = None
    if r.random() < 0.6 and RW > 80:
        cx = int(RW * r.choice((0.22, 0.7, 0.78)))
        chim = cx
        pygame.draw.rect(s, (96, 90, 86), (cx - 7, ridge - 20, 14, 18))
        pygame.draw.rect(s, (120, 114, 108), (cx - 8, ridge - 23, 16, 5))
        pygame.draw.rect(s, (30, 26, 26), (cx - 5, ridge - 22, 10, 3))
        for yy in range(ridge - 16, ridge - 2, 5):
            pygame.draw.line(s, (76, 70, 68), (cx - 7, yy), (cx + 6, yy), 1)
    return s, ridge, chim


def mill_surface(broken, seed):
    """Torre de molino redonda y encalada, vista en 3/4, con el capirote de paja. Devuelve (surf, ax, ay, eje, ventanuco):
    (ax, ay) es el centro de la base por delante; eje, dónde van las aspas; ventanuco, el de arriba."""
    r = random.Random(seed)
    W_, H_ = 240, 380
    s = pygame.Surface((W_, H_), pygame.SRCALPHA)
    ax, ay = W_ // 2, H_ - 6
    cx = ax
    rb, ryb = 80, 46            # base
    rt, ryt = 58, 33            # coronación
    cyb = ay - ryb
    TH = 190                    # alto de la torre
    cyt = cyb - TH
    # sombra en el suelo
    sh = pygame.Surface((W_, 120), pygame.SRCALPHA)
    pygame.draw.ellipse(sh, (0, 0, 0, 80), (cx - rb + 18, 10, rb * 2 + 26, ryb * 2 + 10))
    s.blit(sh, (0, cyb - ryb - 6))
    wash = (204, 196, 178) if not broken else (186, 178, 160)
    stone = (128, 120, 110)

    def light(u):
        # luz de la luna por la izquierda: más clara a la izquierda, oscura por la derecha
        return 1.08 - 0.42 * ((u + 0.45) / 1.45) ** 2 if u > -0.45 else 1.08 - 0.15 * (-0.45 - u)

    def front(u, cy, rx, ry):
        return cx + u * rx, cy + ry * math.sqrt(max(0.0, 1 - u * u))

    N = 40
    us = [-1 + 2 * i / N for i in range(N + 1)]
    # cuerpo: tiras verticales con la luz del cilindro
    for i in range(N):
        u0, u1 = us[i], us[i + 1]
        um = (u0 + u1) / 2
        c = _shade(wash, light(um))
        pts = [front(u0, cyt, rt, ryt), front(u1, cyt, rt, ryt), front(u1, cyb, rb, ryb), front(u0, cyb, rb, ryb)]
        pygame.draw.polygon(s, c, pts)
    # desconchones: la piedra asoma bajo la cal
    for _ in range(14 if broken else 5):
        u = r.uniform(-0.85, 0.85)
        k = r.uniform(0.1, 0.9)
        x, y = front(u, cyt + (cyb - cyt) * k, rt + (rb - rt) * k, ryt + (ryb - ryt) * k)
        w, h = r.randint(8, 22), r.randint(6, 14)
        c = _shade(stone, light(u))
        pygame.draw.ellipse(s, c, (x - w / 2, y - h, w, h))
        for j in range(2):
            pygame.draw.line(s, _shade(c, 0.7), (x - w / 2 + 2, y - h + 4 + j * 5), (x + w / 2 - 2, y - h + 4 + j * 5), 1)
    # hiladas de piedra que se marcan bajo la cal
    for k in [i / 9 for i in range(1, 9)]:
        cy, rx, ry = cyt + (cyb - cyt) * k, rt + (rb - rt) * k, ryt + (ryb - ryt) * k
        pts = [front(u, cy, rx, ry) for u in us]
        for i in range(N):
            pygame.draw.line(s, _shade(wash, light(us[i]) * 0.84), pts[i], pts[i + 1], 1)
    # manchas de humedad que bajan del capirote
    for _ in range(9 if broken else 3):
        u = r.uniform(-0.8, 0.8)
        x, y = front(u, cyt, rt, ryt)
        ln = r.randint(20, 70)
        m = pygame.Surface((10, ln), pygame.SRCALPHA)
        for yy in range(ln):
            pygame.draw.line(m, (60, 66, 50, int(70 * (1 - yy / ln))), (5 - 3 + yy % 2, yy), (5 + 3, yy))
        s.blit(m, (x - 5, y - 2))
    # hiedra por el lado izquierdo, desde el suelo
    if broken:
        for _ in range(70):
            u = r.uniform(-1.0, -0.45)
            k = r.uniform(0.35, 1.0) ** 0.7
            x, y = front(u, cyt + (cyb - cyt) * k, rt + (rb - rt) * k, ryt + (ryb - ryt) * k)
            c = r.choice(((52, 84, 44), (66, 100, 52), (44, 70, 38), (78, 112, 58)))
            pygame.draw.circle(s, c, (int(x + r.uniform(-3, 3)), int(y - r.uniform(0, 12))), r.randint(2, 4))
    # contorno
    lp = [front(-1, cyt, rt, ryt), front(-1, cyb, rb, ryb)]
    rp = [front(1, cyt, rt, ryt), front(1, cyb, rb, ryb)]
    pygame.draw.line(s, (40, 36, 34), lp[0], lp[1], 2)
    pygame.draw.line(s, (40, 36, 34), rp[0], rp[1], 2)
    pygame.draw.lines(s, (40, 36, 34), False, [front(u, cyb, rb, ryb) for u in us], 2)
    # zócalo de piedra
    for u in [i / 12 for i in range(-12, 12)]:
        x0_, y0_ = front(u, cyb, rb, ryb)
        x1_, y1_ = front(u + 1 / 12, cyb, rb, ryb)
        c = _shade(stone, light(u) * r.uniform(0.85, 1.05))
        pygame.draw.polygon(s, c, [(x0_, y0_ - 12), (x1_, y1_ - 12), (x1_, y1_), (x0_, y0_)])
        pygame.draw.line(s, _shade(c, 0.6), (x0_, y0_ - 12), (x0_, y0_), 1)
    # la puerta: arco de piedra, hoja de madera y dos tablones clavados en aspa
    dx, dy = cx, ay - 4
    dw, dh = 30, 46
    pygame.draw.rect(s, (102, 96, 88), (dx - dw / 2 - 5, dy - dh - 2, dw + 10, dh + 2))
    pygame.draw.ellipse(s, (102, 96, 88), (dx - dw / 2 - 5, dy - dh - dw / 2 - 6, dw + 10, dw + 6))
    pygame.draw.rect(s, (78, 54, 34), (dx - dw / 2, dy - dh, dw, dh))
    pygame.draw.ellipse(s, (78, 54, 34), (dx - dw / 2, dy - dh - dw / 2, dw, dw))
    for x in range(int(dx - dw / 2) + 6, int(dx + dw / 2), 7):
        pygame.draw.line(s, (58, 40, 26), (x, dy - dh - 8), (x, dy - 1), 1)
    pygame.draw.circle(s, (40, 36, 34), (int(dx + 9), int(dy - 22)), 2)
    if broken:
        for (a_, b_) in (((dx - dw / 2 - 4, dy - dh + 2), (dx + dw / 2 + 4, dy - 10)), ((dx + dw / 2 + 4, dy - dh + 4), (dx - dw / 2 - 4, dy - 12))):
            pygame.draw.line(s, (132, 100, 64), a_, b_, 6)
            pygame.draw.line(s, (160, 126, 84), a_, b_, 2)
            for p in (a_, b_):
                pygame.draw.circle(s, (50, 46, 44), (int(p[0] + (3 if p[0] < dx else -3)), int(p[1])), 1)
    # escalón
    pygame.draw.rect(s, (118, 112, 104), (dx - dw / 2 - 8, dy - 1, dw + 16, 6))
    # ventanucos: uno a media altura (izquierda) y otro arriba, bajo el capirote
    wins = [(-0.42, 0.55, 9, 14), (0.08, 0.18, 10, 15)]
    win = None
    for (u, k, w, h) in wins:
        x, y = front(u, cyt + (cyb - cyt) * k, rt + (rb - rt) * k, ryt + (ryb - ryt) * k)
        y -= 26
        pygame.draw.rect(s, (96, 90, 84), (x - w / 2 - 3, y - h / 2 - 3, w + 6, h + 5))
        pygame.draw.rect(s, (18, 16, 18), (x - w / 2, y - h / 2, w, h))
        pygame.draw.ellipse(s, (18, 16, 18), (x - w / 2, y - h / 2 - w / 2, w, w))
        pygame.draw.line(s, (90, 64, 40), (x, y - h / 2 - 2), (x, y + h / 2 - 1), 1)
        win = (x, y)
    # el capirote de paja: cono que sobresale un poco de la torre
    cr, cry = rt + 10, ryt + 6
    ccy = cyt + 2
    tip = (cx + 4, ccy - 92)
    for i in range(N):
        u0, u1 = us[i], us[i + 1]
        um = (u0 + u1) / 2
        c = _shade((172, 134, 72) if not broken else (142, 116, 70), light(um) * 0.95)
        pygame.draw.polygon(s, c, [tip, front(u0, ccy, cr, cry), front(u1, ccy, cr, cry)])
    for k in (0.25, 0.45, 0.65, 0.85):        # hileras de paja
        pts = [(tip[0] + (front(u, ccy, cr, cry)[0] - tip[0]) * k, tip[1] + (front(u, ccy, cr, cry)[1] - tip[1]) * k) for u in us]
        for i in range(N):
            pygame.draw.line(s, _shade((120, 92, 52), light(us[i])), pts[i], pts[i + 1], 1)
    for _ in range(160):                        # briznas
        u = r.uniform(-0.95, 0.95)
        k = r.uniform(0.15, 1.0)
        bx_, by_ = front(u, ccy, cr, cry)
        x, y = tip[0] + (bx_ - tip[0]) * k, tip[1] + (by_ - tip[1]) * k
        pygame.draw.line(s, _shade((170, 134, 76), light(u) * r.choice((0.75, 0.9, 1.15))), (x, y), (x + u * 2, y + 4), 1)
    if broken:                                  # un boquete en el capirote
        bx_, by_ = front(0.45, ccy, cr, cry)
        hx, hy = tip[0] + (bx_ - tip[0]) * 0.62, tip[1] + (by_ - tip[1]) * 0.62
        pygame.draw.ellipse(s, (22, 18, 16), (hx - 9, hy - 6, 18, 11))
        for j in range(6):
            q = j / 6 * math.tau
            pygame.draw.line(s, (130, 104, 62), (hx + math.cos(q) * 8, hy + math.sin(q) * 5), (hx + math.cos(q) * 12, hy + math.sin(q) * 8), 1)
    # alero del capirote y remate
    pygame.draw.lines(s, (70, 54, 34), False, [front(u, ccy, cr, cry) for u in us], 3)
    pygame.draw.line(s, (40, 32, 24), tip, front(-1, ccy, cr, cry), 1)
    pygame.draw.line(s, (40, 32, 24), tip, front(1, ccy, cr, cry), 1)
    pygame.draw.line(s, (70, 56, 40), tip, (tip[0], tip[1] - 10), 2)
    pygame.draw.circle(s, (96, 80, 56), (tip[0], tip[1] - 11), 3)
    # el eje de las aspas sale del capirote por delante
    hub = (cx, int(ccy + cry - 18))
    pygame.draw.rect(s, (66, 48, 32), (hub[0] - 7, hub[1] - 4, 14, 26))
    return s, ax, ay, hub, win


class CasasUI:
    def cs_list(self):
        """Casas con tejado de todos los sitios (y las del jugador): [[(L, T, R, B) px, estilo, semilla, ok, lugar]]
        (ok: None hasta comprobarla)."""
        return self.cs_static() + getattr(self, '_cs_dyn', [])

    def cs_static(self):
        cs = getattr(self, '_cs_houses', None)
        if cs is None:
            cs = []
            try:
                P = mundo.plan()
                # los lugares grandes (pueblos) y los sitios diseñados o de relleno
                sites = [dict(k=k, plan=pl, sx=sx, sy=sy) for (sx, sy, w_, h_, pl, k) in P.structs] + list(P.sites)
            except Exception:
                sites = []
            self._cs_big = []       # piezas grandes: [tipo, x, y, lugar, n.º]
            import plantas
            for st in sites:
                stairs = plantas.local_marks(st['plan'])      # (en la Catedral, 'v' es una escalera, no un barco)
                for ch, kind in (('X', 'molino'), ('j', 'faro'), ('v', 'barco'), ('d', 'grada')):
                    if ch in stairs:
                        continue
                    for n, (mx, my) in enumerate(planos.find(st['plan'], ch)):
                        self._cs_big.append([kind, (st['sx'] + mx) * TILE + TILE // 2, (st['sy'] + my) * TILE + TILE // 2, st['k'], n])
                style = planos.ROOFS.get(st.get('plan'))
                if not style:
                    continue
                for (x0, y0, x1, y1) in planos.houses(st['plan']):
                    X0, Y0, X1, Y1 = st['sx'] + x0, st['sy'] + y0, st['sx'] + x1, st['sy'] + y1
                    sty = 'pizarra' if style == 'teja' and x1 - x0 >= 14 else style    # en la ciudad, los edificios grandes, de pizarra
                    cs.append([(X0 * TILE, Y0 * TILE, (X1 + 1) * TILE, (Y1 + 1) * TILE), sty, X0 * 7919 + Y0 * 104729, None,
                               st['k']])
            self._cs_houses = cs
            self._cs_surf = {}
        return cs

    def cs_ok(self, h):
        """La casa sigue en pie en el mapa (los ríos o los caminos pueden haber pisado el plano)."""
        if h[3] is None:
            L, T, R, B = h[0]
            x0, y0, x1, y1 = L // TILE, T // TILE, R // TILE - 1, B // TILE - 1
            per = [(i, y0) for i in range(x0, x1 + 1)] + [(i, y1) for i in range(x0, x1 + 1)] + \
                  [(x0, j) for j in range(y0 + 1, y1)] + [(x1, j) for j in range(y0 + 1, y1)]
            h[3] = sum(1 for p in per if self.gm.tile(*p) == T_WALL) >= 0.6 * len(per)
        return h[3]

    def cs_at(self, x, y):
        """Casa (con tejado) que contiene el punto, o None."""
        for h in self.cs_list():
            L, T, R, B = h[0]
            if L <= x < R and T <= y < B and self.cs_ok(h):
                return h
        return None

    def cs_items(self, ox, oy):
        out = []
        if not self.story:
            return out
        for h in self.cs_list():
            L, T, R, B = h[0]
            if R + 20 < ox or L - 20 > ox + 1280 or B + 20 < oy or T - 60 > oy + 720:
                continue
            if not self.cs_ok(h):
                continue
            out.append((B + 2, 4, (lambda s, ox_, oy_, li, gl, h=h: self.cs_draw(s, h, ox_, oy_, li, gl))))
        for b in self._cs_big:
            if abs(b[1] - ox - 640) > 900 or abs(b[2] - oy - 360) > 800:
                continue
            if b[0] == 'molino':
                out.append((b[2] + 16, 4, (lambda s, ox_, oy_, li, gl, b=b: self.cs_draw_mill(s, (b[1], b[2], b[3]), ox_, oy_, li))))
            elif b[0] == 'faro':
                out.append((b[2] + 16, 4, (lambda s, ox_, oy_, li, gl, b=b: self.cs_draw_faro(s, b, ox_, oy_, li, gl))))
            elif b[0] == 'barco':
                out.append((b[2] + 30, 4, (lambda s, ox_, oy_, li, gl, b=b: self.cs_draw_ship(s, b, ox_, oy_, li))))
            elif b[0] == 'grada':
                out.append((b[2] + 16, 4, (lambda s, ox_, oy_, li, gl, b=b: self.cs_draw_ribs(s, b, ox_, oy_))))
        return out

    def cs_fade(self, key, x0, y0, W_, by, margin=20):
        """Transparencia de una pieza grande: se aclara si el jugador pasa por detrás (por encima de su base)."""
        px_, py_ = self.px, self.py
        behind = x0 + margin < px_ < x0 + W_ - margin and y0 < py_ < by - 30
        a = self.__dict__.setdefault('_cs_alpha', {}).get(key, 255)
        a += ((110 if behind else 255) - a) * 0.18
        self._cs_alpha[key] = a
        return a

    def cs_blit(self, s, surf, pos, a):
        if a < 250:
            surf.set_alpha(int(a))
            s.blit(surf, pos)
            surf.set_alpha(255)
        else:
            s.blit(surf, pos)

    def cs_draw_faro(self, s, b, ox, oy, lights, glows):
        """El faro del espigón: de noche la linterna alumbra y el haz barre el mar."""
        import gfx_ciudad
        got = self.__dict__.setdefault('_cs_big_surf', {}).get('faro')
        if got is None:
            got = self._cs_big_surf['faro'] = gfx_ciudad.faro_surface(b[1])
        surf, ax, ay, lamp = got
        wx, wy = b[1] - ax, b[2] + 16 - ay           # esquina en el mundo
        a = self.cs_fade(('faro', b[1]), wx, wy, surf.get_width(), b[2] + 16)
        self.cs_blit(s, surf, (wx - ox, wy - oy), a)
        lx, ly = wx + lamp[0], wy + lamp[1]
        lights.append((lx, ly, 260, (255, 226, 150)))
        # el haz: una cuña de luz que gira (aplastada por la vista en 3/4)
        ang = self.t * 0.7
        beam = self.__dict__.get('_cs_beam')
        if beam is None:
            beam = self._cs_beam = pygame.Surface((1400, 1400), pygame.SRCALPHA)
        dark = max(0.0, min(1.0, 1 - min(getattr(self, 'amb', (255, 255, 255))) / 255 * 1.1))
        c = 700
        if dark > 0.08:              # de día no se nota
            beam.fill((0, 0, 0, 0))
            for k, (ln, wd, al) in enumerate(((680, 0.09, 14), (520, 0.06, 16), (300, 0.035, 20))):
                p = [(c, c)]
                for t in (-wd, 0, wd):
                    p.append((c + math.cos(ang + t) * ln, c + math.sin(ang + t) * ln * 0.55))
                g = int(al * dark)
                pygame.draw.polygon(beam, (g, int(g * 0.92), int(g * 0.7), 0), p)
            s.blit(beam, (lx - ox - c, ly - oy - c), special_flags=pygame.BLEND_RGB_ADD)
        for d in (130, 260, 400, 560):        # de noche el haz alumbra lo que barre
            lights.append((lx + math.cos(ang) * d, ly + math.sin(ang) * d * 0.55, 60 + d * 0.12, (255, 230, 170)))
        pygame.draw.circle(s, (255, 250, 220), (int(lx - ox), int(ly - oy)), 7)

    def cs_draw_ship(self, s, b, ox, oy, lights):
        """Barco amarrado: se mece un poco y la bandera ondea."""
        import gfx_ciudad
        key = ('barco', b[3], b[4])
        got = self.__dict__.setdefault('_cs_big_surf', {}).get(key)
        if got is None:
            got = self._cs_big_surf[key] = gfx_ciudad.ship_surface(b[4] + (3 if b[3] != 'puerto' else 0))
        surf, ax, ay, top, sp = got
        bob = math.sin(self.t * 1.1 + b[4] * 1.7) * 2.2
        wx, wy = b[1] - ax, b[2] + 30 - ay + bob
        a = self.cs_fade(key, wx, wy, surf.get_width(), b[2] + 30, 60)
        self.cs_blit(s, surf, (wx - ox, wy - oy), a)
        # bandera en el tope del palo mayor
        fx, fy = wx + top[0] - ox, wy + top[1] - oy
        c1, c2 = sp['flag']
        pts = []
        for k in range(7):
            pts.append((fx + 4 + k * 5, fy + 2 + math.sin(self.t * 4 + k * 0.8) * 2))
        poly = pts + [(p[0], p[1] + 14) for p in reversed(pts)]
        pygame.draw.polygon(s, c1, poly)
        pygame.draw.circle(s, c2, (int(pts[3][0]), int(pts[3][1] + 7)), 3)
        pygame.draw.line(s, (50, 40, 30), (fx, fy - 4), (fx, fy + 16), 2)
        # farol de popa (de noche se ve)
        lights.append((b[1] + 120, b[2] - 10, 60, (255, 190, 110)))

    def cs_draw_ribs(self, s, b, ox, oy):
        import gfx_ciudad
        got = self.__dict__.setdefault('_cs_big_surf', {}).get('grada')
        if got is None:
            got = self._cs_big_surf['grada'] = gfx_ciudad.ribs_surface(b[1])
        surf, ax, ay = got
        wx, wy = b[1] - ax, b[2] + 16 - ay
        a = self.cs_fade(('grada', b[1]), wx, wy, surf.get_width(), b[2] + 16)
        self.cs_blit(s, surf, (wx - ox, wy - oy), a)

    def cs_draw_mill(self, s, m, ox, oy, lights):
        """La torre del molino, con el pie en la marca X del plano (centro delante de la base). Las aspas se dibujan aparte
        porque giran; las de Brezal están paradas y rotas desde que el molinero «enfermó», y arriba, de vez en cuando,
        algo se mueve con luz en el ventanuco."""
        broken = m[2] == 'brezal'
        got = self.__dict__.setdefault('_cs_mill_surf', {}).get(broken)
        if got is None:
            got = mill_surface(broken, m[0] * 31 + m[1])
            self._cs_mill_surf[broken] = got
        surf, ax, ay, hub, win = got
        bx, by = m[0] - ox, m[1] + 16 - oy
        x0, y0 = bx - ax, by - ay
        # se aclara si el jugador pasa por detrás
        W_, H_ = surf.get_size()
        px_, py_ = self.px - ox, self.py - oy
        behind = x0 + 20 < px_ < x0 + W_ - 20 and y0 < py_ < by - 40
        a = self.__dict__.setdefault('_cs_alpha', {}).get(('mill', m[0]), 255)
        a += ((110 if behind else 255) - a) * 0.18
        self._cs_alpha[('mill', m[0])] = a
        if a < 250:
            surf.set_alpha(int(a))
            s.blit(surf, (x0, y0))
            surf.set_alpha(255)
        else:
            s.blit(surf, (x0, y0))
        # el ventanuco de arriba: en el de Brezal, a ratos, una luz roja que se mueve
        if broken and self.me.get('mol', 'rumor') in ('rumor', 'llave'):     # cuando la Bestia sale, la luz se va con ella
            ph = (self.t + m[0] * 0.01) % 11.0
            if 6.5 < ph < 8.3:
                k = math.sin((ph - 6.5) / 1.8 * math.pi)
                wx, wy = x0 + win[0], y0 + win[1]
                g_ = pygame.Surface((14, 18), pygame.SRCALPHA)
                pygame.draw.ellipse(g_, (200, 60, 30, int(170 * k)), (2, 4, 10, 10))
                pygame.draw.circle(g_, (255, 150, 90, int(220 * k)), (7 + int(math.sin(self.t * 3) * 2), 8), 2)
                s.blit(g_, (wx - 7, wy - 9))
                lights.append((m[0] - ax + win[0], m[1] + 16 - ay + win[1], int(60 * k) + 10, (220, 70, 40)))
        # las aspas
        cx, cy = x0 + hub[0], y0 + hub[1]
        ang = 0.42 + (0.0 if broken else self.t * 0.6) + (math.sin(self.t * 0.7) * 0.012 if broken else 0)
        sl = pygame.Surface((300, 300), pygame.SRCALPHA)
        c0 = 150
        for i in range(4):
            q = ang + i * math.pi / 2
            ca, sa = math.cos(q), math.sin(q)
            snapped = broken and i == 2
            ln = 128 if not snapped else 62
            pygame.draw.line(sl, (70, 50, 32), (c0, c0), (c0 + ca * ln, c0 + sa * ln), 5)
            pygame.draw.line(sl, (112, 84, 56), (c0, c0), (c0 + ca * ln, c0 + sa * ln), 2)
            if snapped:        # el palo astillado
                ex, ey = c0 + ca * ln, c0 + sa * ln
                pygame.draw.line(sl, (150, 120, 84), (ex, ey), (ex + ca * 6 - sa * 4, ey + sa * 6 + ca * 4), 2)
                pygame.draw.line(sl, (150, 120, 84), (ex, ey), (ex + ca * 7 + sa * 3, ey + sa * 7 - ca * 3), 2)
            nx, ny = -sa, ca
            w = 26
            # el enrejado de la vela y la lona (rasgada en las de Brezal)
            t0, t1 = 0.24, 0.98 if not snapped else 0.9
            p0 = (c0 + ca * ln * t0, c0 + sa * ln * t0)
            p1 = (c0 + ca * ln * t1, c0 + sa * ln * t1)
            q0 = (p0[0] + nx * w, p0[1] + ny * w)
            q1 = (p1[0] + nx * w, p1[1] + ny * w)
            pygame.draw.line(sl, (96, 70, 46), p1, q1, 2)
            pygame.draw.line(sl, (96, 70, 46), q0, q1, 2)
            nbar = 7
            for j in range(nbar + 1):
                tt = t0 + (t1 - t0) * j / nbar
                pa = (c0 + ca * ln * tt, c0 + sa * ln * tt)
                pygame.draw.line(sl, (96, 70, 46), pa, (pa[0] + nx * w, pa[1] + ny * w), 1)
            for j in range(nbar):
                if broken and (i * 7 + j * 3) % 5 in (1, 3):
                    continue                              # lona arrancada: se ve el enrejado
                ta, tb = t0 + (t1 - t0) * j / nbar, t0 + (t1 - t0) * (j + 1) / nbar
                pa = (c0 + ca * ln * ta, c0 + sa * ln * ta)
                pb = (c0 + ca * ln * tb, c0 + sa * ln * tb)
                rag = 0.55 if broken and (i + j) % 4 == 0 else 1.0
                col = (222, 210, 180) if not broken else ((176, 160, 128) if (i + j) % 3 else (150, 134, 106))
                pygame.draw.polygon(sl, col, [(pa[0] + nx * 2, pa[1] + ny * 2), (pb[0] + nx * 2, pb[1] + ny * 2),
                                              (pb[0] + nx * (w - 2) * rag, pb[1] + ny * (w - 2) * rag),
                                              (pa[0] + nx * (w - 2), pa[1] + ny * (w - 2))])
        # el eje y su tapa
        pygame.draw.circle(sl, (52, 38, 26), (c0, c0), 11)
        pygame.draw.circle(sl, (96, 74, 52), (c0, c0), 7)
        pygame.draw.circle(sl, (140, 112, 80), (c0 - 2, c0 - 2), 3)
        if a < 250:
            sl.set_alpha(int(a))
        s.blit(sl, (cx - c0, cy - c0))

    def cs_draw(self, s, h, ox, oy, lights, glows):
        L, T, R, B = h[0]
        key = id(h)
        got = self._cs_surf.get(key)
        if got is None:
            got = roof_surface(R - L, B - T, h[1], h[2])
            self._cs_surf[key] = got
        surf, ridge, chim = got
        x0, y0 = (L - 8 - ox, T - WALL_H - 8 - oy) if h[1] != 'azotea' else (L - 4 - ox, T - WALL_H - 4 - oy)
        # ventanas con luz en la fachada de delante (entre el alero y el suelo)
        self.cs_windows(s, h, ox, oy, lights)
        inside = L - 4 <= self.px <= R + 4 and T - 4 <= self.py <= B + 6
        rv = getattr(self, 'cs_reveal', None)       # una escena quiere ver lo que pasa dentro de esta casa
        reveal = rv is not None and L - 4 <= rv[0] <= R + 4 and T - 4 <= rv[1] <= B + 6
        a = getattr(self, '_cs_alpha', {}).get(key, 255)
        a += ((0 if reveal else 60 if inside else 255) - a) * 0.18
        self.__dict__.setdefault('_cs_alpha', {})[key] = a
        if a < 4:
            pass
        elif a < 250:
            surf.set_alpha(int(a))
            s.blit(surf, (x0, y0))
            surf.set_alpha(None)
        else:
            s.blit(surf, (x0, y0))
        # humo de la chimenea
        if chim is not None and self.rng.random() < 0.06:
            g_ = self.rng.randint(150, 185)
            self.parts.add(L - 8 + chim + self.rng.uniform(-2, 2), T - WALL_H - 8 + ridge - 26, self.rng.uniform(4, 14),
                           -self.rng.uniform(18, 34), 2.6, 5, (g_, g_, g_ + 6), 0)

    def cs_windows(self, s, h, ox, oy, lights):
        L, T, R, B = h[0]
        r = random.Random(h[2])
        ty = B // TILE - 1
        n = 0
        for tx in range(L // TILE + 1, R // TILE - 1):
            # un tramo de muro sin hueco a los lados
            if not all(self.gm.tile(tx + d, ty) == T_WALL for d in (-1, 0, 1)):
                continue
            if (tx - L // TILE) % 3 != 1 or r.random() < 0.25:
                continue
            wx, wy = tx * TILE + TILE // 2 - ox, B - WALL_H + 6 - oy
            pygame.draw.rect(s, (60, 42, 28), (wx - 7, wy - 1, 14, 13))
            lit = (h[2] + tx) % 4 != 0
            col = (255, 196, 110) if lit else (40, 44, 58)
            pygame.draw.rect(s, col, (wx - 5, wy + 1, 10, 9))
            pygame.draw.line(s, (60, 42, 28), (wx, wy + 1), (wx, wy + 9), 1)
            pygame.draw.line(s, (60, 42, 28), (wx - 5, wy + 5), (wx + 5, wy + 5), 1)
            if lit and n < 2:
                lights.append((tx * TILE + TILE // 2, B - 6, 70, (255, 170, 90)))
                n += 1
