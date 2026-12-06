# -*- coding: utf-8 -*-
"""Dibujo de los 8 jefes de las mazmorras únicas, con poses para sus despertares.

Cada función recibe un diccionario de pose P (valores 0..1); con P vacío se dibuja en combate.
"""
import math
import pygame
from gfx import shade, mix, shadow, pt, epoly, draw_weapon, draw_dragon

TAU = math.tau
WHITE = (255, 255, 255)


def _C(fl):
    return (lambda c: WHITE) if fl else (lambda c: c)


def _flame(s, x, y, h, w, col, t, seed=0):
    """Llama vertical parpadeante."""
    f = 0.75 + 0.25 * math.sin(t * 13 + seed * 2.3)
    pygame.draw.polygon(s, col, [(x - w, y), (x - w * 0.3, y - h * 0.55 * f), (x, y - h * f), (x + w * 0.35, y - h * 0.5 * f), (x + w, y)])
    pygame.draw.polygon(s, mix(col, (255, 245, 200), 0.6), [(x - w * 0.45, y), (x, y - h * 0.55 * f), (x + w * 0.45, y)])


# ------------------------------------------------------------------ Azhrak, el Rey Ceniza
def draw_rey_ceniza(s, x, y, face, col, col2, t, k, fl, stage, P):
    C = _C(fl)
    sit, sword, blaze, roar = P.get('sit', 0.0), P.get('sword', 1.0), P.get('blaze', 1.0), P.get('roar', 0.0)
    fire = (40, 30, 30) if stage >= 1 else col2
    if sit > 0.01:
        # trono de ceniza detrás
        tb = pt(x, y, face, -24 * k, 0)
        pygame.draw.polygon(s, C((36, 30, 32)), epoly(tb[0], tb[1], 16 * k, 30 * k, face, 6))
        for sd in (-1, 0, 1):
            sp = pt(tb[0], tb[1], face, -14 * k, sd * 18 * k)
            pygame.draw.polygon(s, C((56, 46, 48)), [pt(sp[0], sp[1], face, 0, -6 * k), pt(sp[0], sp[1], face, -22 * k, 0), pt(sp[0], sp[1], face, 0, 6 * k)])
        pygame.draw.polygon(s, C((90, 40, 24)), epoly(tb[0], tb[1], 12 * k, 24 * k, face, 6), max(1, int(2 * k)))
    y += 5 * k * sit
    shadow(s, x + 5 * k, y + 12 * k, 26 * k, 14 * k, 110)
    # capa de brasas
    cp = []
    for i in range(10):
        f = i / 9
        sd = (f - 0.5) * 2
        L = (30 + 7 * math.sin(i * 1.9 + t * 3)) * k * (1 - 0.3 * sit)
        cp.append(pt(x, y, face + math.sin(t * 2) * 0.1 * sd, -L, sd * 19 * k))
    base = [pt(x, y, face, -2 * k, 16 * k), pt(x, y, face, -2 * k, -16 * k)]
    pygame.draw.polygon(s, C((60, 20, 16)), [base[1]] + cp + [base[0]])
    for i in range(1, 9, 2):
        e_ = cp[i]
        pygame.draw.circle(s, C(col2 if stage < 1 else (255, 70, 20)), e_, max(1, int(2 * k)))
    # cuerpo blindado
    pygame.draw.polygon(s, C(shade(col, 0.7)), epoly(x, y, 13 * k, 19 * k, face, 16))
    pygame.draw.polygon(s, C(col), epoly(*pt(x, y, face, 1 * k, 0), 11 * k, 16 * k, face, 16))
    # grietas incandescentes (más en fase 2)
    for j in range(3 + 3 * stage):
        a0 = j * 1.7
        p1 = pt(x, y, face, math.cos(a0) * 6 * k, math.sin(a0) * 9 * k)
        p2 = pt(x, y, face, math.cos(a0 + 0.6) * 11 * k, math.sin(a0 + 0.6) * 15 * k)
        pygame.draw.line(s, C(mix(col2, (255, 230, 150), 0.3 * (1 + math.sin(t * 6 + j)))), p1, p2, max(1, int(2 * k)))
    for sd in (-1, 1):
        pc = pt(x, y, face, 0, sd * 16 * k)
        pygame.draw.circle(s, C((70, 60, 60)), pc, int(8 * k))
        pygame.draw.circle(s, C((100, 86, 84)), pt(pc[0], pc[1], face, 1 * k, 0), int(5 * k))
        for j in range(3):
            tip = pt(pc[0], pc[1], face, (-4 + j * 4) * k, sd * 11 * k)
            pygame.draw.line(s, C((40, 34, 34)), pc, tip, max(2, int(3 * k)))
    # cabeza con corona de fuego
    hx, hy = pt(x, y, face, (3 + 2 * (1 - sit)) * k, 0)
    pygame.draw.circle(s, C((30, 26, 28)), (hx, hy), int(8 * k))
    for i in range(6):
        a = face + math.pi + (i / 5 - 0.5) * 3.2
        cx_, cy_ = hx + math.cos(a) * 7 * k, hy + math.sin(a) * 7 * k
        _flame(s, cx_, cy_, (7 + 6 * blaze + 5 * roar) * k, 2.4 * k, C(fire if stage < 1 else (90, 20, 120)), t, i)
    for sd in (-1, 1):
        pygame.draw.circle(s, C((255, 200, 80) if blaze > 0.2 else (120, 60, 30)), pt(hx, hy, face, 5 * k, sd * 3 * k), max(1, int(1.7 * k)))
    if roar > 0:
        pygame.draw.circle(s, C((255, 120, 40)), pt(hx, hy, face, 7 * k, 0), int((2 + 3 * roar) * k))
    # espadón
    if sword < 1.0:
        g = pt(x, y, face, (30 - 18 * sword) * k, 10 * k)
        tip_len = 46 * (1 - 0.5 * sword)
        tip = pt(g[0], g[1], face, tip_len * 0.15 * k, 0)
        pygame.draw.line(s, C((60, 50, 50)), g, pt(g[0], g[1], face, -6 * k, 0), max(2, int(3 * k)))
        pygame.draw.line(s, C((150, 140, 140)), g, tip, max(2, int(5 * k)))
        pygame.draw.circle(s, C((90, 40, 20)), g, int(10 * k * (1 - sword)), max(1, int(2 * k)))
    else:
        hand = pt(x, y, face, 7 * k, 14 * k)
        wa = P.get('wang', face + 0.8)
        tip = draw_weapon(s, 'mandoble', hand[0], hand[1], wa, k * 1.5)
        blade = (30, 20, 24) if stage >= 1 else col2
        pygame.draw.line(s, C(blade), hand, tip, max(2, int(3 * k)))
        for i in range(3):
            f = (i + 1) / 4
            px_, py_ = hand[0] + (tip[0] - hand[0]) * f, hand[1] + (tip[1] - hand[1]) * f
            _flame(s, px_, py_, (8 + 5 * blaze) * k, 2.2 * k, C(fire if stage < 1 else (120, 30, 150)), t, i + 7)


