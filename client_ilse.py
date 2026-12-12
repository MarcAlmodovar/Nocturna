# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-e3): Madre Ilse, la Santa de Cera, en el cliente (mixin de GameClient, junto a client_jefes).

- El cuerpo es de cera amarilla y lisa; la toca blanca de la Iglesia le enmarca la cara, con los ojos cerrados (con
  rabia se le agrieta la cera y le sale luz de dentro, y abre los ojos). En la cabeza, una corona de velas encendidas.
- En la mano derecha, el cirial: un candelero alto con una vela que gotea.
- El cierre del presbiterio (jefes.ARENAS['presbiterio'], close 'cera'): la cera baja y tapa la escalera y el rastrillo.
- Los charcos de cera (campo 'cera'), las gotas que caen (círculo tipo 9) y las velas que estallan (círculo tipo 8).
- Sellado en cera (me['ils'], ev 'ilseal'): un bloque de cera alrededor de tus pies.
- La nana (ev 'ilnana'), los efectos de su escena (jefes.SCENES['ilse']) y su muerte: se derrite.
"""
import math
import random
import pygame
import gfx34

PY = gfx34.PROJ_Y
WAX, WAX_D, WAX_L = (236, 222, 186), (196, 176, 134), (252, 246, 226)
TOCA = (246, 242, 232)
FLAME = ((255, 246, 200), (255, 196, 90), (236, 110, 40))


def _flame(s, x, y, h, w, t, seed=0, alpha=None):
    """Una llamita de vela con la base en (x, y)."""
    for i, (c, kk) in enumerate(zip(FLAME[::-1], (1.0, 0.7, 0.42))):
        hh = h * kk * (0.85 + 0.15 * math.sin(t * 14 + seed * 1.3 + i))
        ww = w * kk
        sway = math.sin(t * 8 + seed * 1.9) * w * 0.3
        col = c if alpha is None else (*c, alpha)
        pygame.draw.polygon(s, col, [(x - ww, y), (x + sway * 0.5, y - hh), (x + ww, y), (x, y + ww * 0.6)])


def _candle(s, x, y, h, w, t, seed, C=lambda c: c, lit=True):
    """Una vela de pie con la base en (x, y): el cuerpo, un goterón y la llama."""
    pygame.draw.rect(s, C(WAX_D), (x - w / 2, y - h, w, h))
    pygame.draw.rect(s, C(WAX), (x - w / 2, y - h, max(1, w - 1), h))
    pygame.draw.line(s, C(WAX_L), (x + w * 0.2, y - h), (x + w * 0.2, y - h * 0.55), 1)
    if lit:
        _flame(s, x, y - h, max(3, w * 2.2), max(1.4, w * 0.55), t, seed)


class IlseUI:
    # ---------------------------------------------------------------- el cirial
    def il_weapon(self, s, side, hand, a, k, C, pose, p2):
        if side != 'r':
            return
        hx, hy = hand
        ca, sa = math.cos(a), math.sin(a)
        P = lambda f, sd=0: (hx + (f * ca - sd * sa) * k, hy + (f * sa + sd * ca) * k)
        # el asta, dorada y gastada, con un nudo
        pygame.draw.line(s, C((150, 112, 54)), P(-14), P(40), max(2, int(2.2 * k)))
        pygame.draw.line(s, C((214, 176, 96)), P(-14, -0.6), P(40, -0.6), max(1, int(0.8 * k)))
        pygame.draw.circle(s, C((190, 150, 70)), [int(v) for v in P(10)], max(2, int(2.0 * k)))
        # el plato y la vela, que gotea
        cx, cy = P(41)
        pygame.draw.ellipse(s, C((200, 160, 76)), (cx - 5 * k, cy - 2 * k, 10 * k, 4 * k))
        _candle(s, cx, cy - 1 * k, 9 * k, 3.4 * k, self.t, 5, C)
        if int(self.t * 3) % 4 == 0 and self.rng.random() < 0.3:
            self.parts.add(cx, cy, 0, 60, 0.5, 3, WAX_L, 0)                         # cae una gota

    # ---------------------------------------------------------------- la toca, la corona de velas y la cera que gotea
    def il_extra(self, s, x, y, hy, shy, dx, dy, k, C, p2, glows, lights, wx, wy):
        hr = 7 * k
        back = dy < -0.25
        t = self.t
        # la toca: el casquete blanco y las dos caídas a los lados de la cara hasta los hombros
        top = pygame.Rect(0, 0, (hr + 1.5 * k) * 2, (hr + 1.5 * k) * 1.4)
        top.center = (x, hy - 3 * k)
        pygame.draw.ellipse(s, C(TOCA), top)
        if back:
            pygame.draw.polygon(s, C(TOCA), [(x - hr - 1.5 * k, hy - 2 * k), (x + hr + 1.5 * k, hy - 2 * k),
                                             (x + hr + 3 * k, shy + 6 * k), (x - hr - 3 * k, shy + 6 * k)])
            pygame.draw.line(s, C((214, 208, 196)), (x, hy - 4 * k), (x, shy + 6 * k), max(1, int(k)))
        else:
            for sd in (-1, 1):
                pygame.draw.polygon(s, C(TOCA), [(x + sd * (hr - 1 * k), hy - 3 * k), (x + sd * (hr + 2 * k), hy - 1 * k),
                                                 (x + sd * (hr + 3.5 * k), shy + 5 * k), (x + sd * (hr - 2 * k), shy + 3 * k)])
            pygame.draw.line(s, C((214, 208, 196)), (x - hr, hy - 4.5 * k), (x + hr, hy - 4.5 * k), max(1, int(k)))
            ex = x + dx * 3.2 * k
            sp = 2.6 * k * (1 - 0.6 * abs(dx))
            if p2:
                # la cera se agrieta: los ojos abiertos, con luz de horno, y grietas que brillan
                for sd in (-1, 1):
                    pygame.draw.circle(s, (255, 190, 80), (int(ex + sd * sp), int(hy)), max(1, int(1.3 * k)))
                pygame.draw.lines(s, (255, 170, 60), False, [(ex - 3 * k, hy - 3 * k), (ex - 1 * k, hy + 1 * k),
                                                              (ex - 2 * k, hy + 4 * k)], max(1, int(0.8 * k)))
                pygame.draw.lines(s, (255, 170, 60), False, [(x + 2 * k, shy + 2 * k), (x + 4 * k, shy + 8 * k),
                                                              (x + 1 * k, shy + 13 * k)], max(1, int(0.9 * k)))
                glows.append((wx, wy - 36 * k, 26 * k, (255, 150, 50)))
            else:
                # los ojos cerrados, en paz
                for sd in (-1, 1):
                    pygame.draw.line(s, C(WAX_D), (ex + sd * sp - 1.2 * k, hy + 0.3 * k), (ex + sd * sp + 1.2 * k, hy + 0.3 * k),
                                     max(1, int(0.8 * k)))
            # goterones de cera en la cara y el pecho
            for i, (ox_, top_, L) in enumerate(((-2.0, -1.0, 4.0), (2.5, 1.5, 3.0), (-4.5, 9.0, 7.0), (3.5, 11.0, 9.0))):
                yy = hy + top_ * k if i < 2 else shy + (top_ - 8) * k
                L_ = L * k * (0.9 + 0.1 * math.sin(t * 1.3 + i))
                pygame.draw.line(s, C(WAX_L), (x + ox_ * k, yy), (x + ox_ * k, yy + L_), max(1, int(1.1 * k)))
                pygame.draw.circle(s, C(WAX_L), (int(x + ox_ * k), int(yy + L_)), max(1, int(1.0 * k)))
        # la corona de velas, que nunca se apagan (con rabia se las arranca: le quedan los cabos)
        n = 7
        for i in range(n):
            u = (i - (n - 1) / 2) / ((n - 1) / 2)
            cx = x + u * (hr + 0.5 * k)
            base = hy - hr * 0.55 - (1 - u * u) * 3.2 * k
            h = (3 if p2 and i % 2 else 6.5 - abs(u) * 2) * k
            _candle(s, cx, base, h, 1.7 * k, t, i * 7 + 1, C, lit=not (p2 and i % 2))
        lights.append((wx, wy - 52 * k, 170, (255, 206, 130)))
        glows.append((wx, wy - 50 * k, 18 * k, (255, 200, 110)))

    # ---------------------------------------------------------------- el cierre del presbiterio
    def il_barrier(self, s, sx, sy, i, h):
        """La cera que baja y tapa la escalera y el rastrillo: un montón que crece, con su vela encima."""
        rr = random.Random(i * 7 + 3)
        hh = (30 + rr.uniform(0, 14)) * h
        if hh < 1:
            return
        w = 15 + rr.uniform(-2, 3)
        pts = [(sx - w, sy + 4), (sx - w * 0.8, sy - hh * 0.6), (sx - w * 0.3, sy - hh), (sx + w * 0.4, sy - hh * 0.9),
               (sx + w * 0.9, sy - hh * 0.5), (sx + w, sy + 4)]
        pygame.draw.polygon(s, WAX_D, pts)
        pygame.draw.polygon(s, WAX, [(px - 1.5 if px < sx else px - 3, py + 1) for px, py in pts[:-1]] + [(sx + w - 3, sy + 3)])
        for q in range(2):
            gx = sx + rr.uniform(-w * 0.6, w * 0.6)
            pygame.draw.line(s, WAX_L, (gx, sy - hh * 0.7), (gx, sy - hh * 0.2), 2)
        if h > 0.7 and i % 2 == 0:
            _candle(s, sx + rr.uniform(-4, 4), sy - hh * 0.92, 9, 3, self.t, i)

    # ---------------------------------------------------------------- lo del suelo
    def il_draw_wax(self, A, x, y, sx, sy, r, fade, lights):
        """Un charco de cera: amarillo y brillante cuando está caliente, con su borde que se enfría."""
        a = int(150 * fade)
        pygame.draw.circle(A, (226, 206, 160, a), (sx, sy), r)
        pygame.draw.circle(A, (246, 234, 200, int(120 * fade)), (sx - r * 0.15, sy - r * 0.12), int(r * 0.6))
        pygame.draw.circle(A, (190, 166, 120, int(200 * fade)), (sx, sy), r, 3)
        rr = random.Random(int(x * 3 + y))
        for i in range(5):
            aa = rr.random() * math.tau
            d = rr.uniform(0.3, 0.8) * r
            pygame.draw.circle(A, (255, 248, 230, int(140 * fade)), (sx + math.cos(aa) * d, sy + math.sin(aa) * d * 0.8),
                               rr.randint(2, 4))
        if self.rng.random() < 0.05:
            self.parts.add(x + self.rng.uniform(-r, r) * 0.6, y + self.rng.uniform(-r, r) * 0.5, 0, -20, 0.9, 3,
                           (250, 240, 210), 3)                                          # el vaho de la cera caliente

    def il_draw_candle(self, A, x, y, sx, sy, r, prog, glows, lights):
        """Una vela que la Madre planta: la llama crece con la mecha y al final tiembla antes de estallar."""
        h = 18 + 6 * prog
        _candle(A, sx, sy, h, 6, self.t, int(x) % 17, lambda c: (*c, 255))
        if prog > 0.75:
            jit = (prog - 0.75) * 4
            _flame(A, sx + self.rng.uniform(-1, 1) * jit * 2, sy - h, 10 + 14 * jit, 4 + 3 * jit, self.t, 3, 240)
        glows.append((x, y - h, 14 + 26 * prog, (255, 190, 90)))
        lights.append((x, y - h, 70 + 120 * prog, (255, 190, 110)))

    def il_draw_drip(self, A, x, y, sx, sy, r, prog, glows):
        """Una gota grande de cera que cae del cirial."""
        fall = (1 - prog) * 300
        pygame.draw.ellipse(A, (250, 238, 200, 235), (sx - 5, sy - fall - 9, 10, 14))
        pygame.draw.circle(A, (255, 252, 240, 235), (int(sx - 2), int(sy - fall - 4)), 2)
        glows.append((x, y - fall, 10, (255, 210, 140)))

    def il_draw_seal(self, s, ox, oy):
        """Sellado en cera: un bloque de cera alrededor de tus pies."""
        left = self.me.get('ils') if self.story else None
        if not left:
            return
        x, y = self.px - ox, self.py - oy - gfx34.LIFT
        u = min(1.0, left / 0.4)
        pts = [(x - 15, y + 4), (x - 13, y - 14 * u), (x - 5, y - 20 * u), (x + 6, y - 18 * u), (x + 14, y - 10 * u),
               (x + 15, y + 4)]
        pygame.draw.polygon(s, WAX_D, pts)
        pygame.draw.polygon(s, WAX, [(px * 0.92 + x * 0.08, py + 1) for px, py in pts])
        pygame.draw.line(s, WAX_L, (x - 6, y - 14 * u), (x - 6, y - 2), 2)

    # ---------------------------------------------------------------- eventos
    def il_ev(self, ev):
        k = ev[0]
        if k == 'ilseal':
            x, y, pid = ev[1:4]
            self.parts.burst(x, y - 8, 16, WAX_L, spd=80, life=0.6, size=3)
            self.sfx.play('splash', 0.5)
            if pid == self.myid and self.t - getattr(self, 'il_seal_note', -99) > 6:
                self.il_seal_note = self.t
                self.notify('La cera te pega los pies: no te quedes quieto en los charcos', (240, 220, 170))
            return True
        if k == 'ilnana':
            x, y = ev[1:3]
            self.sfx.play('holy', 0.5)
            self.sfx.play('bell', 0.35)
            for i in range(20):
                a = i / 20 * math.tau
                self.parts.add(x + math.cos(a) * 60, y + math.sin(a) * 40 - 60, math.cos(a) * 30, -40, 2.2, 3,
                               (255, 236, 190) if i % 2 else (240, 210, 150), 1)
            return True
        return False

    def il_dead_fx(self, d, t, k):
        """Al caer, la Madre se derrite: chorros de cera que bajan y la corona que se apaga en humo."""
        x, y = d['x'], d['y']
        P = self.parts
        if t > 0.8:
            for _ in range(3):
                hy = self.rng.uniform(10, 70) * k * max(0.0, 1 - (t - 0.8) / 2.2)
                P.add(x + self.rng.uniform(-14, 14) * k, y - hy, self.rng.uniform(-6, 6), self.rng.uniform(30, 70), 0.9, 3,
                      WAX_L if self.rng.random() < 0.6 else WAX, 0)
            if self.rng.random() < 0.4:
                P.add(x + self.rng.uniform(-10, 10) * k, y - 62 * k * max(0.2, 1 - t / 3), self.rng.uniform(-8, 8), -50, 1.6, 4,
                      (120, 110, 100), 3)                                            # el humo de las velas que se apagan

    # ---------------------------------------------------------------- la escena
    def il_scene_fx(self, n, x, y):
        """Los efectos de la presentación de Ilse (jefes.SCENES['ilse']); x, y: donde está ella."""
        P = self.parts
        a_ = None
        try:
            import jefes as J
            a_ = J.ARENAS['presbiterio']
        except (ImportError, KeyError):
            pass
        if n == 'canto':                                     # el coro de cera canta sin abrir la boca
            self.sfx.play('holy', 0.35)
        elif n == 'velas':                                   # las velas del presbiterio tiemblan
            if a_:
                bx = a_['box']
                P.add(self.rng.uniform(bx[0], bx[2]), self.rng.uniform(bx[1] - 120, bx[1] + 40), 0, -30, 1.2, 3,
                      (255, 210, 130), 1)
        elif n == 'goteo':                                   # le gotea la cera
            P.add(x + self.rng.uniform(-30, 30), y - self.rng.uniform(40, 120), 0, 80, 0.7, 3, WAX_L, 0)
        elif n == 'escamas':                                 # se levanta: se le caen escamas de cera
            P.burst(x, y - 60, 26, WAX, spd=110, life=1.0, size=3)
            self.sfx.play('crush', 0.3)
        elif n == 'pasos':                                   # un paso, pesado
            self.shake = max(self.shake, 3)
            self.sfx.play('step_stone', 0.8)
            P.burst(x, y + 4, 8, WAX_D, spd=40, life=0.6, size=2)
        elif n == 'latido':                                  # a ti: el humo de aquella noche
            self.sfx.play('fire', 0.4)
            self.shake = max(self.shake, 2)
        elif n == 'humo':
            P.add(self.px + self.rng.uniform(-50, 50), self.py - self.rng.uniform(0, 40), self.rng.uniform(-10, 10), -40,
                  1.6, 4, (90, 40, 34) if self.rng.random() < 0.5 else (60, 54, 52), 3)
        elif n == 'llamarada':                               # abre los brazos y todas las velas se avivan
            self.jf_fx.append(['pillar', x, y, 0.0, 0, 0, 0.0, 2.4, (255, 210, 130)])
            self.sfx.play('flame', 0.8)
            if a_:
                bx = a_['box']
                for _ in range(40):
                    P.add(self.rng.uniform(bx[0], bx[2]), self.rng.uniform(bx[1], bx[3]), 0, -120, 0.9, 4,
                          (255, 200, 110), 1)
        elif n == 'chispas_cera':
            P.burst(x + self.rng.uniform(-20, 20), y - 70 + self.rng.uniform(-30, 20), 2, (255, 220, 150), spd=70,
                    life=0.6, size=2)
        else:
            return False
        return True
