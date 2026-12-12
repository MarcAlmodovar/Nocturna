# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-e1): el Hermano Bastian, el Inquisidor, en el cliente (mixin de GameClient, junto a
client_jefes).

- El mangual en la mano derecha (mango corto, cadena y bola de pinchos con la llama de la Iglesia): cuelga cuando anda,
  gira por encima de la cabeza al prepararse y sale estirado al golpear.
- La antorcha en la mano izquierda, siempre encendida.
- El cierre de la nave (jefes.ARENAS['nave'], close 'hoguera'): pilas de leña en las puertas que prenden.
- La marca del hereje (ev 'jmark', me['bsm']): una llama roja encima de tu cabeza mientras te dure.
"""
import math
import random
import pygame
import gfx34

PY = gfx34.PROJ_Y
IRON, IRON_D, WOOD = (96, 92, 96), (54, 50, 54), (92, 66, 44)
FIRE = ((255, 236, 160), (255, 170, 60), (220, 80, 30))


def _flame(s, x, y, h, w, t, seed=0):
    """Una llama que tiembla, con la base en (x, y) y alto h."""
    for i, (c, k) in enumerate(zip(FIRE[::-1], (1.0, 0.7, 0.42))):
        hh = h * k * (0.85 + 0.15 * math.sin(t * 13 + seed + i))
        ww = w * k
        sway = math.sin(t * 7 + seed * 1.7) * w * 0.35
        pygame.draw.polygon(s, c, [(x - ww, y), (x - ww * 0.6, y - hh * 0.5), (x + sway, y - hh),
                                   (x + ww * 0.6, y - hh * 0.5), (x + ww, y)])


class BastianUI:
    # ---------------------------------------------------------------- el mangual y la antorcha
    def bs_weapon(self, s, side, hand, a, k, C, pose, p2):
        hx, hy = hand
        ca, sa = math.cos(a), math.sin(a)
        P = lambda f, sd=0: (hx + (f * ca - sd * sa) * k, hy + (f * sa + sd * ca) * k)
        if side == 'l':
            # la antorcha: un palo con la cabeza envuelta en trapo y pez, siempre ardiendo
            pygame.draw.line(s, C(WOOD), P(-6), P(14), max(2, int(1.8 * k)))
            tx, ty = P(16)
            pygame.draw.circle(s, C((40, 30, 24)), (int(tx), int(ty)), max(2, int(2.6 * k)))
            _flame(s, tx, ty, (11 + (5 if p2 else 0)) * k, 3.2 * k, self.t, 3)
            return
        # el mango, corto, con el pomo
        pygame.draw.line(s, C(WOOD), P(-4), P(12), max(2, int(2.0 * k)))
        pygame.draw.circle(s, C(IRON_D), [int(v) for v in P(-5)], max(1, int(1.6 * k)))
        cx, cy = P(12)
        # dónde va la bola: colgando, girando por encima o estirada en el golpe
        if pose in ('over_w', 'over_h', 'spin_w', 'spin_s', 'flurry_w', 'flurry_s'):
            spd = 16 if pose in ('spin_s', 'flurry_s', 'over_h') else 9
            ang = self.t * spd
            bx, by = cx + math.cos(ang) * 22 * k, cy + math.sin(ang) * 22 * k * PY - 8 * k
        elif pose.endswith('_s'):
            bx, by = P(36)
        else:
            sw = math.sin(self.t * 3.0) * 4 * k
            bx, by = cx + sw, cy + 10 * k
        # la cadena: eslabones
        n = 6
        for i in range(1, n):
            u = i / n
            pygame.draw.circle(s, C(IRON), (int(cx + (bx - cx) * u), int(cy + (by - cy) * u)), max(1, int(0.9 * k)))
        # la bola de pinchos
        r = 5.2 * k
        for i in range(8):
            q = i / 8 * math.tau + self.t * 0.5
            pygame.draw.line(s, C(IRON_D), (bx, by), (bx + math.cos(q) * r * 1.55, by + math.sin(q) * r * 1.55),
                             max(1, int(k)))
        pygame.draw.circle(s, C(IRON_D), (int(bx), int(by)), int(r))
        pygame.draw.circle(s, C(IRON), (int(bx - r * 0.3), int(by - r * 0.3)), max(1, int(r * 0.5)))
        pygame.draw.circle(s, C((170, 40, 30)), (int(bx + r * 0.2), int(by + r * 0.1)), max(1, int(r * 0.28)))   # la llama grabada
        if p2:
            _flame(s, bx, by - r * 0.4, 9 * k, 2.6 * k, self.t, 7)          # con rabia, la bola arde

    # ---------------------------------------------------------------- el cierre de la nave
    def bs_barrier(self, s, sx, sy, i, h):
        """Una pila de leña en la puerta que los monjes han echado y Bastian ha prendido."""
        rr = random.Random(i * 5 + 2)
        for q in range(4):
            a = rr.uniform(-0.6, 0.6)
            L = rr.uniform(16, 24)
            x0, y0 = sx + rr.uniform(-8, 8), sy + rr.uniform(-3, 3)
            pygame.draw.line(s, (70, 48, 30), (x0 - math.cos(a) * L / 2, y0 - math.sin(a) * L / 2 * PY),
                             (x0 + math.cos(a) * L / 2, y0 + math.sin(a) * L / 2 * PY), 5)
        if h > 0.05:
            for q in range(2):
                _flame(s, sx + (q - 0.5) * 10 + rr.uniform(-3, 3), sy - 2, (34 + rr.uniform(0, 16)) * h, 8 * h,
                       self.t, i * 3 + q)

    # ---------------------------------------------------------------- la marca del hereje
    def bs_ev(self, ev):
        x, y, pid = ev[1:4]
        self.parts.burst(x, y - 60, 12, (220, 60, 30), spd=90, life=0.7, size=3)
        if pid == self.myid:
            self.sfx.play('fire', 0.7)
            self.notify('Bastian te ha marcado como hereje: si te curas, te castiga', (240, 120, 90))
        return True

    def bs_draw_mark(self, s, ox, oy):
        left = self.me.get('bsm') if self.story else None
        if not left:
            return
        x, y = self.px - ox, self.py - oy - gfx34.LIFT - 78
        if left < 3 and int(self.t * 6) % 2:
            return                                  # parpadea cuando se acaba
        pygame.draw.circle(s, (60, 10, 8), (int(x), int(y)), 14)
        _flame(s, x, y + 9, 30, 9, self.t, 11)
        pygame.draw.circle(s, (200, 50, 34), (int(x), int(y)), 14, 2)