# ------------------------------------------------------------------ Vyrnax, el Dragón del Cielo Partido
def draw_dragon_trueno(s, x, y, face, col, col2, t, k, fl, stage, P):
    C = _C(fl)
    coil = P.get('coil', 0.0)
    eyes = P.get('eyes', 1.0)
    N = 22
    pts = []
    for i in range(N):
        f = i / (N - 1)
        # cuerpo en S (combate)
        sx_ = -i * 7.2 * k
        sy_ = math.sin(t * 3 - i * 0.45) * 9 * k * f
        p_s = pt(x, y, face, sx_ + 20 * k, sy_)
        # enroscado (dormido)
        a = i * 0.42 + t * 0.15
        rr = (6 + i * 1.7) * k
        p_c = (x + math.cos(a) * rr, y + math.sin(a) * rr * 0.8)
        pts.append((p_s[0] + (p_c[0] - p_s[0]) * coil, p_s[1] + (p_c[1] - p_s[1]) * coil))
    shadow(s, x + 10 * k, y + 16 * k, 42 * k, 22 * k, 80)
    # alas finas de nube eléctrica
    if coil < 0.6:
        wk = (1 - coil / 0.6)
        flap = math.sin(t * 4)
        for sd in (-1, 1):
            root = pts[5]
            tip = pt(root[0], root[1], face, (-6 + flap * 6) * k, sd * (44 + flap * 6) * k * wk)
            mid = pt(root[0], root[1], face, -24 * k, sd * 30 * k * wk)
            pygame.draw.polygon(s, C(shade(col, 0.6)), [root, tip, mid])
            pygame.draw.line(s, C(col2), root, tip, max(1, int(2 * k)))
    for i in range(N - 1, -1, -1):
        rad = (9 - i * 0.3) * k
        c = mix(col, shade(col, 0.6), i / N)
        pygame.draw.circle(s, C(c), pts[i], max(2, int(rad)))
        if i % 2 == 0:
            pygame.draw.circle(s, C(mix(col, col2, 0.25)), pts[i], max(1, int(rad * 0.45)))
    # crestas
    for i in range(1, N, 3):
        a = math.atan2(pts[i - 1][1] - pts[i][1], pts[i - 1][0] - pts[i][0])
        pygame.draw.polygon(s, C(col2), [pt(pts[i][0], pts[i][1], a, 0, -3 * k), pt(pts[i][0], pts[i][1], a, -6 * k, 0), pt(pts[i][0], pts[i][1], a, 0, 3 * k)])
    # cabeza
    hx, hy = pts[0]
    ha = face if coil < 0.5 else math.atan2(pts[0][1] - pts[1][1], pts[0][0] - pts[1][0])
    pygame.draw.polygon(s, C(shade(col, 1.1)), epoly(hx, hy, 13 * k, 8 * k, ha, 12))
    pygame.draw.polygon(s, C(shade(col, 0.8)), [pt(hx, hy, ha, 10 * k, -4 * k), pt(hx, hy, ha, 18 * k, 0), pt(hx, hy, ha, 10 * k, 4 * k)])
    for sd in (-1, 1):
        pygame.draw.line(s, C((230, 230, 200)), pt(hx, hy, ha, -4 * k, sd * 5 * k), pt(hx, hy, ha, -18 * k, sd * 12 * k), max(1, int(3 * k)))
        # bigotes
        w0 = pt(hx, hy, ha, 12 * k, sd * 4 * k)
        pts_w = [pt(w0[0], w0[1], ha, -j * 5 * k, sd * (j * 3 + math.sin(t * 5 + j) * 2) * k) for j in range(5)]
        pygame.draw.lines(s, C(col2), False, pts_w, max(1, int(k)))
        pygame.draw.circle(s, C(col2 if eyes > 0.3 else (60, 60, 80)), pt(hx, hy, ha, 4 * k, sd * 4 * k), max(1, int(2 * k)))
    # chispas
    if not fl:
        for j in range(2 + 3 * stage):
            i = int((t * 7 + j * 5) % N)
            a = (t * 23 + j * 2.1) % TAU
            p0 = pts[i]
            p1 = (p0[0] + math.cos(a) * 12 * k, p0[1] + math.sin(a) * 12 * k)
            p2 = (p1[0] + math.cos(a + 1) * 8 * k, p1[1] + math.sin(a + 1) * 8 * k)
            pygame.draw.lines(s, (255, 255, 200), False, [p0, p1, p2], 1)


