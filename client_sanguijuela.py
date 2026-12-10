# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-b): los Hermanos Sanguijuela en el cliente (mixin de GameClient; servidor en
server_sanguijuela.py).

- Sus armas: el garfio de barquero de Abdón; la lanceta y el tarro de sanguijuelas de Senén.
- Lo que tiran: sanguijuelas (se retuercen en el aire) y la red de pescar.
- El enganche (te sujeta: no te puedes mover ni rodar ni atacar mientras dura) con la cuerda del garfio hasta ti, la
  sangre que va de ti a Senén cuando te sangra, la tinaja que se bebe y el agua que salta entre las tablas.
- Las dos barras de vida de la pareja y el cierre de la pasarela (estacas con redes).
"""
import math
import pygame
import jefes as J
from data import BOSSES

W, H = 1280, 720


class SanguijuelaUI:
    def sg_init(self):
        self.sg_held = 0.0       # cuánto te queda sujeto por el garfio
        self.sg_grabs = []       # [id de Abdón, id del jugador, tiempo que queda]

    # ---------------------------------------------------------------- el enganche
    def sg_pev(self, pe):
        if pe[0] == 'held':
            self.sg_held = pe[1]
            if pe[1] <= 0:
                return True                  # te suelta
            self.roll_t = 0
            self.dash_t = 0
            self.shake = max(self.shake, 7)
            self.sfx.play('crush', 0.7)
            return True
        return False

    def sg_locked(self):
        return getattr(self, 'sg_held', 0.0) > 0

    def sg_update(self, dt):
        if getattr(self, 'sg_held', 0.0) > 0:
            self.sg_held = max(0.0, self.sg_held - dt)
        keep = []
        for g in getattr(self, 'sg_grabs', ()):
            g[2] -= dt
            if g[2] > 0:
                keep.append(g)
        self.sg_grabs = keep

    def sg_event(self, ev):
        k = ev[0]
        P = self.parts
        if k == 'jgrab':
            self.sg_grabs.append([ev[3], ev[4], ev[5]])
            return True
        if k == 'jdrain':
            # la sangre va del sangrado al que sangra (Senén, o tú con su hechizo)
            x0, y0, x1, y1 = ev[1:5]
            T = 0.45
            for _ in range(7):
                sx, sy = x0 + self.rng.uniform(-6, 6), y0 - 22 + self.rng.uniform(-6, 6)
                P.add(sx, sy, (x1 - sx) / T, (y1 - 24 - sy) / T, T, 3, (170, 20, 26), 1)
            if math.hypot(x0 - self.px, y0 - self.py) < 500:
                self.sfx.play('hit', 0.25)
            return True
        if k == 'jdrink':
            x, y = ev[1:3]
            P.burst(x, y - 30, 18, (120, 20, 26), spd=90, life=0.9, size=3)
            P.burst(x, y - 10, 10, (40, 30, 26), spd=60, life=1.2, size=3)
            self.sfx.play('crush', 0.4)
            return True
        if k == 'jsplash':
            x, y, r = ev[1:4]
            for i in range(28):
                a = i / 28 * math.tau
                P.add(x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.3, math.cos(a) * 160, math.sin(a) * 90 - 120,
                      0.8, 3, (110, 150, 150), 1)
            P.burst(x, y, 14, (120, 96, 66), spd=180, life=0.6, size=3)        # astillas de las tablas
            self.sfx.play('crush', 0.9)
            self.shake = max(self.shake, 12)
            return True
        return False

    def sg_draw_grabs(self, s, ox, oy):
        """La cuerda del garfio, de la mano de Abdón hasta ti (o hasta el compañero al que ha enganchado)."""
        for bid, pid, tl in getattr(self, 'sg_grabs', ()):
            b = self.jf_boss_pos(bid)
            if b is None:
                continue
            if pid == self.myid:
                px, py = self.px, self.py
            else:
                o = self.others.get(pid)
                if o is None:
                    continue
                px, py = o.x, o.y
            x0, y0 = b[0] - ox, b[1] - oy - 46
            x1, y1 = px - ox, py - oy - 22
            pygame.draw.line(s, (70, 56, 40), (x0, y0), (x1, y1), 4)
            pygame.draw.line(s, (130, 112, 84), (x0, y0 - 1), (x1, y1 - 1), 1)
            pygame.draw.lines(s, (150, 150, 158), False, [(x1 - 6, y1 - 8), (x1, y1 - 2), (x1 + 6, y1 - 6)], 3)

    def sg_draw_held(self, s):
        if self.sg_locked():
            self.F.blit(s, 'med', 'Enganchado', W / 2, H * 0.3, (230, 120, 110), 'tc')

    # ---------------------------------------------------------------- armas
    def sg_weapon(self, s, kind, side, hand, a, k, C, pose, p2):
        hx, hy = hand
        ca, sa = math.cos(a), math.sin(a)
        P = lambda f, sd=0: (hx + (f * ca - sd * sa) * k, hy + (f * sa + sd * ca) * k)
        if kind == 'abdon':
            if side != 'r':
                return
            # el garfio de barquero: pértiga larga, el gancho de hierro y la punta, que sale por delante
            pygame.draw.line(s, C((70, 56, 40)), P(-20), P(42), max(2, int(2.2 * k)))
            pygame.draw.line(s, C((112, 92, 64)), P(-20, -0.6), P(42, -0.6), 1)
            pygame.draw.line(s, C((96, 96, 104)), P(42), P(52), max(2, int(1.6 * k)))
            pygame.draw.lines(s, C((140, 140, 150)), False, [P(44), P(46, 6), P(42, 10), P(38, 8)], max(2, int(1.6 * k)))
            if p2:
                pygame.draw.line(s, (160, 30, 30), P(40, 9), P(38, 8), max(1, int(k)))
            return
        # Senén: la lanceta de sangrador en la derecha y el tarro de las sanguijuelas en la izquierda
        if side == 'r':
            pygame.draw.line(s, C((60, 44, 36)), P(-2), P(4), max(2, int(1.6 * k)))
            pygame.draw.line(s, C((210, 210, 218)), P(4), P(15), max(1, int(1.2 * k)))
            pygame.draw.line(s, C((160, 30, 34)), P(12), P(15), max(1, int(k)))
            return
        c = P(4)
        pygame.draw.ellipse(s, C((150, 100, 70)), (c[0] - 4 * k, c[1] - 5 * k, 8 * k, 9 * k))
        pygame.draw.ellipse(s, C((90, 60, 42)), (c[0] - 3 * k, c[1] - 6 * k, 6 * k, 3 * k))
        pygame.draw.circle(s, (40, 20, 24), (int(c[0]), int(c[1] - 5 * k)), max(1, int(1.2 * k)))

    # ---------------------------------------------------------------- proyectiles
    def sg_draw_proj(self, s, kind, x, y, sx, sy, a, vx, vy, glows, lights):
        if kind == 'sanguijuela':
            ca, sa = math.cos(a), math.sin(a)
            # una sanguijuela gorda, del largo de un dedo, que se retuerce en el aire con la boca roja por delante
            ph = self.t * 26 + x * 0.05
            pts = []
            for i in range(7):
                f = (i - 3) * 3.0
                wg = math.sin(ph + i * 0.9) * 3.0
                pts.append((sx + ca * f - sa * wg, sy + sa * f * 0.8 + ca * wg))
            pygame.draw.lines(s, (24, 14, 16), False, pts, 9)
            pygame.draw.lines(s, (78, 34, 38), False, pts, 6)
            pygame.draw.lines(s, (150, 76, 70), False, pts[1:-1], 2)
            pygame.draw.circle(s, (200, 40, 44), (int(pts[-1][0]), int(pts[-1][1])), 3)
            glows.append((x, y, 22, (140, 20, 26)))
            return True
        if kind == 'red':
            r = 22 + math.sin(self.t * 12) * 2
            for i in range(-2, 3):
                pygame.draw.line(s, (170, 160, 130), (sx + i * r / 2.5 - r * 0.3, sy - r * 0.6), (sx + i * r / 2.5 + r * 0.3, sy + r * 0.6), 1)
                pygame.draw.line(s, (170, 160, 130), (sx - r, sy + i * r / 4), (sx + r, sy + i * r / 4), 1)
            for i in range(6):
                q = i / 6 * math.tau + self.t * 3
                pygame.draw.circle(s, (110, 110, 118), (int(sx + math.cos(q) * r), int(sy + math.sin(q) * r * 0.6)), 2)
            return True
        return False

    # ---------------------------------------------------------------- el cierre: estacas con redes
    def sg_barrier(self, s, sx, sy, i, h):
        up = h * 66
        for j, dx in enumerate((-14, 14)):
            base = sy + 4
            top = base - up
            pygame.draw.line(s, (64, 50, 36), (sx + dx, base), (sx + dx + (j * 2 - 1) * 2, top), 5)
            pygame.draw.polygon(s, (64, 50, 36), [(sx + dx - 3, top), (sx + dx + 3, top), (sx + dx, top - 7)])
        if h > 0.4:
            for r_ in range(4):
                yy = sy - up * (0.25 + r_ * 0.2)
                pygame.draw.line(s, (176, 168, 140), (sx - 14, yy), (sx + 14, yy + 3), 1)
            for c_ in range(-2, 3):
                pygame.draw.line(s, (176, 168, 140), (sx + c_ * 6, sy - up * 0.2), (sx + c_ * 6 + 3, sy - up * 0.85), 1)
            pygame.draw.lines(s, (130, 130, 140), False, [(sx - 2, sy - up * 0.6), (sx + 2, sy - up * 0.6 + 5),
                                                          (sx - 2, sy - up * 0.6 + 8)], 2)

    # ---------------------------------------------------------------- las dos barras
    def sg_bars(self, s, best):
        """Si el jefe más cercano pelea en pareja: una barra para cada hermano (la del que ha caído, vacía)."""
        kind = best.d[1]
        if kind not in J.PAIRS and kind not in J.PAIR_OF:
            return False
        main = J.PAIR_OF.get(kind, kind)
        pair = J.PAIRS[main]
        found = {}
        for v in self.ents.values():
            if v.d[1] in (main, pair) and v.d[8] & 4 and (v.x - best.x) ** 2 + (v.y - best.y) ** 2 < 1400 ** 2:
                found[v.d[1]] = v
        from client import GOLD
        bw = 300
        y = H - 128
        for i, kk in enumerate((main, pair)):
            x = W / 2 - bw - 20 + i * (bw + 40)
            v = found.get(kk)
            f = v.d[4] / max(1, v.d[5]) if v else 0.0
            rage = v is not None and v.d[8] & 1024
            name = BOSSES[kk]['n'].split(',')[0]
            self.F.blit(s, 'small', name, x, y - 22, (240, 225, 190) if not rage else (255, 170, 140))
            pygame.draw.rect(s, (10, 6, 8), (x - 2, y - 2, bw + 4, 14))
            pygame.draw.rect(s, (150, 20, 30) if not rage else (200, 60, 20), (x, y, int(bw * f), 10))
            pygame.draw.rect(s, (230, 60, 60) if not rage else (255, 150, 60), (x, y, int(bw * f), 3))
            pygame.draw.rect(s, GOLD, (x - 2, y - 2, bw + 4, 14), 1)
        self.F.blit(s, 'tiny', J.DEFS[main].get('pair_n', ''), W / 2, y + 16, (190, 170, 150), 'tc')
        return True
