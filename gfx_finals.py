# -*- coding: utf-8 -*-
"""Dibujo de los Señores de la Noche nuevos, con poses para sus animaciones de despertar."""
import math
import pygame
from gfx import shade, mix, shadow, pt, epoly, draw_weapon

TAU = math.tau
WHITE = (255, 255, 255)


def _lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------ Valdrak, el Rey Empalado
def draw_impaled(s, x, y, face, col, col2, t, k=1.0, fl=False, stage=0, kneel=0.0, sword=1.0, scream=0.0, head=1.0, wang=None):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    steel = (120, 118, 130) if stage < 2 else (90, 70, 80)
    gold = (190, 150, 70)
    blood = col2
    y += 6 * k * kneel
    sc = k * (1 - 0.12 * kneel)
    shadow(s, x + 5 * sc, y + 10 * sc, 22 * sc, 12 * sc, 110)
    # charco de sangre al arrodillarse
    if kneel > 0.01 or sword < 0.5:
        pygame.draw.ellipse(s, C((90, 8, 16)), (x - 26 * sc, y - 4 * sc, 52 * sc, 22 * sc))
    # capa hecha jirones
    sway = math.sin(t * 2.2) * 0.12
    cp = []
    for i in range(9):
        f = i / 8
        side = (f - 0.5) * 2
        L = (26 + 6 * math.sin(i * 1.7 + t * 3)) * sc
        cp.append(pt(x, y, face + sway * side, -L, side * 16 * sc))
    base = [pt(x, y, face, -2 * sc, 14 * sc), pt(x, y, face, -2 * sc, -14 * sc)]
    pygame.draw.polygon(s, C((70, 14, 22) if stage < 2 else (100, 10, 20)), [base[1]] + cp + [base[0]])
    # cuerpo
    pygame.draw.polygon(s, C(shade(col, 0.7)), epoly(x, y, 11 * sc, 17 * sc, face, 16))
    pygame.draw.polygon(s, C(col), epoly(*pt(x, y, face, 1 * sc, 0), 9 * sc, 15 * sc, face, 16))
    for sd in (-1, 1):
        pc = pt(x, y, face, 0, sd * 14 * sc)
        pygame.draw.circle(s, C(steel), pc, int(7 * sc))
        pygame.draw.circle(s, C(shade(steel, 1.3)), pt(pc[0], pc[1], face, 1 * sc, 0), int(4 * sc))
        for j in range(3):
            tip = pt(pc[0], pc[1], face, (-3 + j * 3) * sc, sd * 9 * sc)
            pygame.draw.line(s, C(shade(steel, 0.8)), pc, tip, max(1, int(2 * sc)))
    # herida del pecho (brilla tras arrancar la espada)
    wound = pt(x, y, face, 4 * sc, 0)
    if sword >= 0.99:
        pygame.draw.circle(s, C(blood), wound, int(4 * sc))
        pygame.draw.circle(s, C((255, 120, 120)), wound, max(1, int(2 * sc)))
    # cabeza y corona
    hx, hy = pt(x, y, face, (2 + 4 * head) * sc, 0)
    pygame.draw.circle(s, C((40, 38, 46)), (hx, hy), int(7 * sc))
    for i in range(7):
        a = face + math.pi / 2 + (i / 6 - 0.5) * 2.6 + math.pi
        a = face + (i / 6 - 0.5) * 3.6 + math.pi
        p1 = (hx + math.cos(a) * 6 * sc, hy + math.sin(a) * 6 * sc)
        p2 = (hx + math.cos(a) * 10 * sc, hy + math.sin(a) * 10 * sc)
        pygame.draw.line(s, C(gold if stage < 2 else (140, 40, 40)), p1, p2, max(1, int(2 * sc)))
    pygame.draw.circle(s, C(gold if stage < 2 else (140, 40, 40)), (hx, hy), int(7 * sc), max(1, int(2 * sc)))
    eye_c = (255, 40, 50) if head > 0.3 else (90, 20, 20)
    for sd in (-1, 1):
        pygame.draw.circle(s, C(eye_c), pt(hx, hy, face, 4 * sc, sd * 2.5 * sc), max(1, int(1.5 * sc)))
    if scream > 0:
        m = pt(hx, hy, face, 6 * sc, 0)
        pygame.draw.circle(s, C((255, 60, 60)), m, int((2 + 3 * scream) * sc))
    # espada
    if sword < 1.0:
        # atravesada en el pecho: empuñadura delante, hoja saliendo por la espalda
        pull = sword
        hilt = pt(x, y, face, (12 + 26 * pull) * sc, 2 * sc)
        tipb = pt(x, y, face, (-34 + 26 * pull) * sc, 2 * sc)
        pygame.draw.line(s, C((210, 214, 224)), hilt, tipb, max(2, int(5 * sc)))
        pygame.draw.line(s, C((255, 255, 255)), hilt, tipb, 1)
        g1, g2 = pt(hilt[0], hilt[1], face, 0, -6 * sc), pt(hilt[0], hilt[1], face, 0, 6 * sc)
        pygame.draw.line(s, C(gold), g1, g2, max(2, int(3 * sc)))
        pygame.draw.line(s, C((60, 30, 30)), hilt, pt(hilt[0], hilt[1], face, 8 * sc, 0), max(2, int(3 * sc)))
        for i in range(3):
            d = pt(x, y, face, (-6 - i * 9 + 26 * pull) * sc, 2 * sc)
            pygame.draw.circle(s, C(blood), d, max(1, int(2 * sc)))
    else:
        hand = pt(x, y, face, 6 * sc, 12 * sc)
        wa = wang if wang is not None else face + 0.8
        tip = draw_weapon(s, 'mandoble', hand[0], hand[1], wa, sc * 1.25)
        pygame.draw.line(s, C(blood), hand, tip, max(1, int(2 * sc)))
    if stage >= 1:
        for i in range(4):
            a = t * 2 + i / 4 * TAU
            p = pt(x, y, face + a, 13 * sc, 0)
            pygame.draw.circle(s, C(blood), p, max(1, int(2 * sc)))


