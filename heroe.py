# -*- coding: utf-8 -*-
"""Modo historia (H2): el personaje propio en el juego y su retrato.

- Las opciones de aspecto están en aspecto.py (aquí se reexportan para quien las usaba desde heroe).
- draw_hero: el personaje en el juego (vista 3/4, gfx34.draw_humanoid con su cuerpo, pelo, barba y ropa).
- draw_portrait: retrato grande de frente (retrato.py), con parpadeo.
- armor_icon: icono de una pieza de armadura.
Todo dibujado por código.
"""
import math
import pygame
import gfx34
from gfx import shade, mix
import personaje as pj
import armaduras
import aspecto as A
import retrato
from aspecto import (SKINS, HAIR_COLS, EYE_COLS, PAINT_COLS, HAIRS, BEARDS, MUSTS, VOICES, LOOK, LOOK_BY_KEY, LOOK_TABS,  # noqa: F401
                     DEFAULT_LOOK, ORIGIN_STYLE, get, random_look, clean)


def _hair_col(look):
    return mix(HAIR_COLS[get(look, 'hcol')], (206, 206, 206), A.f(look, 'hgray') * 0.65)


def _beard_col(look):
    return mix(HAIR_COLS[get(look, 'bcol')], (206, 206, 206), A.f(look, 'hgray') * 0.5)


def _style(look, origin, arm=None):
    st = dict(ORIGIN_STYLE.get(origin, {}))
    f = lambda k: A.f(look, k)
    st['skin'] = SKINS[get(look, 'skin')]
    st['eyes'] = EYE_COLS[get(look, 'eyes')]
    st['head'] = _hair_col(look)
    st['bw'] = 0.84 + 0.3 * f('build') + 0.1 * f('muscle')
    st['shw'] = 0.9 + 0.3 * f('shoul') + 0.1 * f('muscle')
    st['armw'] = 0.75 + 0.45 * f('muscle') + 0.15 * f('build')
    st['hair_fn'] = lambda *a: _hair_small(look, *a)
    st['cols'] = armaduras.style(arm, st) if arm else None
    return st


def hero_scale(look):
    return 0.89 + 0.22 * A.f(look, 'height')


def draw_hero(s, x, y, face, look, origin, t, scale=1.0, wpn=None, wang=None, moving=True, glowc=None, fl=False, alpha=255, arm=None):
    """Personaje de la historia de pie, con los pies en (x, y). arm = {hueco: conjunto} de la armadura puesta."""
    o = pj.ORIGINS.get(origin, pj.ORIGINS['caballero'])
    st = _style(look, origin, arm)
    col, col2 = st.pop('cols') or (o['col'], o['col2'])
    k = scale * hero_scale(look)
    gfx34.draw_humanoid(s, x, y, face, col, col2, '_heroe', t, k, wpn, wang, fl, moving, glowc,
                        styles={'_heroe': st}, extra=lambda *a: _face_small(look, *a))