# ------------------------------------------------------------------ Kagetsu, el Maestro de los Mil Cortes
def draw_kagetsu(s, x, y, face, col, col2, t, k, fl, stage, P):
    C = _C(fl)
    seiza = P.get('seiza', 0.0)
    drawn = P.get('drawn', 1.0)
    haori = (150, 30, 40) if stage >= 1 else (54, 60, 86)
    shadow(s, x + 3 * k, y + 8 * k, 14 * k, 8 * k, 100)
    y += 3 * k * seiza
    # haori ondeando
    cp = []
    for i in range(7):
        f = i / 6
        sd = (f - 0.5) * 2
        L = (16 + 4 * math.sin(i * 1.3 + t * 5)) * k * (1 - 0.4 * seiza)
        cp.append(pt(x, y, face + math.sin(t * 3) * 0.15 * sd, -L, sd * 11 * k))
    base = [pt(x, y, face, 0, 9 * k), pt(x, y, face, 0, -9 * k)]
    pygame.draw.polygon(s, C(haori), [base[1]] + cp + [base[0]])
    pygame.draw.lines(s, C(shade(haori, 1.5)), False, cp, max(1, int(k)))
    # cuerpo
    pygame.draw.polygon(s, C(col), epoly(x, y, 7 * k, 10 * k, face, 14))
    pygame.draw.line(s, C((200, 190, 160)), pt(x, y, face, 2 * k, -8 * k), pt(x, y, face, 2 * k, 8 * k), max(1, int(2 * k)))
    # sombrero de paja
    hx, hy = pt(x, y, face, 2 * k, 0)
    pygame.draw.circle(s, C((150, 120, 70)), (hx, hy), int(11 * k))
    pygame.draw.circle(s, C((120, 94, 52)), (hx, hy), int(11 * k), max(1, int(k)))
    for i in range(8):
        a = i / 8 * TAU
        pygame.draw.line(s, C((110, 86, 48)), (hx, hy), (hx + math.cos(a) * 11 * k, hy + math.sin(a) * 11 * k), 1)
    pygame.draw.circle(s, C((170, 140, 84)), (hx, hy), int(3 * k))
    # máscara: ojos que brillan bajo el ala
    for sd in (-1, 1):
        pygame.draw.circle(s, C(col2 if stage < 1 else (255, 90, 90)), pt(hx, hy, face, 9 * k, sd * 3 * k), max(1, int(1.6 * k)))
    # katana
    sheath_c = (24, 20, 30)
    sh0 = pt(x, y, face, -2 * k, 8 * k)
    if seiza > 0.5:
        sh0 = pt(x, y, face, 6 * k, -10 * k)
        sh1 = pt(x, y, face, 6 * k, 12 * k)
        pygame.draw.line(s, C(sheath_c), sh0, sh1, max(2, int(3 * k)))
        pygame.draw.line(s, C((200, 170, 90)), sh1, pt(sh1[0], sh1[1], face + math.pi / 2, 5 * k, 0), max(2, int(3 * k)))
        return
    sh1 = pt(x, y, face, -20 * k, 12 * k)
    pygame.draw.line(s, C(sheath_c), sh0, sh1, max(2, int(3 * k)))
    if drawn > 0.5:
        hand = pt(x, y, face, 5 * k, 9 * k)
        wa = P.get('wang', face + 0.6)
        tip = draw_weapon(s, 'katana', hand[0], hand[1], wa, k * 1.2)
        pygame.draw.line(s, C(col2), hand, tip, 1)