# ------------------------------------------------------------------ Ysolde, Madre del Abismo
def draw_abyss(s, x, y, face, col, col2, t, k=1.0, fl=False, stage=0, rise=1.0, eye=1.0, tent=1.0, pool=1.0):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    teal = col2 if stage < 2 else (255, 80, 120)
    # charco
    if pool > 0:
        pr = 34 * k * (0.4 + 0.6 * pool)
        pygame.draw.ellipse(s, C((4, 6, 10)), (x - pr, y - pr * 0.55, pr * 2, pr * 1.1))
        pygame.draw.ellipse(s, C(shade(teal, 0.45)), (x - pr, y - pr * 0.55, pr * 2, pr * 1.1), max(1, int(2 * k)))
        for i in range(5):
            a = t * 0.7 + i * 1.3
            bx, by = x + math.cos(a) * pr * 0.6, y + math.sin(a * 1.3) * pr * 0.3
            br = (1.5 + 1.5 * math.sin(t * 4 + i)) * k * pool
            if br > 0.5:
                pygame.draw.circle(s, C(shade(teal, 0.6)), (bx, by), max(1, int(br)), 1)
    # tentáculos
    n = 8 if stage < 1 else 10
    for i in range(n):
        if tent <= 0:
            break
        a0 = i / n * TAU + 0.2
        L = (44 + 8 * math.sin(i * 2.3)) * k * tent
        pts = []
        for j in range(9):
            f = j / 8
            w = math.sin(t * 2.4 + i * 1.7 + f * 4) * 0.35 * f
            r_ = 10 * k + L * f
            pts.append((x + math.cos(a0 + w) * r_, y + math.sin(a0 + w) * r_ * 0.75 - 4 * k * rise))
        for j in range(len(pts) - 1):
            wdt = max(1, int((7 - j * 0.7) * k * 0.6))
            pygame.draw.line(s, C(mix(col, (40, 50, 60), j / 8)), pts[j], pts[j + 1], wdt)
        for j in range(2, 8, 2):
            pygame.draw.circle(s, C(teal), pts[j], max(1, int(1.2 * k)))
    if rise <= 0.02:
        return
    # cuerpo (cúpula) y ojo
    br = 22 * k * rise
    cy = y - 10 * k * rise
    shadow(s, x + 4 * k, y + 6 * k, br * 1.1, br * 0.5, 120)
    pygame.draw.circle(s, C(shade(col, 0.8)), (x, cy), int(br))
    pygame.draw.circle(s, C(col), (x - br * 0.15, cy - br * 0.2), int(br * 0.82))
    for i in range(6):
        a = i / 6 * TAU + t * 0.2
        pygame.draw.circle(s, C(shade(teal, 0.5)), (x + math.cos(a) * br * 0.8, cy + math.sin(a) * br * 0.8), max(1, int(2 * k * rise)))
    er = br * 0.62
    ex, ey = x + math.cos(face) * br * 0.12, cy + math.sin(face) * br * 0.12
    if eye <= 0.05:
        pygame.draw.line(s, C(shade(teal, 0.7)), (ex - er, ey), (ex + er, ey), max(1, int(2 * k)))
        return
    oh = er * eye
    pygame.draw.ellipse(s, C((230, 235, 220)), (ex - er, ey - oh * 0.75, er * 2, oh * 1.5))
    ir = er * 0.55
    ix, iy = ex + math.cos(face) * er * 0.3, ey + math.sin(face) * oh * 0.25
    pygame.draw.circle(s, C(teal), (ix, iy), int(ir))
    pygame.draw.ellipse(s, C((0, 0, 0)), (ix - ir * 0.22, iy - ir * 0.8, ir * 0.44, ir * 1.6))
    pygame.draw.circle(s, C(WHITE), (ix - ir * 0.4, iy - ir * 0.4), max(1, int(ir * 0.18)))
    pygame.draw.ellipse(s, C(shade(col, 0.6)), (ex - er, ey - oh * 0.75, er * 2, oh * 1.5), max(1, int(2 * k)))


