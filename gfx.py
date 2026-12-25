# -*- coding: utf-8 -*-
"""Gráficos: terreno por bloques, decoración, entidades, proyectiles, brillos."""
import corrupcion as CO
import math
import random
from collections import OrderedDict
import pygame
from data import *

TAU = math.tau
WHITE = (255, 255, 255)


def shade(c, k):
    return (min(255, max(0, int(c[0] * k))), min(255, max(0, int(c[1] * k))), min(255, max(0, int(c[2] * k))))


def mix(a, b, t):
    return (int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t), int(a[2] + (b[2] - a[2]) * t))


def epoly(cx, cy, rx, ry, ang, n=16):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for i in range(n):
        t = i / n * TAU
        x, y = math.cos(t) * rx, math.sin(t) * ry
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


def rot(x, y, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return x * ca - y * sa, x * sa + y * ca


def pt(cx, cy, ang, fx, sy):
    """Punto local: fx hacia delante, sy a la derecha."""
    ca, sa = math.cos(ang), math.sin(ang)
    return cx + fx * ca - sy * sa, cy + fx * sa + sy * ca


# ------------------------------------------------------------------- brillos
_glow_cache = {}


def glow(radius, color, power=2.0):
    radius = max(2, int(radius))
    key = (radius, color, power)
    s = _glow_cache.get(key)
    if s is None:
        s = pygame.Surface((radius * 2, radius * 2))
        s.fill((0, 0, 0))
        steps = min(radius, 28)
        for i in range(steps, 0, -1):
            r = radius * i / steps
            k = (1 - i / steps) ** power
            k = max(k, 0.0)
            pygame.draw.circle(s, (int(color[0] * k), int(color[1] * k), int(color[2] * k)), (radius, radius), max(1, int(r)))
        if len(_glow_cache) > 900:
            _glow_cache.clear()
        _glow_cache[key] = s
    return s


def qcol(c, q=32):
    return (min(255, c[0] // q * q + q // 2), min(255, c[1] // q * q + q // 2), min(255, c[2] // q * q + q // 2))


def add_glow(surf, x, y, radius, color, power=2.0):
    radius = max(2, int(radius) // 3 * 3)
    g = glow(radius, qcol(color), power)
    surf.blit(g, (x - radius, y - radius), special_flags=pygame.BLEND_ADD)


def max_glow(surf, x, y, radius, color):
    """Luz para el mapa de iluminación: mezcla por máximo (no satura a blanco)."""
    radius = max(2, int(radius) // 3 * 3)
    g = glow(radius, qcol(color), 1.4)
    surf.blit(g, (x - radius, y - radius), special_flags=pygame.BLEND_RGB_MAX)


_puff_cache = {}


def puff(surf, x, y, r, col, alpha):
    r = max(1, int(r))
    a = max(0, min(255, int(alpha) // 16 * 16))
    key = (r, qcol(col, 16), a)
    s = _puff_cache.get(key)
    if s is None:
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*key[1], a), (r, r), r)
        if len(_puff_cache) > 1500:
            _puff_cache.clear()
        _puff_cache[key] = s
    surf.blit(s, (x - r, y - r))


_shadow_cache = {}


NO_SHADOW = False


def shadow(surf, x, y, rx, ry, alpha=70):
    if NO_SHADOW:
        return
    key = (int(rx), int(ry), alpha)
    s = _shadow_cache.get(key)
    if s is None:
        s = pygame.Surface((int(rx * 2) + 2, int(ry * 2) + 2), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (0, 0, 0, alpha), s.get_rect())
        _shadow_cache[key] = s
    surf.blit(s, (x - rx, y - ry))


# =================================================================== terreno
SWAY_DECOR = (D_TUFT, D_REEDS, D_FLOWERS, D_FERN)


class Terrain:
    S = CHUNK * TILE

    def __init__(self, gm):
        self.gm = gm
        self.cache = OrderedDict()
        self.meta = {}
        self.max_cache = 70
        self.dirty = set()

    def invalidate(self, tx, ty):
        for oy in (-2, 0, 2):
            for ox in (-2, 0, 2):
                k = ((tx + ox) // CHUNK, (ty + oy) // CHUNK)
                if k in self.cache:
                    self.dirty.add(k)

    def rebuild_dirty(self, n=2):
        for _ in range(n):
            if not self.dirty:
                return
            k = self.dirty.pop()
            if k in self.cache:
                self.cache[k] = self.render_chunk(*k)

    def tile_rand(self, tx, ty, salt=0):
        h = (tx * 73856093) ^ (ty * 19349663) ^ (salt * 83492791) ^ (self.gm.seed * 2654435761)
        return random.Random(h & 0xffffffff)

    def get(self, cx, cy, build=True):
        k = (cx, cy)
        s = self.cache.get(k)
        if s is not None:
            self.cache.move_to_end(k)
            return s
        if not build:
            return None
        s = self.render_chunk(cx, cy)
        self.cache[k] = s
        if len(self.cache) > self.max_cache:
            old, _ = self.cache.popitem(last=False)
            self.meta.pop(old, None)
        return s

    # ------------------------------------------------------------ alturas (mundo de la historia, 2026-12-09)
    def H(self, tx, ty):
        gm = self.gm
        if not getattr(gm, 'big', False) or not (0 <= tx < gm.w and 0 <= ty < gm.h):
            return 0
        return gm.hgt[ty * gm.w + tx]

    def face_top(self, tx, ty):
        """Si en (tx, ty) cae el acantilado de un escalón del norte, la altura de arriba; si no, 0."""
        h0 = self.H(tx, ty)
        for k in range(1, 9):
            hk = self.H(tx, ty - k)
            if (hk - h0) * 2 >= k:
                return hk
        return 0

    def is_face(self, tx, ty):
        return self.gm.tile(tx, ty) in (T_CLIFF, T_STAIRS) and self.face_top(tx, ty) > 0

    def masonry(self, tx, ty):
        """¿Es (tx, ty) parte de un castillo con alturas propias (planos.HEIGHTS)? Sus escalones son muros de sillería."""
        if not getattr(self.gm, 'big', False):
            return False
        import mundo
        return mundo.plan().hstruct_at(tx, ty, 1) is not None

    def cliff_rock(self, tx, ty):
        if self.masonry(tx, ty):
            return (126, 121, 114)
        b = self.gm.biome[ty * self.gm.w + tx] if 0 <= tx < self.gm.w and 0 <= ty < self.gm.h else B_PLAINS
        return {B_SNOW: (150, 154, 164), B_VOLCANO: (72, 62, 60), B_DESERT: (164, 128, 92), B_CRYSTAL: (98, 88, 118),
                B_CURSED: (88, 82, 92), B_BEACH: (150, 136, 112), B_SWAMP: (92, 88, 74)}.get(b, (112, 104, 94))

    def base_color(self, tx, ty):
        gm = self.gm
        t = gm.tile(tx, ty)
        c = TILE_COLORS[t]
        if t in (T_CLIFF, T_STAIRS):
            if self.face_top(tx, ty):
                c = self.cliff_rock(tx, ty) if t == T_CLIFF else TILE_COLORS[T_STAIRS]
            else:
                b = gm.biome[ty * gm.w + tx] if 0 <= tx < gm.w and 0 <= ty < gm.h else B_PLAINS
                c = TILE_COLORS[BIOMES[b]['ground']] if t == T_CLIFF else TILE_COLORS[T_STAIRS]
                if t == T_CLIFF and self.masonry(tx, ty):
                    c = TILE_COLORS[T_FLOOR]             # el adarve de un castillo: losas
        h = ((tx * 92837111) ^ (ty * 689287499)) & 255
        k = 0.93 + (h / 255) * 0.12
        lv = self.H(tx, ty)
        if lv and t not in (T_DEEP, T_SHALLOW) and not (t in (T_CLIFF, T_STAIRS) and self.face_top(tx, ty)):
            k *= 1 + 0.085 * lv                 # lo alto, más claro: así se lee qué está arriba
            c = (min(255, c[0] + 5 * lv), min(255, c[1] + 4 * lv), min(255, c[2] + 2 * lv))
        if t in (T_DEEP, T_SHALLOW):
            k = 0.97 + (h / 255) * 0.05
            # profundidad: más oscuro lejos de la costa
            if t == T_DEEP:
                near = 0
                for oy in (-2, 0, 2):
                    for ox in (-2, 0, 2):
                        if gm.tile(tx + ox, ty + oy) not in (T_DEEP,):
                            near += 1
                k *= 0.82 + near * 0.05
        if getattr(gm, 'big', False):
            c = CO.ground(c, t, tx, ty)            # el mundo podrido (corrupcion.py)
        return shade(c, k)

    def render_chunk(self, cx, cy):
        gm = self.gm
        N = CHUNK
        S = self.S
        M = 2
        small = pygame.Surface((N + M * 2, N + M * 2))
        for j in range(-M, N + M):
            for i in range(-M, N + M):
                small.set_at((i + M, j + M), self.base_color(cx * N + i, cy * N + j))
        # smoothscale lleva el píxel x de destino al x·(n−1)/m de origen: con m = TILE·(n−1) cada centro de casilla cae en
        # su sitio (desplazado media casilla) y los bordes de un bloque casan con los del de al lado
        n_ = N + M * 2
        big = pygame.transform.smoothscale(small, ((n_ - 1) * TILE, (n_ - 1) * TILE))
        surf = pygame.Surface((S, S))
        surf.blit(big, (-M * TILE + TILE // 2, -M * TILE + TILE // 2))
        water, lava, lights, fires = [], [], [], []
        # detalles de suelo
        for j in range(N):
            for i in range(N):
                tx, ty = cx * N + i, cy * N + j
                t = gm.tile(tx, ty)
                x0, y0 = i * TILE, j * TILE
                self.tile_detail(surf, t, tx, ty, x0, y0)
                if t in (T_SHALLOW, T_DEEP):
                    water.append((tx, ty, t))
                elif t == T_LAVA:
                    lava.append((tx, ty))
        # montañas: se dibujan de pie (gfx34.rock_strips); aquí solo una base oscura
        RC = TILE_COLORS[T_ROCK]
        def rock_col(tx, ty):
            nb = [self.gm.biome[min(self.gm.h - 1, max(0, ty + oy)) * self.gm.w + min(self.gm.w - 1, max(0, tx + ox))] for ox, oy in ((-3, 0), (3, 0), (0, 3), (0, -3))]
            if B_SNOW in nb:
                return (150, 152, 160)
            if B_VOLCANO in nb:
                return (70, 62, 60)
            if B_DESERT in nb:
                return (150, 120, 90)
            if B_CRYSTAL in nb or B_CURSED in nb:
                return (92, 84, 100)
            return RC
        self._rock_col = rock_col
        for j in range(N):
            for i in range(N):
                if gm.tile(cx * N + i, cy * N + j) == T_ROCK:
                    pygame.draw.rect(surf, shade(rock_col(cx * N + i, cy * N + j), 0.45), (i * TILE, j * TILE, TILE, TILE))
        # decoración (incluye márgenes para copas que cruzan bloques)
        live, trees, talls = [], [], []
        self._live = (live, trees, cx * S, cy * S)
        for j in range(-3, N + 3):
            for i in range(-3, N + 3):
                tx, ty = cx * N + i, cy * N + j
                if not (0 <= tx < gm.w and 0 <= ty < gm.h):
                    continue
                d = gm.decor[ty * gm.w + tx]
                if d == D_GIANTTREE and not (0 <= i < N and 0 <= j < N):
                    # la sombra de las copas gigantes de los bloques de al lado también cae en este
                    r = self.tile_rand(tx, ty, 7)
                    ddx, ddy = r.randint(-5, 5), r.randint(-5, 5)
                    x0, y0 = i * TILE + TILE // 2, j * TILE + TILE // 2
                    shadow(surf, x0 + ddx + 10, y0 + ddy + 4, 62, 26, 70)
                    shadow(surf, x0 + ddx + 4, y0 + ddy + 2, 22, 9, 90)
                    continue
                if d:
                    x0, y0 = i * TILE + TILE // 2, j * TILE + TILE // 2
                    if d in SWAY_DECOR:
                        if 0 <= i < N and 0 <= j < N:
                            self.live_decor(d, tx, ty, x0, y0)
                        continue
                    if d in gfx34.TALL_DECOR:
                        if 0 <= i < N and 0 <= j < N:
                            r = self.tile_rand(tx, ty, 7)
                            ddx, ddy = (r.randint(-5, 5), r.randint(-5, 5)) if d not in VILLAGE_DECOR else (0, 0)
                            talls.append((cx * S + x0 + ddx, cy * S + y0 + ddy, gfx34.decor_variant(
                                r, d, gm.biome[ty * gm.w + tx], CO.bucket(tx, ty) if getattr(gm, 'big', False) else 0)))
                            if d == D_GIANTTREE:
                                # la sombra de la copa: grande y suave, desplazada como las demás
                                shadow(surf, x0 + ddx + 10, y0 + ddy + 4, 62, 26, 70)
                                shadow(surf, x0 + ddx + 4, y0 + ddy + 2, 22, 9, 90)
                            elif d in (D_TREE, D_BIGTREE, D_PINE, D_SNOWPINE, D_BOULDER, D_PILLAR, D_STATUE):
                                shadow(surf, x0 + ddx + 4, y0 + ddy + 2, 15 if d != D_BIGTREE else 26, 7 if d != D_BIGTREE else 11, 80)
                    else:
                        self.draw_decor(surf, d, tx, ty, x0, y0, inside=0 <= i < N and 0 <= j < N)
                    if 0 <= i < N and 0 <= j < N:
                        if d == D_CRYSTAL:
                            lights.append((tx * TILE + 16, ty * TILE + 16, 90, (160, 90, 255)))
                        elif d == D_GLOWSHROOM:
                            lights.append((tx * TILE + 16, ty * TILE + 16, 70, (60, 220, 200)))
                        elif d == D_LAMP:
                            lights.append((tx * TILE + 22, ty * TILE - 30, 110, (255, 190, 110)))
                        elif d == D_HEARTH:
                            lights.append((tx * TILE + 16, ty * TILE + 4, 150, (255, 160, 80)))
                        elif d == D_ALTAR:
                            lights.append((tx * TILE + 16, ty * TILE - 10, 90, (255, 210, 150)))
                        elif d == D_CANDLES:
                            lights.append((tx * TILE + 16, ty * TILE - 26, 120, (255, 200, 120)))
                        elif d == D_WAX:
                            lights.append((tx * TILE + 17, ty * TILE - 14, 46, (255, 214, 140)))
                        elif d == D_VAT:
                            lights.append((tx * TILE + 16, ty * TILE + 2, 110, (255, 150, 70)))
                        elif d == D_CAMPFIRE:
                            fires.append((tx * TILE + 16, ty * TILE + 16))
        self._live = None
        talls.sort(key=lambda q: q[1])
        walls = gfx34.wall_strips(gm, cx, cy, self.tile_rand) + gfx34.rock_strips(gm, cx, cy, self.tile_rand, rock_col)
        self.meta[(cx, cy)] = (water, lava, lights, fires, live, trees, talls, walls)
        return surf.convert() if pygame.display.get_init() and pygame.display.get_surface() else surf

    def cliff_detail(self, s, t, tx, ty, x0, y0):
        """Acantilado (de frente, al sur de un escalón), reborde (a los lados y detrás) y escalones."""
        gm = self.gm
        r = self.tile_rand(tx, ty, 41)
        top = self.face_top(tx, ty)
        if top:
            up = 0
            while up < 8 and self.is_face(tx, ty - up - 1):
                up += 1
            dn = 0
            while dn < 8 and self.is_face(tx, ty + dn + 1):
                dn += 1
            n = up + dn + 1
            f0, f1 = up / n, (up + 1) / n                  # qué trozo del acantilado es esta casilla (0 arriba, 1 abajo)
            rc = self.cliff_rock(tx, ty)
            if t == T_CLIFF and self.masonry(tx, ty):
                self.ashlar(s, tx, ty, x0, y0, rc, up, dn, f0)
                return
            if t == T_STAIRS:
                # escalones tallados en la roca
                pygame.draw.rect(s, shade(rc, 0.62), (x0, y0, TILE, TILE))
                sc = TILE_COLORS[T_STAIRS]
                for k in range(4):
                    yy = y0 + k * 8
                    pygame.draw.rect(s, shade(sc, 0.95 + 0.08 * (k % 2) - 0.12 * f0), (x0 + 1, yy, TILE - 2, 8))
                    pygame.draw.line(s, shade(sc, 1.25), (x0 + 1, yy), (x0 + TILE - 2, yy), 1)
                    pygame.draw.line(s, shade(sc, 0.6), (x0 + 1, yy + 7), (x0 + TILE - 2, yy + 7), 1)
                for side in (0, 1):
                    nb = tx + (1 if side else -1)
                    if gm.tile(nb, ty) == T_CLIFF:
                        xx = x0 + (TILE - 2 if side else 0)
                        pygame.draw.line(s, shade(rc, 0.45), (xx, y0), (xx, y0 + TILE), 2)
            else:
                for k in range(4):                         # degradado: arriba más claro, abajo en sombra
                    fk = f0 + (f1 - f0) * (k + 0.5) / 4
                    pygame.draw.rect(s, shade(rc, 1.02 - 0.42 * fk), (x0, y0 + k * 8, TILE, 8))
                # grietas verticales que siguen de una casilla a otra
                cr = random.Random((tx * 7919) & 0xffffffff)
                for _ in range(2):
                    xx = x0 + cr.randint(3, 28)
                    pygame.draw.line(s, shade(rc, 0.55 - 0.2 * f0), (xx, y0), (xx + r.randint(-2, 2), y0 + TILE), 1)
                # estratos y caras de la roca
                for _ in range(r.randint(1, 3)):
                    xx, yy, ww = x0 + r.randint(0, 20), y0 + r.randint(3, 28), r.randint(6, 14)
                    pygame.draw.line(s, shade(rc, 1.15 - 0.4 * f0), (xx, yy), (xx + ww, yy + r.randint(-1, 1)), 1)
                if r.random() < 0.35:
                    xx, yy = x0 + r.randint(2, 20), y0 + r.randint(2, 18)
                    pygame.draw.polygon(s, shade(rc, 1.1 - 0.35 * f0), [(xx, yy), (xx + 9, yy + 2), (xx + 7, yy + 11), (xx - 1, yy + 8)])
                if r.random() < 0.15 and gm.biome[ty * gm.w + tx] not in (B_DESERT, B_VOLCANO, B_SNOW):
                    pygame.draw.circle(s, (70, 104, 54), (x0 + r.randint(4, 28), y0 + r.randint(4, 28)), r.randint(2, 4))   # musgo
            if up == 0:
                # arriba: la hierba del escalón cuelga sobre el borde
                gc = self.base_color(tx, ty - 1)
                pts = [(x0, y0)]
                for k in range(5):
                    pts.append((x0 + k * 8 + 4, y0 + r.randint(3, 7)))
                pts += [(x0 + TILE, y0)]
                pygame.draw.polygon(s, gc, pts)
                pygame.draw.lines(s, shade(gc, 0.7), False, pts[1:-1], 1)
                pygame.draw.line(s, shade(gc, 1.2), (x0, y0), (x0 + TILE, y0), 1)
            for side in (-1, 1):
                if not self.is_face(tx + side, ty) and self.H(tx + side, ty) < top:
                    # el final del acantilado: la esquina de la roca
                    xx = x0 if side < 0 else x0 + TILE - 6
                    for k in range(6):
                        f = (k if side > 0 else 5 - k) / 5
                        pygame.draw.line(s, shade(rc, 0.85 - 0.3 * f), (xx + k, y0), (xx + k, y0 + TILE - 1), 1)
            if dn == 0:
                # al pie: piedras sueltas y la sombra en el suelo
                pygame.draw.rect(s, shade(rc, 0.42), (x0, y0 + TILE - 4, TILE, 4))
                for _ in range(r.randint(1, 3)):
                    xx = x0 + r.randint(3, 28)
                    pygame.draw.ellipse(s, shade(rc, 0.85), (xx - 3, y0 + TILE - 5, r.randint(5, 8), 4))
            return
        # reborde o rampa: el suelo de arriba con piedras hacia el lado que baja
        h0 = self.H(tx, ty)
        rc = self.cliff_rock(tx, ty)
        sides = [(ox, oy) for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1)) if self.H(tx + ox, ty + oy) < h0]
        if t == T_CLIFF and self.masonry(tx, ty):
            # el pretil del adarve o de la terraza: un murete con almenas hacia el lado que baja
            gc = self.base_color(tx, ty)
            for (ox, oy) in sides:
                if ox:
                    xs = x0 + TILE - 9 if ox > 0 else x0
                    pygame.draw.rect(s, shade(rc, 0.8), (xs, y0, 9, TILE))
                    pygame.draw.line(s, shade(rc, 1.2), (xs + (0 if ox > 0 else 8), y0), (xs + (0 if ox > 0 else 8), y0 + TILE - 1), 1)
                    for k in range(0, TILE, 12):
                        pygame.draw.rect(s, shade(rc, 1.05), (xs + 1, y0 + k + 1, 7, 7))
                        pygame.draw.rect(s, shade(rc, 0.6), (xs + 1, y0 + k + 1, 7, 7), 1)
                elif oy < 0:
                    pygame.draw.rect(s, shade(rc, 0.8), (x0, y0, TILE, 9))
                    pygame.draw.line(s, shade(rc, 1.2), (x0, y0 + 8), (x0 + TILE - 1, y0 + 8), 1)
                    for k in range(0, TILE, 12):
                        pygame.draw.rect(s, shade(rc, 1.05), (x0 + k + 1, y0 + 1, 7, 7))
                        pygame.draw.rect(s, shade(rc, 0.6), (x0 + k + 1, y0 + 1, 7, 7), 1)
                else:
                    pygame.draw.rect(s, shade(rc, 0.85), (x0, y0 + TILE - 10, TILE, 10))
                    pygame.draw.line(s, shade(gc, 1.2), (x0, y0 + TILE - 11), (x0 + TILE, y0 + TILE - 11), 2)
            return
        if t == T_STAIRS:
            sc = TILE_COLORS[T_STAIRS]
            pygame.draw.rect(s, shade(sc, 0.9), (x0, y0, TILE, TILE))
            vert = any(oy == 0 for ox, oy in sides)
            for k in range(4):
                if vert:
                    pygame.draw.line(s, shade(sc, 0.62), (x0 + k * 8 + 7, y0 + 1), (x0 + k * 8 + 7, y0 + TILE - 2), 1)
                    pygame.draw.line(s, shade(sc, 1.22), (x0 + k * 8, y0 + 1), (x0 + k * 8, y0 + TILE - 2), 1)
                else:
                    pygame.draw.line(s, shade(sc, 0.62), (x0 + 1, y0 + k * 8 + 7), (x0 + TILE - 2, y0 + k * 8 + 7), 1)
                    pygame.draw.line(s, shade(sc, 1.22), (x0 + 1, y0 + k * 8), (x0 + TILE - 2, y0 + k * 8), 1)
            return
        gc = self.base_color(tx, ty)
        for (ox, oy) in sides:
            if ox:
                # el costado del escalón: roca que baja, vista de lado, con el borde de hierba arriba
                w_ = 11
                xs = x0 + TILE - w_ if ox > 0 else x0
                for k in range(w_):
                    u = k / (w_ - 1)
                    f = u if ox > 0 else 1 - u                 # 0 junto a la hierba, 1 en el borde
                    pygame.draw.line(s, shade(rc, 1.0 - 0.45 * f), (xs + k, y0), (xs + k, y0 + TILE - 1), 1)
                ex = xs if ox > 0 else xs + w_ - 1
                pygame.draw.line(s, shade(gc, 1.18), (ex, y0), (ex, y0 + TILE - 1), 2)
                if r.random() < 0.6:
                    yy = y0 + r.randint(4, 26)
                    pygame.draw.line(s, shade(rc, 0.55), (xs + 2, yy), (xs + w_ - 3, yy + r.randint(-2, 2)), 1)
            elif oy < 0:
                # detrás: el canto del escalón, con luz
                pygame.draw.rect(s, shade(rc, 0.75), (x0, y0, TILE, 4))
                pygame.draw.line(s, shade(gc, 1.3), (x0, y0 + 4), (x0 + TILE, y0 + 4), 2)
            else:
                # delante, sobre el agua: la roca cae
                for k in range(9):
                    pygame.draw.line(s, shade(rc, 0.95 - 0.05 * k), (x0, y0 + TILE - 9 + k), (x0 + TILE, y0 + TILE - 9 + k), 1)
                pygame.draw.line(s, shade(gc, 1.2), (x0, y0 + TILE - 10), (x0 + TILE, y0 + TILE - 10), 2)
        if r.random() < 0.3:
            xx, yy = x0 + r.randint(8, 24), y0 + r.randint(8, 24)
            pygame.draw.ellipse(s, shade(rc, 0.9), (xx - 4, yy - 3, 8, 6))

    def ashlar(self, s, tx, ty, x0, y0, rc, up, dn, f0):
        """Muro de sillería (la cara de un escalón dentro de un castillo): hiladas de sillares a matajunta, más oscuro abajo;
        arriba, el parapeto con sus almenas; abajo, el zócalo."""
        r = self.tile_rand(tx, ty, 43)
        n = up + dn + 1
        for k in range(4):
            fk = (up + (k + 0.5) / 4) / n
            yy = y0 + k * 8
            row = (ty * 4 + k)
            pygame.draw.rect(s, shade(rc, 1.04 - 0.38 * fk), (x0, yy, TILE, 8))
            pygame.draw.line(s, shade(rc, 0.55 - 0.15 * fk), (x0, yy + 7), (x0 + TILE - 1, yy + 7), 1)
            off = 0 if row % 2 else 8
            for xx in range(x0 - 16 + off + (tx * 32) % 16, x0 + TILE, 16):
                if x0 <= xx < x0 + TILE:
                    pygame.draw.line(s, shade(rc, 0.55 - 0.15 * fk), (xx, yy), (xx, yy + 7), 1)
                    if xx + 1 < x0 + TILE:
                        pygame.draw.line(s, shade(rc, 1.18 - 0.3 * fk), (xx + 1, yy), (xx + 1, yy + 6), 1)
            if r.random() < 0.12:
                xx = x0 + r.randint(2, 22)
                pygame.draw.rect(s, shade(rc, 0.85 - 0.2 * fk), (xx, yy + 1, r.randint(5, 9), 5))      # un sillar más oscuro
        if r.random() < 0.08 and dn > 0:
            pygame.draw.line(s, (78, 108, 60), (x0 + r.randint(4, 28), y0), (x0 + r.randint(4, 28), y0 + TILE), 2)   # hiedra
        if up == 0:
            # el parapeto: almenas y troneras
            pygame.draw.rect(s, shade(rc, 1.12), (x0, y0, TILE, 6))
            for k in range(0, TILE, 16):
                xx = x0 + k + (tx * 32) % 16 // 2
                pygame.draw.rect(s, shade(rc, 0.35), (xx + 5, y0, 6, 4))
            pygame.draw.line(s, shade(rc, 1.35), (x0, y0), (x0 + TILE - 1, y0), 1)
            pygame.draw.line(s, shade(rc, 0.6), (x0, y0 + 6), (x0 + TILE - 1, y0 + 6), 1)
        if dn == 0:
            pygame.draw.rect(s, shade(rc, 0.45), (x0, y0 + TILE - 5, TILE, 5))           # el zócalo
            pygame.draw.line(s, shade(rc, 0.75), (x0, y0 + TILE - 5), (x0 + TILE - 1, y0 + TILE - 5), 1)
        for side in (-1, 1):
            if not self.is_face(tx + side, ty) and self.H(tx + side, ty) < self.face_top(tx, ty):
                xx = x0 if side < 0 else x0 + TILE - 5
                pygame.draw.rect(s, shade(rc, 0.7 if side > 0 else 0.92), (xx, y0, 5, TILE))     # la esquina del muro

    def tile_detail(self, s, t, tx, ty, x0, y0):
        gm = self.gm
        r = self.tile_rand(tx, ty)
        C = TILE_COLORS[t]
        rot = 0.0
        if getattr(gm, 'big', False):
            C = CO.ground(C, t, tx, ty)
            rot = CO.at(tx, ty)
        if t in (T_CLIFF, T_STAIRS):
            self.cliff_detail(s, t, tx, ty, x0, y0)
            return
        if getattr(gm, 'big', False):
            # sombra al pie de los escalones de al lado (a la derecha y a la izquierda) y del de arriba
            h0 = self.H(tx, ty)
            if self.H(tx - 1, ty) > h0:
                sh = pygame.Surface((12, TILE), pygame.SRCALPHA)
                for k in range(12):
                    pygame.draw.line(sh, (0, 0, 0, 80 - k * 6), (k, 0), (k, TILE))
                s.blit(sh, (x0, y0))
            if self.H(tx + 1, ty) > h0:
                sh = pygame.Surface((6, TILE), pygame.SRCALPHA); sh.fill((0, 0, 0, 35)); s.blit(sh, (x0 + TILE - 6, y0))
            if self.is_face(tx, ty - 1) or (self.H(tx, ty - 1) > h0 and gm.tile(tx, ty - 1) == T_CLIFF):
                sh = pygame.Surface((TILE, 14), pygame.SRCALPHA)
                for k in range(14):
                    pygame.draw.line(sh, (0, 0, 0, 90 - k * 6), (0, k), (TILE, k))
                s.blit(sh, (x0, y0))
        if t in (T_GRASS, T_FOREST, T_SWAMP):
            for _ in range(r.randint(2, 5)):
                x, y = x0 + r.randint(2, 29), y0 + r.randint(4, 30)
                c = shade(C, r.uniform(0.7, 1.3))
                pygame.draw.line(s, c, (x, y), (x + r.randint(-2, 2), y - r.randint(3, 6)), 1)
            if t == T_SWAMP and r.random() < 0.2:
                pygame.draw.ellipse(s, shade(C, 0.75), (x0 + r.randint(0, 14), y0 + r.randint(0, 18), r.randint(10, 18), r.randint(6, 10)))
            if rot > 0.3 and r.random() < rot * 0.8:
                # hierba seca: matas pajizas, tumbadas
                x, y = x0 + r.randint(3, 27), y0 + r.randint(8, 28)
                dry = (140, 124, 84) if rot < 0.7 else (104, 96, 80)
                for k_ in range(3):
                    pygame.draw.line(s, shade(dry, r.uniform(0.8, 1.1)), (x + k_ * 2, y), (x + k_ * 2 + r.randint(2, 5), y - r.randint(2, 4)), 1)
            if rot > 0.6 and r.random() < (rot - 0.6) * 0.5:
                # tierra pelada, con grietas
                x, y = x0 + r.randint(4, 26), y0 + r.randint(4, 26)
                pygame.draw.ellipse(s, shade(C, 0.82), (x - 7, y - 4, 14, 8))
                pygame.draw.line(s, shade(C, 0.6), (x - 5, y), (x + r.randint(-2, 6), y + r.randint(-3, 3)), 1)
        elif t in (T_SAND, T_DESERT):
            if r.random() < 0.5:
                y = y0 + r.randint(6, 26)
                pts = [(x0 + k * 4, y + math.sin((tx * 32 + x0 + k * 4) * 0.2) * 2) for k in range(9)]
                pygame.draw.lines(s, shade(C, 0.9), False, pts, 1)
            for _ in range(r.randint(0, 3)):
                s.set_at((x0 + r.randint(0, 31), y0 + r.randint(0, 31)), shade(C, r.uniform(0.75, 1.15)))
        elif t == T_SNOW:
            for _ in range(r.randint(0, 3)):
                s.set_at((x0 + r.randint(0, 31), y0 + r.randint(0, 31)), (255, 255, 255))
            if r.random() < 0.15:
                pygame.draw.ellipse(s, shade(C, 0.94), (x0 + r.randint(0, 10), y0 + r.randint(0, 20), 20, 8))
        elif t == T_ICE:
            if r.random() < 0.5:
                a = r.uniform(0, math.pi)
                pygame.draw.line(s, (220, 240, 255), (x0 + 16 - math.cos(a) * 12, y0 + 16 - math.sin(a) * 12), (x0 + 16 + math.cos(a) * 12, y0 + 16 + math.sin(a) * 12), 1)
        elif t == T_ASH:
            for _ in range(r.randint(1, 4)):
                s.set_at((x0 + r.randint(0, 31), y0 + r.randint(0, 31)), shade(C, r.uniform(0.5, 0.8)))
            if r.random() < 0.06:
                x, y = x0 + r.randint(4, 28), y0 + r.randint(4, 28)
                pts = [(x, y)]
                for _ in range(3):
                    x += r.randint(-6, 6); y += r.randint(-6, 6)
                    pts.append((x, y))
                pygame.draw.lines(s, (200, 70, 20), False, pts, 1)
        elif t == T_CRYSTAL:
            for _ in range(r.randint(0, 3)):
                s.set_at((x0 + r.randint(0, 31), y0 + r.randint(0, 31)), (200, 160, 255))
        elif t == T_CURSED:
            if r.random() < 0.1:
                x, y = x0 + r.randint(4, 28), y0 + r.randint(4, 28)
                pygame.draw.line(s, (80, 50, 100), (x, y), (x + r.randint(-8, 8), y + r.randint(-8, 8)), 1)
            for _ in range(r.randint(0, 2)):
                s.set_at((x0 + r.randint(0, 31), y0 + r.randint(0, 31)), shade(C, 0.6))
        elif t == T_SHALLOW:
            if r.random() < 0.3:
                pygame.draw.ellipse(s, shade(C, 1.12), (x0 + r.randint(0, 16), y0 + r.randint(0, 24), 12, 4), 1)
        elif t == T_WALL:
            pygame.draw.rect(s, C, (x0, y0, TILE, TILE))
            for row in range(4):
                yy = y0 + row * 8
                off = 8 if row % 2 else 0
                pygame.draw.line(s, shade(C, 0.7), (x0, yy), (x0 + TILE, yy), 1)
                for xx in range(x0 + off, x0 + TILE, 16):
                    pygame.draw.line(s, shade(C, 0.7), (xx, yy), (xx, yy + 8), 1)
            pygame.draw.line(s, shade(C, 1.35), (x0, y0 + 1), (x0 + TILE, y0 + 1), 2)
            if gm.tile(tx, ty + 1) != T_WALL:
                pygame.draw.rect(s, shade(C, 0.5), (x0, y0 + TILE - 7, TILE, 7))
            if r.random() < 0.2:
                pygame.draw.circle(s, (60, 90, 50), (x0 + r.randint(4, 28), y0 + r.randint(4, 28)), r.randint(2, 5))
        elif t == T_FLOOR:
            pygame.draw.rect(s, shade(C, r.uniform(0.92, 1.05)), (x0, y0, TILE, TILE))
            pygame.draw.rect(s, shade(C, 0.72), (x0, y0, TILE, TILE), 1)
            pygame.draw.line(s, shade(C, 0.72), (x0 + 16, y0), (x0 + 16, y0 + 16), 1)
            pygame.draw.line(s, shade(C, 0.72), (x0, y0 + 16), (x0 + TILE, y0 + 16), 1)
            if r.random() < 0.15:
                pygame.draw.line(s, shade(C, 0.6), (x0 + r.randint(0, 31), y0 + r.randint(0, 31)), (x0 + r.randint(0, 31), y0 + r.randint(0, 31)), 1)
            if r.random() < 0.08:
                pygame.draw.circle(s, (70, 100, 60), (x0 + r.randint(4, 28), y0 + r.randint(4, 28)), r.randint(3, 6))
        elif t == T_ROAD:
            for _ in range(r.randint(1, 4)):
                pygame.draw.circle(s, shade(C, r.uniform(0.75, 1.2)), (x0 + r.randint(2, 29), y0 + r.randint(2, 29)), r.randint(1, 2))
        elif t == T_BRIDGE:
            horiz = gm.tile(tx - 1, ty) in (T_BRIDGE, T_ROAD) or gm.tile(tx + 1, ty) in (T_BRIDGE, T_ROAD)
            pygame.draw.rect(s, C, (x0, y0, TILE, TILE))
            for k in range(4):
                if horiz:
                    pygame.draw.rect(s, shade(C, 0.8 + 0.1 * (k % 2)), (x0 + k * 8, y0, 7, TILE))
                else:
                    pygame.draw.rect(s, shade(C, 0.8 + 0.1 * (k % 2)), (x0, y0 + k * 8, TILE, 7))
        elif t == T_LAVA:
            pygame.draw.rect(s, (200, 60, 10), (x0, y0, TILE, TILE))
            for _ in range(3):
                x, y = x0 + r.randint(0, 31), y0 + r.randint(0, 31)
                pygame.draw.circle(s, (255, 170, 40), (x, y), r.randint(2, 6))
            for oy, ox in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if gm.tile(tx + ox, ty + oy) != T_LAVA:
                    if oy == -1:
                        pygame.draw.rect(s, (60, 30, 20), (x0, y0, TILE, 4))
                    elif oy == 1:
                        pygame.draw.rect(s, (60, 30, 20), (x0, y0 + TILE - 4, TILE, 4))
                    elif ox == -1:
                        pygame.draw.rect(s, (60, 30, 20), (x0, y0, 4, TILE))
                    else:
                        pygame.draw.rect(s, (60, 30, 20), (x0 + TILE - 4, y0, 4, TILE))
        # sombra proyectada por muros/rocas
        if t not in (T_WALL, T_ROCK) and gm.tile(tx, ty - 1) == T_WALL:
            sh = pygame.Surface((TILE, 10), pygame.SRCALPHA)
            sh.fill((0, 0, 0, 70))
            s.blit(sh, (x0, y0))

    def live_decor(self, d, tx, ty, x, y):
        """Hierba, juncos y flores: no se hornean en el bloque; se guardan para dibujarlos cada fotograma meciéndose."""
        live, trees, X0, Y0 = self._live
        r = self.tile_rand(tx, ty, 7)
        x += r.randint(-5, 5) + X0
        y += r.randint(-5, 5) + Y0
        blades = []
        if d == D_TUFT:
            C = TILE_COLORS.get(self.gm.tiles[ty * self.gm.w + tx], (80, 130, 60))
            for k in range(r.randint(3, 6)):
                blades.append((r.randint(-8, 8), 5, r.randint(-4, 4), r.randint(5, 11), shade(C, r.uniform(0.6, 1.4)), 1, None))
        elif d == D_REEDS:
            for k in range(r.randint(4, 7)):
                blades.append((r.randint(-9, 9), 6, r.randint(-2, 2), r.randint(12, 20), (80, 110, 50), 1, (110, 70, 40)))
        elif d == D_FERN:
            # helecho: frondas largas que salen del centro y se abren
            cg = r.choice([(52, 108, 50), (62, 120, 46), (44, 96, 56)])
            for k in range(r.randint(5, 8)):
                a = -math.pi / 2 + r.uniform(-1.2, 1.2)
                h = r.randint(9, 15)
                blades.append((0, 4, int(math.cos(a) * h * 1.1), int(-math.sin(a) * h * 0.8), shade(cg, r.uniform(0.8, 1.2)), 2,
                               shade(cg, 1.3)))
        elif d == D_FLOWERS:
            cols = [(240, 230, 90), (240, 120, 160), (180, 140, 255), (255, 255, 255), (255, 150, 60)]
            c = r.choice(cols)
            for k in range(r.randint(3, 6)):
                blades.append((r.randint(-10, 10), r.randint(0, 10), r.randint(-2, 2), r.randint(5, 10), (70, 120, 55), 1, c))
        if getattr(self.gm, 'big', False):
            v = CO.at(tx, ty)
            if v > 0.1:
                # el mundo podrido (corrupcion.py): la hierba se seca y las flores se mueren (sin flor, tallos pardos)
                z = CO.zone_cell(tx, ty)
                dead_flower = d == D_FLOWERS and r.random() < v * 1.1
                blades = [(a, b_, c_, e, CO.rot_color(col, min(1.0, v * 1.25), z), wd,
                           None if dead_flower else (CO.rot_color(tip, v * 0.8, z) if tip and d != D_FLOWERS else tip))
                          for (a, b_, c_, e, col, wd, tip) in blades]
        live.append((x, y, d, blades))

    def stair_decor(self, s, d, tx, ty, x0, y0):
        """Escalera a otra planta (plantas.py): la que baja es una boca oscura con peldaños que se hunden hacia el norte; la que
        sube, peldaños que van aclarándose hacia arriba. Con murete a los lados donde acaba la escalera."""
        gm = self.gm
        st = (150, 140, 124)
        same = lambda ox: gm.decor[ty * gm.w + tx + ox] == d
        if d == D_STAIR_DN:
            pygame.draw.rect(s, (8, 7, 10), (x0, y0, TILE, TILE))
            for k in range(5):                       # de abajo (cerca, claro) a arriba (lejos, a oscuras)
                f = 1 - k / 5
                yy = y0 + TILE - (k + 1) * 6
                pygame.draw.rect(s, shade(st, 0.25 + 0.7 * f), (x0, yy, TILE, 5))
                pygame.draw.line(s, shade(st, 0.35 + 0.85 * f), (x0, yy), (x0 + TILE - 1, yy), 1)
            dk = pygame.Surface((TILE, 14), pygame.SRCALPHA)
            for k in range(14):
                pygame.draw.line(dk, (0, 0, 0, 220 - k * 15), (0, k), (TILE, k))
            s.blit(dk, (x0, y0))
        else:
            for k in range(5):                       # de abajo (sombra) a arriba (luz)
                f = k / 4
                yy = y0 + TILE - (k + 1) * 6 - 2
                pygame.draw.rect(s, shade(st, 0.7 + 0.45 * f), (x0, yy, TILE, 6))
                pygame.draw.line(s, shade(st, 0.9 + 0.5 * f), (x0, yy), (x0 + TILE - 1, yy), 1)
                pygame.draw.line(s, shade(st, 0.45), (x0, yy + 5), (x0 + TILE - 1, yy + 5), 1)
            pygame.draw.rect(s, shade(st, 0.55), (x0, y0 + TILE - 2, TILE, 2))
        for side in (-1, 1):
            if not same(side):
                xx = x0 if side < 0 else x0 + TILE - 5
                pygame.draw.rect(s, shade(st, 0.62), (xx, y0, 5, TILE))
                pygame.draw.line(s, shade(st, 1.15), (xx + (4 if side < 0 else 0), y0), (xx + (4 if side < 0 else 0), y0 + TILE - 1), 1)

    def draw_decor(self, s, d, tx, ty, x, y, inside=False):
        if d == D_MILLBASE:
            return
        if d == D_COBBLE:
            import gfx_pueblo
            s.blit(gfx_pueblo.cobble(tx * 7 + ty * 13), (x - TILE // 2, y - TILE // 2))
            return
        if d in (D_STAIR_DN, D_STAIR_UP):
            self.stair_decor(s, d, tx, ty, x - TILE // 2, y - TILE // 2)
            return
        if d == D_RUG:
            import gfx_pueblo
            gm = self.gm
            no = lambda dx, dy: gm.decor[(ty + dy) * gm.w + tx + dx] != D_RUG
            s.blit(gfx_pueblo.rug((no(0, -1), no(0, 1), no(-1, 0), no(1, 0))), (x - TILE // 2, y - TILE // 2))
            return
        r = self.tile_rand(tx, ty, 7)
        x += r.randint(-5, 5)
        y += r.randint(-5, 5)
        b = self.gm.biome[ty * self.gm.w + tx]
        if d in (D_TREE, D_BIGTREE):
            R = r.randint(17, 23) if d == D_TREE else r.randint(32, 40)
            base = (50, 110, 45) if b != B_FOREST else (36, 88, 40)
            if b == B_CURSED:
                base = (60, 60, 50)
            if r.random() < 0.15 and b == B_PLAINS:
                base = (150, 120, 40)
            if inside and getattr(self, '_live', None):
                lv = self._live
                lv[1].append((x + lv[2], y + lv[3], R, base))
            shadow(s, x + 7, y + 9, R, R * 0.8, 80)
            pygame.draw.circle(s, (70, 50, 30), (x, y + 4), max(4, R // 4))
            pygame.draw.circle(s, shade(base, 0.7), (x, y), R)
            for k in range(6):
                a = k / 6 * TAU + r.random()
                pygame.draw.circle(s, shade(base, r.uniform(0.82, 1.0)), (int(x + math.cos(a) * R * 0.45), int(y + math.sin(a) * R * 0.45)), int(R * 0.55))
            pygame.draw.circle(s, shade(base, 1.15), (int(x - R * 0.25), int(y - R * 0.3)), int(R * 0.5))
            pygame.draw.circle(s, shade(base, 1.35), (int(x - R * 0.35), int(y - R * 0.4)), int(R * 0.22))
            if r.random() < 0.3:
                for k in range(4):
                    pygame.draw.circle(s, (200, 50, 60) if b != B_CURSED else (120, 90, 140), (x + r.randint(-R // 2, R // 2), y + r.randint(-R // 2, R // 2)), 2)
        elif d in (D_PINE, D_SNOWPINE):
            R = r.randint(15, 21)
            shadow(s, x + 6, y + 8, R, R * 0.8, 80)
            cols = [(24, 70, 50), (32, 90, 60), (44, 112, 72)]
            for k, c in enumerate(cols):
                rr = R * (1 - k * 0.28)
                pts = []
                for i in range(16):
                    a = i / 16 * TAU
                    m = rr * (1 if i % 2 == 0 else 0.72)
                    pts.append((x + math.cos(a) * m - k * 2, y + math.sin(a) * m - k * 2))
                pygame.draw.polygon(s, c, pts)
                if d == D_SNOWPINE:
                    for i in range(0, 16, 3):
                        a = i / 16 * TAU + 0.2
                        pygame.draw.circle(s, (235, 240, 250), (int(x + math.cos(a) * rr * 0.75 - k * 2), int(y + math.sin(a) * rr * 0.75 - k * 2)), 3)
            pygame.draw.circle(s, (240, 245, 255) if d == D_SNOWPINE else (60, 130, 80), (x - 5, y - 5), 3)
        elif d == D_DEADTREE:
            shadow(s, x + 5, y + 7, 14, 10, 60)
            col = (90, 76, 66) if b != B_VOLCANO else (40, 34, 32)
            pygame.draw.circle(s, shade(col, 0.8), (x, y), 6)
            for k in range(r.randint(4, 6)):
                a = r.random() * TAU
                L = r.randint(10, 20)
                ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
                pygame.draw.line(s, col, (x, y), (ex, ey), 3)
                a2 = a + r.uniform(-0.8, 0.8)
                pygame.draw.line(s, col, (ex, ey), (ex + math.cos(a2) * 7, ey + math.sin(a2) * 7), 2)
        elif d == D_PALM:
            shadow(s, x + 6, y + 8, 18, 12, 70)
            for k in range(7):
                a = k / 7 * TAU + r.random() * 0.3
                ex, ey = x + math.cos(a) * 20, y + math.sin(a) * 20
                pygame.draw.line(s, (60, 130, 50), (x, y), (ex, ey), 5)
                pygame.draw.line(s, (90, 170, 70), (x, y), (ex, ey), 2)
            pygame.draw.circle(s, (120, 90, 50), (x, y), 5)
        elif d == D_CACTUS:
            shadow(s, x + 5, y + 7, 10, 8, 70)
            c = (60, 140, 70)
            pygame.draw.circle(s, shade(c, 0.85), (x, y), 9)
            pygame.draw.circle(s, c, (x - 1, y - 1), 7)
            for a in (0.3, 2.4, 4.1):
                ex, ey = x + math.cos(a) * 11, y + math.sin(a) * 11
                pygame.draw.circle(s, shade(c, 0.9), (int(ex), int(ey)), 4)
            pygame.draw.circle(s, (240, 120, 160), (x - 2, y - 3), 2)
        elif d == D_LOG:
            # tronco caído, con musgo y alguna seta
            L_ = r.randint(40, 58)
            a = r.uniform(-0.35, 0.35)
            ca, sa = math.cos(a), math.sin(a)
            x0_, y0_, x1_, y1_ = x - ca * L_ / 2, y - sa * L_ / 2, x + ca * L_ / 2, y + sa * L_ / 2
            shadow(s, x + 3, y + 7, L_ * 0.55, 7, 70)
            bark = (86, 64, 44)
            pygame.draw.line(s, shade(bark, 0.7), (x0_, y0_ + 3), (x1_, y1_ + 3), 13)
            pygame.draw.line(s, bark, (x0_, y0_), (x1_, y1_), 11)
            pygame.draw.line(s, shade(bark, 1.25), (x0_, y0_ - 3), (x1_, y1_ - 3), 2)
            pygame.draw.circle(s, (150, 116, 80), (int(x1_), int(y1_)), 6)
            pygame.draw.circle(s, (120, 90, 60), (int(x1_), int(y1_)), 3, 1)
            for _ in range(3):
                u = r.uniform(0.15, 0.8)
                pygame.draw.ellipse(s, (74, 116, 52), (x0_ + (x1_ - x0_) * u - 6, y0_ + (y1_ - y0_) * u - 6, 12, 6))
            if r.random() < 0.5:
                u = r.uniform(0.2, 0.7)
                pygame.draw.circle(s, (210, 190, 150), (int(x0_ + (x1_ - x0_) * u), int(y0_ + (y1_ - y0_) * u + 5)), 2)
        elif d == D_ROCK:
            R = r.randint(4, 8)
            col = (120, 115, 108) if b not in (B_VOLCANO,) else (60, 54, 52)
            if b == B_SNOW:
                col = (150, 156, 166)
            pts = [(x + math.cos(i / 6 * TAU) * R * r.uniform(0.7, 1.1), y + math.sin(i / 6 * TAU) * R * r.uniform(0.7, 1.1)) for i in range(6)]
            shadow(s, x + 3, y + 4, R, R * 0.7, 60)
            pygame.draw.polygon(s, shade(col, 0.85), pts)
            pygame.draw.circle(s, shade(col, 1.15), (x - R // 3, y - R // 3), max(1, R // 2))
        elif d == D_BOULDER:
            R = r.randint(12, 16)
            col = (124, 118, 110) if b != B_SNOW else (160, 166, 176)
            pts = [(x + math.cos(i / 8 * TAU) * R * r.uniform(0.8, 1.1), y + math.sin(i / 8 * TAU) * R * r.uniform(0.8, 1.1)) for i in range(8)]
            shadow(s, x + 6, y + 7, R, R * 0.75, 80)
            pygame.draw.polygon(s, shade(col, 0.75), pts)
            pygame.draw.polygon(s, col, [(px - 2, py - 3) for px, py in pts[3:8]] + [(x - 2, y - 3)])
            pygame.draw.circle(s, shade(col, 1.25), (x - R // 3, y - R // 3), R // 3)
            if b == B_SNOW:
                pygame.draw.ellipse(s, (240, 245, 255), (x - R + 3, y - R + 1, R * 1.4, R * 0.7))
        elif d == D_CRYSTAL:
            shadow(s, x + 5, y + 7, 13, 9, 70)
            cols = [(160, 100, 255), (230, 150, 255), (130, 200, 255)]
            for k in range(r.randint(3, 4)):
                a = -math.pi / 2 + r.uniform(-0.9, 0.9)
                L = r.randint(12, 22)
                w = r.randint(4, 6)
                c = r.choice(cols)
                bx, by = x + r.randint(-4, 4), y + r.randint(-2, 4)
                tip = (bx + math.cos(a) * L, by + math.sin(a) * L)
                l = (bx + math.cos(a + 1.57) * w, by + math.sin(a + 1.57) * w)
                rr_ = (bx + math.cos(a - 1.57) * w, by + math.sin(a - 1.57) * w)
                pygame.draw.polygon(s, shade(c, 0.7), [l, tip, rr_])
                pygame.draw.polygon(s, c, [l, tip, (bx, by)])
                pygame.draw.line(s, (255, 240, 255), (bx, by), tip, 1)
        elif d == D_TOMB:
            shadow(s, x + 4, y + 6, 10, 8, 70)
            col = (110, 106, 114)
            if r.random() < 0.5:
                pygame.draw.rect(s, shade(col, 0.7), (x - 8, y - 10, 16, 20), border_radius=6)
                pygame.draw.rect(s, col, (x - 7, y - 11, 14, 18), border_radius=6)
                pygame.draw.line(s, shade(col, 0.6), (x, y - 7), (x, y + 3), 2)
                pygame.draw.line(s, shade(col, 0.6), (x - 4, y - 4), (x + 4, y - 4), 2)
            else:
                pygame.draw.rect(s, shade(col, 0.7), (x - 3, y - 12, 6, 22))
                pygame.draw.rect(s, shade(col, 0.7), (x - 9, y - 6, 18, 6))
                pygame.draw.rect(s, col, (x - 2, y - 12, 4, 20))
                pygame.draw.rect(s, col, (x - 8, y - 6, 16, 4))
        elif d in (D_MUSHROOM, D_GLOWSHROOM):
            for k in range(r.randint(1, 3)):
                mx, my = x + r.randint(-8, 8), y + r.randint(-8, 8)
                R = r.randint(4, 7)
                c = (200, 50, 50) if d == D_MUSHROOM else (60, 220, 210)
                if d == D_MUSHROOM and getattr(self.gm, 'big', False):
                    c = CO.rot_color(c, CO.at(tx, ty) * 0.7, CO.zone_cell(tx, ty))   # setas pálidas en lo podrido
                shadow(s, mx + 2, my + 3, R, R * 0.7, 60)
                pygame.draw.circle(s, shade(c, 0.75), (mx, my), R)
                pygame.draw.circle(s, c, (mx - 1, my - 1), R - 1)
                pygame.draw.circle(s, (250, 240, 220) if d == D_MUSHROOM else (200, 255, 250), (mx - 2, my - 2), max(1, R // 3))
        elif d == D_BUSH:
            col = (60, 120, 50) if b != B_CURSED else (70, 70, 60)
            rot = CO.at(tx, ty) if getattr(self.gm, 'big', False) else 0
            if rot > 0.1:
                col = CO.rot_color(col, min(1.0, rot * 1.25), CO.zone_cell(tx, ty))
            shadow(s, x + 4, y + 5, 11, 7, 60)
            if rot > 0.7:
                # zarza muerta: un ovillo de ramitas secas
                for k in range(7):
                    a = r.random() * math.tau
                    pygame.draw.line(s, shade((96, 82, 66), r.uniform(0.8, 1.1)), (x, y + 3), (x + math.cos(a) * 9, y + math.sin(a) * 6 - 2), 1)
                return
            for k in range(4):
                pygame.draw.circle(s, shade(col, r.uniform(0.8, 1.1)), (x + r.randint(-6, 6), y + r.randint(-5, 5)), r.randint(5, 8))
            if r.random() < 0.4 - rot * 0.4:
                for k in range(3):
                    pygame.draw.circle(s, (220, 60, 80), (x + r.randint(-6, 6), y + r.randint(-5, 5)), 2)
        elif d == D_FLOWERS:
            cols = [(240, 230, 90), (240, 120, 160), (180, 140, 255), (255, 255, 255), (255, 150, 60)]
            c = r.choice(cols)
            for k in range(r.randint(3, 6)):
                fx, fy = x + r.randint(-10, 10), y + r.randint(-10, 10)
                pygame.draw.circle(s, c, (fx, fy), 2)
                s.set_at((fx, fy), (255, 255, 200))
        elif d == D_TUFT:
            C = TILE_COLORS.get(self.gm.tiles[ty * self.gm.w + tx], (80, 130, 60))
            if getattr(self.gm, 'big', False):
                C = CO.rot_color(C, min(1.0, CO.at(tx, ty) * 1.25), CO.zone_cell(tx, ty))
            for k in range(r.randint(3, 6)):
                bx = x + r.randint(-8, 8)
                pygame.draw.line(s, shade(C, r.uniform(0.6, 1.4)), (bx, y + 5), (bx + r.randint(-4, 4), y - r.randint(4, 9)), 1)
        elif d == D_BONES:
            c = (220, 214, 196)
            for k in range(r.randint(2, 3)):
                a = r.random() * math.pi
                bx, by = x + r.randint(-6, 6), y + r.randint(-6, 6)
                pygame.draw.line(s, c, (bx - math.cos(a) * 6, by - math.sin(a) * 6), (bx + math.cos(a) * 6, by + math.sin(a) * 6), 2)
            if r.random() < 0.4:
                pygame.draw.circle(s, c, (x + 4, y - 3), 4)
                s.set_at((x + 3, y - 3), (40, 30, 30))
        elif d == D_REEDS:
            for k in range(r.randint(4, 7)):
                bx = x + r.randint(-9, 9)
                top = y - r.randint(6, 14)
                pygame.draw.line(s, (80, 110, 50), (bx, y + 6), (bx + r.randint(-2, 2), top), 1)
                pygame.draw.line(s, (110, 70, 40), (bx, top), (bx, top + 4), 2)
        elif d == D_ICESPIKE:
            shadow(s, x + 5, y + 7, 12, 8, 60)
            for k in range(3):
                a = -math.pi / 2 + (k - 1) * 0.6 + r.uniform(-0.2, 0.2)
                L = r.randint(12, 20)
                bx, by = x + (k - 1) * 6, y + 4
                tip = (bx + math.cos(a) * L, by + math.sin(a) * L)
                pygame.draw.polygon(s, (150, 200, 240), [(bx - 4, by), tip, (bx + 4, by)])
                pygame.draw.line(s, (230, 250, 255), (bx, by), tip, 1)
        elif d == D_OBSIDIAN:
            R = r.randint(10, 14)
            pts = [(x + math.cos(i / 5 * TAU) * R * r.uniform(0.6, 1.1), y + math.sin(i / 5 * TAU) * R * r.uniform(0.6, 1.1)) for i in range(5)]
            shadow(s, x + 5, y + 6, R, R * 0.7, 80)
            pygame.draw.polygon(s, (22, 18, 28), pts)
            pygame.draw.line(s, (140, 90, 200), pts[0], pts[1], 2)
            pygame.draw.line(s, (90, 60, 130), pts[1], pts[2], 1)
        elif d == D_TENT:
            c = r.choice([(170, 140, 100), (150, 70, 60), (110, 120, 140)])
            shadow(s, x + 6, y + 8, 18, 14, 80)
            pts = [(x - 15, y - 13), (x + 15, y - 13), (x + 17, y + 15), (x - 17, y + 15)]
            pygame.draw.polygon(s, shade(c, 0.8), pts)
            pygame.draw.polygon(s, c, [(x - 15, y - 13), (x, y - 13), (x, y + 15), (x - 17, y + 15)])
            pygame.draw.line(s, shade(c, 0.55), (x, y - 15), (x, y + 17), 3)
            pygame.draw.polygon(s, (40, 30, 25), [(x - 4, y + 15), (x + 4, y + 15), (x, y + 5)])
        elif d == D_CAMPFIRE:
            for k in range(8):
                a = k / 8 * TAU
                pygame.draw.circle(s, (110, 104, 98), (int(x + math.cos(a) * 11), int(y + math.sin(a) * 11)), 4)
            pygame.draw.line(s, (90, 60, 40), (x - 8, y - 4), (x + 8, y + 4), 4)
            pygame.draw.line(s, (90, 60, 40), (x - 8, y + 4), (x + 8, y - 4), 4)
            pygame.draw.circle(s, (40, 30, 30), (x, y), 5)
        elif d == D_PILLAR:
            col = (150, 146, 138) if b != B_CURSED else (110, 104, 116)
            shadow(s, x + 7, y + 9, 15, 12, 90)
            pygame.draw.circle(s, shade(col, 0.6), (x, y), 14)
            pygame.draw.circle(s, shade(col, 0.85), (x - 1, y - 1), 12)
            pygame.draw.circle(s, col, (x - 2, y - 2), 9)
            pygame.draw.circle(s, shade(col, 1.2), (x - 4, y - 4), 4)
            if r.random() < 0.4:
                pygame.draw.circle(s, (70, 110, 60), (x + 5, y + 4), 4)
        elif d == D_FLESH:
            # (el mundo podrido) un bulto de carne que sale de la tierra, con raíces rojas que se meten en el suelo
            shadow(s, x + 2, y + 4, 12, 6, 70)
            meat = r.choice([(120, 52, 56), (138, 64, 62), (104, 44, 52)])
            for k in range(r.randint(3, 5)):
                a = r.random() * math.tau
                L = r.randint(9, 16)
                pts = [(x, y + 2)]
                for q in range(1, 4):
                    pts.append((x + math.cos(a) * L * q / 3 + r.randint(-2, 2), y + 2 + math.sin(a) * L * q / 3 * 0.6 + r.randint(-2, 2)))
                pygame.draw.lines(s, shade(meat, 0.7), False, pts, 2)
            for k in range(r.randint(2, 4)):
                bx, by, R = x + r.randint(-5, 5), y + r.randint(-4, 3), r.randint(4, 7)
                pygame.draw.circle(s, shade(meat, 0.75), (bx, by + 1), R)
                pygame.draw.circle(s, meat, (bx, by), R - 1)
                pygame.draw.circle(s, shade(meat, 1.35), (bx - R // 3, by - R // 3), max(1, R // 3))
            if r.random() < 0.5:                          # una vena que late (oscura)
                pygame.draw.line(s, (70, 24, 34), (x - 4, y - 2), (x + 3, y + 1), 1)
        elif d == D_STUMP:
            shadow(s, x + 3, y + 4, 10, 6, 70)
            pygame.draw.circle(s, (80, 56, 36), (x, y), 9)
            pygame.draw.circle(s, (160, 124, 82), (x, y - 1), 7)
            pygame.draw.circle(s, (124, 92, 58), (x, y - 1), 4, 1)
            pygame.draw.circle(s, (124, 92, 58), (x, y - 1), 2)
            for k in range(3):
                a = r.random() * TAU
                pygame.draw.line(s, (80, 56, 36), (x + math.cos(a) * 8, y + math.sin(a) * 8), (x + math.cos(a) * 13, y + math.sin(a) * 13), 3)
        elif d == D_RUBBLE:
            col = (118, 112, 106) if b not in (B_VOLCANO,) else (50, 44, 48)
            if b == B_CRYSTAL:
                col = (150, 110, 210)
            for k in range(6):
                rx_, ry_ = x + r.randint(-11, 11), y + r.randint(-9, 9)
                rr = r.randint(2, 5)
                pygame.draw.circle(s, shade(col, 0.7), (rx_ + 1, ry_ + 1), rr)
                pygame.draw.circle(s, shade(col, r.uniform(0.9, 1.15)), (rx_, ry_), rr)
        elif d == D_STATUE:
            shadow(s, x + 7, y + 9, 16, 12, 90)
            pygame.draw.rect(s, (90, 86, 92), (x - 13, y - 13, 26, 26))
            pygame.draw.rect(s, (120, 116, 122), (x - 11, y - 11, 22, 22))
            pygame.draw.circle(s, (150, 146, 150), (x, y - 2), 8)
            pygame.draw.circle(s, (170, 166, 170), (x - 2, y - 4), 4)


# =================================================================== armas
def draw_weapon(s, cat, x, y, a, k=1.0, glowc=None, alpha=False):
    """Dibuja un arma desde la mano (x, y) apuntando en ángulo a."""
    if cat.startswith('u_'):
        return draw_unique_weapon(s, cat, x, y, a, k)
    if cat.startswith('m_'):
        return draw_catalyst(s, cat, x, y, a, k)
    if cat.startswith('h_'):
        import gfx_armas
        return gfx_armas.draw(s, cat, x, y, a, k)
    wc_ = WEAPON_CATS.get(cat, {})
    if wc_.get('ext'):
        import gfx_ext
        return gfx_ext.draw_ext_weapon(s, cat, x, y, a, k)
    if wc_.get('form'):
        cat = wc_['look']
    ca, sa = math.cos(a), math.sin(a)
    P = lambda f, sd=0: (x + (f * ca - sd * sa) * k, y + (f * sa + sd * ca) * k)
    steel, dark, wood, gold = (215, 220, 230), (90, 92, 100), (110, 76, 46), (230, 190, 80)
    if cat in ('espada', 'mandoble', 'daga', 'katana'):
        L = {'espada': 30, 'mandoble': 42, 'daga': 16, 'katana': 34}[cat]
        w = {'espada': 3, 'mandoble': 5, 'daga': 2, 'katana': 2}[cat]
        pygame.draw.line(s, wood if cat != 'katana' else (40, 30, 50), P(-5), P(3), 3)
        pygame.draw.line(s, gold, P(3, -6 if cat != 'katana' else -3), P(3, 6 if cat != 'katana' else 3), 3)
        if cat == 'katana':
            pts = [P(3 + i * L / 6, -i * i * 0.18) for i in range(7)]
            pygame.draw.lines(s, steel, False, pts, 3)
            pygame.draw.lines(s, (255, 255, 255), False, pts[1:], 1)
        else:
            pygame.draw.polygon(s, steel, [P(4, -w), P(4 + L, 0), P(4, w)])
            pygame.draw.line(s, (255, 255, 255), P(5), P(3 + L * 0.9), 1)
        tip = P(4 + L)
    elif cat == 'lanza':
        pygame.draw.line(s, wood, P(-16), P(40), 3)
        pygame.draw.polygon(s, steel, [P(38, -4), P(52, 0), P(38, 4)])
        tip = P(52)
    elif cat == 'martillo':
        pygame.draw.line(s, wood, P(-6), P(26), 4)
        pts = [P(22, -9), P(34, -9), P(34, 9), P(22, 9)]
        pygame.draw.polygon(s, dark, pts)
        pygame.draw.polygon(s, steel, [P(23, -8), P(33, -8), P(33, 0), P(23, 0)])
        tip = P(30)
    elif cat == 'hacha':
        pygame.draw.line(s, wood, P(-6), P(28), 3)
        pygame.draw.polygon(s, steel, [P(18, 0), P(22, -12), P(32, -14), P(30, 0)])
        pygame.draw.polygon(s, shade(steel, 0.8), [P(18, 0), P(30, 0), P(32, 6), P(22, 4)])
        tip = P(30, -10)
    elif cat == 'guadana':
        pygame.draw.line(s, (60, 46, 40), P(-14), P(40), 3)
        pts = [P(40, 0), P(44, -10), P(38, -26), P(26, -34), P(34, -20), P(36, -8)]
        pygame.draw.polygon(s, steel, pts)
        pygame.draw.lines(s, (255, 255, 255), False, pts[1:4], 1)
        tip = P(26, -34)
    elif cat == 'latigo':
        pts = [P(i * 6, math.sin(i * 0.9) * 4) for i in range(10)]
        pygame.draw.line(s, wood, P(-4), P(6), 4)
        pygame.draw.lines(s, (120, 70, 50), False, pts, 2)
        tip = pts[-1]
    elif cat == 'punos':
        for sd in (-4, 0, 4):
            pygame.draw.line(s, steel, P(2, sd), P(12, sd * 1.4), 2)
        tip = P(12)
    elif cat == 'arco':
        pts = [P(6 + math.cos(t) * 4, math.sin(t) * 16) for t in [i / 10 * math.pi - math.pi / 2 for i in range(11)]]
        pts = [P(4 + 8 * math.cos((i / 10 - 0.5) * math.pi), 16 * math.sin((i / 10 - 0.5) * math.pi)) for i in range(11)]
        pygame.draw.lines(s, wood, False, pts, 3)
        pygame.draw.line(s, (230, 230, 220), pts[0], pts[-1], 1)
        tip = P(12)
    elif cat == 'ballesta':
        pygame.draw.line(s, wood, P(-6), P(22), 5)
        pygame.draw.line(s, dark, P(16, -13), P(16, 13), 3)
        pygame.draw.line(s, (230, 230, 220), P(16, -13), P(6), 1)
        pygame.draw.line(s, (230, 230, 220), P(16, 13), P(6), 1)
        tip = P(24)
    elif cat == 'baston':
        pygame.draw.line(s, (80, 56, 40), P(-12), P(34), 3)
        pygame.draw.circle(s, (150, 120, 255), P(37), 6)
        pygame.draw.circle(s, (230, 220, 255), P(36, -1), 2)
        tip = P(37)
    elif cat == 'sello':
        c = P(10)
        pygame.draw.circle(s, gold, c, 8)
        pygame.draw.circle(s, (255, 240, 180), c, 8, 2)
        pygame.draw.line(s, (150, 110, 40), (c[0] - 4, c[1]), (c[0] + 4, c[1]), 2)
        pygame.draw.line(s, (150, 110, 40), (c[0], c[1] - 4), (c[0], c[1] + 4), 2)
        tip = c
    elif cat == 'tomo':
        c = P(10)
        r = pygame.Rect(0, 0, int(16 * k), int(20 * k))
        r.center = (int(c[0]), int(c[1]))
        pygame.draw.rect(s, (50, 44, 100), r, border_radius=2)
        pygame.draw.rect(s, (230, 210, 120), r, 1, border_radius=2)
        pygame.draw.lines(s, (250, 240, 130), False, [(c[0] + 2 * k, c[1] - 7 * k), (c[0] - 3 * k, c[1]), (c[0] + 2 * k, c[1]), (c[0] - 2 * k, c[1] + 7 * k)], 2)
        tip = c
    elif cat == 'chakram':
        c = P(11)
        pygame.draw.circle(s, steel, c, max(3, int(9 * k)), max(2, int(3 * k)))
        for i in range(6):
            aa = a + i / 6 * math.tau
            pygame.draw.polygon(s, (240, 240, 250), [(c[0] + math.cos(aa) * 8 * k, c[1] + math.sin(aa) * 8 * k),
                                                     (c[0] + math.cos(aa + 0.3) * 13 * k, c[1] + math.sin(aa + 0.3) * 13 * k),
                                                     (c[0] + math.cos(aa + 0.5) * 8 * k, c[1] + math.sin(aa + 0.5) * 8 * k)])
        tip = c
    elif cat == 'cuchillos':
        for sd in (-6, 0, 6):
            pygame.draw.polygon(s, steel, [P(2, sd - 1.8), P(15, sd * 1.2), P(2, sd + 1.8)])
            pygame.draw.line(s, wood, P(-2, sd), P(2, sd), 2)
        tip = P(15)
    elif cat == 'vara':
        pygame.draw.line(s, (90, 50, 30), P(-10), P(30), 3)
        pygame.draw.circle(s, (230, 90, 20), P(33), max(3, int(6 * k)))
        pygame.draw.circle(s, (255, 220, 120), P(33), max(2, int(3 * k)))
        tip = P(33)
    elif cat == 'rodela':
        pygame.draw.line(s, wood, P(-5), P(3), 3)
        pygame.draw.line(s, gold, P(3, -5), P(3, 5), 3)
        pygame.draw.polygon(s, steel, [P(4, -3), P(30, 0), P(4, 3)])
        tip = P(30)
    elif cat == 'mangual':
        pygame.draw.line(s, wood, P(-4), P(14), 3)
        pts = [P(14 + i * 3, math.sin(i * 1.3) * 2) for i in range(6)]
        for q in pts:
            pygame.draw.circle(s, dark, q, max(1, int(1.5 * k)))
        b = P(34, 2)
        pygame.draw.circle(s, dark, b, max(3, int(7 * k)))
        pygame.draw.circle(s, steel, (b[0] - 1, b[1] - 1), max(2, int(5 * k)))
        for i in range(6):
            aa = i / 6 * math.tau
            pygame.draw.line(s, steel, (b[0] + math.cos(aa) * 5 * k, b[1] + math.sin(aa) * 5 * k), (b[0] + math.cos(aa) * 10 * k, b[1] + math.sin(aa) * 10 * k), 2)
        tip = b
    else:
        tip = P(10)
    return tip


def draw_dummy(s, x, y, t, fl=False, hurt=0.0):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    wob = math.sin(t * 30) * 3 * hurt
    shadow(s, x + 4, y + 8, 16, 7, 80)
    pygame.draw.line(s, C((100, 70, 40)), (x, y + 10), (x + wob, y - 18), 5)
    pygame.draw.line(s, C((110, 78, 44)), (x - 18 + wob, y - 6), (x + 18 + wob, y - 6), 4)
    pygame.draw.ellipse(s, C((190, 160, 90)), (x - 12 + wob, y - 16, 24, 26))
    pygame.draw.ellipse(s, C((160, 130, 70)), (x - 12 + wob, y - 16, 24, 26), 2)
    pygame.draw.circle(s, C((200, 50, 40)), (x + wob, y - 3), 7, 2)
    pygame.draw.circle(s, C((200, 50, 40)), (x + wob, y - 3), 2)
    pygame.draw.circle(s, C((200, 175, 110)), (x + wob, y - 24), 7)
    pygame.draw.line(s, C((120, 90, 50)), (x - 3 + wob, y - 26), (x + 3 + wob, y - 22), 1)


def draw_statue(s, x, y, char, t, active=False, near=False):
    c = CHARACTERS[char]
    shadow(s, x + 5, y + 10, 24, 12, 90)
    pts = [(x + math.cos(i / 8 * TAU + 0.39) * 22, y + 6 + math.sin(i / 8 * TAU + 0.39) * 14) for i in range(8)]
    pygame.draw.polygon(s, (80, 76, 84), pts)
    pygame.draw.polygon(s, (130, 126, 136), [(px_, py_ - 4) for px_, py_ in pts])
    pygame.draw.polygon(s, (170, 166, 176) if not active else (230, 200, 120), [(px_, py_ - 4) for px_, py_ in pts], 2)
    col = mix(c['col'], (150, 150, 160), 0.25)
    col2 = mix(c['col2'], (170, 170, 180), 0.25)
    draw_humanoid(s, x, y + 1, math.pi / 2 + math.sin(t * 0.8) * 0.1, col, col2, char, 0, 1.25, c['weapon'], math.pi / 2 + 0.7, False, False)



# =================================================================== humanoides
HUMAN_STYLES = {
    # jugadores
    'vanguardia': dict(head=(200, 200, 215), helm='yelmo', cape=(40, 70, 150), shield=True, pauldron=True),
    'cazadora': dict(head=(60, 110, 60), helm='capucha', cape=(50, 90, 50), quiver=True),
    'piromante': dict(head=(120, 30, 30), helm='sombrero', cape=(150, 40, 30), robe=True, embers=True),
    'sombra': dict(head=(40, 30, 50), helm='capucha', cape=(30, 22, 40), scarf=(150, 30, 60)),
    'berserker': dict(head=(140, 110, 80), helm='cuernos', cape=(110, 80, 50), fur=True),
    'invocadora': dict(head=(60, 140, 140), helm='velo', cape=(30, 80, 90), robe=True, wisps=True),
    'tempestad': dict(head=(220, 180, 140), helm='calvo', cape=(50, 60, 120), sash=(250, 220, 90)),
    'guardiana': dict(head=(230, 200, 120), helm='halo', cape=(240, 235, 210), robe=True),
    # enemigos
    'bandido': dict(helm='capucha', cape=None),
    'armadura': dict(helm='yelmo', pauldron=True),
    'duende': dict(helm='orejas'),
    'druida': dict(helm='astas', robe=True),
    'zombi': dict(helm='calvo'),
    'bruja': dict(helm='sombrero', robe=True),
    'momia': dict(helm='vendas'),
    'nomada': dict(helm='turbante'),
    'sacerdote': dict(helm='mitra', robe=True),
    'mago': dict(helm='sombrero', robe=True),
    'cultista': dict(helm='capucha', robe=True),
    'esqueleto': dict(helm='calavera'),
    'nigromante': dict(helm='capucha', robe=True, wisps=True),
    'espectral': dict(helm='yelmo', pauldron=True, ghost=True),
    'faraon': dict(helm='nemes', robe=True),
    'errante': dict(helm='yelmo', pauldron=True, cape=(40, 30, 30)),
    'lich': dict(helm='corona', robe=True, wisps=True),
    'heraldo': dict(helm='halo', robe=True, pauldron=True, wings=True),
    'duelista': dict(helm='sombrero', cape=(120, 30, 40), sash=(230, 200, 120)),
    'ballestero': dict(helm='yelmo', quiver=True, cape=(70, 80, 50)),
    'asesino': dict(helm='capucha', cape=(25, 25, 32), scarf=(160, 30, 50)),
    'caballero': dict(helm='yelmo', pauldron=True, shield=True, cape=(60, 70, 110)),
    'brujo': dict(helm='capucha', robe=True, wisps=True),
    'comandante': dict(helm='yelmo', pauldron=True, cape=(150, 30, 30), sash=(230, 190, 90)),
    'monje': dict(helm='calvo', robe=True, sash=(250, 240, 250)),
    'templario': dict(helm='yelmo', pauldron=True, cape=(230, 220, 200), sash=(200, 40, 40)),
    'danzarin': dict(helm='turbante', scarf=(240, 200, 120), cape=None),
    'inquisidor': dict(helm='mitra', robe=True, cape=(150, 30, 30)),
    # II-c: los penitentes de la Llama Velada (data.py): hábito blanco con capucha y la faja roja de la llama
    'penitente': dict(helm='capucha', robe=True, shield=True, cape=(226, 218, 198), sash=(186, 46, 40)),
    'penitente_ballestero': dict(helm='capucha', quiver=True, cape=(226, 218, 198), sash=(186, 46, 40)),
    # la Catedral grande: los Hermanos de la Llama (hábito pardo y tonsura) y el Cerero Mayor (delantal de cuero con cera)
    'hermano_llama': dict(helm='calvo', robe=True, sash=(186, 46, 40)),
    'cerero': dict(helm='calvo', robe=True, shield=False, cape=None, sash=(232, 220, 190)),
    'banera': dict(helm='capucha', robe=True, cape=(232, 220, 190), sash=(150, 96, 56)),
    # la Ciudad hundida (II-g): la Guardia Gris ahogada (armadura con verdín), los buzos del Gremio (faja de oro de la Bolsa)
    # y el capitán del puerto (sombrero de capitán y casaca)
    'ahogado_gris': dict(helm='yelmo', pauldron=True, shield=True, cape=(64, 82, 76)),
    'buzo': dict(helm='capucha', cape=None, scarf=(196, 160, 60)),
    'buzo_ballestero': dict(helm='capucha', quiver=True, cape=(60, 72, 80), scarf=(196, 160, 60)),
    'capitan_ahogado': dict(helm='sombrero', pauldron=True, cape=(36, 56, 76), sash=(150, 120, 60)),
    # el Castillo Gris entero (2026-12-12): los carreteros (sombrero y pañuelo), Ivo (yelmo, capa gris y faja blanca, como
    # la tiza), Tobías (capucha y capa de plumas) y los Caballeros de la Castellana (yelmo y capa negra de plumas)
    'carretero': dict(helm='sombrero', scarf=(150, 122, 80)),
    'sargento': dict(helm='yelmo', pauldron=True, cape=(96, 98, 108), sash=(232, 232, 236)),
    'cuervero': dict(helm='capucha', robe=True, cape=(26, 24, 30), scarf=(120, 110, 96)),
    'caballero_cuervo': dict(helm='yelmo', pauldron=True, shield=True, cape=(24, 24, 30), sash=(70, 70, 80)),
}


def draw_humanoid(*a, **kw):
    """Persona de pie (vista 3/4): ver gfx34.draw_humanoid."""
    return gfx34.draw_humanoid(*a, **kw)


def draw_humanoid_top(s, x, y, face, col, col2, style, t, scale=1.0, wpn=None, wang=None, fl=False, moving=True, glowc=None, alpha=255, rarity_col=None):
    st = HUMAN_STYLES.get(style, {})
    k = scale
    C = (lambda c: WHITE) if fl else (lambda c: c)
    bob = math.sin(t * 10) * 1.2 * k if moving else 0
    shadow(s, x + 3 * k, y + 6 * k, 13 * k, 8 * k, 70)
    # capa
    cape = st.get('cape', col2)
    if 'cape' in st and st['cape'] is None:
        cape = None
    if cape:
        sway = math.sin(t * 6) * 0.15
        p1 = pt(x, y, face, -2 * k, -10 * k)
        p2 = pt(x, y, face, -2 * k, 10 * k)
        p3 = pt(x, y, face + sway, -20 * k - bob, 8 * k)
        p4 = pt(x, y, face + sway, -22 * k - bob, 0)
        p5 = pt(x, y, face + sway, -20 * k - bob, -8 * k)
        pygame.draw.polygon(s, C(shade(cape, 0.85)), [p1, p5, p4, p3, p2])
    if st.get('scarf'):
        sw = math.sin(t * 8) * 4
        pygame.draw.line(s, C(st['scarf']), pt(x, y, face, -3 * k, 2 * k), pt(x, y, face, -20 * k, (6 + sw) * k), int(3 * k))
    if st.get('wings'):
        fl_ = math.sin(t * 3) * 0.2
        for sd in (-1, 1):
            pts = [pt(x, y, face, -4 * k, sd * 8 * k), pt(x, y, face + sd * fl_, -10 * k, sd * 34 * k), pt(x, y, face, -24 * k, sd * 30 * k),
                   pt(x, y, face, -16 * k, sd * 12 * k)]
            pygame.draw.polygon(s, C((250, 240, 200)), pts)
            pygame.draw.lines(s, C((255, 210, 120)), False, pts[:3], 2)
    # cuerpo (hombros)
    body = col
    rx = 9 * k if not st.get('robe') else 11 * k
    pygame.draw.polygon(s, C(shade(body, 0.7)), epoly(x, y, 8 * k, 13 * k, face, 14))
    pygame.draw.polygon(s, C(body), epoly(x - math.cos(face) * 1, y - math.sin(face) * 1, 7 * k, 12 * k, face, 14))
    if st.get('robe'):
        pygame.draw.polygon(s, C(shade(body, 0.85)), epoly(x - math.cos(face) * 3 * k, y - math.sin(face) * 3 * k, rx, 11 * k, face, 14))
    if st.get('fur'):
        for i in range(-2, 3):
            pygame.draw.circle(s, C((150, 130, 100)), pt(x, y, face, -2 * k, i * 4 * k), int(3 * k))
    if st.get('pauldron'):
        for sd in (-1, 1):
            pygame.draw.circle(s, C((170, 172, 185)), pt(x, y, face, 0, sd * 10 * k), int(5 * k))
            pygame.draw.circle(s, C((215, 218, 230)), pt(x, y, face, 1 * k, sd * 10 * k), int(3 * k))
    if st.get('sash'):
        pygame.draw.line(s, C(st['sash']), pt(x, y, face, 4 * k, -8 * k), pt(x, y, face, -4 * k, 8 * k), int(3 * k))
    if st.get('quiver'):
        pygame.draw.line(s, C((110, 70, 40)), pt(x, y, face, -8 * k, -6 * k), pt(x, y, face, -2 * k, 6 * k), int(4 * k))
        for i in range(3):
            pygame.draw.circle(s, C((230, 230, 220)), pt(x, y, face, -9 * k + i * 2 * k, -5 * k + i * 3 * k), max(1, int(1.5 * k)))
    # mano izquierda / escudo
    if st.get('shield') or wpn == 'rodela':
        sp = pt(x, y, face, 6 * k, -11 * k)
        pygame.draw.polygon(s, C((60, 90, 170)), epoly(sp[0], sp[1], 4 * k, 10 * k, face, 10))
        pygame.draw.polygon(s, C((220, 200, 120)), epoly(sp[0], sp[1], 4 * k, 10 * k, face, 10), max(1, int(2 * k)))
    else:
        pygame.draw.circle(s, C(shade(col2 or body, 1.0)), pt(x, y, face, 7 * k, -9 * k), int(3 * k))
    # arma
    hand = pt(x, y, face, 6 * k, 9 * k)
    if wpn:
        wa = face if wang is None else wang
        if glowc:
            add_glow(s, *pt(hand[0], hand[1], wa, 18 * k, 0), int(16 * k), glowc)
        draw_weapon(s, wpn, hand[0], hand[1], wa, k * 0.9)
    pygame.draw.circle(s, C(shade(col2 or body, 1.0)), hand, int(3 * k))
    # cabeza
    head = st.get('head', col2 if col2 else shade(col, 1.2))
    hx, hy = pt(x, y, face, 1 * k, 0)
    helm = st.get('helm')
    skin = (225, 190, 160)
    if helm in ('calavera',):
        skin = (230, 225, 210)
    elif helm == 'vendas':
        skin = (210, 200, 160)
    elif style in ('zombi',):
        skin = (140, 170, 150)
    hr = 6.5 * k
    if helm == 'capucha':
        pygame.draw.circle(s, C(shade(head, 0.8)), (hx, hy), int(hr + 1.5 * k))
        pygame.draw.polygon(s, C(shade(head, 0.7)), [pt(hx, hy, face, -3 * k, -5 * k), pt(hx, hy, face, -12 * k, 0), pt(hx, hy, face, -3 * k, 5 * k)])
        pygame.draw.circle(s, C((30, 24, 24)), pt(hx, hy, face, 3 * k, 0), int(3.5 * k))
    elif helm == 'yelmo':
        pygame.draw.circle(s, C((150, 152, 165)), (hx, hy), int(hr + 1 * k))
        pygame.draw.circle(s, C((200, 202, 215)), pt(hx, hy, face, -1 * k, -2 * k), int(hr * 0.6))
        pygame.draw.line(s, C((40, 40, 50)), pt(hx, hy, face, 5 * k, -3 * k), pt(hx, hy, face, 5 * k, 3 * k), max(1, int(2 * k)))
        pygame.draw.line(s, C((200, 40, 40)), pt(hx, hy, face, -2 * k, 0), pt(hx, hy, face, -11 * k, 0), max(1, int(3 * k)))
    elif helm == 'sombrero':
        pygame.draw.circle(s, C(shade(head, 0.7)), (hx, hy), int(hr + 5 * k))
        pygame.draw.circle(s, C(head), (hx, hy), int(hr))
        pygame.draw.polygon(s, C(shade(head, 1.2)), [pt(hx, hy, face, 0, -4 * k), pt(hx, hy, face - 0.6, -9 * k, 0), pt(hx, hy, face, 0, 4 * k)])
    elif helm == 'cuernos':
        pygame.draw.circle(s, C((140, 140, 150)), (hx, hy), int(hr + 1 * k))
        for sd in (-1, 1):
            pygame.draw.polygon(s, C((230, 220, 190)), [pt(hx, hy, face, 0, sd * 5 * k), pt(hx, hy, face, 7 * k, sd * 14 * k), pt(hx, hy, face, -2 * k, sd * 7 * k)])
    elif helm == 'velo':
        pygame.draw.circle(s, C(head), (hx, hy), int(hr + 1 * k))
        pygame.draw.circle(s, C((200, 255, 250)), pt(hx, hy, face, 3 * k, 0), int(2.5 * k))
    elif helm == 'halo':
        pygame.draw.circle(s, C(skin), (hx, hy), int(hr))
        pygame.draw.circle(s, C((250, 220, 120)), pt(hx, hy, face, -1 * k, 0), int(hr * 0.7))
        pygame.draw.circle(s, C((255, 230, 140)), (hx, hy), int(hr + 4 * k), max(1, int(2 * k)))
    elif helm == 'corona':
        pygame.draw.circle(s, C((220, 220, 200)), (hx, hy), int(hr))
        for i in range(6):
            a = i / 6 * TAU
            pygame.draw.circle(s, C((240, 200, 70)), (hx + math.cos(a) * hr, hy + math.sin(a) * hr), max(2, int(2.5 * k)))
        pygame.draw.circle(s, C((120, 255, 170)), pt(hx, hy, face, 3 * k, -2 * k), max(1, int(1.5 * k)))
        pygame.draw.circle(s, C((120, 255, 170)), pt(hx, hy, face, 3 * k, 2 * k), max(1, int(1.5 * k)))
    elif helm == 'nemes':
        pygame.draw.circle(s, C((230, 190, 70)), (hx, hy), int(hr + 2 * k))
        for sd in (-1, 1):
            pygame.draw.polygon(s, C((40, 90, 160)), [pt(hx, hy, face, 2 * k, sd * 5 * k), pt(hx, hy, face, -8 * k, sd * 9 * k), pt(hx, hy, face, -8 * k, sd * 4 * k)])
        pygame.draw.circle(s, C((180, 140, 90)), pt(hx, hy, face, 2 * k, 0), int(hr * 0.6))
    elif helm == 'turbante':
        pygame.draw.circle(s, C((230, 215, 180)), (hx, hy), int(hr + 1.5 * k))
        pygame.draw.circle(s, C((200, 180, 140)), (hx, hy), int(hr), max(1, int(2 * k)))
    elif helm == 'mitra':
        pygame.draw.circle(s, C((240, 230, 200)), (hx, hy), int(hr + 1 * k))
        pygame.draw.polygon(s, C((240, 200, 70)), [pt(hx, hy, face, 3 * k, -4 * k), pt(hx, hy, face, 10 * k, 0), pt(hx, hy, face, 3 * k, 4 * k)])
    elif helm == 'astas':
        pygame.draw.circle(s, C(skin), (hx, hy), int(hr))
        for sd in (-1, 1):
            pygame.draw.line(s, C((120, 90, 60)), pt(hx, hy, face, 0, sd * 4 * k), pt(hx, hy, face, -4 * k, sd * 14 * k), max(1, int(2 * k)))
            pygame.draw.line(s, C((120, 90, 60)), pt(hx, hy, face, -2 * k, sd * 9 * k), pt(hx, hy, face, 4 * k, sd * 13 * k), max(1, int(2 * k)))
    elif helm == 'orejas':
        for sd in (-1, 1):
            pygame.draw.polygon(s, C(col), [pt(hx, hy, face, 0, sd * 4 * k), pt(hx, hy, face, -4 * k, sd * 12 * k), pt(hx, hy, face, 3 * k, sd * 5 * k)])
        pygame.draw.circle(s, C(col), (hx, hy), int(hr * 0.9))
        pygame.draw.circle(s, C((255, 230, 80)), pt(hx, hy, face, 4 * k, -2 * k), max(1, int(1.5 * k)))
        pygame.draw.circle(s, C((255, 230, 80)), pt(hx, hy, face, 4 * k, 2 * k), max(1, int(1.5 * k)))
    elif helm == 'calavera':
        pygame.draw.circle(s, C(skin), (hx, hy), int(hr))
        pygame.draw.circle(s, C((30, 20, 20)), pt(hx, hy, face, 3 * k, -2.5 * k), max(1, int(1.8 * k)))
        pygame.draw.circle(s, C((30, 20, 20)), pt(hx, hy, face, 3 * k, 2.5 * k), max(1, int(1.8 * k)))
    elif helm == 'vendas':
        pygame.draw.circle(s, C(skin), (hx, hy), int(hr))
        for i in range(3):
            pygame.draw.line(s, C(shade(skin, 0.8)), pt(hx, hy, face, -4 * k + i * 4 * k, -6 * k), pt(hx, hy, face, -2 * k + i * 4 * k, 6 * k), 1)
        pygame.draw.circle(s, C((255, 200, 60)), pt(hx, hy, face, 4 * k, 0), max(1, int(1.5 * k)))
    elif helm == 'calvo':
        pygame.draw.circle(s, C(skin), (hx, hy), int(hr))
        pygame.draw.circle(s, C(shade(skin, 1.1)), pt(hx, hy, face, -1 * k, -2 * k), int(hr * 0.4))
    else:
        pygame.draw.circle(s, C(skin), (hx, hy), int(hr))
        pygame.draw.circle(s, C(head), pt(hx, hy, face, -2 * k, 0), int(hr * 0.9))


# =================================================================== criaturas
def draw_quad(*a, **kw):
    return gfx34.draw_quad(*a, **kw)


def draw_quad_top(s, x, y, face, col, col2, style, t, k=1.0, fl=False, moving=True):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    L = 16 * k
    W = 8 * k
    if style in ('jabali',):
        L, W = 15 * k, 11 * k
    elif style == 'sapo':
        L, W = 13 * k, 14 * k
    elif style == 'salamandra':
        L, W = 18 * k, 6 * k
    shadow(s, x + 4 * k, y + 6 * k, L * 1.1, W * 1.3, 70)
    ph = t * 12 if moving else 0
    # patas
    for fx in (-0.55, 0.55):
        for sd in (-1, 1):
            sw = math.sin(ph + (fx > 0) * math.pi + (sd > 0) * math.pi) * 4 * k
            p = pt(x, y, face, fx * L + sw, sd * (W + 2 * k))
            pygame.draw.circle(s, C(shade(col, 0.6)), p, max(2, int(3.4 * k)))
    # cola
    tw = math.sin(t * 8) * 0.4
    if style == 'salamandra':
        pts = [pt(x, y, face, -L - i * 6 * k, math.sin(t * 8 + i) * 4 * k) for i in range(5)]
        pygame.draw.lines(s, C(col), False, [pt(x, y, face, -L * 0.6, 0)] + pts, max(2, int(5 * k)))
    elif style != 'sapo':
        tl = pt(x, y, face + tw * 0.2, -L - 9 * k, math.sin(t * 7) * 4 * k)
        pygame.draw.line(s, C(shade(col, 0.8)), pt(x, y, face, -L * 0.8, 0), tl, max(2, int(4 * k)))
    # cuerpo
    pygame.draw.polygon(s, C(shade(col, 0.75)), epoly(x, y, L, W, face, 16))
    pygame.draw.polygon(s, C(col), epoly(*pt(x, y, face, 0, -1 * k), L * 0.9, W * 0.75, face, 16))
    if style in ('lobo', 'lobo_rey', 'bicefala'):
        for i in range(4):
            p = pt(x, y, face, -L * 0.4 + i * 5 * k, 0)
            pygame.draw.circle(s, C(shade(col, 0.6)), p, max(1, int(2 * k)))
    if style == 'salamandra':
        for i in range(4):
            pygame.draw.circle(s, C((255, 220, 60)), pt(x, y, face, -L * 0.5 + i * 7 * k, (-1) ** i * 2 * k), max(1, int(2 * k)))
    if style == 'sapo':
        for i in range(5):
            pygame.draw.circle(s, C(shade(col, 0.65)), pt(x, y, face, (i - 2) * 4 * k, ((i * 7) % 5 - 2) * 3 * k), max(1, int(2 * k)))
    heads = [0] if style != 'bicefala' else [-0.45, 0.45]
    for ho in heads:
        hp = pt(x, y, face + ho, L * 0.95, 0)
        hr = 6.5 * k if style not in ('sapo',) else 8 * k
        if style == 'lobo_rey':
            hr = 7.5 * k
        pygame.draw.circle(s, C(shade(col, 0.95)), hp, int(hr))
        snout = pt(hp[0], hp[1], face + ho, hr * 0.9, 0)
        if style in ('lobo', 'lobo_rey', 'bicefala'):
            pygame.draw.circle(s, C(shade(col, 1.1)), snout, int(hr * 0.55))
            for sd in (-1, 1):
                pygame.draw.polygon(s, C(shade(col, 0.7)), [pt(hp[0], hp[1], face + ho, -2 * k, sd * 3 * k), pt(hp[0], hp[1], face + ho, -6 * k, sd * 8 * k),
                                                          pt(hp[0], hp[1], face + ho, 1 * k, sd * 6 * k)])
            eye = (255, 60, 40) if style != 'lobo' or col[0] > 200 else (255, 210, 80)
            if col[2] > 220:
                eye = (120, 220, 255)
            pygame.draw.circle(s, C(eye), pt(hp[0], hp[1], face + ho, 3 * k, -2.5 * k), max(1, int(1.5 * k)))
            pygame.draw.circle(s, C(eye), pt(hp[0], hp[1], face + ho, 3 * k, 2.5 * k), max(1, int(1.5 * k)))
        elif style == 'jabali':
            pygame.draw.circle(s, C((150, 110, 100)), snout, int(hr * 0.5))
            for sd in (-1, 1):
                pygame.draw.line(s, C((240, 235, 220)), pt(hp[0], hp[1], face, 4 * k, sd * 4 * k), pt(hp[0], hp[1], face, 11 * k, sd * 7 * k), max(1, int(2 * k)))
        elif style == 'sapo':
            for sd in (-1, 1):
                ep = pt(hp[0], hp[1], face, 2 * k, sd * 5 * k)
                pygame.draw.circle(s, C((230, 220, 90)), ep, max(2, int(3 * k)))
                pygame.draw.circle(s, C((20, 20, 20)), ep, max(1, int(1.5 * k)))
        elif style == 'salamandra':
            pygame.draw.circle(s, C((255, 230, 80)), pt(hp[0], hp[1], face, 2 * k, -3 * k), max(1, int(1.5 * k)))
            pygame.draw.circle(s, C((255, 230, 80)), pt(hp[0], hp[1], face, 2 * k, 3 * k), max(1, int(1.5 * k)))
    if style == 'lobo_rey':
        for i in range(5):
            a = (i - 2) * 0.35
            pygame.draw.polygon(s, C(col2), [pt(x, y, face, L * 0.3, a * 10 * k), pt(x, y, face + a, L * 0.3 + 2, 0), pt(x, y, face, L * 0.1 - 10 * k, a * 18 * k)])


def draw_spider(s, x, y, face, col, col2, t, k=1.0, fl=False, moving=True):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    shadow(s, x + 3 * k, y + 5 * k, 16 * k, 13 * k, 70)
    ph = t * 14 if moving else 0
    for sd in (-1, 1):
        for i in range(4):
            base = pt(x, y, face, (1.5 - i) * 3 * k, sd * 4 * k)
            sw = math.sin(ph + i * 1.3 + (sd > 0) * 2) * 3 * k
            knee = pt(x, y, face, (1.5 - i) * 7 * k + sw, sd * 15 * k)
            foot = pt(x, y, face, (1.5 - i) * 10 * k + sw, sd * 22 * k)
            pygame.draw.line(s, C(shade(col, 0.7)), base, knee, max(1, int(2.4 * k)))
            pygame.draw.line(s, C(shade(col, 0.7)), knee, foot, max(1, int(1.8 * k)))
    ab = pt(x, y, face, -10 * k, 0)
    pygame.draw.circle(s, C(col), ab, int(11 * k))
    pygame.draw.circle(s, C(col2), ab, int(4 * k))
    pygame.draw.polygon(s, C(col2), epoly(ab[0], ab[1], 7 * k, 2 * k, face, 8))
    hd = pt(x, y, face, 5 * k, 0)
    pygame.draw.circle(s, C(shade(col, 1.2)), hd, int(7 * k))
    for i in range(4):
        pygame.draw.circle(s, C((255, 40, 40)), pt(hd[0], hd[1], face, 4 * k, (i - 1.5) * 2.4 * k), max(1, int(1.3 * k)))


def draw_scorpion(s, x, y, face, col, t, k=1.0, fl=False, moving=True, beetle=False):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    shadow(s, x + 3 * k, y + 5 * k, 16 * k, 12 * k, 70)
    ph = t * 12 if moving else 0
    for sd in (-1, 1):
        for i in range(3):
            sw = math.sin(ph + i * 1.6 + (sd > 0) * 2) * 3 * k
            pygame.draw.line(s, C(shade(col, 0.65)), pt(x, y, face, (1 - i) * 5 * k, sd * 6 * k), pt(x, y, face, (1 - i) * 7 * k + sw, sd * 16 * k), max(1, int(2 * k)))
    if beetle:
        pygame.draw.polygon(s, C(shade(col, 0.7)), epoly(x, y, 15 * k, 11 * k, face, 16))
        pygame.draw.polygon(s, C(col), epoly(*pt(x, y, face, 0, -1), 13 * k, 9 * k, face, 16))
        pygame.draw.line(s, C(shade(col, 0.5)), pt(x, y, face, 8 * k, 0), pt(x, y, face, -14 * k, 0), max(1, int(2 * k)))
        pygame.draw.polygon(s, C((240, 220, 255)), [pt(x, y, face, 12 * k, -3 * k), pt(x, y, face, 24 * k, 0), pt(x, y, face, 12 * k, 3 * k)])
        pygame.draw.circle(s, C((255, 240, 255)), pt(x, y, face, -3 * k, -4 * k), max(1, int(3 * k)))
        return
    # pinzas
    for sd in (-1, 1):
        a1 = pt(x, y, face, 8 * k, sd * 5 * k)
        a2 = pt(x, y, face, 16 * k, sd * 10 * k)
        pygame.draw.line(s, C(col), a1, a2, max(2, int(3 * k)))
        pygame.draw.circle(s, C(shade(col, 1.1)), pt(x, y, face, 20 * k, sd * 9 * k), max(2, int(4.5 * k)))
    pygame.draw.polygon(s, C(shade(col, 0.8)), epoly(x, y, 11 * k, 8 * k, face, 12))
    # cola curvada sobre el lomo
    tw = math.sin(t * 5) * 2 * k
    pts = [pt(x, y, face, -10 * k, 0), pt(x, y, face, -18 * k, tw), pt(x, y, face, -20 * k, 4 * k + tw), pt(x, y, face, -14 * k, 6 * k), pt(x, y, face, -6 * k, 4 * k)]
    for i, p in enumerate(pts):
        pygame.draw.circle(s, C(shade(col, 0.9 + i * 0.05)), p, max(2, int((5 - i * 0.5) * k)))
    pygame.draw.circle(s, C((60, 30, 30)), pts[-1], max(1, int(2.5 * k)))


def draw_blob(s, x, y, col, t, r, fl=False, glow_=False, face=0):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    shadow(s, x + 2, y + r * 0.5, r, r * 0.5, 70)
    pts = []
    for i in range(14):
        a = i / 14 * TAU
        m = r * (1 + 0.1 * math.sin(t * 6 + i * 1.7))
        pts.append((x + math.cos(a) * m, y + math.sin(a) * m * 0.85))
    pygame.draw.polygon(s, C(shade(col, 0.7)), pts)
    pygame.draw.circle(s, C(col), (x - r * 0.1, y - r * 0.15), int(r * 0.75))
    pygame.draw.circle(s, C(shade(col, 1.4)), (x - r * 0.35, y - r * 0.4), max(2, int(r * 0.25)))
    for sd in (-1, 1):
        ep = pt(x, y, face, r * 0.3, sd * r * 0.3)
        pygame.draw.circle(s, C((20, 20, 20) if not glow_ else (255, 250, 200)), ep, max(1, int(r * 0.13)))


def draw_swarm(s, x, y, col, t, r, fl=False):
    for i in range(14):
        a = t * (3 + i % 3) + i * 2.1
        d = r * (0.3 + 0.7 * abs(math.sin(t * 2 + i)))
        px, py = x + math.cos(a) * d, y + math.sin(a * 1.3) * d
        pygame.draw.circle(s, WHITE if fl else shade(col, 0.8 + (i % 3) * 0.2), (px, py), 2)


def draw_worm(s, x, y, face, col, col2, t, k=1.0, fl=False, hidden=False):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    if hidden:
        pygame.draw.ellipse(s, (120, 100, 70), (x - 16 * k, y - 8 * k, 32 * k, 16 * k))
        for i in range(5):
            a = t * 5 + i
            pygame.draw.circle(s, (150, 130, 90), (x + math.cos(a) * 12 * k, y + math.sin(a) * 6 * k), max(2, int(3 * k)))
        return
    n = 7
    segs = []
    for i in range(n):
        segs.append(pt(x, y, face, -i * 8 * k, math.sin(t * 6 - i * 0.8) * 4 * k))
    shadow(s, x + 4 * k, y + 6 * k, 30 * k, 12 * k, 60)
    for i in range(n - 1, -1, -1):
        rr = (12 - i * 0.9) * k
        pygame.draw.circle(s, C(shade(col, 0.75 + (i % 2) * 0.15)), segs[i], int(rr))
    hp = segs[0]
    pygame.draw.circle(s, C(col2), pt(hp[0], hp[1], face, 6 * k, 0), int(6 * k))
    for i in range(4):
        a = face + (i - 1.5) * 0.6
        pygame.draw.line(s, C((240, 230, 210)), pt(hp[0], hp[1], face, 6 * k, 0), (hp[0] + math.cos(a) * 16 * k, hp[1] + math.sin(a) * 16 * k), max(1, int(2 * k)))


def draw_big(*a, **kw):
    return gfx34.draw_big(*a, **kw)


def draw_big_top(s, x, y, face, col, col2, style, t, k=1.0, fl=False, moving=True):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    R = 20 * k
    shadow(s, x + 5 * k, y + 8 * k, R * 1.1, R * 0.8, 80)
    sw = math.sin(t * 5) * 3 * k if moving else 0
    if style == 'treant':
        for sd in (-1, 1):
            arm = pt(x, y, face, 6 * k + sw * sd, sd * 22 * k)
            pygame.draw.line(s, C(col), pt(x, y, face, 0, sd * 10 * k), arm, max(3, int(6 * k)))
            for j in range(3):
                pygame.draw.line(s, C(col), arm, pt(arm[0], arm[1], face + (j - 1) * 0.6, 9 * k, 0), max(1, int(2 * k)))
        pygame.draw.circle(s, C(shade(col, 0.8)), (x, y), int(R * 0.8))
        for i in range(7):
            a = i / 7 * TAU + 0.3
            pygame.draw.circle(s, C(shade(col2, 0.8 + 0.08 * (i % 3))), (x + math.cos(a) * R * 0.6, y + math.sin(a) * R * 0.6 - 3 * k), int(R * 0.5))
        pygame.draw.circle(s, C(col2), (x - 3 * k, y - 6 * k), int(R * 0.55))
        for sd in (-1, 1):
            pygame.draw.circle(s, C((255, 230, 100)), pt(x, y, face, R * 0.55, sd * 5 * k), max(1, int(2.2 * k)))
    elif style == 'yeti':
        for sd in (-1, 1):
            pygame.draw.circle(s, C(shade(col, 0.85)), pt(x, y, face, 8 * k + sw * sd, sd * 19 * k), int(7 * k))
        for i in range(10):
            a = i / 10 * TAU
            pygame.draw.circle(s, C(shade(col, 0.85)), (x + math.cos(a) * R * 0.75, y + math.sin(a) * R * 0.75), int(R * 0.35))
        pygame.draw.circle(s, C(col), (x, y), int(R * 0.85))
        hp = pt(x, y, face, R * 0.55, 0)
        pygame.draw.circle(s, C(col2), hp, int(7 * k))
        for sd in (-1, 1):
            pygame.draw.circle(s, C((20, 30, 60)), pt(hp[0], hp[1], face, 2 * k, sd * 3 * k), max(1, int(1.5 * k)))
            pygame.draw.polygon(s, C((240, 240, 230)), [pt(hp[0], hp[1], face, -2 * k, sd * 5 * k), pt(hp[0], hp[1], face, -8 * k, sd * 12 * k), pt(hp[0], hp[1], face, 1 * k, sd * 8 * k)])
    elif style in ('magma', 'cristal'):
        rocks = 8
        for i in range(rocks):
            a = i / rocks * TAU + 0.4
            p = (x + math.cos(a) * R * 0.7, y + math.sin(a) * R * 0.7)
            rr = R * (0.42 + 0.08 * ((i * 7) % 3))
            if style == 'cristal':
                pts = [(p[0] + math.cos(a + j / 5 * TAU) * rr, p[1] + math.sin(a + j / 5 * TAU) * rr) for j in range(5)]
                pygame.draw.polygon(s, C(shade(col, 0.8 + 0.1 * (i % 3))), pts)
                pygame.draw.line(s, C(col2), pts[0], pts[2], 1)
            else:
                pygame.draw.circle(s, C(shade(col, 0.9 + 0.15 * (i % 3))), p, int(rr))
        for sd in (-1, 1):
            fist = pt(x, y, face, 10 * k + sw * sd, sd * 24 * k)
            pygame.draw.circle(s, C(shade(col, 1.1)), fist, int(8 * k))
            if style == 'magma':
                pygame.draw.circle(s, C(col2), fist, int(3 * k))
        pygame.draw.circle(s, C(col), (x, y), int(R * 0.75))
        if style == 'magma':
            for i in range(5):
                a = i / 5 * TAU + t
                pygame.draw.line(s, C(col2), (x, y), (x + math.cos(a) * R * 0.7, y + math.sin(a) * R * 0.7), max(1, int(2 * k)))
            pygame.draw.circle(s, C((255, 220, 120)), (x, y), int(R * 0.3))
        else:
            pygame.draw.polygon(s, C(col2), [pt(x, y, face, R * 0.6, 0), pt(x, y, face, 0, R * 0.4), pt(x, y, face, -R * 0.4, 0), pt(x, y, face, 0, -R * 0.4)])
            pygame.draw.circle(s, C((255, 255, 255)), pt(x, y, face, R * 0.3, 0), max(2, int(3 * k)))
        for sd in (-1, 1):
            pygame.draw.circle(s, C((255, 240, 160) if style == 'magma' else (255, 230, 255)), pt(x, y, face, R * 0.55, sd * 5 * k), max(1, int(2.2 * k)))


def draw_mushroom(s, x, y, face, col, col2, t, k=1.0, fl=False, windup=False):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    pulse = (1 + 0.25 * abs(math.sin(t * 20))) if windup else 1
    shadow(s, x + 2, y + 5, 12 * k, 7 * k, 70)
    R = 12 * k * pulse
    pygame.draw.circle(s, C(shade(col, 0.7)), (x, y), int(R))
    pygame.draw.circle(s, C(col if not windup or int(t * 12) % 2 else (255, 255, 255)), (x - 1, y - 1), int(R * 0.85))
    for i in range(5):
        a = i / 5 * TAU + 0.5
        pygame.draw.circle(s, C(col2), (x + math.cos(a) * R * 0.5, y + math.sin(a) * R * 0.5), max(1, int(2.5 * k)))
    for sd in (-1, 1):
        pygame.draw.circle(s, C((20, 20, 20)), pt(x, y, face, R * 0.4, sd * 3 * k), max(1, int(1.6 * k)))


def draw_ghost(s, x, y, face, col, t, k=1.0, fl=False, alpha=170):
    R = int(16 * k)
    surf = pygame.Surface((R * 4, R * 4), pygame.SRCALPHA)
    cx, cy = R * 2, R * 2
    c = WHITE if fl else col
    tail = []
    for i in range(7):
        tail.append(pt(cx, cy, face, -i * 4 * k, math.sin(t * 6 + i) * 3 * k * (i / 3)))
    for i in range(6, -1, -1):
        pygame.draw.circle(surf, (*shade(c, 0.6 + i * 0.03), int(alpha * (1 - i / 8))), tail[i], max(2, int((10 - i * 1.2) * k)))
    pygame.draw.circle(surf, (*c, alpha), (cx, cy), int(10 * k))
    pygame.draw.circle(surf, (*shade(c, 1.2), alpha), (cx - 2 * k, cy - 3 * k), int(5 * k))
    for sd in (-1, 1):
        pygame.draw.circle(surf, (20, 10, 30, 230), pt(cx, cy, face, 4 * k, sd * 3.5 * k), max(1, int(2 * k)))
    s.blit(surf, (x - cx, y - cy - math.sin(t * 3) * 3))


def draw_flyer(s, x, y, face, col, col2, style, t, k=1.0, fl=False):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    hover = math.sin(t * 4) * 3
    shadow(s, x + 6, y + 12, 9 * k, 5 * k, 50)
    y -= 8 + hover
    flap = abs(math.sin(t * (18 if style == 'imp' else 9)))
    for sd in (-1, 1):
        if style == 'polilla':
            w1 = [pt(x, y, face, 2 * k, sd * 3 * k), pt(x, y, face, 12 * k, sd * (8 + 10 * flap) * k), pt(x, y, face, -2 * k, sd * (14 + 6 * flap) * k)]
            w2 = [pt(x, y, face, -2 * k, sd * 3 * k), pt(x, y, face, -12 * k, sd * (8 + 6 * flap) * k), pt(x, y, face, -4 * k, sd * (12 + 4 * flap) * k)]
            pygame.draw.polygon(s, C(col), w1)
            pygame.draw.polygon(s, C(col2), w2)
            pygame.draw.circle(s, C(col2), w1[1], max(1, int(2.5 * k)))
        else:
            w = [pt(x, y, face, 2 * k, sd * 4 * k), pt(x, y, face, 6 * k, sd * (10 + 8 * flap) * k), pt(x, y, face, -4 * k, sd * (16 + 4 * flap) * k),
                 pt(x, y, face, -6 * k, sd * 6 * k)]
            pygame.draw.polygon(s, C(col2), w)
            pygame.draw.lines(s, C(shade(col, 0.8)), False, w[:3], 1)
    pygame.draw.polygon(s, C(col), epoly(x, y, 7 * k, 4.5 * k, face, 10))
    hp = pt(x, y, face, 6 * k, 0)
    pygame.draw.circle(s, C(shade(col, 1.15)), hp, int(4 * k))
    if style == 'imp':
        for sd in (-1, 1):
            pygame.draw.line(s, C((40, 20, 20)), pt(hp[0], hp[1], face, 0, sd * 2 * k), pt(hp[0], hp[1], face, -5 * k, sd * 6 * k), 2)
        pygame.draw.circle(s, C((255, 230, 60)), pt(hp[0], hp[1], face, 2 * k, 0), max(1, int(1.5 * k)))
    else:
        for sd in (-1, 1):
            pygame.draw.line(s, C(col2), pt(hp[0], hp[1], face, 2 * k, sd * 1 * k), pt(hp[0], hp[1], face, 9 * k, sd * 6 * k), 1)


def draw_turret(s, x, y, face, col, style, t, k=1.0, fl=False, windup=False):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    shadow(s, x + 4, y + 6, 18 * k, 12 * k, 80)
    base = (80, 90, 110) if style == 'hielo' else (70, 60, 90)
    pts = [(x + math.cos(i / 6 * TAU) * 16 * k, y + math.sin(i / 6 * TAU) * 16 * k) for i in range(6)]
    pygame.draw.polygon(s, C(shade(base, 0.8)), pts)
    pygame.draw.polygon(s, C(base), [(px_ - 1, py_ - 2) for px_, py_ in pts], 0)
    pygame.draw.polygon(s, C(shade(base, 1.3)), pts, 2)
    spin = t * (4 if windup else 1.2)
    pts2 = [(x + math.cos(spin + i / 4 * TAU) * 10 * k, y - 4 * k + math.sin(spin + i / 4 * TAU) * 10 * k) for i in range(4)]
    pygame.draw.polygon(s, C(col), pts2)
    pygame.draw.polygon(s, C(shade(col, 1.4)), pts2, 1)
    pygame.draw.circle(s, C((255, 255, 255)), (x, y - 4 * k), max(2, int((4 if windup else 2.5) * k)))


def draw_hydra(s, x, y, face, col, col2, t, k=1.0, fl=False):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    shadow(s, x + 6, y + 10, 34 * k, 22 * k, 80)
    pygame.draw.polygon(s, C(shade(col, 0.75)), epoly(x, y, 28 * k, 22 * k, face, 18))
    pygame.draw.polygon(s, C(col), epoly(*pt(x, y, face, 0, -2), 24 * k, 18 * k, face, 18))
    for i in range(6):
        pygame.draw.circle(s, C(col2), pt(x, y, face, -14 * k + i * 4 * k, ((i * 5) % 3 - 1) * 8 * k), max(2, int(3 * k)))
    for j, off in enumerate((-0.7, 0, 0.7)):
        sway = math.sin(t * 2.5 + j * 2) * 0.25
        pts = [pt(x, y, face + off * (0.6 + i * 0.1) + sway * i / 4, 14 * k + i * 9 * k, 0) for i in range(5)]
        for i, p in enumerate(pts):
            pygame.draw.circle(s, C(shade(col, 0.85 + i * 0.04)), p, int((8 - i * 0.5) * k))
        hp = pts[-1]
        ha = face + off + sway
        pygame.draw.polygon(s, C(shade(col, 1.1)), epoly(hp[0], hp[1], 10 * k, 6.5 * k, ha, 10))
        for sd in (-1, 1):
            pygame.draw.circle(s, C((255, 240, 80)), pt(hp[0], hp[1], ha, 3 * k, sd * 3 * k), max(1, int(1.8 * k)))
        pygame.draw.line(s, C((230, 230, 200)), pt(hp[0], hp[1], ha, 8 * k, -2 * k), pt(hp[0], hp[1], ha, 12 * k, -1 * k), 1)


def draw_dragon(s, x, y, face, col, col2, t, k=1.0, fl=False):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    shadow(s, x + 14, y + 22, 50 * k, 26 * k, 70)
    flap = math.sin(t * 3)
    for sd in (-1, 1):
        root = pt(x, y, face, 4 * k, sd * 10 * k)
        tip1 = pt(x, y, face, (8 + 6 * flap) * k, sd * (52 + 6 * flap) * k)
        tip2 = pt(x, y, face, -18 * k, sd * (60 + 4 * flap) * k)
        tip3 = pt(x, y, face, -30 * k, sd * 34 * k)
        back = pt(x, y, face, -14 * k, sd * 10 * k)
        pygame.draw.polygon(s, C(shade(col2, 0.7)), [root, tip1, tip2, tip3, back])
        for tp in (tip1, tip2, tip3):
            pygame.draw.line(s, C(shade(col, 0.7)), root, tp, max(1, int(2 * k)))
    tail = [pt(x, y, face, -20 * k - i * 9 * k, math.sin(t * 3 + i * 0.7) * 6 * k) for i in range(6)]
    for i, p in enumerate(tail):
        pygame.draw.circle(s, C(shade(col, 0.8)), p, int((9 - i * 1.2) * k))
    pygame.draw.polygon(s, C(shade(col, 0.75)), epoly(x, y, 24 * k, 14 * k, face, 16))
    pygame.draw.polygon(s, C(col), epoly(*pt(x, y, face, 0, -2), 20 * k, 11 * k, face, 16))
    for i in range(5):
        pygame.draw.polygon(s, C(col2), [pt(x, y, face, -14 * k + i * 7 * k, -3 * k), pt(x, y, face, -10 * k + i * 7 * k, 0), pt(x, y, face, -14 * k + i * 7 * k, 3 * k)])
    neck = [pt(x, y, face, 18 * k + i * 7 * k, math.sin(t * 2 + i) * 2 * k) for i in range(4)]
    for i, p in enumerate(neck):
        pygame.draw.circle(s, C(shade(col, 0.9)), p, int((8 - i) * k))
    hp = pt(x, y, face, 46 * k, 0)
    pygame.draw.polygon(s, C(shade(col, 1.05)), epoly(hp[0], hp[1], 12 * k, 8 * k, face, 10))
    for sd in (-1, 1):
        pygame.draw.line(s, C((220, 210, 190)), pt(hp[0], hp[1], face, -4 * k, sd * 5 * k), pt(hp[0], hp[1], face, -16 * k, sd * 11 * k), max(1, int(3 * k)))
        pygame.draw.circle(s, C(col2), pt(hp[0], hp[1], face, 4 * k, sd * 4 * k), max(1, int(2 * k)))


def draw_nightlord(s, x, y, face, col, col2, t, k=1.0, fl=False, p2=False):
    C = (lambda c: WHITE) if fl else (lambda c: c)
    hover = math.sin(t * 2) * 4
    shadow(s, x + 8, y + 26, 34 * k, 16 * k, 90)
    y -= 12 + hover
    flap = math.sin(t * 2.2)
    for sd in (-1, 1):
        for j in range(4):
            a = sd * (0.9 + j * 0.35) + flap * 0.1 * sd
            L = (50 + j * 8) * k
            p = pt(x, y, face + math.pi, 0, 0)
            tip = (x + math.cos(face + math.pi + a) * L, y + math.sin(face + math.pi + a) * L)
            mid = (x + math.cos(face + math.pi + a - sd * 0.25) * L * 0.6, y + math.sin(face + math.pi + a - sd * 0.25) * L * 0.6)
            pygame.draw.polygon(s, C((30 + j * 8, 10, 50 + j * 10)), [p, mid, tip, (x + math.cos(face + math.pi + a + sd * 0.12) * L * 0.5, y + math.sin(face + math.pi + a + sd * 0.12) * L * 0.5)])
    ring = (255, 200, 80) if p2 else col2
    pygame.draw.circle(s, C(ring), (x, y), int(30 * k), max(2, int(4 * k)))
    for i in range(16):
        a = i / 16 * TAU + t * 0.6
        pygame.draw.line(s, C(ring), (x + math.cos(a) * 32 * k, y + math.sin(a) * 32 * k), (x + math.cos(a) * (40 + 6 * math.sin(t * 5 + i)) * k, y + math.sin(a) * (40 + 6 * math.sin(t * 5 + i)) * k), 2)
    pygame.draw.circle(s, C((8, 4, 14)), (x, y), int(27 * k))
    pygame.draw.polygon(s, C(col), epoly(x, y, 14 * k, 20 * k, face, 16))
    pygame.draw.polygon(s, C((60, 30, 90)), epoly(*pt(x, y, face, 0, 0), 10 * k, 16 * k, face, 16), 2)
    hp = pt(x, y, face, 6 * k, 0)
    pygame.draw.circle(s, C((14, 8, 20)), hp, int(9 * k))
    for i in range(5):
        a = face + (i - 2) * 0.45
        pygame.draw.line(s, C(ring), hp, (hp[0] + math.cos(a) * 15 * k, hp[1] + math.sin(a) * 15 * k), max(1, int(2 * k)))
    for sd in (-1, 1):
        pygame.draw.circle(s, C((255, 255, 255)), pt(hp[0], hp[1], face, 4 * k, sd * 3 * k), max(1, int(2 * k)))


# =================================================================== icono de armas (UI)
_icon_cache = {}


def weapon_icon(cat, size=44, rarity=0, elem=''):
    key = (cat, size, rarity, elem)
    s = _icon_cache.get(key)
    if s:
        return s
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    k = size / 44 * 0.95
    a = -math.pi / 4
    lc = WEAPON_CATS.get(cat, {}).get('look', cat)
    if cat.startswith('u_'):
        elem = elem or 'u'
    L = {'lanza': 52, 'guadana': 40, 'mandoble': 46, 'baston': 37, 'martillo': 34, 'hacha': 32, 'latigo': 54, 'vara': 36, 'mangual': 40,
         'rodela': 32}.get(lc, 30) + (10 if cat.startswith('u_') else 0)
    hx = size / 2 - math.cos(a) * L * k / 2
    hy = size / 2 - math.sin(a) * L * k / 2
    if lc in ('arco', 'ballesta', 'sello', 'punos', 'tomo', 'chakram', 'cuchillos'):
        hx, hy = size * 0.3, size * 0.7
    if elem:
        g = glow(int(size * 0.45), WEAPON_CATS[cat]['ucol'] if elem == 'u' else ELEM_COLORS[elem])
        s2 = pygame.Surface((size, size))
        s2.fill((0, 0, 0))
        s2.blit(g, (size / 2 - g.get_width() / 2, size / 2 - g.get_height() / 2))
        s2.set_colorkey((0, 0, 0))
        s2.set_alpha(140)
        s.blit(s2, (0, 0))
    draw_weapon(s, cat, hx, hy, a, k * (0.8 if lc in ('lanza', 'latigo') else 1.0) * (0.85 if cat.startswith('u_') else 1.0))
    _icon_cache[key] = s
    return s


def talisman_icon(key, size=44, rarity=0):
    k2 = ('tal', key, size, rarity)
    s = _icon_cache.get(k2)
    if s:
        return s
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    c = RARITY_COLORS[rarity]
    cx = cy = size // 2
    pygame.draw.line(s, (200, 190, 150), (cx - 10, 4), (cx, cy - 8), 1)
    pygame.draw.line(s, (200, 190, 150), (cx + 10, 4), (cx, cy - 8), 1)
    pts = [(cx + math.cos(i / 6 * TAU + 0.5) * size * 0.28, cy + 3 + math.sin(i / 6 * TAU + 0.5) * size * 0.28) for i in range(6)]
    pygame.draw.polygon(s, shade(c, 0.6), pts)
    pygame.draw.polygon(s, c, pts, 2)
    stat = TALISMANS[key]['stat']
    sym = {'hp': (230, 60, 60), 'dmg': (255, 140, 50), 'spd': (120, 230, 255), 'ls': (200, 30, 60), 'crit': (255, 240, 100), 'cdr': (150, 200, 255),
           'dr': (180, 180, 200), 'flask': (255, 120, 80), 'runes': (255, 210, 80), 'aspd': (160, 255, 160), 'stregen': (120, 220, 120),
           'ult': (220, 120, 255), 'st': (100, 200, 100)}.get(stat, (255, 255, 255))
    pygame.draw.circle(s, sym, (cx, cy + 3), int(size * 0.12))
    pygame.draw.circle(s, (255, 255, 255), (cx - 2, cy + 1), max(1, int(size * 0.04)))
    fam = TAL_FAMILY.get(key)
    if fam:
        fc = TAL_FAMILIES[fam][1]
        gy = cy - size * 0.2
        pygame.draw.polygon(s, (20, 16, 20), [(cx, gy - 5), (cx + 5, gy), (cx, gy + 5), (cx - 5, gy)])
        pygame.draw.polygon(s, fc, [(cx, gy - 4), (cx + 4, gy), (cx, gy + 4), (cx - 4, gy)])
    _icon_cache[k2] = s
    return s


# =================================================================== retrato de personaje
def char_portrait(char, size=64, t=0.0):
    c = CHARACTERS[char]
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    k = size / 30
    draw_humanoid(s, size / 2, size * 0.44 + 35 * k, math.pi / 2 - 0.35, c['col'], c['col2'], char, t, scale=k, wpn=None, moving=False)
    return s


def draw_horse(*a, **kw):
    return gfx34.draw_horse(*a, **kw)


def draw_horse_top(s, x, y, ang, t, moving=True, k=1.35):
    """Corcel espectral (vista cenital)."""
    body, dark, mane, light = (96, 86, 112), (44, 38, 54), (90, 235, 225), (140, 130, 160)
    gal = t * 14 if moving else 0
    shadow(s, x + 4 * k, y + 8 * k, 30 * k, 13 * k, 90)
    for fx_ in (-0.55, 0.55):
        for sd in (-1, 1):
            sw = math.sin(gal + (fx_ > 0) * 2.4 + (sd > 0) * 1.2) * 7 * k
            p = pt(x, y, ang, fx_ * 24 * k + sw, sd * 10 * k)
            pygame.draw.circle(s, dark, p, max(2, int(4 * k)))
    tl = [pt(x, y, ang, (-26 - i * 6) * k, math.sin(t * 9 + i) * 3 * k) for i in range(4)]
    for i, q in enumerate(tl):
        pygame.draw.circle(s, mane, q, max(2, int((5 - i) * k)))
    pygame.draw.polygon(s, dark, epoly(x, y, 27 * k, 12 * k, ang, 16))
    pygame.draw.polygon(s, body, epoly(*pt(x, y, ang, 0, -1), 25 * k, 10 * k, ang, 16))
    pygame.draw.polygon(s, light, epoly(*pt(x, y, ang, 4 * k, -3 * k), 14 * k, 4 * k, ang, 12))
    neck = pt(x, y, ang, 26 * k, 0)
    head = pt(x, y, ang, 38 * k, 0)
    pygame.draw.line(s, body, pt(x, y, ang, 16 * k, 0), neck, max(3, int(9 * k)))
    pygame.draw.polygon(s, dark, epoly(head[0], head[1], 10 * k, 6.5 * k, ang, 10))
    pygame.draw.polygon(s, body, epoly(head[0], head[1], 9 * k, 5.5 * k, ang, 10))
    for i in range(5):
        pygame.draw.circle(s, mane, pt(x, y, ang, (12 + i * 5) * k, (-3 + math.sin(t * 8 + i) * 1.5) * k), max(2, int(3 * k)))
    for sd in (-1, 1):
        pygame.draw.circle(s, (180, 255, 250), pt(head[0], head[1], ang, 3 * k, sd * 3.5 * k), max(1, int(1.4 * k)))
    pygame.draw.polygon(s, (120, 40, 44), epoly(*pt(x, y, ang, -2 * k, 0), 9 * k, 9 * k, ang, 10))
    pygame.draw.polygon(s, (210, 180, 100), epoly(*pt(x, y, ang, -2 * k, 0), 9 * k, 9 * k, ang, 10), 2)


# ------------------------------------------------------------------ armas únicas
def draw_catalyst(s, cat, x, y, a, k=1.0):
    """Bastones y sellos de la historia: cada uno con su forma (ver magia.CATALYSTS)."""
    ca, sa = math.cos(a), math.sin(a)
    P = lambda f, sd=0: (x + (f * ca - sd * sa) * k, y + (f * sa + sd * ca) * k)
    W_ = lambda n: max(1, int(n * k))
    t = pygame.time.get_ticks() / 1000.0
    c = WEAPON_CATS.get(cat, {}).get('ucol') or (150, 150, 200)
    if cat == 'm_baston_aprendiz':
        # vara recta de fresno con un cristal azul pequeño engastado
        pygame.draw.line(s, (96, 70, 46), P(-12), P(32), W_(3))
        pygame.draw.line(s, (150, 120, 80), P(28, -3), P(28, 3), W_(2))
        pygame.draw.polygon(s, c, [P(31), P(36, -3), P(41), P(36, 3)])
        pygame.draw.circle(s, (220, 235, 255), P(36, -1), W_(1.5))
        return P(41)
    if cat == 'm_baston_ermitano':
        # rama torcida con musgo y un nudo
        pts = [P(-12 + i * 5, 2.5 * math.sin(i * 1.3)) for i in range(10)]
        pygame.draw.lines(s, (84, 66, 44), False, pts, W_(3))
        for i in (3, 6):
            pygame.draw.circle(s, (100, 140, 80), pts[i], W_(2))
        pygame.draw.circle(s, (70, 54, 36), P(36), W_(5))
        pygame.draw.circle(s, c, P(36), W_(3))
        return P(38)
    if cat == 'm_baston_primeros':
        # piedra clara de las ruinas, aro de oro y una gema de ámbar que late
        pygame.draw.line(s, (196, 188, 168), P(-12), P(32), W_(4))
        pygame.draw.line(s, (150, 142, 124), P(-12, 1), P(32, 1), W_(1))
        for f in (4, 18):
            pygame.draw.line(s, (220, 180, 80), P(f, -3), P(f, 3), W_(2))
        pygame.draw.circle(s, (220, 180, 80), P(37), W_(6), W_(2))
        g = 0.75 + 0.25 * math.sin(t * 3)
        pygame.draw.circle(s, (int(255 * g), int(170 * g), 60), P(37), W_(3.5))
        return P(37)
    if cat == 'm_baston_lentes':
        # bastón de latón rematado en una lente
        pygame.draw.line(s, (120, 96, 60), P(-12), P(30), W_(3))
        pygame.draw.line(s, (200, 170, 100), P(26, -5), P(30, 0), W_(2))
        pygame.draw.line(s, (200, 170, 100), P(26, 5), P(30, 0), W_(2))
        pygame.draw.circle(s, (40, 60, 90), P(38), W_(8))
        pygame.draw.circle(s, c, P(38), W_(6))
        pygame.draw.circle(s, (235, 245, 255), P(36, -2), W_(2))
        pygame.draw.circle(s, (210, 180, 110), P(38), W_(8), W_(2))
        return P(38)
    # sellos: se llevan en la mano, de frente
    cc = P(10)
    if cat == 'm_sello_llama':
        pygame.draw.circle(s, (200, 160, 70), cc, W_(8))
        pygame.draw.circle(s, (255, 230, 150), cc, W_(8), W_(2))
        fl = [(cc[0], cc[1] - 5 * k), (cc[0] + 3 * k, cc[1] + 1 * k), (cc[0], cc[1] + 4 * k), (cc[0] - 3 * k, cc[1] + 1 * k)]
        pygame.draw.polygon(s, (255, 120 + int(40 * math.sin(t * 5)), 40), fl)
        return cc
    if cat == 'm_sello_peregrino':
        # medallón de cuero y madera colgado de un cordel
        pygame.draw.line(s, (120, 96, 70), P(0), cc, W_(1))
        pygame.draw.circle(s, (130, 96, 60), cc, W_(7))
        pygame.draw.circle(s, (90, 64, 40), cc, W_(7), W_(2))
        pygame.draw.line(s, c, (cc[0] - 3 * k, cc[1]), (cc[0] + 3 * k, cc[1]), W_(2))
        pygame.draw.line(s, c, (cc[0], cc[1] - 4 * k), (cc[0], cc[1] + 4 * k), W_(2))
        return cc
    # m_sello_guardia: placa de acero con forma de escudo y una cruz grabada
    pts = [(cc[0] - 7 * k, cc[1] - 7 * k), (cc[0] + 7 * k, cc[1] - 7 * k), (cc[0] + 6 * k, cc[1] + 3 * k), (cc[0], cc[1] + 9 * k),
           (cc[0] - 6 * k, cc[1] + 3 * k)]
    pygame.draw.polygon(s, (120, 124, 136), pts)
    pygame.draw.polygon(s, (210, 214, 225), pts, W_(2))
    pygame.draw.line(s, (240, 220, 150), (cc[0], cc[1] - 5 * k), (cc[0], cc[1] + 5 * k), W_(2))
    pygame.draw.line(s, (240, 220, 150), (cc[0] - 4 * k, cc[1] - 2 * k), (cc[0] + 4 * k, cc[1] - 2 * k), W_(2))
    return cc


def draw_unique_weapon(s, cat, x, y, a, k=1.0):
    ca, sa = math.cos(a), math.sin(a)
    P = lambda f, sd=0: (x + (f * ca - sd * sa) * k, y + (f * sa + sd * ca) * k)
    W_ = lambda n: max(1, int(n * k))
    t = pygame.time.get_ticks() / 1000.0
    if cat == 'u_lanza_guia':
        # la lanza de Zahir: asta de guía de caravanas, hoja de sauce y el cordón rojo de Hamid atado al cuello
        pygame.draw.line(s, (70, 48, 32), P(-16), P(34), W_(2.6))
        pygame.draw.line(s, (140, 102, 64), P(-16, -0.6), P(34, -0.6), W_(0.8))
        for f in (-2, 6):
            pygame.draw.line(s, (44, 58, 104), P(f, -1.6), P(f + 3, 1.6), W_(1.4))
        pygame.draw.polygon(s, (176, 180, 186), [P(32), P(37, -3.4), P(47), P(37, 3.4)])
        pygame.draw.line(s, (236, 240, 244), P(33), P(46), W_(0.9))
        q = P(32)
        for j in range(3):
            sw = math.sin(t * 6 + j) * 1.6 * k
            pygame.draw.line(s, (176, 44, 36), q, (q[0] - (4 + j * 2) * k, q[1] + (4 + j * 1.4) * k + sw), W_(1.1))
        return P(47)
    if cat == 'u_hoces':
        # las dos hoces de Ulric: la de la mano y su gemela, cruzada detrás
        for sd, sh in ((7, 0.7), (0, 1.0)):
            col = (int(200 * sh), int(196 * sh), int(186 * sh))
            pygame.draw.line(s, (70, 50, 36), P(-5, sd), P(10, sd), W_(3))
            # hoja en media luna: arco exterior grueso y arco interior más cerrado
            outer = [P(9 + 14 * math.sin(u / 10 * 2.8), sd - 16 * (1 - math.cos(u / 10 * 2.8)) * 0.85) for u in range(11)]
            inner = [P(10 + 10 * math.sin(u / 10 * 2.8), sd - 2 - 12 * (1 - math.cos(u / 10 * 2.8)) * 0.85) for u in range(11)]
            pygame.draw.polygon(s, col, outer + inner[::-1])
            pygame.draw.lines(s, (240, 236, 228) if sh == 1.0 else col, False, inner, W_(1))
            if sh == 1.0:
                pygame.draw.lines(s, (130, 30, 30), False, outer[3:7], W_(1))
        return P(22, -12)
    if cat == 'u_garras':
        # garras de oso sobre un guante de piel: tres uñas curvas, oscuras, con la punta roja
        pygame.draw.circle(s, (96, 68, 46), (int(P(2)[0]), int(P(2)[1])), W_(5))
        for sd in (-4, 0, 4):
            pts = [P(4, sd), P(10, sd * 1.1), P(15, sd * 1.25 - 2), P(18, sd * 1.3 - 5)]
            pygame.draw.lines(s, (40, 32, 28), False, pts, W_(2))
            pygame.draw.line(s, (170, 40, 30), pts[-2], pts[-1], W_(1))
        return P(18, -5)
    if cat == 'u_cadena':
        # la cadena de Lisandro: mango de cuero, eslabones y el collar de oro en la punta
        pygame.draw.line(s, (70, 50, 36), P(-8), P(4), W_(4))
        for i in range(6):
            q = P(6 + i * 5, math.sin(t * 6 + i) * 2)
            pygame.draw.ellipse(s, (150, 150, 162), (q[0] - 3 * k, q[1] - 2 * k, 6 * k, 4 * k), W_(1))
        c_ = P(38, 0)
        pygame.draw.circle(s, (220, 186, 90), (int(c_[0]), int(c_[1])), W_(5), W_(2))
        return P(40)
    if cat == 'u_asta':
        # el asta del Ciervo de Musgo: hueso claro y nudoso, con dos puntas al final y el musgo creciéndole encima
        bone, moss = (214, 200, 166), (96, 140, 66)
        pygame.draw.line(s, (150, 132, 100), P(-12), P(30), W_(4))
        pygame.draw.line(s, bone, P(-12, -1), P(30, -1), W_(2))
        pygame.draw.line(s, bone, P(30), P(44, -2), W_(3))
        pygame.draw.line(s, bone, P(34, 0), P(42, 8), W_(2))
        pygame.draw.line(s, bone, P(24, 0), P(31, -8), W_(2))
        for f in (-4, 8, 18):
            pygame.draw.circle(s, moss, (int(P(f, 1)[0]), int(P(f, 1)[1])), W_(3))
        return P(44, -2)
    if cat == 'u_garfio':
        # el garfio de barquero de Abdón Sanguijuela: pértiga larga y oscura de agua, gancho de hierro y una punta
        pygame.draw.line(s, (76, 62, 46), P(-16), P(38), W_(3))
        pygame.draw.line(s, (110, 92, 66), P(-16, -1), P(38, -1), 1)
        pygame.draw.line(s, (90, 90, 96), P(38), P(48), W_(2))
        pygame.draw.lines(s, (120, 120, 128), False, [P(40), P(42, 6), P(38, 10), P(34, 8)], W_(2))
        pygame.draw.line(s, (150, 40, 40), P(36, 9), P(34, 8), W_(1))
        return P(48)
    if cat == 'u_pala':
        # la pala de Osric: mango largo con puño en T y hoja de hierro ancha y gastada, con tierra pegada
        pygame.draw.line(s, (58, 42, 30), P(-12), P(30), W_(3))
        pygame.draw.line(s, (96, 72, 50), P(-12, -1), P(30, -1), 1)
        pygame.draw.line(s, (58, 42, 30), P(-12, -4), P(-12, 4), W_(2))
        pygame.draw.polygon(s, (120, 120, 128), [P(29, -4), P(29, 4), P(40, 5), P(45, 0), P(40, -5)])
        pygame.draw.polygon(s, (92, 72, 52), [P(38, -4), P(44, 0), P(38, 4), P(41, 0)])
        return P(45)
    if cat == 'u_estoque':
        # el estoque de Lady Corvina: hoja fina y larga, cazoleta de lazo negro y una pluma atada al pomo
        pygame.draw.line(s, (30, 26, 34), P(-8), P(4), W_(3))
        pygame.draw.circle(s, (60, 54, 70), P(-9), W_(2))
        pygame.draw.arc(s, (40, 36, 48), pygame.Rect(P(1, -7)[0] - 6, P(1, -7)[1] - 2, 12, 16), 0.3, 3.0, W_(2))
        pygame.draw.line(s, (200, 204, 214), P(4), P(44), W_(2))
        pygame.draw.line(s, (240, 244, 250), P(6, -1), P(42, -1), 1)
        pygame.draw.polygon(s, (36, 30, 44), [P(-9), P(-16, 4), P(-20, 9), P(-13, 6)])
        pygame.draw.line(s, (150, 30, 60), P(-9), P(-18, 7), 1)
        return P(44)
    if cat == 'u_martillo_heraldo':
        # el martillo de Gaspar: mango largo y cabeza dorada que todavía guarda la luz que robó
        pygame.draw.line(s, (90, 70, 50), P(-10), P(30), W_(4))
        pygame.draw.line(s, (230, 200, 120), P(-10), P(-6), W_(5))
        head = [P(24, -11), P(38, -11), P(40, 0), P(38, 11), P(24, 11), P(22, 0)]
        pygame.draw.polygon(s, (190, 150, 60), head)
        pygame.draw.polygon(s, (255, 230, 150), head, W_(2))
        g = 0.7 + 0.3 * math.sin(t * 4)
        pygame.draw.circle(s, (255, int(240 * g), int(170 * g)), P(31), W_(4))
        return P(38)
    if cat == 'u_solnegro':
        pygame.draw.line(s, (40, 26, 20), P(-7), P(4), W_(4))
        pygame.draw.circle(s, (255, 150, 40), P(4), W_(6))
        pygame.draw.circle(s, (20, 10, 10), P(4), W_(4))
        blade = [P(6, -7), P(40, -6), P(54, 0), P(40, 6), P(6, 7)]
        pygame.draw.polygon(s, (26, 18, 22), blade)
        pygame.draw.lines(s, (255, 120, 30), False, [P(6, -7), P(40, -6), P(54, 0)], W_(2))
        pygame.draw.lines(s, (255, 200, 90), False, [P(10, 0), P(46, 0)], 1)
        for i in range(3):
            f = 14 + i * 12 + 3 * math.sin(t * 6 + i)
            pygame.draw.circle(s, (255, 90 + i * 40, 20), P(f, 0), W_(2))
        return P(54)
    if cat == 'u_tormenta':
        pygame.draw.line(s, (70, 60, 90), P(-18), P(40), W_(3))
        for f in (0, 20):
            pygame.draw.line(s, (250, 230, 110), P(f, -3), P(f, 3), W_(2))
        pts = [P(38, 0), P(44, -6), P(48, 2), P(54, -4), P(60, 0), P(54, 4), P(48, -2), P(44, 6)]
        pygame.draw.polygon(s, (255, 240, 140), pts)
        pygame.draw.lines(s, (255, 255, 255), False, [P(40, 0), P(60, 0)], 1)
        return P(60)
    if cat == 'u_luna':
        pygame.draw.line(s, (30, 30, 60), P(-6), P(4), W_(3))
        c = P(4)
        pygame.draw.circle(s, (200, 220, 255), c, W_(5), W_(2))
        pts = [P(5 + i * 6.5, -i * i * 0.22) for i in range(7)]
        pygame.draw.lines(s, (200, 220, 255), False, pts, W_(4))
        pygame.draw.lines(s, (255, 255, 255), False, pts[1:], 1)
        return pts[-1]
    if cat == 'u_glaciar':
        pygame.draw.line(s, (120, 150, 180), P(-6), P(26), W_(4))
        pts = [P(20, -12), P(26, -16), P(36, -12), P(40, 0), P(36, 12), P(26, 16), P(20, 12)]
        pygame.draw.polygon(s, (150, 220, 255), pts)
        pygame.draw.polygon(s, (230, 250, 255), pts, 1)
        for sd in (-14, 0, 14):
            pygame.draw.line(s, (240, 255, 255), P(30, sd * 0.6), P(36 + abs(sd) * 0.3, sd * 1.2), 1)
        return P(34)
    if cat == 'u_carmesi':
        pygame.draw.line(s, (50, 20, 26), P(-14), P(42), W_(3))
        for sd, L in ((-1, 1.0), (1, 0.7)):
            pts = [P(42, 0), P(46, -10 * sd * L), P(40, -28 * sd * L), P(26, -36 * sd * L), P(36, -20 * sd * L), P(38, -8 * sd * L)]
            pygame.draw.polygon(s, (200, 20, 40), pts)
            pygame.draw.lines(s, (255, 120, 130), False, pts[1:4], 1)
        return P(26, -36)
    if cat == 'u_cometa':
        pygame.draw.line(s, (50, 50, 90), P(-12), P(34), W_(3))
        c = P(38)
        pygame.draw.circle(s, (150, 180, 255), c, W_(9), 1)
        for i in range(5):
            aa = t * 2 + i / 5 * math.tau
            pygame.draw.line(s, (220, 230, 255), c, (c[0] + math.cos(aa) * 8 * k, c[1] + math.sin(aa) * 8 * k), 1)
        pygame.draw.circle(s, (240, 245, 255), c, W_(4))
        return c
    if cat == 'u_vacio':
        for sd in (-5, 5):
            pygame.draw.line(s, (30, 20, 40), P(-4, sd), P(3, sd), W_(3))
            pts = [P(3, sd - 2), P(8, sd - 4), P(13, sd - 1), P(20, sd * 1.2), P(13, sd + 1.5), P(8, sd + 3), P(3, sd + 2)]
            pygame.draw.polygon(s, (110, 50, 200), pts)
            pygame.draw.lines(s, (220, 180, 255), False, pts[1:4], 1)
        return P(20)
    if cat == 'u_dragon':
        pts = [P(4 + 10 * math.cos((i / 10 - 0.5) * math.pi), 19 * math.sin((i / 10 - 0.5) * math.pi)) for i in range(11)]
        pygame.draw.lines(s, (150, 60, 30), False, pts, W_(4))
        for e_ in (pts[0], pts[-1]):
            pygame.draw.circle(s, (255, 150, 60), e_, W_(3))
        pygame.draw.line(s, (255, 200, 140), pts[0], pts[-1], 1)
        pygame.draw.polygon(s, (255, 120, 40), [P(12, -3), P(18, 0), P(12, 3)])
        return P(14)
    return P(10)


import gfx34  # noqa: E402  (al final: gfx34 usa funciones de este módulo)