# ------------------------------------------------------------------ Hrima, la Reina del Invierno Eterno
def draw_reina_glacial(s, x, y, face, col, col2, t, k, fl, stage, P):
    C = _C(fl)
    frozen = P.get('frozen', 0.0)
    crack = P.get('crack', 0.0)
    rise = P.get('rise', 1.0)
    hov = (math.sin(t * 2) * 3 - 6 * rise) * k
    shadow(s, x + 4 * k, y + 14 * k, 20 * k, 10 * k, 90)
    yy = y + hov
    # vestido acampanado con orla de hielo
    n = 14
    hem = []
    for i in range(n):
        a = i / n * TAU
        rr = (17 + 3 * math.sin(i * 2.1 + t * 2)) * k
        hem.append((x + math.cos(a) * rr, yy + math.sin(a) * rr * 0.8))
    pygame.draw.polygon(s, C(shade(col, 0.75)), hem)
    for i in range(n):
        a = i / n * TAU
        p0 = hem[i]
        p1 = (x + math.cos(a) * 24 * k, yy + math.sin(a) * 20 * k)
        pygame.draw.polygon(s, C(col2), [p0, p1, hem[(i + 1) % n]])
    pygame.draw.polygon(s, C(col), epoly(x, yy, 9 * k, 11 * k, face, 14))
    # pelo blanco que flota
    for i in range(6):
        a = face + math.pi + (i / 5 - 0.5) * 1.6
        p0 = pt(x, yy, face, 2 * k, 0)
        p1 = (p0[0] + math.cos(a + math.sin(t * 2 + i) * 0.2) * 16 * k, p0[1] + math.sin(a + math.sin(t * 2 + i) * 0.2) * 16 * k)
        pygame.draw.line(s, C((235, 240, 255)), p0, p1, max(1, int(2 * k)))
    hx, hy = pt(x, yy, face, 3 * k, 0)
    pygame.draw.circle(s, C((220, 230, 245)), (hx, hy), int(6 * k))
    # corona de carámbanos
    for i in range(7):
        a = face + math.pi + (i / 6 - 0.5) * 3.4
        L = (8 + 4 * (i % 2)) * k
        pygame.draw.polygon(s, C(col2), [(hx + math.cos(a - 0.15) * 5 * k, hy + math.sin(a - 0.15) * 5 * k),
                                          (hx + math.cos(a) * (5 * k + L), hy + math.sin(a) * (5 * k + L)),
                                          (hx + math.cos(a + 0.15) * 5 * k, hy + math.sin(a + 0.15) * 5 * k)])
    for sd in (-1, 1):
        pygame.draw.circle(s, C((120, 230, 255)), pt(hx, hy, face, 4 * k, sd * 2.4 * k), max(1, int(1.5 * k)))
    # cetro
    hand = pt(x, yy, face, 6 * k, 10 * k)
    tip = pt(hand[0], hand[1], face - 0.3, 26 * k, 0)
    pygame.draw.line(s, C((200, 230, 255)), hand, tip, max(2, int(2 * k)))
    pygame.draw.polygon(s, C((170, 240, 255)), epoly(tip[0], tip[1], 6 * k, 3 * k, face + t, 6))
    # cristales en órbita (fase 2)
    if stage >= 1:
        for i in range(6):
            a = t * 1.5 + i / 6 * TAU
            cx_, cy_ = x + math.cos(a) * 30 * k, yy + math.sin(a) * 24 * k
            pygame.draw.polygon(s, C((200, 245, 255)), [(cx_, cy_ - 6 * k), (cx_ + 3 * k, cy_), (cx_, cy_ + 6 * k), (cx_ - 3 * k, cy_)])
    # bloque de hielo (dormida)
    if frozen > 0.01:
        blk = pygame.Surface((int(60 * k), int(64 * k)), pygame.SRCALPHA)
        w_, h_ = blk.get_size()
        poly = [(w_ * 0.2, 0), (w_ * 0.8, 0), (w_, h_ * 0.3), (w_ * 0.9, h_), (w_ * 0.1, h_), (0, h_ * 0.35)]
        pygame.draw.polygon(blk, (170, 220, 255, int(150 * frozen)), poly)
        pygame.draw.polygon(blk, (235, 250, 255, int(230 * frozen)), poly, 2)
        pygame.draw.line(blk, (255, 255, 255, int(200 * frozen)), (w_ * 0.25, h_ * 0.1), (w_ * 0.15, h_ * 0.6), 2)
        r_ = __import__('random').Random(7)
        for j in range(int(crack * 12)):
            a0 = r_.random() * TAU
            px0, py0 = w_ / 2, h_ / 2
            pts_ = [(px0, py0)]
            for q in range(3):
                a0 += r_.uniform(-0.6, 0.6)
                px0 += math.cos(a0) * w_ * 0.15
                py0 += math.sin(a0) * h_ * 0.15
                pts_.append((px0, py0))
            pygame.draw.lines(blk, (255, 255, 255, 255), False, pts_, 1)
        s.blit(blk, (x - w_ / 2, y - h_ * 0.62))


