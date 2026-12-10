# -*- coding: utf-8 -*-
"""Retratos de los jefes que no son personas (2026-12-10): Ruperto, la Bestia del Molino (un oso con los jirones del
delantal y harina en el pelo); Lisandro, el Lobo de la Corona (lobo con jubón de la Corona y collar de oro) y el Ciervo
de Musgo (cornamenta con musgo y ojos de luz verde). Mismo marco que retrato.py: 108 unidades de ancho, (0, 0) en la
línea de los ojos.
"""
import math
import random
import pygame
import retrato as R
from gfx import shade

_CACHE = {}


class _B(R._R):
    def __init__(self, W, H):
        import aspecto as A
        super().__init__(dict(A.DEFAULT_LOOK), 'caballero', W, H, None, True)

    def blob(self, pts, col, closed=True, n=6):
        pygame.draw.polygon(self.s, col, self.PP(R._cr(pts, n, closed)))

    def fur(self, cx, cy, rx, ry, col, n, seed, ln=4.0):
        """Mechones de pelo (trazos cortos) dentro de una elipse."""
        rnd = random.Random(seed)
        for _ in range(n):
            a = rnd.uniform(0, math.tau)
            r = math.sqrt(rnd.random())
            x, y = cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r
            d = math.atan2(y - cy + 6, x - cx) if rnd.random() < 0.7 else rnd.uniform(0, math.tau)
            c = shade(col, rnd.uniform(0.75, 1.2))
            pygame.draw.line(self.s, c, self.P(x, y), self.P(x + math.cos(d) * ln, y + math.sin(d) * ln), self.lw(0.7))

    def eye(self, x, y, r, col, glow=False):
        if glow:
            lay = self.layer()
            pygame.draw.circle(lay, col + (120,), self.P(x, y), self.u(r * 3))
            self.s.blit(self.soft(lay, 3), (0, 0))
        pygame.draw.ellipse(self.s, (20, 14, 10), (*self.P(x - r * 1.25, y - r * 0.9), self.u(r * 2.5), self.u(r * 1.8)))
        pygame.draw.ellipse(self.s, col, (*self.P(x - r, y - r * 0.7), self.u(r * 2), self.u(r * 1.4)))
        pygame.draw.ellipse(self.s, (10, 8, 6), (*self.P(x - r * 0.28, y - r * 0.62), self.u(r * 0.56), self.u(r * 1.24)))
        pygame.draw.circle(self.s, (255, 250, 230), self.P(x - r * 0.35, y - r * 0.3), self.u(r * 0.22))

    # ------------------------------------------------------------------ Ruperto
    def bestia(self):
        fc, dk, lt = (96, 68, 46), (58, 40, 28), (150, 116, 84)
        apron = (222, 214, 196)
        # hombros enormes y el delantal hecho jirones
        self.blob([(-62, 95), (-58, 52), (-40, 36), (0, 32), (40, 36), (58, 52), (62, 95)], fc, False)
        self.fur(0, 62, 56, 26, fc, 260, 1, 5)
        self.blob([(-24, 95), (-22, 58), (-12, 50), (12, 50), (22, 58), (24, 95)], apron, False)
        for x in (-20, -8, 6, 18):
            pygame.draw.polygon(self.s, shade(apron, 0.7), self.PP([(x, 95), (x + 4, 82), (x + 8, 95)]))
        for sd in (-1, 1):                           # las tiras del delantal sobre los hombros
            pygame.draw.line(self.s, shade(apron, 0.85), self.P(sd * 14, 50), self.P(sd * 30, 36), self.lw(3))
        pygame.draw.circle(self.s, (150, 40, 30), self.P(8, 72), self.u(3.2))      # una mancha que no es de harina
        # orejas
        for sd in (-1, 1):
            pygame.draw.circle(self.s, fc, self.P(sd * 27, -28), self.u(10))
            pygame.draw.circle(self.s, dk, self.P(sd * 27, -27), self.u(5.5))
        # cabeza
        self.blob([(-34, -6), (-30, -26), (-14, -36), (0, -38), (14, -36), (30, -26), (34, -6), (30, 16), (16, 30), (0, 33),
                   (-16, 30), (-30, 16)], fc)
        self.fur(0, -4, 30, 30, fc, 320, 2, 4)
        # hocico
        self.blob([(-13, 6), (-10, -2), (0, -4), (10, -2), (13, 6), (11, 20), (0, 25), (-11, 20)], lt)
        self.blob([(-6, 4), (0, 1), (6, 4), (4, 9), (0, 10), (-4, 9)], (30, 22, 18))
        pygame.draw.line(self.s, (40, 28, 20), self.P(0, 10), self.P(0, 16), self.lw(1.2))
        # la boca entreabierta, con los colmillos
        pygame.draw.arc(self.s, (40, 28, 20), (*self.P(-9, 12), self.u(18), self.u(10)), math.pi * 1.1, math.pi * 1.9, self.lw(1.4))
        for sd in (-1, 1):
            pygame.draw.polygon(self.s, (236, 226, 200), self.PP([(sd * 6, 19), (sd * 4.5, 19), (sd * 5.4, 23.5)]))
        # ojos amarillos, uno medio cerrado (todavía es Ruperto)
        self.eye(-13, -12, 3.2, (250, 210, 90), True)
        self.eye(13, -12, 3.2, (250, 210, 90), True)
        pygame.draw.polygon(self.s, fc, self.PP([(9, -16), (17, -16), (17, -12.5), (9, -12.8)]))
        # harina en el pelo
        rnd = random.Random(5)
        for _ in range(60):
            x, y = rnd.uniform(-30, 30), rnd.uniform(-34, 40)
            pygame.draw.circle(self.s, (236, 230, 216), self.P(x, y), self.u(rnd.uniform(0.4, 1.0)))

    # ------------------------------------------------------------------ Lisandro
    def lisandro(self):
        fc, dk, lt = (110, 106, 112), (66, 62, 70), (176, 172, 176)
        gold = (210, 176, 80)
        jub = (104, 100, 108)
        # el jubón de la Corona, roto
        self.blob([(-50, 95), (-46, 54), (-28, 40), (0, 38), (28, 40), (46, 54), (50, 95)], jub, False)
        for x in (-30, -12, 10, 30):
            pygame.draw.line(self.s, shade(jub, 0.6), self.P(x, 95), self.P(x + 3, 60), self.lw(1.2))
        pygame.draw.lines(self.s, gold, False, self.PP([(-46, 56), (-24, 44), (0, 50), (24, 44), (46, 56)]), self.lw(1.6))
        pygame.draw.polygon(self.s, (40, 36, 44), self.PP([(18, 95), (24, 70), (30, 95)]))   # un desgarrón
        # cuello de pelo
        self.blob([(-30, 46), (-34, 20), (-20, 12), (0, 14), (20, 12), (34, 20), (30, 46), (0, 50)], fc)
        self.fur(0, 30, 30, 14, fc, 220, 3, 5)
        # el collar de oro (el de la cadena)
        pygame.draw.arc(self.s, gold, (*self.P(-24, 24), self.u(48), self.u(18)), math.pi * 1.05, math.pi * 1.95, self.lw(3.4))
        pygame.draw.circle(self.s, gold, self.P(0, 41), self.u(3.4))
        pygame.draw.circle(self.s, shade(gold, 0.6), self.P(0, 41), self.u(1.6))
        # orejas puntiagudas
        for sd in (-1, 1):
            pygame.draw.polygon(self.s, fc, self.PP([(sd * 10, -32), (sd * 26, -56), (sd * 30, -22)]))
            pygame.draw.polygon(self.s, dk, self.PP([(sd * 14, -31), (sd * 25, -49), (sd * 27, -25)]))
        # cabeza
        self.blob([(-28, -8), (-24, -28), (-10, -36), (0, -37), (10, -36), (24, -28), (28, -8), (24, 10), (0, 18), (-24, 10)], fc)
        self.fur(0, -10, 26, 24, fc, 260, 4, 4)
        # hocico largo, más claro
        self.blob([(-10, -10), (0, -14), (10, -10), (9, 14), (6, 28), (0, 31), (-6, 28), (-9, 14)], lt)
        self.blob([(-5, 25), (0, 23), (5, 25), (3, 30), (0, 31), (-3, 30)], (24, 20, 24))
        pygame.draw.line(self.s, (50, 44, 50), self.P(0, 30), self.P(0, 34), self.lw(1))
        for sd in (-1, 1):
            pygame.draw.polygon(self.s, (236, 230, 214), self.PP([(sd * 5, 32), (sd * 3.5, 32), (sd * 4.4, 37)]))
        # la frente fruncida y los ojos de oro
        for sd in (-1, 1):
            pygame.draw.line(self.s, dk, self.P(sd * 4, -20), self.P(sd * 18, -16), self.lw(1.6))
        self.eye(-12, -11, 3.0, (250, 200, 60), True)
        self.eye(12, -11, 3.0, (250, 200, 60), True)
        # cicatriz de cadena en el cuello
        pygame.draw.line(self.s, (150, 120, 120), self.P(-26, 18), self.P(-12, 22), self.lw(1.2))

    # ------------------------------------------------------------------ el Ciervo de Musgo
    def ciervo(self):
        fc, dk, moss = (70, 92, 52), (40, 54, 32), (110, 150, 70)
        glow = (150, 200, 110)
        # la cornamenta, con musgo y lianas (más baja que en el juego, para que quepa)
        def A(x, y):
            return x * 1.1, -28 + (y + 30) * 0.6
        bone = (120, 100, 70)
        for sd in (-1, 1):
            main = [(sd * 10, -30), (sd * 22, -50), (sd * 30, -72), (sd * 40, -90)]
            pygame.draw.lines(self.s, bone, False, self.PP([A(*q) for q in main]), self.lw(3.2))
            for (x0, y0), (dx, dy) in (((sd * 20, -46), (sd * 16, -8)), ((sd * 27, -64), (sd * 8, -18)),
                                       ((sd * 33, -78), (sd * 18, -4)), ((sd * 24, -56), (-sd * 6, -16))):
                pygame.draw.line(self.s, bone, self.P(*A(x0, y0)), self.P(*A(x0 + dx, y0 + dy)), self.lw(2.2))
            for (x, y) in ((sd * 22, -50), (sd * 30, -70), (sd * 36, -82)):
                pygame.draw.circle(self.s, moss, self.P(*A(x, y)), self.u(3.6))
            pygame.draw.lines(self.s, shade(moss, 0.8), False, self.PP([A(sd * 26, -60), A(sd * 27, -46), (sd * 28, -20)]),
                              self.lw(0.9))
        # cuello y pecho
        self.blob([(-40, 95), (-34, 50), (-18, 26), (0, 22), (18, 26), (34, 50), (40, 95)], fc, False)
        self.fur(0, 60, 34, 30, fc, 200, 6, 5)
        self.blob([(-14, 95), (-12, 50), (0, 40), (12, 50), (14, 95)], (170, 180, 140), False)    # el pecho claro
        # orejas
        for sd in (-1, 1):
            self.blob([(sd * 14, -22), (sd * 30, -36), (sd * 40, -30), (sd * 30, -18)], fc)
            self.blob([(sd * 18, -23), (sd * 30, -32), (sd * 36, -29), (sd * 28, -21)], (150, 120, 110))
        # cabeza larga
        self.blob([(-18, -18), (-12, -30), (0, -33), (12, -30), (18, -18), (16, 0), (10, 20), (6, 32), (0, 35), (-6, 32),
                   (-10, 20), (-16, 0)], fc)
        self.fur(0, -8, 14, 26, fc, 160, 7, 3)
        self.blob([(-8, 18), (0, 15), (8, 18), (6, 32), (0, 35), (-6, 32)], dk)
        self.blob([(-4, 30), (0, 28), (4, 30), (2, 33), (-2, 33)], (20, 24, 16))
        # musgo en la frente
        rnd = random.Random(9)
        for _ in range(26):
            pygame.draw.circle(self.s, shade(moss, rnd.uniform(0.7, 1.2)), self.P(rnd.uniform(-12, 12), rnd.uniform(-32, -18)),
                               self.u(rnd.uniform(1.2, 2.6)))
        # ojos de luz, a los lados
        self.eye(-14, -8, 3.0, glow, True)
        self.eye(14, -8, 3.0, glow, True)

    def draw(self, k):
        self.background()
        getattr(self, k)()
        self.vignette()
        return self.s


def render(k, size):
    w, h = int(size[0]), int(size[1])
    key = (k, w, h)
    if key not in _CACHE:
        ss = 2 if w >= 160 else 3
        img = _B(w * ss, h * ss).draw(k)
        _CACHE[key] = pygame.transform.smoothscale(img, (w, h))
    return _CACHE[key]
