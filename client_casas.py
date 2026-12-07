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


def _shade(c, k):
    return (max(0, min(255, int(c[0] * k))), max(0, min(255, int(c[1] * k))), max(0, min(255, int(c[2] * k))))


def roof_surface(w, h, style, seed):
    """Tejado para una casa de w × h píxeles (muros incluidos). Devuelve (surf, alto_cumbrera, chimenea_x o None)."""
    r = random.Random(seed)
    RW, RH = w + 16, h + 14
    s = pygame.Surface((RW, RH), pygame.SRCALPHA)
    ridge = int(RH * 0.34)
    if style == 'pizarra':
        base = r.choice(PIZARRA)
    elif style == 'junco':
        base = r.choice(JUNCO)
    else:
        base = r.choice(PAJA)
    back, front = _shade(base, 0.72), base
    # vertiente de atrás
    pygame.draw.polygon(s, back, [(7, 2), (RW - 7, 2), (RW - 3, ridge), (3, ridge)])
    # vertiente de delante
    pygame.draw.rect(s, front, (0, ridge, RW, RH - ridge - 3))
    if style == 'pizarra':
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
    if style != 'pizarra':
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


class CasasUI:
    def cs_list(self):
        """Casas con tejado de todos los sitios: [[(L, T, R, B) px, estilo, semilla, ok]] (ok: None hasta comprobarla)."""
        cs = getattr(self, '_cs_houses', None)
        if cs is None:
            cs = []
            try:
                P = mundo.plan()
                # los lugares grandes (pueblos) y los sitios diseñados o de relleno
                sites = [dict(k=k, plan=pl, sx=sx, sy=sy) for (sx, sy, w_, h_, pl, k) in P.structs] + list(P.sites)
            except Exception:
                sites = []
            self._cs_mills = []
            for st in sites:
                for (mx, my) in planos.find(st['plan'], 'X'):
                    self._cs_mills.append([(st['sx'] + mx) * TILE + TILE // 2, (st['sy'] + my) * TILE + TILE // 2, st['k']])
                style = planos.ROOFS.get(st.get('plan'))
                if not style:
                    continue
                for (x0, y0, x1, y1) in planos.houses(st['plan']):
                    X0, Y0, X1, Y1 = st['sx'] + x0, st['sy'] + y0, st['sx'] + x1, st['sy'] + y1
                    cs.append([(X0 * TILE, Y0 * TILE, (X1 + 1) * TILE, (Y1 + 1) * TILE), style, X0 * 7919 + Y0 * 104729, None,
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
        for m in self._cs_mills:
            if abs(m[0] - ox - 640) > 900 or abs(m[1] - oy - 360) > 700:
                continue
            h = self.cs_at(m[0], m[1] + 2 * TILE)
            if h is None:
                continue
            out.append((h[0][3] + 4, 4, (lambda s, ox_, oy_, li, gl, m=m, h=h: self.cs_draw_mill(s, m, h, ox_, oy_))))
        return out

    def cs_draw_mill(self, s, m, h, ox, oy):
        """Aspas del molino sobre el tejado. Las de Brezal están paradas y rotas (el molinero «enfermó»)."""
        L, T, R, B = h[0]
        a_ = getattr(self, '_cs_alpha', {}).get(id(h), 255)
        cx = (L + R) / 2 - ox
        cy = (T + B) / 2 - WALL_H - 18 - oy
        broken = m[2] == 'brezal'
        ang = 0.42 + (0.0 if broken else self.t * 0.6) + math.sin(self.t * 0.7) * (0.015 if broken else 0)
        layer = pygame.Surface((200, 200), pygame.SRCALPHA)
        c0 = 100
        for i in range(4):
            a = ang + i * math.pi / 2
            ca, sa = math.cos(a), math.sin(a)
            ln = 84 if not (broken and i == 2) else 52
            ex, ey = c0 + ca * ln, c0 + sa * ln
            pygame.draw.line(layer, (86, 60, 38), (c0, c0), (ex, ey), 4)
            # la tela de cada aspa (rota en las de Brezal)
            px_, py_ = -sa, ca
            for j in range(6 if not broken else (3 if i % 2 else 5)):
                t0 = 0.3 + j * 0.115
                bx, by = c0 + ca * ln * t0, c0 + sa * ln * t0
                w = 14
                col = (214, 200, 168) if not (broken and j % 3 == 1) else (150, 136, 110)
                pygame.draw.polygon(layer, col, [(bx, by), (bx + ca * 9, by + sa * 9), (bx + ca * 9 + px_ * w, by + sa * 9 + py_ * w),
                                                 (bx + px_ * w, by + py_ * w)])
                pygame.draw.lines(layer, (96, 70, 46), True, [(bx, by), (bx + ca * 9, by + sa * 9), (bx + ca * 9 + px_ * w, by + sa * 9 + py_ * w),
                                                              (bx + px_ * w, by + py_ * w)], 1)
        pygame.draw.circle(layer, (70, 50, 34), (c0, c0), 8)
        pygame.draw.circle(layer, (120, 96, 70), (c0, c0), 4)
        if a_ < 250:
            layer.set_alpha(int(a_))
        s.blit(layer, (cx - c0, cy - c0))

    def cs_draw(self, s, h, ox, oy, lights, glows):
        L, T, R, B = h[0]
        key = id(h)
        got = self._cs_surf.get(key)
        if got is None:
            got = roof_surface(R - L, B - T, h[1], h[2])
            self._cs_surf[key] = got
        surf, ridge, chim = got
        x0, y0 = L - 8 - ox, T - WALL_H - 8 - oy
        # ventanas con luz en la fachada de delante (entre el alero y el suelo)
        self.cs_windows(s, h, ox, oy, lights)
        inside = L - 4 <= self.px <= R + 4 and T - 4 <= self.py <= B + 6
        a = getattr(self, '_cs_alpha', {}).get(key, 255)
        a += ((60 if inside else 255) - a) * 0.18
        self.__dict__.setdefault('_cs_alpha', {})[key] = a
        if a < 250:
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