# ------------------------------------------------------------------ Conde Vaelor
def draw_conde(s, x, y, face, col, col2, t, k, fl, stage, P):
    C = _C(fl)
    form = P.get('form', 1.0)
    cape = P.get('cape', 1.0)
    bow = P.get('bow', 0.0)
    if form < 0.98:
        # murciélagos que se juntan
        n = 26
        for i in range(n):
            a = i * 2.4 + t * (2.5 + i % 3)
            rr = (10 + (1 - form) * (60 + (i * 13) % 50)) * k
            bx, by = x + math.cos(a) * rr, y + math.sin(a) * rr * 0.7 - 8 * k
            flap = math.sin(t * 20 + i) * 3 * k
            pygame.draw.polygon(s, C((30, 12, 20)), [(bx - 5 * k, by + flap), (bx, by), (bx + 5 * k, by + flap), (bx, by + 2 * k)])
            pygame.draw.circle(s, C((255, 40, 60)), (bx, by), max(1, int(k * 0.8)))
        if form < 0.5:
            return
    sc = k * (0.6 + 0.4 * form)
    shadow(s, x + 4 * sc, y + 10 * sc, 18 * sc, 9 * sc, 100)
    # capa: se abre como alas
    spread = 0.4 + 0.9 * cape
    for sd in (-1, 1):
        pts_ = [pt(x, y, face, 2 * sc, sd * 7 * sc)]
        for j in range(6):
            f = j / 5
            ang = sd * (0.3 + spread * f)
            L = (22 + 6 * math.sin(t * 3 + j)) * sc
            pts_.append(pt(x, y, face + math.pi - ang * 0.9, L * (0.6 + 0.4 * f), 0))
        pts_.append(pt(x, y, face, -6 * sc, 0))
        pygame.draw.polygon(s, C((26, 10, 18)), pts_)
        pygame.draw.lines(s, C(col2), False, pts_[1:-1], max(1, int(sc)))
    # cuerpo
    pygame.draw.polygon(s, C(col), epoly(x, y, 8 * sc, 10 * sc, face, 14))
    pygame.draw.line(s, C((220, 200, 210)), pt(x, y, face, 7 * sc, -3 * sc), pt(x, y, face, 2 * sc, 0), max(1, int(2 * sc)))
    pygame.draw.line(s, C((220, 200, 210)), pt(x, y, face, 7 * sc, 3 * sc), pt(x, y, face, 2 * sc, 0), max(1, int(2 * sc)))
    # cuello alto
    for sd in (-1, 1):
        pygame.draw.polygon(s, C((120, 10, 30)), [pt(x, y, face, 2 * sc, sd * 4 * sc), pt(x, y, face, -2 * sc, sd * 11 * sc), pt(x, y, face, 6 * sc, sd * 7 * sc)])
    hx, hy = pt(x, y, face, (4 + 4 * bow) * sc, 0)
    pygame.draw.circle(s, C((225, 215, 225)), (hx, hy), int(6 * sc))
    pygame.draw.polygon(s, C((30, 26, 34)), [pt(hx, hy, face, -6 * sc, -5 * sc), pt(hx, hy, face, 4 * sc, 0), pt(hx, hy, face, -6 * sc, 5 * sc)])
    for sd in (-1, 1):
        pygame.draw.circle(s, C((255, 30, 50)), pt(hx, hy, face, 4 * sc, sd * 2.4 * sc), max(1, int(1.5 * sc)))
    # estoque
    hand = pt(x, y, face, 6 * sc, 9 * sc)
    wa = P.get('wang', face + 0.4)
    tip = pt(hand[0], hand[1], wa, 30 * sc, 0)
    pygame.draw.line(s, C((220, 220, 235)), hand, tip, max(1, int(2 * sc)))
    pygame.draw.circle(s, C((200, 160, 80)), hand, max(2, int(3 * sc)), max(1, int(sc)))
    if stage >= 1:
        pygame.draw.line(s, C(col2), hand, tip, 1)