# ------------------------------------------------------------------ pelo en pequeño (en el juego)
def _hair_small(look, s, x, hy, dx, dy, back, ex, hr, k, C):
    h = A.hair(look)
    col = _hair_col(look)
    dk = shade(col, 0.72)
    lt = shade(col, 1.35) if sum(col) > 90 else mix(col, (150, 150, 170), 0.4)
    sk = SKINS[get(look, 'skin')]
    adx = abs(dx)
    side = adx > 0.7
    sg = 1 if dx >= 0 else -1
    hlen = A.f(look, 'hlen')
    hvol = A.f(look, 'hvol')
    v = ({0: 0, 1: 0, 2: 0.4, 3: 0.8, 4: 1.5}[h['cap']] + h['vol'] * 0.5) * (0.6 + 0.8 * hvol) * k
    R = hr + v
    tex = h['tex']
    lw = max(1, int(k))
    ex_ = h['ex']

    def L_of(n):
        return hr * [0, 0.45, 1.0, 1.7, 2.5, 3.2][n] * (0.75 + 0.5 * hlen)

    # ---- lo que cuelga (de frente va a los lados de la cara; de espaldas tapa la espalda)
    n = max(h['back'], h['side'] if not back else 0)
    if 'afro' in ex_:
        r = R * 1.45
        pygame.draw.circle(s, C(dk), (x - dx * 1.5 * k, hy - 2.5 * k), r)
        pygame.draw.circle(s, C(col), (x - dx * 1.5 * k - 0.8 * k, hy - 3.3 * k), r - 1.2 * k)
        for i in range(10):
            a = i / 10 * math.tau
            pygame.draw.circle(s, C(lt if i % 3 == 0 else dk), (x - dx * 1.5 * k + math.cos(a) * r * 0.62, hy - 3 * k + math.sin(a) * r * 0.62),
                               max(1, int(1.1 * k)), lw)
        if not back:
            _face_window(s, x, hy, dx, hr, k, C, look)
        return
    if n:
        L = L_of(n)
        top = hy - hr * 0.35
        if back:
            w = R * (1.0 + 0.05 * n)
            pts = [(x - w, top), (x + w, top), (x + w * 1.05, hy + L * 0.6), (x + w * 0.8, hy + L), (x - w * 0.8, hy + L), (x - w * 1.05, hy + L * 0.6)]
            pygame.draw.polygon(s, C(dk), pts)
            pygame.draw.polygon(s, C(col), [(px * 0.86 + x * 0.14, py) for px, py in pts[:2]] + [(x + w * 0.5, hy + L * 0.9), (x - w * 0.5, hy + L * 0.9)])
            for i in range(-2, 3):
                pygame.draw.line(s, C(shade(col, 0.62)), (x + i * w * 0.3, top + 3 * k), (x + i * w * 0.36, hy + L * 0.9), lw)
        else:
            sides = (-sg,) if side else (-1, 1)
            for sd in sides:
                bx = x + sd * hr * 0.82 if not side else x - dx * hr * 0.55
                w = (hr * 0.42 + v * 0.6) if not side else hr * 0.75 + v
                if tex == 'rastas':
                    for j in range(3 if not side else 5):
                        xx = bx + (j - (1 if not side else 2)) * 1.8 * k
                        pygame.draw.line(s, C(dk if j % 2 else col), (xx, top), (xx + sd * 1 * k, hy + L), max(1, int(1.8 * k)))
                    continue
                wav = (lambda yy: math.sin(yy / k * 0.5) * 1.2 * k) if tex in ('ondulado', 'salvaje') else (lambda yy: 0)
                pts_l, pts_r = [], []
                for j in range(7):
                    yy = top + (hy + L - top) * j / 6
                    ww = w * (1 + 0.25 * j / 6) if tex != 'liso' else w
                    pts_l.append((bx - ww / 2 + wav(yy), yy))
                    pts_r.append((bx + ww / 2 + wav(yy), yy))
                pts = pts_l + pts_r[::-1]
                pygame.draw.polygon(s, C(dk), pts)
                pygame.draw.polygon(s, C(col), [(px + (1 if px < bx else -1) * 0.6 * k, py) for px, py in pts[:6]] + [(bx + wav(hy), hy + L * 0.7)])
                if tex == 'rizado':
                    for j in range(5):
                        yy = top + (hy + L - top) * (j + 0.5) / 5
                        pygame.draw.circle(s, C(col if j % 2 else dk), (bx + (1 if j % 2 else -1) * w * 0.25, yy), max(1, int(w * 0.45)))
    # ---- recogidos
    tl = 0.6 + 0.8 * hlen
    if ('coleta' in ex_ or 'coleta_alta' in ex_) and (back or adx > 0.25):
        high = 'coleta_alta' in ex_
        bx = x - dx * hr * 0.85
        top = hy - (hr * 0.8 if high else hr * 0.1)
        L = hr * 1.6 * tl
        sw = math.sin(pygame.time.get_ticks() * 0.004) * 0.8 * k
        pygame.draw.polygon(s, C(dk), [(bx - 2.2 * k, top), (bx + 2.2 * k, top), (bx - dx * 3 * k + 1 * k + sw, top + L), (bx - dx * 3 * k - 1 * k + sw, top + L)])
        pygame.draw.circle(s, C((70, 46, 34)), (bx, top + 0.5 * k), max(1, int(1.6 * k)))
    if 'coleta' in ex_ and not back and adx <= 0.25:
        bx = x - sg * hr * 0.95
        pygame.draw.polygon(s, C(dk), [(bx - 2 * k, hy - 1 * k), (bx + 2 * k, hy - 1 * k), (bx + 1 * k, hy + hr * 1.6 * tl), (bx - 1 * k, hy + hr * 1.6 * tl)])
    if 'trenza' in ex_ or 'trenzas' in ex_:
        sides = (-sg,) if 'trenza' in ex_ else (-1, 1)
        for sd in sides:
            bx = x + sd * hr * 0.88 if not side else x - dx * hr * 0.75
            if back:
                bx = x + sd * hr * 0.5 if 'trenzas' in ex_ else x
            for i in range(int(4 + 3 * tl)):
                pygame.draw.circle(s, C(col if i % 2 else dk), (bx + (0.6 * k if i % 2 else -0.6 * k), hy + i * 2.6 * k), max(1, int(1.9 * k)))
    if 'coletas' in ex_:
        for sd in (-1, 1):
            bx = x + sd * hr * 1.05
            pygame.draw.polygon(s, C(dk), [(bx, hy - hr * 0.6), (bx + sd * 3.5 * k, hy - hr * 0.3), (bx + sd * 3 * k, hy + hr * 1.3 * tl), (bx + sd * 0.5 * k, hy + hr * 1.2 * tl)])
    # ---- casquete
    cap = h['cap']
    if cap == 1 or h['shave']:
        buzz = mix(col, sk, 0.45)
        if back:
            pygame.draw.circle(s, C(buzz), (x, hy - 0.5 * k), hr - 0.5 * k)
        else:
            pygame.draw.ellipse(s, C(buzz), (x - hr + 0.3 * k - dx * 0.8 * k, hy - hr - 0.2 * k, hr * 2 - 0.6 * k, hr * 1.05))
    if cap >= 2:
        hl = {'normal': 0.42, 'entradas': 0.55, 'alta': 0.6}[h['hl']]
        if back:
            pygame.draw.circle(s, C(dk), (x, hy - 0.5 * k), R)
            pygame.draw.circle(s, C(col), (x - 0.6 * k, hy - 1.2 * k), R - 1 * k)
            if 'coronilla' in ex_:
                pygame.draw.circle(s, C(shade(sk, 0.95)), (x, hy - hr * 0.35), hr * 0.5)
        else:
            pts = []
            for i in range(17):
                a = math.pi * (0.92 + 1.16 * i / 16)
                pts.append((x - dx * 0.8 * k + math.cos(a) * R, hy - 0.6 * k + math.sin(a) * R * 1.02))
            fx = ex + dx * 0.5 * k
            fw = hr * (0.72 - 0.3 * adx)
            # línea del pelo: sienes y frente
            pts += [(x + hr * 0.92, hy - hr * 0.05), (fx + fw, hy - hr * hl), (fx, hy - hr * (hl + (0.12 if h['hl'] == 'entradas' else 0))),
                    (fx - fw, hy - hr * hl), (x - hr * 0.92, hy - hr * 0.05)]
            if side:
                # de lado: la frente por delante y la nuca con pelo por detrás de la oreja
                fxl = abs(fx - x)
                inner = [(x + sg * (fxl + fw * 1.1), hy - hr * hl * 0.9), (x + sg * (fxl - fw), hy - hr * hl), (x - sg * hr * 0.05, hy - hr * 0.15),
                         (x - sg * hr * 0.45, hy + hr * 0.55), (x - sg * R * 0.98, hy + hr * 0.35)]
                pts = pts[:17] + (inner if sg > 0 else inner[::-1])
            pygame.draw.polygon(s, C(dk), pts)
            pygame.draw.polygon(s, C(col), [(px - 0.5 * k, py - 0.7 * k) for px, py in pts[1:16]] + [(x, hy - hr * hl - 0.5 * k)])
            if h['shave']:
                for sd in (-1, 1):
                    if side and sd != -sg:
                        continue
                    pygame.draw.ellipse(s, C(mix(col, sk, 0.45)), (x + sd * hr * 0.62 - hr * 0.32 - dx * 0.8 * k, hy - hr * 0.75, hr * 0.64, hr * 0.8))
            fr = h['fr']
            if fr == 'flequillo':
                yb = hy - hr * (0.18 - 0.15 * hlen)
                pts = [(fx - fw - 0.5 * k, hy - hr * 0.7)]
                for j in range(6):
                    pts.append((fx - fw + 2 * fw * j / 5, yb - (1 * k if j % 2 else 0)))
                pts.append((fx + fw + 0.5 * k, hy - hr * 0.7))
                pygame.draw.polygon(s, C(col), pts)
            elif fr == 'lado' or fr == 'mechon':
                d = -1 if get(look, 'hpart') == 0 else 1
                low = hy - hr * (0.15 if fr == 'lado' else -0.35)
                pygame.draw.polygon(s, C(col), [(fx + d * fw * 0.6, hy - hr * 0.85), (fx + d * fw * 0.3, hy - hr * 0.45), (fx - d * fw * 0.6, low),
                                                (fx - d * fw * 1.15, hy - hr * 0.35), (fx - d * fw * 0.6, hy - hr * 0.9)])
                pygame.draw.line(s, C(lt), (fx + d * fw * 0.3, hy - hr * 0.7), (fx - d * fw * 0.6, low - 1 * k), lw)
            elif fr == 'cortinas':
                for sd in (-1, 1):
                    pygame.draw.polygon(s, C(col), [(fx, hy - hr * 0.8), (fx + sd * fw * 1.05, hy - hr * 0.6), (fx + sd * fw * 1.05, hy - hr * 0.05),
                                                    (fx + sd * fw * 0.35, hy - hr * 0.45)])
            elif fr == 'tupe':
                pygame.draw.ellipse(s, C(dk), (fx - hr * 0.62, hy - hr * 1.38 - v, hr * 1.24, hr * 0.8))
                pygame.draw.ellipse(s, C(col), (fx - hr * 0.55, hy - hr * 1.42 - v, hr * 1.05, hr * 0.62))
            elif fr in ('puntas', 'despeinado'):
                nsp = 6 if fr == 'puntas' else 5
                Lk = (1.5 if fr == 'puntas' else 0.9) * (0.7 + 0.6 * hvol)
                for i in range(nsp):
                    a = math.pi * (1.08 + 0.84 * i / (nsp - 1))
                    bx_, by_ = x + math.cos(a) * R * 0.85, hy + math.sin(a) * R * 0.85 - 0.5 * k
                    tx, ty = x + math.cos(a + 0.12) * R * (1 + 0.4 * Lk), hy + math.sin(a + 0.12) * R * (1 + 0.4 * Lk) - 1 * k
                    pygame.draw.polygon(s, C(col), [(bx_ - 1.8 * k, by_), (bx_ + 1.8 * k, by_), (tx, ty)])
                if fr == 'despeinado':
                    for j in range(3):
                        xx = fx - fw * 0.7 + fw * 0.7 * j
                        pygame.draw.polygon(s, C(col), [(xx - 1.6 * k, hy - hr * 0.6), (xx + 1.6 * k, hy - hr * 0.6), (xx + 0.6 * k, hy - hr * 0.15)])
            elif fr == 'rizos':
                for i in range(-2, 3):
                    pygame.draw.circle(s, C(col if i % 2 else shade(col, 0.88)), (fx + i * fw * 0.48, hy - hr * hl + abs(i) * 0.5 * k), max(1, int(2.2 * k)))
                for i in range(7):
                    a = math.pi * (1.0 + i / 6)
                    pygame.draw.circle(s, C(col), (x + math.cos(a) * R * 0.9, hy + math.sin(a) * R * 0.9), max(1, int(2.0 * k)))
            elif fr == 'raya':
                pygame.draw.line(s, C(shade(col, 0.55)), (fx, hy - hr * hl - 0.5 * k), (x - dx * 1 * k, hy - R + 0.5 * k), lw)
            # brillo
            pygame.draw.arc(s, C(lt), (x - R * 0.75 - dx * k, hy - R * 0.95, R * 1.2, R * 1.1), math.pi * 0.5, math.pi * 0.85, lw)
    # ---- arriba
    if 'mono' in ex_ or 'samurai' in ex_:
        r = hr * (0.5 if 'mono' in ex_ else 0.32) * (0.8 + 0.4 * hvol)
        cx_ = x - dx * 2 * k
        cy_ = hy - hr - r * 0.6
        pygame.draw.circle(s, C(dk), (cx_, cy_), r)
        pygame.draw.circle(s, C(col), (cx_ - 0.5 * k, cy_ - 0.5 * k), r * 0.8)
        pygame.draw.line(s, C((70, 46, 34)), (cx_ - r * 0.8, cy_ + r * 0.75), (cx_ + r * 0.8, cy_ + r * 0.75), lw)
    if 'cresta' in ex_:
        hh = hr * (0.9 + 0.6 * hvol)
        if side:
            pts = [(x - dx * hr * 0.9, hy - hr * 0.5)]
            for i in range(6):
                t = i / 5
                pts.append((x + dx * hr * (0.9 - 1.8 * t) * -1, hy - hr - hh * math.sin(math.pi * (0.2 + 0.6 * t)) - (1 * k if i % 2 else 0)))
            pts.append((x + dx * hr * 0.9, hy - hr * 0.5))
            pygame.draw.polygon(s, C(col), pts)
        else:
            pygame.draw.polygon(s, C(dk), [(x - 2.2 * k, hy - hr * 0.5), (x + 2.2 * k, hy - hr * 0.5), (x + 1.6 * k, hy - hr - hh), (x - 1.6 * k, hy - hr - hh)])
            pygame.draw.polygon(s, C(col), [(x - 1.2 * k, hy - hr * 0.5), (x + 1.2 * k, hy - hr * 0.5), (x + 0.8 * k, hy - hr - hh), (x - 0.8 * k, hy - hr - hh)])