# ------------------------------------------------------------------ Gharok, la Bestia que Devora el Sol
def draw_sunbeast(s, x, y, face, col, col2, t, k=1.0, fl=False, stage=0, height=0.0, howl=0.0, moving=True):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    fire = col2 if stage < 2 else (255, 70, 30)
    L, Wd = 20 * k, 10 * k
    hf = max(0.25, 1 - height / 900)
    shadow(s, x + 6 * k, y + 8 * k, L * 1.3 * hf, Wd * 1.5 * hf, int(110 * hf))
    y -= height
    ph = t * 9 if moving else 0
    # patas
    for fx in (-0.6, 0.6):
        for sd in (-1, 1):
            sw = math.sin(ph + (fx > 0) * math.pi + (sd > 0) * math.pi) * 5 * k
            p = pt(x, y, face, fx * L + sw, sd * (Wd + 3 * k))
            pygame.draw.circle(s, C(shade(col, 0.6)), p, max(2, int(4.5 * k)))
            for c_ in (-1, 0, 1):
                pygame.draw.line(s, C((220, 210, 190)), p, pt(p[0], p[1], face, 5 * k, c_ * 2 * k), 1)
    # cola de fuego
    for i in range(6):
        f = i / 5
        tp = pt(x, y, face + math.sin(t * 6 + i) * 0.15, -L - i * 6 * k, math.sin(t * 7 + i * 0.8) * 4 * k)
        pygame.draw.circle(s, C(mix(fire, (255, 230, 150), f)), tp, max(1, int((6 - i * 0.8) * k)))
    # cuerpo
    pygame.draw.polygon(s, C(shade(col, 0.7)), epoly(x, y, L, Wd, face, 18))
    pygame.draw.polygon(s, C(col), epoly(*pt(x, y, face, 0, -1 * k), L * 0.9, Wd * 0.75, face, 18))
    for i in range(5):
        a = pt(x, y, face, -L * 0.6 + i * L * 0.3, 0)
        pygame.draw.line(s, C(shade(fire, 0.55)), pt(a[0], a[1], face, 0, -Wd * 0.6), pt(a[0], a[1], face, -3 * k, Wd * 0.6), 1)
    # melena de fuego
    hpos = pt(x, y, face, L * (0.95 + 0.25 * howl), 0)
    for i in range(14):
        a = face + math.pi + (i / 13 - 0.5) * 3.6
        fl_ = (10 + 5 * math.sin(t * 10 + i * 1.3)) * k * (1 + 0.4 * howl)
        base = (hpos[0] + math.cos(a) * 8 * k, hpos[1] + math.sin(a) * 8 * k)
        tip = (hpos[0] + math.cos(a) * (8 * k + fl_), hpos[1] + math.sin(a) * (8 * k + fl_) - 4 * k)
        pygame.draw.polygon(s, C(fire), [base, tip, (base[0] + math.cos(a + 1.5) * 3 * k, base[1] + math.sin(a + 1.5) * 3 * k)])
    # cabeza y fauces
    pygame.draw.polygon(s, C(shade(col, 0.85)), epoly(hpos[0], hpos[1], 10 * k, 8 * k, face, 14))
    jaw = 0.25 + 0.6 * howl
    for sd in (-1, 1):
        j1 = pt(hpos[0], hpos[1], face + sd * jaw * 0.5, 15 * k, 0)
        pygame.draw.line(s, C(shade(col, 0.6)), pt(hpos[0], hpos[1], face, 4 * k, sd * 3 * k), j1, max(2, int(4 * k)))
        for f_ in (0.5, 0.8):
            tth = (hpos[0] + (j1[0] - hpos[0]) * f_, hpos[1] + (j1[1] - hpos[1]) * f_)
            pygame.draw.circle(s, C((240, 235, 220)), tth, max(1, int(1.3 * k)))
    if howl > 0.05:
        m = pt(hpos[0], hpos[1], face, 12 * k, 0)
        pygame.draw.circle(s, C((255, 200, 90)), m, max(1, int(3 * k * howl)))
    for sd in (-1, 1):
        e = pt(hpos[0], hpos[1], face, 4 * k, sd * 4 * k)
        pygame.draw.circle(s, C((255, 230, 120) if stage < 2 else (255, 60, 40)), e, max(1, int(2 * k)))
    for sd in (-1, 1):
        ear = pt(hpos[0], hpos[1], face, -4 * k, sd * 7 * k)
        pygame.draw.polygon(s, C(shade(col, 0.5)), [ear, pt(ear[0], ear[1], face, -6 * k, sd * 4 * k), pt(ear[0], ear[1], face, 2 * k, sd * 3 * k)])


def draw_black_sun(s, x, y, r, t, eat=0.0):
    """Sol (o sol negro) en el cielo; eat 0..1 = cuánto lo ha cubierto el eclipse."""
    for i in range(16):
        a = i / 16 * TAU + t * 0.3
        L = r * (1.35 + 0.15 * math.sin(t * 3 + i))
        pygame.draw.line(s, (255, 190, 90), (x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05), (x + math.cos(a) * L, y + math.sin(a) * L), 2)
    pygame.draw.circle(s, (255, 210, 120), (x, y), int(r))
    pygame.draw.circle(s, (255, 245, 210), (x, y), int(r * 0.8))
    if eat > 0:
        ox = x + r * 2.1 * (1 - eat)
        pygame.draw.circle(s, (6, 2, 10), (ox, y), int(r * 1.02))
        if eat > 0.95:
            pygame.draw.circle(s, (255, 120, 40), (x, y), int(r * 1.04), 2)
