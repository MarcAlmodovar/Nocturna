# -*- coding: utf-8 -*-
"""Modo historia, Acto III (III-b): Zahir, el Jinete del Simún, en el cliente (mixin de GameClient, junto a client_jefes).

- Él: turbante y velo añil de guía de caravanas, la túnica desteñida por treinta y cuatro años de sol y los ojos llenos de
  luz de arena. Con rabia, la cara se le deshace y el viento se la va llevando. A caballo, una lanza larga con un
  cordón de niño atado; a pie, la cimitarra.
- La yegua (gfx34.HORSE_COATS['simun']): se encabrita, cocea, se espanta cuando él se cae y vuelve cuando silba
  (me['zh'] = 1 montado, 0 a pie).
- La tormenta de la Garganta (zh_draw_storm): arena que cruza la pantalla, más cerrada cuanto más adentro; con rabia
  casi no se ve. Se para cuando cae. Lo mismo, en muro: el cierre de la arena (close 'simun') y la pared que corta el paso
  a la ciudad (atajos.GATES['simun']).
- Los avisos del simún: la raya por la que va a cruzar (zhraya), las rachas (zhracha) y la arena en los ojos (zhciego).
"""
import math
import random
import pygame
import gfx34
import atajos as AT
import jefes as J
from data import TILE

PY = gfx34.PROJ_Y
INDIGO, INDIGO_D, INDIGO_L = (44, 58, 104), (28, 36, 70), (78, 98, 152)
SAND, SAND_D, SAND_L = (206, 168, 104), (150, 112, 64), (240, 214, 156)
EYE = (255, 214, 120)
STEEL, STEEL_L = (176, 180, 186), (232, 236, 240)
HORSE_K = 1.95
TW, TH = 1280, 720


