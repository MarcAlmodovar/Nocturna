# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-g2): la Reina Ahogada en el cliente (mixin de GameClient, junto a client_jefes).

- El cuerpo: gris azulado y blando, de mucho tiempo en el agua; el vestido verde de reina con algas, el manto y el
  cinturón de oro sin brillo. El pelo suelto, negro, flota a su alrededor como si siguiera debajo del lago. La corona de
  olas, de plata ennegrecida (la de la estatua de la Plaza). Los ojos, blancos y con luz fría; con rabia le sale agua
  negra de la boca.
- En la mano derecha, el cántaro de bronce de la estatua; cuando lo vuelca, cae agua.
- El cierre del Salón del Trono (jefes.ARENAS['trono'], close 'agua'): una cortina de agua cae sobre la escalera.
- Los golpes de agua (círculo tipo 10), los remolinos (campo 'remolino', client_ext), las ondas en el agua ('onda' en
  jf_fx), la marea del salón (ev 'rnmarea', con los corros a salvo alrededor de las columnas) y el agarre (me['rnh']:
  te mete la cabeza en el agua).
- Hundirse (poses 'vanish', 'gone' y 'appear'): solo se ven las ondas. Al caer, el agua se le escurre y se queda en paz.
"""
import math
import random
import pygame
import gfx34

PY = gfx34.PROJ_Y
SKIN = (168, 186, 186)
HAIR = (26, 30, 38)
SILVER, SILVER_L = (98, 106, 116), (176, 190, 200)
BRONZE, BRONZE_D, BRONZE_L = (150, 104, 56), (96, 64, 36), (214, 170, 104)
WATER, WATER_L, FOAM = (40, 110, 140), (110, 190, 220), (220, 240, 245)


class ReinaUI:
    # ---------------------------------------------------------------- el cántaro
    def rn_weapon(self, s, side, hand, a, k, C, pose, p2):
        if side != 'r':
            return
        hx, hy = hand
        ca, sa = math.cos(a), math.sin(a)
        P = lambda f, sd=0: (hx + (f * ca - sd * sa) * k, hy + (f * sa + sd * ca) * k)
        # lo coge por el cuello: la panza, el cuello y el asa
        bx, by = P(9)
        r = 6.2 * k
        pygame.draw.circle(s, C(BRONZE_D), (int(bx), int(by)), int(r) + 1)
        pygame.draw.circle(s, C(BRONZE), (int(bx), int(by)), int(r))
        pygame.draw.circle(s, C(BRONZE_L), (int(bx - r * 0.35), int(by - r * 0.35)), max(1, int(r * 0.35)))
        pygame.draw.line(s, C((70, 120, 90)), P(5, -5), P(12, -4), max(1, int(1.0 * k)))          # verdín
        pygame.draw.line(s, C(BRONZE_D), P(1), P(3), max(2, int(3.4 * k)))                         # el cuello
        mx, my = P(-1)
        pygame.draw.ellipse(s, C(BRONZE_D), (mx - 3.2 * k, my - 1.6 * k, 6.4 * k, 3.2 * k))         # la boca
        pygame.draw.arc(s, C(BRONZE_D), (bx - r * 1.5, by - r * 0.4, r, r * 1.2), 1.2, 4.6, max(1, int(1.2 * k)))
        if pose in ('thr_s', 'summon') or (pose == 'thr_w' and self.rng.random() < 0.3):
            # cae agua de la boca
            for i in range(3):
                u = self.rng.random()
                pygame.draw.line(s, WATER_L, (mx, my), (mx + self.rng.uniform(-4, 4) * k, my + (8 + 18 * u) * k), 2)
            if self.rng.random() < 0.5:
                self.parts.add(mx, my + 20 * k, self.rng.uniform(-30, 30), 40, 0.4, 3, WATER_L, 0)
        elif self.rng.random() < 0.06:
            self.parts.add(mx, my, 0, 50, 0.5, 2, WATER_L, 0)                                   # gotea siempre

    # ---------------------------------------------------------------- el pelo que flota, la corona de olas y la cara
    def rn_extra(self, s, x, y, hy, shy, dx, dy, k, C, p2, glows, lights, wx, wy):
        hr = 7 * k
        t = self.t
        back = dy < -0.25
        # el pelo suelto, que cae por los hombros y la espalda y flota en las puntas, como debajo del agua
        for i in range(10):
            u = (i - 4.5) / 4.5
            if not back and abs(u) < 0.55:
                continue                                                # (de frente, la cara se ve)
            base = (x + u * hr * 0.95, hy - hr * 0.2 + abs(u) * 1.5 * k)
            L = (26 + 5 * math.sin(i * 1.7)) * k
            ang = math.pi / 2 - u * 0.38                             # hacia abajo, abriéndose un poco
            pts = [base]
            for j in range(1, 7):
                f = j / 6
                wav = math.sin(t * 1.4 + i * 0.8 + f * 3.4) * 3.0 * k * f
                lift = f * f * 3 * k                                    # las puntas suben, como en el agua
                pts.append((base[0] + math.cos(ang) * L * f - math.sin(ang) * wav,
                            base[1] + math.sin(ang) * L * f * 0.8 + math.cos(ang) * wav - lift))
            pygame.draw.lines(s, C(HAIR), False, pts, max(2, int((2.4 - abs(u) * 0.8) * k)))
        pygame.draw.ellipse(s, C(HAIR), (x - hr - 1 * k, hy - hr - 1.5 * k, hr * 2 + 2 * k, hr * 1.25))
        if back:
            pygame.draw.polygon(s, C(HAIR), [(x - hr, hy - 1 * k), (x + hr, hy - 1 * k), (x + hr * 1.2, shy + 10 * k),
                                             (x - hr * 1.2, shy + 10 * k)])
        else:
            ex = x + dx * 3.2 * k
            sp = 2.6 * k * (1 - 0.6 * abs(dx))
            for sd in (-1, 1):                         # los ojos, blancos, con luz fría
                pygame.draw.circle(s, (226, 246, 250), (int(ex + sd * sp), int(hy + 0.4 * k)), max(1, int(1.2 * k)))
            glows.append((wx + dx * 3 * k, wy - 40 * k, 5 * k, (140, 220, 240)))
            if p2:
                # agua negra que le sale de la boca y le baja por la barbilla
                my = hy + 3.4 * k
                pygame.draw.ellipse(s, (16, 22, 26), (ex - 1.6 * k, my - 1.0 * k, 3.2 * k, 2.4 * k))
                L = (5 + 2 * math.sin(t * 3)) * k
                pygame.draw.line(s, (20, 30, 36), (ex, my), (ex + 0.4 * k, my + L), max(1, int(1.2 * k)))
                if self.rng.random() < 0.2:
                    self.parts.add(wx + dx * 3 * k, wy - 34 * k, 0, 60, 0.5, 2, (30, 44, 52), 0)
            # mechones mojados pegados a la cara, a los lados
            for sd in (-1, 1):
                pygame.draw.line(s, C(HAIR), (x + sd * hr * 0.85, hy - 2 * k), (x + sd * hr * 1.05, shy + 6 * k),
                                 max(2, int(1.8 * k)))
        # la corona de olas: una banda de plata negra con cinco crestas
        cy = hy - hr * 0.75
        pygame.draw.line(s, C(SILVER), (x - hr * 0.9, cy), (x + hr * 0.9, cy), max(2, int(1.6 * k)))
        for i in range(5):
            u = (i - 2) / 2
            cx = x + u * hr * 0.75
            h = (4.2 - abs(u) * 1.2) * k
            pygame.draw.polygon(s, C(SILVER), [(cx - 1.8 * k, cy), (cx - 0.6 * k, cy - h), (cx + 1.6 * k, cy - h * 0.7),
                                               (cx + 1.2 * k, cy)])
            pygame.draw.line(s, C(SILVER_L), (cx - 0.6 * k, cy - h), (cx + 1.4 * k, cy - h * 0.72), max(1, int(0.7 * k)))
        # algas en el vestido
        for i, (ox_, L) in enumerate(((-4.0, 9.0), (3.0, 12.0), (6.0, 7.0))):
            yy = shy + 12 * k
            sw = math.sin(t * 1.3 + i) * 1.5 * k
            pygame.draw.line(s, C((54, 96, 60)), (x + ox_ * k, yy), (x + ox_ * k + sw, yy + L * k), max(1, int(1.2 * k)))
        lights.append((wx, wy - 30 * k, 190, (110, 190, 210)))
        if self.rng.random() < 0.15:
            self.parts.add(wx + self.rng.uniform(-12, 12) * k, wy - self.rng.uniform(10, 50) * k, 0, 60, 0.5, 2, WATER_L, 0)

    def rn_sink(self, s, sx, sy, k, pose, pp, wx, wy):
        """Metida en el agua: solo se ven las ondas (y, al hundirse o al salir, la espuma)."""
        t = self.t
        for i in range(3):
            f = ((t * 0.8 + i / 3) % 1.0)
            r = (14 + 34 * f) * k
            a = int(200 * (1 - f))
            pygame.draw.ellipse(s, (*FOAM, a) if s.get_flags() & pygame.SRCALPHA else FOAM,
                                (sx - r, sy - r * PY * 0.7, 2 * r, 2 * r * PY * 0.7), max(1, int(2 * (1 - f) + 1)))
        if pose != 'gone' and self.rng.random() < 0.6:
            self.parts.add(wx + self.rng.uniform(-14, 14) * k, wy - self.rng.uniform(0, 20) * k,
                           self.rng.uniform(-40, 40), -self.rng.uniform(40, 120), 0.5, 3, FOAM, 0)

    # ---------------------------------------------------------------- el cierre del salón
    def rn_barrier(self, s, sx, sy, i, h):
        """Una cortina de agua que cae sobre la escalera."""
        if h < 0.02:
            return
        H = 78 * h
        lay = pygame.Surface((36, int(H) + 12), pygame.SRCALPHA)
        rr = random.Random(i * 5 + 1)
        for q in range(7):
            x = 2 + q * 5 + rr.uniform(-1, 1)
            off = (self.t * 260 + rr.uniform(0, 60)) % 30
            for yy in range(-30, int(H), 30):
                y0 = yy + off
                pygame.draw.line(lay, (*WATER_L, 170), (x, max(0, y0)), (x, min(H, y0 + 20)), 2)
            pygame.draw.line(lay, (*WATER, 90), (x + 2, 0), (x + 2, H), 3)
        pygame.draw.ellipse(lay, (*FOAM, 200), (0, H - 4, 36, 12))
        s.blit(lay, (sx - 18, sy - H + 2))

    # ---------------------------------------------------------------- lo del suelo
    def rn_draw_water(self, A, x, y, sx, sy, r, prog, glows):
        """Un golpe de agua que va a caer: el agua se hincha y, al final, salta la espuma."""
        rr = r * (0.4 + 0.6 * prog)
        pygame.draw.ellipse(A, (*WATER_L, int(60 + 100 * prog)), (sx - rr, sy - rr * 0.8, rr * 2, rr * 1.6), 2)
        if prog > 0.8 and self.rng.random() < 0.5:
            a = self.rng.random() * math.tau
            self.parts.add(x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.5, math.cos(a) * 40, -90, 0.4, 3, FOAM, 0)

    def rn_draw_ground(self, A, ox, oy):
        """Las ondas en el agua y la marea del salón (en la capa del suelo, antes que la gente)."""
        for kind, x, y, _a, rng, _h, tt, dur, _c in self.jf_fx:
            if kind == 'onda':
                p = tt / dur
                for i in range(2):
                    f = min(1.0, p * 1.2 + i * 0.2)
                    r = rng * (0.3 + f)
                    pygame.draw.ellipse(A, (*FOAM, int(170 * (1 - f))), (x - ox - r, y - oy - r * 0.6, 2 * r, 1.2 * r), 2)
        m = getattr(self, 'rn_marea', None)
        if not m:
            return
        t0, dur, safe = m
        el = self.t - t0
        if el > dur + 1.0:
            self.rn_marea = None
            return
        import jefes as J
        a = J.ARENAS['trono']
        x0, y0, x1, y1 = a['box']
        u = min(1.0, el / dur)
        fade = 1.0 if el < dur else max(0.0, 1 - (el - dur) / 1.0)
        pygame.draw.rect(A, (20, 60, 86, int((40 + 110 * u) * fade)), (x0 - ox, y0 - oy, x1 - x0, y1 - y0))
        # las columnas: alrededor el agua no sube (los corros a salvo)
        for (px, py) in self.rn_pillars():
            pygame.draw.circle(A, (0, 0, 0, 0), (px - ox, py - oy), safe)
            pygame.draw.circle(A, (*FOAM, int(200 * fade)), (px - ox, py - oy), safe, 2)
        if el < dur and self.rng.random() < 0.7:
            self.parts.add(self.rng.uniform(x0, x1), self.rng.uniform(y0, y1), 0, -30, 0.6, 3, WATER_L, 0)

    def rn_pillars(self):
        if getattr(self, '_rn_pil', None) is None:
            import jefes as J
            import hundida as HU
            from data import TILE
            a = J.ARENAS['trono']
            self._rn_pil = [(x * TILE + TILE // 2, y * TILE + TILE // 2) for (x, y) in HU.tiles('P')
                            if J.inside(a, x * TILE + TILE // 2, y * TILE + TILE // 2)]
        return self._rn_pil

    def rn_draw_hold(self, s, ox, oy):
        """Con la cabeza debajo del agua: el agua alrededor y las burbujas que suben."""
        left = self.me.get('rnh') if self.story else None
        if not left:
            return
        x, y = self.px - ox, self.py - oy - gfx34.LIFT
        lay = pygame.Surface((70, 70), pygame.SRCALPHA)
        pygame.draw.ellipse(lay, (*WATER, 150), (5, 20, 60, 40))
        pygame.draw.ellipse(lay, (*FOAM, 200), (5, 20, 60, 40), 2)
        s.blit(lay, (x - 35, y - 50))
        if self.rng.random() < 0.6:
            self.parts.add(self.px + self.rng.uniform(-8, 8), self.py - 30, self.rng.uniform(-10, 10), -70, 0.7, 3, FOAM, 0)

    # ---------------------------------------------------------------- eventos
    def rn_ev(self, ev):
        k = ev[0]
        if k == 'rnond':
            x, y, r = ev[1:4]
            self.jf_fx.append(['onda', x, y, 0.0, r, 0.0, 0.0, 0.9, FOAM])
            self.parts.burst(x, y - 4, max(4, r // 6), FOAM, spd=90, life=0.5, size=3)
            if math.hypot(x - self.px, y - self.py) < 600:
                self.sfx.play('splash', 0.35)
            return True
        if k == 'rnahoga':
            x, y, pid = ev[1:4]
            self.parts.burst(x, y - 10, 18, FOAM, spd=110, life=0.6, size=3)
            self.sfx.play('splash', 0.8)
            if pid == self.myid:
                self.notify('Te mete la cabeza en el agua', (150, 210, 230))
            return True
        if k == 'rnmarea':
            self.rn_marea = (self.t, ev[3], 110)
            self.sfx.play('splash', 0.9)
            if self.t - getattr(self, 'rn_marea_note', -99) > 20:
                self.rn_marea_note = self.t
                self.notify('Sube el agua del salón: arrímate a una columna', (150, 210, 230))
            return True
        return False

    def rn_dead_fx(self, d, t, k):
        """Al caer, el agua se le escurre del cuerpo y sube un vaho frío."""
        x, y = d['x'], d['y']
        P = self.parts
        if t > 0.6:
            for _ in range(3):
                hy = self.rng.uniform(10, 70) * k * max(0.0, 1 - (t - 0.6) / 2.4)
                P.add(x + self.rng.uniform(-14, 14) * k, y - hy, self.rng.uniform(-6, 6), self.rng.uniform(40, 90), 0.8, 3,
                      WATER_L if self.rng.random() < 0.6 else FOAM, 0)
            if self.rng.random() < 0.4:
                P.add(x + self.rng.uniform(-20, 20) * k, y - self.rng.uniform(0, 30), self.rng.uniform(-8, 8), -30, 1.8, 5,
                      (170, 200, 210), 3)
