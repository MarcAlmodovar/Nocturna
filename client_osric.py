# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-d): Osric, el Sepulturero Mayor, en el cliente (mixin de GameClient, junto a client_jefes).

- La pala de sepulturero (en las dos manos: la derecha lleva el mango y la izquierda lo sujeta por el medio).
- El ataúd pequeño que lleva a la espalda, atado con una cadena; con rabia lo hace girar (poses flurry_*), y entonces
  se dibuja en sus manos, colgando de la cadena.
- Las fosas que se abren (ev 'jfosa', server_osric): un hoyo de tierra con su montón al lado que se cierra despacio.
"""
import math
import pygame
import gfx34

PY = gfx34.PROJ_Y
WOOD, WOOD_D, IRON = (96, 72, 50), (58, 42, 30), (120, 120, 128)


class OsricUI:
    # ---------------------------------------------------------------- la pala
    def os_weapon(self, s, side, hand, a, k, C, pose, p2):
        if side != 'r' or pose in ('flurry_w', 'flurry_s'):
            return
        hx, hy = hand
        ca, sa = math.cos(a), math.sin(a)
        P = lambda f, sd=0: (hx + (f * ca - sd * sa) * k, hy + (f * sa + sd * ca) * k)
        # el mango largo, con el puño en T por detrás
        pygame.draw.line(s, C(WOOD_D), P(-14), P(30), max(2, int(2.2 * k)))
        pygame.draw.line(s, C(WOOD), P(-14, -0.6), P(30, -0.6), 1)
        pygame.draw.line(s, C(WOOD_D), P(-14, -4), P(-14, 4), max(2, int(1.8 * k)))
        # la hoja de hierro, ancha y gastada, con tierra pegada (con rabia, también otra cosa)
        blade = [P(29, -3.2), P(29, 3.2), P(40, 4.2), P(44, 0), P(40, -4.2)]
        pygame.draw.polygon(s, C(IRON), blade)
        pygame.draw.polygon(s, C((70, 70, 76)), blade, max(1, int(k * 0.8)))
        pygame.draw.polygon(s, C((92, 72, 52)), [P(38, -3.4), P(43, 0), P(38, 3.4), P(41, 0)])
        if p2:
            pygame.draw.circle(s, (150, 30, 28), [int(v) for v in P(41, 1)], max(1, int(k)))

    # ---------------------------------------------------------------- el ataúd
    def os_coffin(self, s, x, y, face, k, C, pose, pp, hands):
        """A la espalda (detrás si mira hacia abajo, delante si se va), o en las manos, girando, con rabia."""
        if pose in ('flurry_w', 'flurry_s') and hands.get('r'):
            (hx, hy), _ = hands['r']
            ang = self.t * (14 if pose == 'flurry_s' else 3)
            cx, cy = hx + math.cos(ang) * 30 * k, hy + math.sin(ang) * 30 * k * PY - 6 * k
            pygame.draw.line(s, C(IRON), (hx, hy), (cx, cy), max(1, int(k)))
            self.os_box(s, cx, cy, k * 0.9, ang + math.pi / 2, C)
            return
        bx = x - math.cos(face) * 9 * k
        by = y - 30 * k - math.sin(face) * 4 * k
        self.os_box(s, bx, by, k, math.pi / 2 + math.cos(face) * 0.15, C)
        # la cadena que lo ata, cruzada por el pecho
        pygame.draw.line(s, C(IRON), (bx - 6 * k, by - 6 * k), (x + 5 * k, y - 22 * k), max(1, int(k * 0.8)))

    def os_box(self, s, cx, cy, k, ang, C):
        """Un ataúd de niño: seis lados, de tablas, con una cruz de clavos en la tapa."""
        L, Wd = 15 * k, 5.5 * k
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for f, w in ((-1, 0.7), (-0.45, 1.0), (1, 0.6)):
            pts.append((f * L, w * Wd))
        pts = pts + [(f, -w) for f, w in pts[::-1]]
        poly = [(cx + f * ca - w * sa, cy + f * sa + w * ca) for f, w in pts]
        pygame.draw.polygon(s, C(WOOD), poly)
        pygame.draw.polygon(s, C(WOOD_D), poly, max(1, int(k)))
        pygame.draw.line(s, C(WOOD_D), (cx - 0.9 * L * ca, cy - 0.9 * L * sa), (cx + 0.9 * L * ca, cy + 0.9 * L * sa), 1)
        for f in (-0.5, 0.3):
            px, py = cx + f * L * ca, cy + f * L * sa
            pygame.draw.circle(s, C((150, 150, 156)), (int(px), int(py)), max(1, int(k * 0.6)))

    # ---------------------------------------------------------------- las fosas
    def os_ev(self, ev):
        x, y, r = ev[1:4]
        self.jf_fx.append(['fosa', x, y, 0.0, r, 0.0, 0.0, 2.6, (60, 46, 34)])
        self.parts.burst(x, y, 14, (96, 76, 52), spd=150, life=0.7, size=3)
        self.parts.burst(x, y, 6, (60, 48, 36), spd=90, life=0.9, size=4)
        if math.hypot(x - self.px, y - self.py) < 600:
            self.sfx.play('crush', 0.25)
        return True

    def os_draw_ground(self, A, ox, oy):
        """Las fosas abiertas, en la capa del suelo (antes que la gente y los peligros)."""
        for kind, x, y, _a, rng, _h, tt, dur, _c in self.jf_fx:
            if kind == 'fosa':
                self.os_draw_fosa(A, x - ox, y - oy, rng, tt / dur)

    def os_draw_fosa(self, s, sx, sy, rng, p):
        """El hoyo, oscuro, con la tierra amontonada a un lado; se cierra despacio al final."""
        w = 1.0 if p < 0.7 else max(0.0, 1 - (p - 0.7) / 0.3)
        r = rng * (0.55 + 0.35 * min(1.0, p * 6)) * w
        if r < 2:
            return
        pygame.draw.ellipse(s, (70, 54, 40), (sx - r * 1.25 + r * 0.9, sy - r * 0.45 - 3, r * 1.3, r * 0.8))     # el montón
        pygame.draw.ellipse(s, (104, 82, 58), (sx - r * 1.2 + r * 0.95, sy - r * 0.5 - 4, r * 1.0, r * 0.5))
        pygame.draw.ellipse(s, (46, 36, 28), (sx - r, sy - r * 0.42, r * 1.6, r * 0.84))                      # el hoyo
        pygame.draw.ellipse(s, (18, 14, 12), (sx - r * 0.8, sy - r * 0.3, r * 1.2, r * 0.6))