# ------------------------------------------------------------------ Orrevan, el Astrólogo Caído
def draw_astrologo(s, x, y, face, col, col2, t, k, fl, stage, P):
    C = _C(fl)
    rings = P.get('rings', 1.0)
    eye = P.get('eye', 1.0)
    hov = math.sin(t * 1.6) * 4 * k
    shadow(s, x + 3 * k, y + 16 * k, 16 * k, 8 * k, 80)
    yy = y - 8 * k + hov
    # anillos astronómicos (detrás)
    for j, (rx, ry, sp) in enumerate(((30, 12, 0.7), (24, 20, -1.0), (36, 8, 0.4))):
        if rings <= 0.01:
            break
        ang = t * sp + j
        poly = epoly(x, yy, rx * k * rings, ry * k * rings, ang, 24)
        pygame.draw.polygon(s, C(mix((200, 170, 90), col2, 0.3)), poly, max(1, int(k)))
        pa = t * (1.5 + j) + j * 2
        px_, py_ = poly[int(pa * 4) % len(poly)]
        pygame.draw.circle(s, C([(255, 200, 120), (150, 200, 255), (230, 140, 255)][j]), (px_, py_), max(2, int(3.2 * k)))
    # túnica estrellada
    robe = []
    for i in range(12):
        a = i / 12 * TAU
        rr = (13 + 2 * math.sin(i * 3 + t * 2)) * k
        robe.append((x + math.cos(a) * rr, yy + 6 * k + math.sin(a) * rr * 0.9))
    pygame.draw.polygon(s, C(col), robe)
    for i in range(7):
        a = i * 2.3
        sx_, sy_ = x + math.cos(a) * 8 * k, yy + 6 * k + math.sin(a) * 7 * k
        tw = 0.5 + 0.5 * math.sin(t * 4 + i)
        pygame.draw.circle(s, C(mix(col, (255, 255, 255), tw)), (sx_, sy_), max(1, int(k)))
    # capucha y rostro: una sola estrella-ojo
    hx, hy = pt(x, yy, face, 2 * k, 0)
    pygame.draw.circle(s, C(shade(col, 0.6)), (hx, hy), int(8 * k))
    pygame.draw.circle(s, C((6, 6, 16)), pt(hx, hy, face, 2 * k, 0), int(5.5 * k))
    if eye > 0.05:
        ec = pt(hx, hy, face, 2.5 * k, 0)
        r_ = 3.2 * k * eye
        pygame.draw.polygon(s, C(col2 if stage < 1 else (255, 220, 140)),
                            [(ec[0] + math.cos(a) * r_ * (1 if i % 2 == 0 else 0.4), ec[1] + math.sin(a) * r_ * (1 if i % 2 == 0 else 0.4))
                             for i, a in enumerate([j / 8 * TAU + t for j in range(8)])])
    # telescopio-bastón
    hand = pt(x, yy, face, 6 * k, 10 * k)
    tip = pt(hand[0], hand[1], face - 0.4, 24 * k, 0)
    pygame.draw.line(s, C((170, 140, 80)), hand, tip, max(2, int(3 * k)))
    pygame.draw.circle(s, C((220, 200, 120)), tip, max(2, int(3 * k)))