def _face_window(s, x, hy, dx, hr, k, C, look):
    """Vuelve a pintar la cara encima del afro."""
    sk = SKINS[get(look, 'skin')]
    ex = x + dx * 3.2 * k
    pygame.draw.ellipse(s, C(sk), (ex - hr * 0.72, hy - hr * 0.62, hr * 1.44, hr * 1.5))
    sp = 2.6 * k * (1 - 0.6 * abs(dx))
    ec = EYE_COLS[get(look, 'eyes')]
    if abs(dx) < 0.75:
        for sd in (-1, 1):
            pygame.draw.circle(s, C(ec), (ex + sd * sp, hy), max(1, int(1.2 * k)))
    else:
        pygame.draw.circle(s, C(ec), (x + dx * 4.2 * k, hy), max(1, int(1.2 * k)))


# ------------------------------------------------------------------ cara en pequeño: barba, bigote, marcas
def _face_small(look, s, x, y, hy, shy, dx, dy, k, C):
    if dy < -0.25:
        return
    adx = abs(dx)
    ex = x + dx * 3.2 * k
    hr = 7 * k
    sp = 2.6 * k * (1 - 0.6 * adx)
    lw = max(1, int(k))
    sk = SKINS[get(look, 'skin')]
    b, mu = get(look, 'beard'), get(look, 'must')
    bc = _beard_col(look)
    bd = shade(bc, 0.75)
    blen = 0.6 + 0.8 * A.f(look, 'blen')
    nw = 1 - 0.4 * adx                     # estrechamiento de perfil
    my = hy + hr * 0.5                     # boca
    # ojo ciego o parche
    est = get(look, 'eyest')
    if est:
        sd = -1 if get(look, 'scars') == 0 else 1
        ox = ex + sd * sp if adx < 0.75 else x + dx * 4.2 * k
        if adx < 0.75 or (sd > 0) == (dx > 0):
            if est == 1:
                pygame.draw.circle(s, C((220, 220, 226)), (ox, hy), max(1, int(1.2 * k)))
            else:
                pygame.draw.circle(s, C((30, 24, 22)), (ox, hy), max(1, int(1.9 * k)))
                pygame.draw.line(s, C((30, 24, 22)), (x - hr, hy - hr * 0.45 - sd * 1 * k), (x + hr, hy - hr * 0.45 + sd * 1 * k), lw)
    # pintura
    pt = get(look, 'paint')
    if pt:
        pc = PAINT_COLS[get(look, 'pcol')]
        if pt == 1:
            for sd in (-1, 1):
                pygame.draw.line(s, C(pc), (ex + sd * sp * 1.3, hy + 1.5 * k), (ex + sd * sp * 1.5, hy + 3.6 * k), lw)
        elif pt == 2:
            pygame.draw.line(s, C(pc), (ex - sp - 2 * k * nw, hy - 0.2 * k), (ex + sp + 2 * k * nw, hy - 0.2 * k), max(1, int(2 * k)))
        elif pt == 5:
            sd = -1 if get(look, 'scars') == 0 else 1
            pygame.draw.ellipse(s, C(pc), (ex + (sd - 1) * hr * 0.35 * nw, hy - hr * 0.55, hr * 0.7 * nw, hr * 1.3))
        elif pt == 4:
            for sd in (-1, 1):
                pygame.draw.line(s, C(pc), (ex + sd * sp, hy + 1.2 * k), (ex + sd * sp, hy + 4 * k), lw)
        elif pt == 6:
            for sd in (-1, 1):
                pygame.draw.circle(s, C(pc), (ex + sd * sp, hy), max(1, int(1.8 * k)), lw)
        elif pt in (3, 7):
            pygame.draw.circle(s, C(pc), (ex, hy - hr * 0.45), max(1, int(0.8 * k)))
        elif pt == 8:
            pygame.draw.ellipse(s, C(pc), (ex - 2 * k * nw, my + 0.8 * k, 4 * k * nw, 2.4 * k))
    # cicatriz
    sc = get(look, 'scar')
    if sc in (1, 3, 6):
        sd = -1 if get(look, 'scars') == 0 else 1
        c2 = mix(sk, (200, 110, 110), 0.5)
        if sc == 3:
            pygame.draw.line(s, C(c2), (ex + sd * sp, hy - 3 * k), (ex + sd * sp * 0.8, hy + 3 * k), lw)
        else:
            pygame.draw.line(s, C(c2), (ex + sd * sp * 1.3, hy + 1 * k), (ex + sd * sp * 1.9, hy + 4 * k), lw)
    if not b and not mu:
        return
    # barba
    if b == 1:
        pygame.draw.ellipse(s, C(mix(sk, bc, 0.4)), (ex - hr * 0.72 * nw, hy + hr * 0.1, hr * 1.44 * nw, hr * 0.85))
    elif b in (7, 8, 9, 10, 11):
        L = hr * {7: 0.15, 8: 0.45, 9: 1.1, 10: 1.1, 11: 1.0}[b] * blen
        w = hr * 0.78 * nw
        pts = [(ex - w, hy + hr * 0.12), (ex + w, hy + hr * 0.12), (ex + w * 0.85, my), (ex + w * 0.45, hy + hr * 0.85 + L * 0.6),
               (ex, hy + hr * 0.95 + L), (ex - w * 0.45, hy + hr * 0.85 + L * 0.6), (ex - w * 0.85, my)]
        if b == 11:
            pts[4] = (ex, hy + hr * 0.95 + L * 0.55)
            pts[3:3] = [(ex + w * 0.3, hy + hr * 0.95 + L)]
            pts[6:6] = [(ex - w * 0.3, hy + hr * 0.95 + L)]
        pygame.draw.polygon(s, C(bd), pts)
        pygame.draw.polygon(s, C(bc), [(px * 0.85 + ex * 0.15, py - 0.6 * k) for px, py in pts[2:]])
        if b == 10:
            for i in range(3):
                pygame.draw.circle(s, C(bc if i % 2 else bd), (ex, hy + hr * 0.95 + L + (i + 0.5) * 2.2 * k), max(1, int(1.4 * k)))
        # se ve la boca
        pygame.draw.line(s, C(shade(sk, 0.6)), (ex - 1.6 * k * nw, my - 0.3 * k), (ex + 1.6 * k * nw, my - 0.3 * k), lw)
    elif b in (2, 3, 4):
        L = (hr * 0.5 if b != 4 else hr * 1.0) * blen
        w = (2.2 if b != 4 else 1.4) * k * nw
        pygame.draw.polygon(s, C(bc), [(ex - w, my + 0.8 * k), (ex + w, my + 0.8 * k), (ex, my + 0.8 * k + L)])
        if b == 3:
            for sd in (-1, 1):
                pygame.draw.line(s, C(bc), (ex + sd * 2.4 * k * nw, my - 0.8 * k), (ex + sd * 1.8 * k * nw, my + 2 * k), lw)
    elif b == 5:
        for sd in (-1, 1):
            pygame.draw.line(s, C(bc), (x + sd * hr * 0.82 * nw + dx * 1.5 * k, hy - hr * 0.2), (x + sd * hr * 0.7 * nw + dx * 1.5 * k, hy + hr * 0.5),
                             max(1, int(1.8 * k)))
    elif b == 6:
        pygame.draw.arc(s, C(bc), (ex - hr * 0.8 * nw, hy - hr * 0.6, hr * 1.6 * nw, hr * 1.7), math.pi * 1.1, math.pi * 1.9, max(1, int(1.8 * k)))
    # bigote
    if mu:
        th = {1: 0.9, 2: 1.6, 3: 1.2, 4: 2.2, 5: 1.4, 6: 0.7}[mu]
        w = 2.4 * k * nw
        pygame.draw.line(s, C(bc), (ex - w, my - 0.8 * k), (ex + w, my - 0.8 * k), max(1, int(th * k)))
        if mu == 3:
            for sd in (-1, 1):
                pygame.draw.line(s, C(bc), (ex + sd * w, my - 0.8 * k), (ex + sd * (w + 1.4 * k), my - 2.2 * k), lw)
        elif mu == 5:
            for sd in (-1, 1):
                pygame.draw.line(s, C(bc), (ex + sd * w, my - 0.8 * k), (ex + sd * w, my + 2.4 * k), lw)
        elif mu == 4:
            pygame.draw.line(s, C(bd), (ex - w, my), (ex + w, my), lw)