def _blob(w, h, rr, n, rmin, rmax, a):
    """Una mancha suave de arena: muchos círculos pequeños, encogidos y vueltos a estirar."""
    q = 8
    m = pygame.Surface((w // q, h // q), pygame.SRCALPHA)
    for _ in range(n):
        r = rr.randint(rmin, rmax) // q + 1
        x, y = rr.randint(0, w // q), rr.randint(0, h // q)
        c = rr.choice((SAND, SAND_D, SAND_L))
        for ox in (-w // q, 0, w // q):                      # (casa por los lados: se repite al desplazarse)
            pygame.draw.circle(m, (*c, a), (x + ox, y), r)
    return pygame.transform.smoothscale(m, (w, h))


def ca_side(a):
    return math.cos(a) >= 0


class ZahirUI:
    def zh_on(self):
        """¿Va a caballo? (me['zh'])"""
        return bool(self.me.get('zh', 1))

    # ================================================================ la yegua
    def zh_horse(self, s, x, y, face, moving, speed=1.0, rear=0.0, k=HORSE_K, flash=False):
        """La yegua con los cascos en (x, y). rear: >0 se levanta de manos, <0 cocea (radianes). Devuelve dónde va el jinete."""
        t = self.t
        if abs(rear) < 0.02 and not flash:
            return x, gfx34.draw_horse(s, x, y, face, t, moving, k, 'simun', speed)
        lay = pygame.Surface((340, 280), pygame.SRCALPHA)
        bx, by = 170, 210
        sy = gfx34.draw_horse(lay, bx, by, face, t, moving, k, 'simun', speed)
        if flash:
            lay.fill((150, 150, 150, 0), special_flags=pygame.BLEND_RGBA_ADD)
        d = 1 if math.cos(face) >= 0 else -1
        th = rear * d                                            # girar hacia arriba la parte de delante
        piv = (bx - d * 15 * k, by) if rear > 0 else (bx + d * 15 * k, by)
        ct, st = math.cos(th), math.sin(th)

        def rot(px, py, cx, cy):
            dx, dy = px - cx, py - cy
            return dx * ct + dy * st, -dx * st + dy * ct
        img = pygame.transform.rotate(lay, math.degrees(th))
        w, h = img.get_size()
        qx, qy = rot(piv[0], piv[1], 170, 140)
        tx, ty = x + (piv[0] - bx), y                             # el casco que se apoya no se mueve
        s.blit(img, (tx - (w / 2 + qx), ty - (h / 2 + qy)))
        ax, ay = rot(bx, sy, piv[0], piv[1])
        return tx + ax, ty + ay

    def zh_rear(self, pose, pp):
        if pose == 'jump_w':
            return 0.62 * math.sin(min(1.0, pp * 1.6) * math.pi / 2)
        if pose == 'summon':
            return 0.5 * math.sin(min(1.0, pp * 2.0) * math.pi / 2)
        if pose == 'stab_w':
            return 0.10 * abs(math.sin(pp * 9))                    # escarba
        if pose == 'jump_s':
            return 0.3 * max(0.0, 1 - pp * 4)
        if pose == 'back_w':
            return 0.12 * pp
        if pose == 'back_s':
            return -0.42 * math.sin(min(1.0, pp * 1.5) * math.pi)
        return 0.0

    def zh_seat(self, s, v, x, y, sx, sy, k, pose, pp, jump, flash):
        """Dibuja la yegua debajo de él y devuelve dónde van los pies del jinete."""
        face = v.face
        gal = pose in ('stab_s', 'side_s', 'thr_s') or (v.mv > 0.4 and pose not in ('jump_w', 'summon', 'taunt', 'back_w', 'back_s'))
        hx, hy = self.zh_horse(s, sx, sy - jump * k, face, gal, 1.0 if pose != 'walk' or v.mv > 0.4 else 0.5,
                               self.zh_rear(pose, pp), flash=flash)
        if gal and self.rng.random() < 0.8:
            self.zh_dust(v.x - math.cos(face) * 30, v.y, 2)
        return hx + (x - sx) * 0.6, hy + 9 * k + (2 * k if pose == 'taunt' else 0)

    def zh_dust(self, x, y, n=2):
        for _ in range(n):
            self.parts.add(x + self.rng.uniform(-18, 18), y + self.rng.uniform(-6, 6), self.rng.uniform(-30, 30),
                           -self.rng.uniform(10, 46), 0.8, self.rng.randint(4, 8), SAND if self.rng.random() < 0.6 else SAND_D, 2)

    def zh_hide(self, s, v, sx, sy, k, pose, pp):
        """Metiéndose en la tormenta o saliendo de ella: un remolino de arena lo tapa."""
        n = 10 if pose == 'vanish' else 6
        for _ in range(n):
            a = self.rng.uniform(0, math.tau)
            self.parts.add(v.x + math.cos(a) * 44, v.y - self.rng.uniform(0, 80) + math.sin(a) * 14, -math.sin(a) * 130,
                           math.cos(a) * 30 - 30, 0.5, self.rng.randint(4, 9), SAND if self.rng.random() < 0.5 else SAND_L, 1)

    # ================================================================ lo que lleva encima
    def zh_extra(self, s, x, y, hy, shy, dx, dy, k, C, p2, glows, wx, wy, up):
        """El turbante, el velo y los ojos; con rabia, la cara y la túnica se van en arena."""
        hr = 7 * k
        t = self.t
        back = dy < -0.25
        # la cola del turbante, al viento
        for j in range(2):
            pts = [(x - dx * 3 * k, hy - 2 * k + j * 2 * k)]
            for i in range(1, 7):
                f = i / 6
                pts.append((pts[0][0] - (dx * 0.6 + 0.8) * 18 * k * f, pts[0][1] + (math.sin(t * 7 - f * 4 + j) * 3 * f + 3 * f) * k))
            pygame.draw.lines(s, C(INDIGO_D if j else INDIGO), False, pts, max(2, int((2.6 - j * 0.8) * k)))
        # el velo (tapa la cara salvo los ojos) y el turbante en vueltas
        pygame.draw.circle(s, C(INDIGO), (int(x), int(hy + 0.5 * k)), int(hr + 0.8 * k))
        pygame.draw.polygon(s, C(INDIGO), [(x - hr, hy + 2 * k), (x + hr, hy + 2 * k), (x + hr * 0.8 + dx * 2 * k, shy + 5 * k),
                                           (x - hr * 0.8 + dx * 2 * k, shy + 5 * k)])
        for i in range(3):
            yy = hy - hr * 0.95 + i * 2.5 * k
            pygame.draw.ellipse(s, C((INDIGO_L, INDIGO, INDIGO_D)[i]), (x - hr - 1.4 * k, yy - 1.2 * k, hr * 2 + 2.8 * k, 4.6 * k))
        if not back:
            ex = x + dx * 3.2 * k
            pygame.draw.ellipse(s, C((92, 60, 42)), (ex - 4.6 * k, hy - 0.6 * k, 9.2 * k, 3.4 * k))      # la franja de los ojos
            sp = 2.3 * k * (1 - 0.6 * abs(dx))
            for sd in (-1, 1):
                pygame.draw.circle(s, EYE, (int(ex + sd * sp), int(hy + 1.0 * k)), max(1, int(1.1 * k)))
            glows.append((wx + dx * 3 * k, wy - up, 7 * k, (200, 150, 60)))
            if p2:                                              # la arena que le cae de los ojos
                for sd in (-1, 1):
                    pygame.draw.line(s, SAND_L, (ex + sd * sp, hy + 1.5 * k), (ex + sd * sp, hy + (6 + 2 * math.sin(t * 5 + sd)) * k),
                                     max(1, int(0.9 * k)))
        if self.rng.random() < (0.9 if p2 else 0.3):
            self.parts.add(wx + self.rng.uniform(-9, 9) * k, wy - up + self.rng.uniform(-4, 30) * k, -self.rng.uniform(60, 150),
                           self.rng.uniform(-10, 20), 0.7, self.rng.randint(2, 4), SAND_L if self.rng.random() < 0.5 else SAND, 1)

    def zh_weapon(self, s, side, hand, a, k, C, pose, p2, mounted):
        if side != 'r':
            return
        hx, hy = hand
        if mounted and pose in ('idle', 'walk', 'over_r', 'appear'):
            a = -math.pi / 2 + (0.28 if ca_side(a) else -0.28) + 0.03 * math.sin(self.t * 2.4)     # de guardia, la lanza en alto
        ca, sa = math.cos(a), math.sin(a)
        P = lambda f, sd=0: (hx + (f * ca - sd * sa) * k, hy + (f * sa + sd * ca) * k)
        W_ = lambda w: max(1, int(w * k))
        if mounted:
            L = 22 if pose in ('thr_w',) else 44
            if pose == 'thr_s':
                return                                          # acaba de soltar la jabalina
            pygame.draw.line(s, C((70, 48, 32)), P(-20), P(L - 8), W_(2.2))
            pygame.draw.line(s, C((128, 92, 58)), P(-20, -0.6), P(L - 8, -0.6), W_(0.8))
            pygame.draw.polygon(s, C(STEEL), [P(L - 9, -2.6), P(L + 2), P(L - 9, 2.6), P(L - 6)])
            pygame.draw.line(s, C(STEEL_L), P(L - 8), P(L + 1), 1)
            if L > 30:                                           # el cordón rojo, como los que llevan los niños de las caravanas
                q = P(L - 11)
                for j in range(3):
                    sw = math.sin(self.t * 8 + j) * 2 * k
                    pygame.draw.line(s, C((176, 44, 36)), q, (q[0] - (6 + j * 2) * k, q[1] + (3 + j) * k + sw), W_(1.1))
            return
        # la cimitarra: hoja curva que se ensancha hacia la punta
        pygame.draw.line(s, C((60, 40, 30)), P(-4), P(3), W_(2.4))
        pygame.draw.line(s, C((196, 156, 70)), P(3, -3.5), P(3, 3.5), W_(1.6))
        up, lo = [], []
        for i in range(8):
            f = i / 7
            c = math.sin(f * math.pi * 0.8) * 5.0
            wd = 1.2 + 1.9 * math.sin(min(1.0, f * 1.25) * math.pi)
            up.append(P(4 + f * 27, -c - wd + f * 3)); lo.append(P(4 + f * 27, -c + wd + f * 3))
        pygame.draw.polygon(s, C(STEEL), up + lo[::-1])
        pygame.draw.lines(s, C(STEEL_L), False, lo, W_(0.9))

    # ================================================================ la yegua suelta
    def zh_items(self, ox, oy):
        """La yegua que huye cuando él se cae y la que vuelve cuando silba; y el muro de tormenta que corta el paso."""
        out = []
        for h in self.__dict__.get('zh_loose', []):
            p = h['t'] / h['dur']
            x, y = h['x0'] + (h['x1'] - h['x0']) * p, h['y0'] + (h['y1'] - h['y0']) * p
            if -200 < x - ox < TW + 200 and -100 < y - oy < TH + 200:
                out.append((y, 4, lambda s, ox_, oy_, li, gl, x=x, y=y, h=h: self.zh_horse(s, x - ox_, y - oy_, h['a'], True)))
                if self.rng.random() < 0.7:
                    self.zh_dust(x, y, 2)
        if 'at' in self.me and 'simun' not in self.me['at']:
            g = AT.GATES['simun']['row']
            yy = g[0] * TILE + TILE // 2
            if -60 < yy - oy < TH + 260 and abs(g[1] * TILE - ox - TW / 2) < 60 * TILE:
                out.append((yy, 4, lambda s, ox_, oy_, li, gl: self.zh_wall(s, ox_, oy_)))
        return out

    def zh_wall(self, s, ox, oy):
        for (tx, ty) in AT.tiles('simun'):
            sx, sy = tx * TILE + TILE // 2 - ox, ty * TILE + TILE - oy
            if -60 < sx < TW + 60:
                self.zh_barrier(s, sx, sy, tx, 1.0)

    def zh_update(self, dt):
        keep = []
        for h in self.__dict__.setdefault('zh_loose', []):
            h['t'] += dt
            if h['t'] < h['dur']:
                keep.append(h)
        self.zh_loose = keep

    # ================================================================ muro de arena
    def zh_cols(self):
        c = self.__dict__.get('_zh_cols')
        if c is None:
            c = self._zh_cols = []
            for i in range(8):
                rr = random.Random(90 + i)
                w, h = 84, 210
                lay = _blob(w, h, rr, 46, 16, 34, 64)
                for _ in range(34):
                    y = rr.randint(0, h)
                    x = rr.randint(-10, w - 20)
                    pygame.draw.line(lay, (*rr.choice((SAND_L, SAND, SAND_D)), rr.randint(60, 150)), (x, y),
                                     (x + rr.randint(14, 40), y - rr.randint(2, 8)), rr.choice((1, 1, 2)))
                # se deshace por arriba y por los lados
                fade = pygame.Surface((w, h), pygame.SRCALPHA)
                for x in range(w):
                    e = min(1.0, min(x, w - 1 - x) / 22)
                    for yb in range(0, h, 6):
                        pygame.draw.rect(fade, (255, 255, 255, int(235 * e * min(1.0, yb / 90))), (x, yb, 1, 6))
                lay.blit(fade, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                c.append(lay.convert_alpha())
        return c

    def zh_barrier(self, s, sx, sy, i, h):
        """Una pieza del muro de tormenta en (sx, sy): arena que sube girando."""
        if h < 0.03:
            return
        cols = self.zh_cols()
        t = self.t
        for j in range(2):
            img = cols[(i * 3 + j * 5 + int(t * 7 + i * 0.7)) % 8]
            hh = int((150 + 34 * math.sin(t * 1.7 + i * 0.9 + j * 2)) * h)
            part = img.subsurface((0, img.get_height() - min(210, hh), 84, min(210, hh)))
            s.blit(part, (sx - 42 + math.sin(t * 2.3 + i * 1.1 + j * 3) * 9, sy - part.get_height() + 10 + j * 5))

    # ================================================================ la tormenta en la pantalla
    def zh_tex(self):
        c = self.__dict__.get('_zh_tex')
        if c is None:
            out = []
            for n, (cnt, wide, al) in enumerate(((420, 46, 90), (260, 90, 120))):
                rr = random.Random(7 + n)
                lay = _blob(TW, TH, rr, 80, 60, 170, 20 + 8 * n)
                for _ in range(cnt):
                    x, y, L = rr.randint(0, TW), rr.randint(0, TH), rr.randint(wide // 3, wide)
                    col = (*rr.choice((SAND_L, SAND, SAND_L)), rr.randint(al // 3, al))
                    for ox in (-TW, 0):
                        pygame.draw.line(lay, col, (x + ox, y), (x + ox + L, y + L * 0.16), rr.choice((1, 1, 2)))
                out.append(lay.convert_alpha())
            vs = []
            for inner, top in ((0.42, 235), (0.10, 250)):          # el borde de la vista: normal y con arena en los ojos
                m = pygame.Surface((80, 45), pygame.SRCALPHA)
                for y in range(45):
                    for x in range(80):
                        d = math.hypot((x - 39.5) / 40, (y - 22) / 22.5)
                        u = max(0.0, min(1.0, (d - inner) / 0.62))
                        m.set_at((x, y), (172, 132, 80, int(top * u * u * (3 - 2 * u))))
                vs.append(pygame.transform.smoothscale(m, (TW, TH)).convert_alpha())
            c = self._zh_tex = (out, vs)
        return c

    def zh_level(self):
        """Cuánta tormenta toca aquí (0..1)."""
        if not self.story or 'zahir' in (self.me.get('jd') or []):
            return 0.0
        a = J.ARENAS.get('garganta')
        if a is None or 'at' not in self.me:
            return 0.0
        d = math.hypot(self.px - a['x'], self.py - a['y'])
        base = max(0.0, min(1.0, 1 - (d - a['r']) / 1500)) * 0.62
        if self.t < self.__dict__.get('zh_torm_t', -9.0):
            base = max(base, 1.0)
        elif base > 0.5 and any(st == 1 and k == 'garganta' for k, st, _ in self.me.get('ja') or []):
            base = 0.46 if not self.zh_rage() else 0.72           # en la pelea se abre un poco; con rabia se cierra
        return base

    def zh_rage(self):
        return any(v.d[1] == 'zahir' and v.d[8] & 1024 for v in self.ents.values())

    def zh_draw_storm(self, s):
        cur = self.__dict__.get('zh_cur', 0.0)
        want = self.zh_level()
        cur += (want - cur) * 0.025
        self.zh_cur = cur
        blind = self.__dict__.get('zh_blind_t', -9.0) - self.t
        if cur < 0.02 and blind <= 0:
            return
        tex, vs = self.zh_tex()
        if cur >= 0.02:
            # el viento sopla hacia un lado; en una racha, hacia donde empuja
            g = self.__dict__.get('zh_gust_ev')
            ang, spd = 0.12, 620
            if g and self.t < g[2]:
                ang, spd = g[0], 1500
            off = self.__dict__.setdefault('zh_off', [0.0, 0.0])
            dt = getattr(self, 'jf_dt', 1 / 60)
            off[0] += math.cos(ang) * spd * dt
            off[1] += math.sin(ang) * spd * dt * 0.7
            for n, img in enumerate(tex):
                if n and cur < 0.3:
                    break
                ox = int(off[0] * (1 + n * 0.6)) % TW
                oy = int(off[1] * (1 + n * 0.6)) % TH
                img.set_alpha(int(255 * min(1.0, cur * 1.15)))
                for bx in (ox - TW, ox):
                    for by in (oy - TH, oy):
                        if bx < TW and by < TH and bx + TW > 0 and by + TH > 0:
                            s.blit(img, (bx, by))
            v = vs[0]
            v.set_alpha(int(255 * min(1.0, cur * 1.05)))
            s.blit(v, (0, 0))
        if blind > 0:
            v = vs[1]
            v.set_alpha(int(255 * min(1.0, blind / 0.8)))
            s.blit(v, (0, 0))

    # ================================================================ lo del suelo
    def zh_draw_ground(self, A, ox, oy):
        """Las rayas por donde va a cruzar el simún: la arena se levanta en línea, de punta a punta."""
        keep = []
        for r in self.__dict__.setdefault('zh_rayas', []):
            x, y, a, L, dur, t0 = r
            p = (self.t - t0) / dur
            if p >= 1.35:
                continue
            keep.append(r)
            ca, sa = math.cos(a), math.sin(a)
            w = 34
            al = int(120 * min(1.0, p * 3) * (1.0 if p < 1 else max(0.0, 1 - (p - 1) / 0.35)))
            x0, y0 = x - ox, y - oy
            x1, y1 = x0 + ca * L, y0 + sa * L
            q = [(x0 - sa * w, y0 + ca * w), (x1 - sa * w, y1 + ca * w), (x1 + sa * w, y1 - ca * w), (x0 + sa * w, y0 - ca * w)]
            pygame.draw.polygon(A, (*SAND_L, al // 2), q)
            f = min(1.0, p)
            pygame.draw.line(A, (255, 120, 60, al), q[0], (q[0][0] + (q[1][0] - q[0][0]) * f, q[0][1] + (q[1][1] - q[0][1]) * f), 3)
            pygame.draw.line(A, (255, 120, 60, al), q[3], (q[3][0] + (q[2][0] - q[3][0]) * f, q[3][1] + (q[2][1] - q[3][1]) * f), 3)
            if p < 1:
                for _ in range(3):
                    u = self.rng.random()
                    self.parts.add(x + ca * L * u, y + sa * L * u, ca * 160, sa * 160 - 30, 0.5, 4, SAND_L, 1)
        self.zh_rayas = keep

    def zh_draw_burst(self, A, x, y, sx, sy, r, prog):
        """Un surco a punto de reventar (círculo tipo 11): la arena tiembla y salta."""
        for i in range(5):
            a = i * 1.256 + self.t * 3
            q = r * (0.3 + 0.6 * prog)
            pygame.draw.circle(A, (*SAND_L, int(80 + 120 * prog)), (sx + math.cos(a) * q, sy + math.sin(a) * q * 0.8), 3)
        if prog > 0.82 and self.rng.random() < 0.6:
            self.parts.add(x + self.rng.uniform(-r, r) * 0.6, y, self.rng.uniform(-40, 40), -170, 0.5, 6, SAND, 2)

    def zh_draw_proj(self, s, kind, x, y, sx, sy, a, lights, glows):
        if kind != 'jabalina':
            return False
        ca, sa = math.cos(a), math.sin(a)
        P = lambda f, sd=0: (sx + f * ca - sd * sa, sy + f * sa + sd * ca)
        pygame.draw.line(s, (70, 48, 32), P(-34), P(14), 4)
        pygame.draw.line(s, (140, 102, 64), P(-34, -1), P(14, -1), 1)
        pygame.draw.polygon(s, STEEL_L, [P(13, -4), P(28), P(13, 4)])
        pygame.draw.polygon(s, (176, 44, 36), [P(-34), P(-42, -5), P(-30, -1), P(-42, 5)])
        pygame.draw.line(s, (*SAND_L, 120), P(-40), P(-64), 1)
        glows.append((x, y, 16, (120, 90, 40)))
        return True

    # ================================================================ sucesos
    def zh_ev(self, ev):
        k = ev[0]
        P = self.parts
        near = lambda x, y, r=1100: math.hypot(x - self.px, y - self.py) < r
        if k == 'zhgal':
            x, y, on = ev[1:4]
            P.burst(x, y, 14 if on else 6, SAND, spd=150, life=0.7, size=6)
            if near(x, y):
                self.sfx.play('step' if not on else 'crush', 0.4)
                if on:
                    self.shake = max(self.shake, 4)
            return True
        if k == 'zhcae':
            x, y, a = ev[1:4]
            L = 1500
            self.__dict__.setdefault('zh_loose', []).append(
                {'x0': x, 'y0': y, 'x1': x + math.cos(a) * L, 'y1': y + math.sin(a) * L, 'a': a, 't': 0.0, 'dur': 2.0})
            P.burst(x, y - 20, 34, SAND_L, spd=220, life=0.9, size=6)
            self.sfx.play('crush', 0.9)
            self.shake = max(self.shake, 12)
            self.notify('Zahir cae del caballo: ahora', (255, 220, 150))
            return True
        if k == 'zhsilba':
            x0, y0, x1, y1, dur = ev[1:6]
            self.__dict__.setdefault('zh_loose', []).append(
                {'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 'a': math.atan2(y1 - y0, x1 - x0), 't': 0.0, 'dur': dur})
            self.sfx.play('grace', 0.4)
            return True
        if k == 'zhraya':
            x, y, a, L, dur = ev[1:6]
            self.__dict__.setdefault('zh_rayas', []).append((x, y, a, L, dur, self.t))
            self.sfx.play('swing', 0.6)
            return True
        if k == 'zhtorm':
            self.zh_torm_t = self.t + ev[3]
            self.sfx.play('roar_big', 0.6)
            self.shake = max(self.shake, 6)
            if self.t - getattr(self, 'zh_note', -99) > 30:
                self.zh_note = self.t
                self.notify('El Simún: mira por dónde se levanta la arena', (255, 220, 150))
            return True
        if k == 'zhracha':
            a, warn, dur = ev[1:4]
            self.zh_gust_ev = (a, self.t, self.t + warn + dur)
            self.sfx.play('swing', 0.5)
            return True
        if k == 'zharena':
            x, y, a = ev[1:4]
            for _ in range(46):
                b = a + self.rng.uniform(-0.6, 0.6)
                v = self.rng.uniform(160, 460)
                P.add(x + math.cos(a) * 20, y - 30, math.cos(b) * v, math.sin(b) * v, 0.5, self.rng.randint(3, 7), SAND_L, 1)
            self.sfx.play('swing', 0.7)
            return True
        return False

    def zh_pev(self, pe):
        self.zh_blind_t = self.t + pe[1]

    def zh_dead_fx(self, d, t, k):
        """Al caer, el viento se lo lleva en arena, hacia la ciudad."""
        if t > 1.2:
            for _ in range(5):
                hy = self.rng.uniform(0, 56) * k * max(0.0, 1 - (t - 1.2) / 2.0)
                self.parts.add(d['x'] + self.rng.uniform(-12, 12) * k, d['y'] - hy, self.rng.uniform(20, 90), self.rng.uniform(10, 50),
                               1.3, self.rng.randint(2, 5), SAND_L if self.rng.random() < 0.6 else INDIGO_L, 1)