# ------------------------------------------------------------------ Nhal, la Que Devora la Luz
def draw_devoradora(s, x, y, face, col, col2, t, k, fl, stage, P):
    C = _C(fl)
    grow = P.get('grow', 1.0)
    maw = P.get('maw', 1.0)
    sc = k * (0.15 + 0.85 * grow)
    disk = col2 if stage < 1 else (255, 90, 140)
    # disco de acreción
    for j in range(4):
        rr = (30 - j * 5) * sc
        ang = t * (0.8 + j * 0.3)
        poly = epoly(x, y, rr * 1.4, rr * 0.55, ang * 0.2 + 0.3, 28)
        pygame.draw.polygon(s, C(shade(disk, 0.35 + j * 0.15)), poly, max(1, int((3 - j * 0.5) * sc)))
        for q in range(3):
            pa = int((t * (3 + j) * 6 + q * 9) % len(poly))
            pygame.draw.circle(s, C(mix(disk, (255, 255, 255), 0.5)), poly[pa], max(1, int(1.5 * sc)))
    # tentáculos de vacío
    nt = 6 + 3 * stage
    for i in range(nt):
        a = i / nt * TAU + t * 0.3
        pts_ = []
        for j in range(7):
            f = j / 6
            w = math.sin(t * 3 + i + j * 0.8) * 0.35
            pts_.append((x + math.cos(a + w * f) * (14 + 30 * f) * sc * grow, y + math.sin(a + w * f) * (14 + 30 * f) * sc * grow))
        pygame.draw.lines(s, C((20, 8, 34)), False, pts_, max(2, int(4 * sc)))
        pygame.draw.lines(s, C(shade(disk, 0.6)), False, pts_, max(1, int(sc)))
    # núcleo negro
    pygame.draw.circle(s, C((4, 0, 8)), (x, y), int(16 * sc))
    pygame.draw.circle(s, C(disk), (x, y), int(16 * sc), max(1, int(2 * sc)))
    # fauces: anillo de dientes que se abre
    if maw > 0.02:
        n = 14
        for i in range(n):
            a = i / n * TAU + t * 0.6
            r0 = 15 * sc
            r1 = r0 - 7 * sc * maw
            pygame.draw.polygon(s, C((230, 220, 240)), [(x + math.cos(a - 0.12) * r0, y + math.sin(a - 0.12) * r0),
                                                         (x + math.cos(a) * r1, y + math.sin(a) * r1),
                                                         (x + math.cos(a + 0.12) * r0, y + math.sin(a + 0.12) * r0)])
    # ojo central
    ec = pt(x, y, face, 3 * sc, 0)
    pygame.draw.circle(s, C(disk), ec, max(1, int(3 * sc * maw)))