# ------------------------------------------------------------------ retrato grande
def portrait_style(origin, arm=None):
    """Estilo de ropa y colores para el retrato: el del origen, cambiado por la armadura del torso si la lleva."""
    st = dict(ORIGIN_STYLE.get(origin, {}))
    cols = armaduras.style(arm, st) if arm else None
    keep = ('cape', 'pauldron', 'pauldc', 'fur', 'robe', 'sash', 'scarf', 'quiver')
    return {k: st[k] for k in keep if k in st}, cols


def draw_portrait(s, rect, look, origin='caballero', t=0.0, bg=True, arm=None, fast=False):
    st, cols = portrait_style(origin, arm)
    retrato.draw(s, rect, look, origin, t, bg, cols, st, fast)


# ------------------------------------------------------------------ iconos de armadura
_ICONS = {}


def armor_icon(it, size):
    """Icono de una pieza de armadura (casco, torso, guantes o botas) con los colores de su conjunto."""
    key = (it['set'], it['sl'], size)
    if key in _ICONS:
        return _ICONS[key]
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    L = armaduras.SETS[it['set']]['look']
    u = size / 40
    c1, c2 = L['col'], L['col2']
    hc = L.get('head', c1)
    ol = (20, 16, 18)
    sl = it['sl']
    if sl == 'cabeza':
        helm = L.get('helm', '')
        if helm in ('yelmo', 'cuernos'):
            pygame.draw.ellipse(s, hc, (8 * u, 6 * u, 24 * u, 28 * u))
            pygame.draw.rect(s, ol, (11 * u, 17 * u, 18 * u, 3 * u))
            pygame.draw.line(s, shade(hc, 1.3), (20 * u, 7 * u), (20 * u, 16 * u), max(1, int(2 * u)))
            if helm == 'cuernos':
                for sd in (-1, 1):
                    pygame.draw.polygon(s, (230, 220, 200), [(20 * u + sd * 10 * u, 12 * u), (20 * u + sd * 18 * u, 2 * u), (20 * u + sd * 13 * u, 14 * u)])
        elif helm == 'sombrero':
            pygame.draw.ellipse(s, hc, (3 * u, 24 * u, 34 * u, 9 * u))
            pygame.draw.polygon(s, hc, [(12 * u, 27 * u), (28 * u, 27 * u), (22 * u, 4 * u)])
            pygame.draw.line(s, c2, (12 * u, 25 * u), (28 * u, 25 * u), max(1, int(2 * u)))
        elif helm == 'turbante':
            for i in range(3):
                pygame.draw.ellipse(s, shade(hc, 1 - i * 0.08), (8 * u, (10 + i * 7) * u, 24 * u, 10 * u))
            pygame.draw.circle(s, c2, (20 * u, 18 * u), 3 * u)
        elif helm == 'astas':
            pygame.draw.ellipse(s, (90, 120, 70), (8 * u, 16 * u, 24 * u, 10 * u))
            for sd in (-1, 1):
                pygame.draw.lines(s, hc, False, [(20 * u + sd * 6 * u, 18 * u), (20 * u + sd * 12 * u, 8 * u), (20 * u + sd * 16 * u, 4 * u)], max(2, int(3 * u)))
        elif helm == 'velo':
            pygame.draw.polygon(s, hc, [(10 * u, 8 * u), (30 * u, 8 * u), (34 * u, 34 * u), (6 * u, 34 * u)])
            pygame.draw.line(s, c2, (10 * u, 12 * u), (30 * u, 12 * u), max(1, int(2 * u)))
        elif helm == 'capucha':
            pygame.draw.polygon(s, hc, [(20 * u, 3 * u), (34 * u, 22 * u), (30 * u, 35 * u), (10 * u, 35 * u), (6 * u, 22 * u)])
            pygame.draw.ellipse(s, ol, (13 * u, 16 * u, 14 * u, 16 * u))
        else:      # trapo
            pygame.draw.ellipse(s, c1, (8 * u, 12 * u, 24 * u, 16 * u))
            pygame.draw.line(s, shade(c1, 0.7), (28 * u, 20 * u), (35 * u, 30 * u), max(2, int(3 * u)))
    elif sl == 'torso':
        pygame.draw.polygon(s, c1, [(8 * u, 8 * u), (32 * u, 8 * u), (30 * u, 34 * u), (10 * u, 34 * u)])
        pygame.draw.polygon(s, shade(c1, 1.2), [(13 * u, 10 * u), (20 * u, 10 * u), (18 * u, 30 * u), (13 * u, 30 * u)])
        pygame.draw.line(s, c2, (10 * u, 26 * u), (30 * u, 26 * u), max(1, int(2 * u)))
        if L.get('pauldron'):
            for sd in (-1, 1):
                pygame.draw.ellipse(s, L.get('pauldc', (165, 168, 182)), (20 * u + sd * 12 * u - 6 * u, 4 * u, 12 * u, 9 * u))
        if L.get('fur'):
            for i in range(-2, 3):
                pygame.draw.circle(s, (150, 130, 100), (20 * u + i * 5 * u, 8 * u), 3.5 * u)
    elif sl == 'brazos':
        for sd in (-1, 1):
            cx = 20 * u + sd * 8 * u
            pygame.draw.rect(s, L['handc'], (cx - 5 * u, 10 * u, 10 * u, 16 * u), border_radius=int(2 * u))
            pygame.draw.ellipse(s, shade(L['handc'], 0.85), (cx - 6 * u, 24 * u, 12 * u, 10 * u))
            pygame.draw.line(s, c2, (cx - 5 * u, 13 * u), (cx + 5 * u, 13 * u), max(1, int(2 * u)))
    else:
        for sd in (-1, 1):
            cx = 20 * u + sd * 7 * u
            pygame.draw.rect(s, L['legc'], (cx - 4 * u, 6 * u, 8 * u, 22 * u), border_radius=int(2 * u))
            pygame.draw.ellipse(s, L['bootc'], (cx - 5 * u + sd * 2 * u, 26 * u, 12 * u, 8 * u))
    # contorno suave
    m = pygame.mask.from_surface(s)
    for p_ in m.outline():
        s.set_at(p_, ol + (255,))
    _ICONS[key] = s
    return s