# ------------------------------------------------------------------ Ignareth, el Primer Dragón
def draw_dragon_ancestral(s, x, y, face, col, col2, t, k, fl, stage, P):
    C = _C(fl)
    wings = P.get('wings', 1.0)
    breath = P.get('breath', 0.0)
    # alas enormes con membrana
    flap = math.sin(t * 2.2) * (0.3 if wings > 0.5 else 0.05)
    for sd in (-1, 1):
        root = pt(x, y, face, 4 * k, sd * 12 * k)
        span = (30 + 50 * wings) * k
        f1 = pt(x, y, face, (10 + flap * 20) * k, sd * span)
        f2 = pt(x, y, face, -10 * k, sd * span * 1.08)
        f3 = pt(x, y, face, -32 * k, sd * span * 0.8)
        f4 = pt(x, y, face, -40 * k, sd * span * 0.4)
        back = pt(x, y, face, -16 * k, sd * 10 * k)
        mem = shade(col2, 0.55) if stage < 1 else (200, 60, 20)
        pygame.draw.polygon(s, C(mem), [root, f1, f2, f3, f4, back])
        for fp in (f1, f2, f3, f4):
            pygame.draw.line(s, C(shade(col, 0.6)), root, fp, max(2, int(2.5 * k)))
        pygame.draw.circle(s, C((220, 200, 170)), f1, max(2, int(3 * k)))
    draw_dragon(s, x, y, face, col, col2, t, k, fl)
    # corona de cuernos y pecho incandescente
    hp = pt(x, y, face, 46 * k, 0)
    for j in range(5):
        a = face + math.pi + (j / 4 - 0.5) * 1.8
        pygame.draw.line(s, C((240, 230, 200)), pt(hp[0], hp[1], face, -6 * k, 0),
                         (hp[0] + math.cos(a) * 18 * k, hp[1] + math.sin(a) * 18 * k), max(1, int(2.5 * k)))
    chest = pt(x, y, face, 10 * k, 0)
    glow_c = (255, 180, 60) if stage < 1 else (255, 240, 180)
    pygame.draw.circle(s, C(glow_c), chest, int((4 + 1.5 * math.sin(t * 5)) * k))
    if breath > 0:
        for i in range(8):
            f = i / 7
            px_, py_ = pt(hp[0], hp[1], face, (14 + 60 * f * breath) * k, math.sin(t * 20 + i) * 6 * f * k)
            pygame.draw.circle(s, C(mix((255, 230, 120), (255, 80, 20), f)), (px_, py_), int((4 + 10 * f) * k * breath))


DRAW = {'rey_ceniza': draw_rey_ceniza, 'dragon_trueno': draw_dragon_trueno, 'kagetsu': draw_kagetsu, 'reina_glacial': draw_reina_glacial,
        'conde_carmesi': draw_conde, 'astrologo': draw_astrologo, 'devoradora': draw_devoradora, 'dragon_ancestral': draw_dragon_ancestral}
# escala base de cada uno respecto a su radio
KSCALE = {'rey_ceniza': 19, 'dragon_trueno': 24, 'kagetsu': 11, 'reina_glacial': 14, 'conde_carmesi': 11, 'astrologo': 14,
          'devoradora': 22, 'dragon_ancestral': 30}

# vista 3/4: los jefes con forma humana se dibujan de pie
import gfx34 as _g34  # noqa: E402
for _k in _g34.BOSS_STYLES:
    DRAW[_k] = _g34.make_boss_drawer(_k, KSCALE[_k])
STANDING = set(_g34.BOSS_STYLES)
