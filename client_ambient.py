# -*- coding: utf-8 -*-
"""Escenario vivo del mundo abierto (solo cliente, solo visual).

- Viento con rachas: mece la hierba, los juncos, las flores y las copas, y empuja el clima.
- Sombras de nubes que cruzan el suelo de día.
- Bandadas: pájaros y gaviotas de día, cuervos en la necrópolis, buitres que planean en círculo
  sobre el desierto y murciélagos de noche.
- Partículas nuevas por bioma: hojas que caen en el bosque, ceniza en el volcán, almas en la
  necrópolis, burbujas en la ciénaga y ráfagas de viento visibles.
"""
import math
import random
import pygame
import ajustes
from data import *
import math
from gfx import shade, mix, add_glow

W_, H_ = 1280, 720
TAU = math.tau


class AmbientFX:
    # ------------------------------------------------------------------ estado
    def ambient_init(self):
        self.wind_t = 0.0
        self.wind = 0.5          # fuerza 0..1.5
        self.wind_a = 0.25       # dirección (radianes)
        self.gust = 0.0
        self.clouds = []
        self.flocks = []
        self.bubbles = []
        self.flock_cd = 6.0
        self.arng = random.Random(1234)
        self._cloud_surfs = [self._make_cloud(k) for k in range(4)]
        self._streak = None

    def _make_cloud(self, k):
        r = random.Random(50 + k)
        sm = pygame.Surface((96, 72), pygame.SRCALPHA)      # (con margen: si un círculo toca el borde, la sombra sale cortada recta)
        for i in range(r.randint(5, 8)):
            pygame.draw.circle(sm, (8, 12, 24, 255), (r.randint(30, 66), r.randint(28, 44)), r.randint(7, 13))
        tiny = pygame.transform.smoothscale(sm, (36, 27))
        big = pygame.transform.smoothscale(tiny, (int(r.randint(520, 760) * 1.5), int(r.randint(300, 420) * 1.8)))
        return big

    def day_factor(self):
        a = self.amb
        return max(0.0, min(1.0, ((a[0] + a[1] + a[2]) / 765 - 0.55) / 0.4))

    # ------------------------------------------------------------------ lógica
    def ambient_update(self, dt):
        R = self.arng
        self.wind_t += dt
        t = self.wind_t
        if self.gust <= 0 and R.random() < dt * 0.06:
            self.gust = 1.0
        self.gust = max(0.0, self.gust - dt * 0.35)
        g = math.sin(min(1.0, self.gust) * math.pi) if self.gust > 0 else 0.0
        self.wind = 0.45 + 0.3 * math.sin(t * 0.11) + 0.15 * math.sin(t * 0.37) + 0.8 * g
        self.wind_a = 0.25 + 0.35 * math.sin(t * 0.023)
        wx, wy = math.cos(self.wind_a), math.sin(self.wind_a)
        dg = self.cur_dungeon() if hasattr(self, 'cur_dungeon') else None
        if dg:
            self.clouds.clear()
            self.flocks.clear()
            return
        cx, cy = self.camx, self.camy
        # nubes (espacio del mundo)
        sp = 25 + 45 * self.wind
        for c in self.clouds:
            c[0] += wx * sp * dt
            c[1] += wy * sp * dt
        self.clouds = [c for c in self.clouds if abs(c[0] - cx) < 2600 and abs(c[1] - cy) < 2000]
        while len(self.clouds) < 10:
            if not self.clouds:
                x, y = cx + R.uniform(-1800, 1800), cy + R.uniform(-1300, 1300)
            else:
                d = R.uniform(1500, 2300)
                x, y = cx - wx * d + R.uniform(-900, 900) * -wy, cy - wy * d + R.uniform(-900, 900) * wx
            self.clouds.append([x, y, R.randrange(len(self._cloud_surfs)), R.uniform(0.6, 1.0)])
        # viento sobre el clima en pantalla
        push = {'n': 60, 'a': 120, 'p': 40, 'h': 70, 'c': 30, 'w': 0}
        for w_ in self.weather:
            k = push.get(w_[6])
            if k:
                w_[0] += wx * self.wind * k * dt
                w_[1] += wy * self.wind * k * dt * 0.3
            if len(w_) > 7:
                w_[7] += w_[8] * dt
                if w_[6] == 'm':
                    w_[0] += math.sin(t * 2 + w_[8] * 9) * 18 * dt
        # bandadas
        self.flock_cd -= dt
        b = self.gm.biome_at(cx, cy)
        night = self.storm[9] in ('noche', 'final') or self.day_factor() < 0.25
        if self.flock_cd <= 0 and len(self.flocks) < 3 and b != B_OCEAN:
            self.flock_cd = R.uniform(9, 20)
            kind = None
            if night:
                kind = 'bat' if b not in (B_SNOW,) else None
            elif b == B_CURSED:
                kind = 'crow'
            elif b == B_DESERT:
                kind = 'vulture'
            elif b == B_BEACH:
                kind = 'gull'
            elif b in (B_PLAINS, B_FOREST, B_SWAMP, B_CRYSTAL):
                kind = 'bird'
            if kind:
                self.flocks.append(self._new_flock(kind, cx, cy))
        for f in self.flocks:
            f['t'] += dt
            if f['kind'] == 'vulture':
                f['a'] += dt * 0.5
                f['x'] = f['ox'] + math.cos(f['a']) * f['rad']
                f['y'] = f['oy'] + math.sin(f['a']) * f['rad'] * 0.7
                f['h'] = f['a'] + math.pi / 2
            else:
                f['x'] += math.cos(f['h']) * f['sp'] * dt
                f['y'] += math.sin(f['h']) * f['sp'] * dt
                if f['kind'] == 'bat':
                    f['h'] += math.sin(f['t'] * 3) * dt * 0.8
        self.flocks = [f for f in self.flocks if f['t'] < f['life']]
        # burbujas de la ciénaga (espacio del mundo)
        if b == B_SWAMP:
            for _ in range(3):
                if R.random() < dt * 4:
                    x, y = cx + R.uniform(-W_ / 2, W_ / 2), cy + R.uniform(-H_ / 2, H_ / 2)
                    if self.gm.tile(int(x // TILE), int(y // TILE)) in (T_SWAMP, T_SHALLOW):
                        self.bubbles.append([x, y, 0.0, R.uniform(1.2, 2.2), R.uniform(3, 6)])
        for bb in self.bubbles:
            bb[2] += dt
        self.bubbles = [bb for bb in self.bubbles if bb[2] < bb[3]]

    def _new_flock(self, kind, cx, cy):
        R = self.arng
        if kind == 'vulture':
            n = R.randint(2, 4)
            ox, oy = cx + R.uniform(-300, 300), cy + R.uniform(-200, 200)
            return dict(kind=kind, t=0.0, life=R.uniform(25, 40), ox=ox, oy=oy, rad=R.uniform(180, 300), a=R.uniform(0, TAU),
                        x=ox, y=oy, h=0.0, sp=0, birds=[(math.cos(i / n * TAU) * 70, math.sin(i / n * TAU) * 50, R.uniform(0, 6)) for i in range(n)],
                        alt=R.uniform(120, 160), size=11)
        a = R.uniform(0, TAU)
        d = 1000
        x, y = cx - math.cos(a) * d + R.uniform(-300, 300), cy - math.sin(a) * d + R.uniform(-200, 200)
        n = {'bird': R.randint(5, 9), 'gull': R.randint(2, 4), 'crow': R.randint(3, 6), 'bat': R.randint(4, 8)}[kind]
        birds = []
        for i in range(n):
            if kind in ('bird', 'gull'):
                side = 1 if i % 2 else -1
                row = (i + 1) // 2
                birds.append((-row * 22 + R.uniform(-4, 4), side * row * 18 + R.uniform(-4, 4), R.uniform(0, 6)))
            else:
                birds.append((R.uniform(-60, 60), R.uniform(-50, 50), R.uniform(0, 6)))
        sp = {'bird': 150, 'gull': 110, 'crow': 120, 'bat': 170}[kind]
        size = {'bird': 6, 'gull': 9, 'crow': 8, 'bat': 6}[kind]
        return dict(kind=kind, t=0.0, life=2 * d / sp + 2, x=x, y=y, h=a, sp=sp * R.uniform(0.85, 1.15), birds=birds,
                    alt=R.uniform(90, 140), size=size)

    def ambient_spawn(self, b, dt):
        """Partículas nuevas (en pantalla) según el bioma; se mueven con el bucle de clima."""
        R = self.rng
        night = self.storm[9] in ('noche', 'final')
        rot = 0.0
        if self.story and getattr(self.gm, 'big', False):
            import corrupcion as CO
            rot = CO.at(self.camx // TILE, self.camy // TILE)
            if rot > 0.35 and R.random() < dt * (rot - 0.3) * 26:
                # ceniza que cae, gris y lenta (el mundo podrido)
                self.weather.append([R.uniform(-60, W_), -10, R.uniform(-8, 14), R.uniform(18, 40), 18, R.uniform(1, 2.2), 'c',
                                     R.uniform(0, TAU), R.uniform(-2, 2), R.choice(((120, 116, 112), (96, 92, 90), (150, 144, 138)))])
            if rot > 0.45 and b in (B_FOREST, B_PLAINS):
                # las hojas que caen, pocas y secas
                if R.random() < dt * 2.5:
                    self.weather.append([R.uniform(-60, W_), -10, R.uniform(-10, 20), R.uniform(30, 55), 14, R.uniform(3, 5), 'h',
                                         R.uniform(0, TAU), R.uniform(-3, 3), R.choice(((120, 96, 60), (96, 80, 56), (140, 116, 70)))])
                b = None
        if b == B_FOREST and R.random() < dt * 5:
            self.weather.append([R.uniform(-60, W_), -10, R.uniform(-10, 20), R.uniform(30, 55), 14, R.uniform(3, 5), 'h',
                                 R.uniform(0, TAU), R.uniform(-3, 3), R.choice(((70, 120, 40), (150, 130, 40), (170, 90, 30), (110, 140, 50)))])
        elif b == B_PLAINS and R.random() < dt * 1.2:
            self.weather.append([R.uniform(-60, W_), -10, R.uniform(0, 20), R.uniform(30, 50), 14, R.uniform(3, 4), 'h',
                                 R.uniform(0, TAU), R.uniform(-3, 3), (110, 150, 60)])
        elif b == B_VOLCANO and R.random() < dt * 22:
            self.weather.append([R.uniform(-60, W_), -10, R.uniform(-10, 10), R.uniform(25, 60), 16, R.uniform(1, 2.5), 'c',
                                 R.uniform(0, TAU), R.uniform(-2, 2), R.choice(((90, 86, 84), (120, 114, 110), (60, 58, 58)))])
        elif b == B_CURSED and R.random() < dt * (3 if night else 1.4):
            self.weather.append([R.uniform(0, W_), H_ + 20, 0, R.uniform(-40, -20), 9, R.uniform(3, 5), 'm',
                                 0.0, R.uniform(0, 1), None])
        if b in (B_PLAINS, B_DESERT, B_SNOW, B_BEACH) and self.wind > 0.8 and R.random() < dt * 3 * (self.wind - 0.7):
            a = self.wind_a
            x, y = (-80, R.uniform(0, H_)) if R.random() < 0.7 else (R.uniform(0, W_), -40)
            sp = 500 + 200 * self.wind
            self.weather.append([x, y, math.cos(a) * sp, math.sin(a) * sp, 3, R.uniform(60, 140), 'w', 0.0, 0.0, None])

    # ------------------------------------------------------------------ dibujo
    def ambient_draw_low(self, s, ox, oy):
        """Bajo la iluminación: sombras de nubes, sombras de pájaros y burbujas."""
        t = self.t
        for bb in self.bubbles:
            x, y = bb[0] - ox, bb[1] - oy
            f = bb[2] / bb[3]
            if f < 0.8:
                pygame.draw.circle(s, (120, 150, 90), (x, y), bb[4] * (0.4 + f), 1)
                s.set_at((int(x - bb[4] * 0.3), int(y - bb[4] * 0.3)), (220, 240, 200))
            else:
                k = (f - 0.8) / 0.2
                for i in range(5):
                    a = i / 5 * TAU
                    pygame.draw.circle(s, (140, 170, 110), (x + math.cos(a) * bb[4] * (1 + k * 1.5), y + math.sin(a) * bb[4] * (1 + k * 1.5)), 1)
        df = self.day_factor()
        if df <= 0.05 or self.storm[9] == 'final' or not ajustes.get('fx'):
            return
        for c in self.clouds:
            surf = self._cloud_surfs[c[2]]
            w, h = surf.get_size()
            x, y = c[0] - ox - w / 2, c[1] - oy - h / 2
            if x > W_ or y > H_ or x + w < 0 or y + h < 0:
                continue
            surf.set_alpha(int(125 * df * c[3]))
            s.blit(surf, (x, y))
        for f in self.flocks:
            if f['kind'] == 'bat':
                continue
            for (bx, by, ph) in f['birds']:
                x, y = f['x'] + self._rot(bx, by, f['h'])[0] - ox + f['alt'] * 0.6, f['y'] + self._rot(bx, by, f['h'])[1] - oy + f['alt']
                if -20 < x < W_ + 20 and -20 < y < H_ + 20:
                    sh = self._bird_shadow(f['size'])
                    s.blit(sh, (x - sh.get_width() / 2, y - sh.get_height() / 2))

    def _bird_shadow(self, sz):
        c = getattr(self, '_bsh', None)
        if c is None:
            c = self._bsh = {}
        if sz not in c:
            sm = pygame.Surface((sz * 2 + 4, int(sz * 0.8) + 4), pygame.SRCALPHA)
            pygame.draw.ellipse(sm, (0, 0, 0, 60), (2, 2, sz * 2, int(sz * 0.8)))
            c[sz] = sm
        return c[sz]

    @staticmethod
    def _rot(x, y, a):
        c, s_ = math.cos(a), math.sin(a)
        return x * c - y * s_, x * s_ + y * c

    def ambient_draw_high(self, s, ox, oy):
        """Sobre todo lo demás: las bandadas (vuelan por encima de la cámara)."""
        t = self.t
        cols = {'bird': (40, 34, 36), 'gull': (236, 236, 240), 'crow': (16, 14, 20), 'bat': (30, 20, 36), 'vulture': (54, 40, 34)}
        for f in self.flocks:
            col = cols[f['kind']]
            sz = f['size']
            h = f['h']
            fx, fy = math.cos(h), math.sin(h)
            px, py = -fy, fx
            for (bx, by, ph) in f['birds']:
                rx, ry = self._rot(bx, by, h)
                # parallax: los pájaros están más cerca de la cámara que el suelo
                x = (f['x'] + rx - ox - W_ / 2) * 1.08 + W_ / 2
                y = (f['y'] + ry - oy - H_ / 2) * 1.08 + H_ / 2
                if not (-30 < x < W_ + 30 and -30 < y < H_ + 30):
                    continue
                if f['kind'] == 'vulture':
                    flap = 0.25 * math.sin(t * 1.2 + ph)
                elif f['kind'] == 'bat':
                    flap = math.sin(t * 22 + ph)
                else:
                    flap = math.sin(t * (9 if f['kind'] != 'gull' else 5) + ph)
                wing = sz * (0.55 + 0.45 * abs(flap))
                back = flap * sz * 0.5
                lt = (x + px * wing - fx * back, y + py * wing - fy * back)
                rt = (x - px * wing - fx * back, y - py * wing - fy * back)
                mid_l = (x + px * wing * 0.5 + fx * sz * 0.15, y + py * wing * 0.5 + fy * sz * 0.15)
                mid_r = (x - px * wing * 0.5 + fx * sz * 0.15, y - py * wing * 0.5 + fy * sz * 0.15)
                w_ = 2 if sz < 9 else 3
                pygame.draw.lines(s, col, False, [lt, mid_l, (x, y), mid_r, rt], w_)
                pygame.draw.circle(s, col, (x + fx * 2, y + fy * 2), max(2, sz // 4))
                if f['kind'] == 'gull':
                    pygame.draw.circle(s, (60, 60, 64), lt, 1)
                    pygame.draw.circle(s, (60, 60, 64), rt, 1)

    def draw_amb_weather(self, s, w_):
        x, y, vx, vy, life, size, k = w_[:7]
        if k == 'h':
            a = w_[7]
            c = w_[9]
            ca, sa = math.cos(a), math.sin(a)
            L, Wd = size * 1.6, size * 0.7 * abs(math.sin(a * 1.7)) + 0.8
            pts = [(x + ca * L, y + sa * L), (x - sa * Wd, y + ca * Wd), (x - ca * L, y - sa * L), (x + sa * Wd, y - ca * Wd)]
            pygame.draw.polygon(s, c, pts)
            pygame.draw.line(s, shade(c, 0.7), pts[0], pts[2], 1)
        elif k == 'c':
            c = w_[9]
            a = w_[7]
            pygame.draw.ellipse(s, c, (x - size, y - size * abs(math.cos(a)) * 0.6 - 0.5, size * 2, size * abs(math.cos(a)) * 1.2 + 1))
        elif k == 'm':
            ph = w_[8]
            fade = min(1.0, life / 3)
            r_ = int(size * (1 + 0.2 * math.sin(self.t * 4 + ph * 10)))
            add_glow(s, x, y, int(r_ * 5 * fade) + 1, (40, 90, 80))
            pygame.draw.circle(s, mix((150, 255, 220), (30, 60, 60), 1 - fade), (x, y), r_)
            for i in range(3):
                pygame.draw.circle(s, (70, 160, 140), (x - vx * 0.02 * i + math.sin(self.t * 3 + i + ph * 7) * 3, y + i * r_ * 1.4), max(1, r_ - i - 1))
        elif k == 'w':
            st = self._streak_surf()
            a = math.degrees(-math.atan2(vy, vx))
            img = pygame.transform.rotate(pygame.transform.smoothscale(st, (int(size), 6)), a)
            img.set_alpha(int(110 * min(1.0, life)))
            s.blit(img, (x - img.get_width() / 2, y - img.get_height() / 2))

    def _streak_surf(self):
        if self._streak is None:
            st = pygame.Surface((120, 6), pygame.SRCALPHA)
            for i in range(120):
                a = int(150 * math.sin(i / 119 * math.pi))
                pygame.draw.line(st, (240, 245, 255, a), (i, 2), (i, 3))
            self._streak = st
        return self._streak

    # ------------------------------------------------------------------ vegetación
    def sway_at(self, wx, wy):
        t = self.t
        return (0.12 + 0.3 * self.wind) * math.sin(t * (1.6 + self.wind) + wx * 0.011 + wy * 0.007) + 0.12 * self.wind

    def draw_vegetation(self, s, ox, oy, chunks):
        """Dibuja hierba, juncos y flores meciéndose, y un brillo móvil en las copas de los árboles."""
        t = self.t
        pl = [(self.px, self.py)]
        for v in self.others.values():
            if v.d[0] != self.myid:
                pl.append((v.x, v.y))
        for meta in chunks:
            live, trees = meta[4], meta[5]
            for (x, y, R, base) in trees:
                sx, sy = x - ox, y - oy
                if -R < sx < W_ + R and -R < sy < H_ + R:
                    sw = self.sway_at(x, y)
                    pygame.draw.circle(s, shade(base, 1.16), (sx - R * 0.15 + sw * R * 0.35, sy - R * 0.28 + sw * R * 0.1), int(R * 0.4))
                    pygame.draw.circle(s, shade(base, 1.34), (sx - R * 0.3 + sw * R * 0.45, sy - R * 0.4 + sw * R * 0.12), max(2, int(R * 0.16)))
            for (x, y, d, blades) in live:
                sx, sy = x - ox, y - oy
                if not (-24 < sx < W_ + 24 and -30 < sy < H_ + 24):
                    continue
                sw = self.sway_at(x, y)
                for (px_, py_) in pl:
                    dx, dy = x - px_, y - py_
                    if dx * dx + dy * dy < 1600:
                        sw += 0.9 * (1 if dx >= 0 else -1) * (1 - math.hypot(dx, dy) / 40)
                for (bx, by, tdx, h, c, wdt, tip) in blades:
                    x0, y0 = sx + bx, sy + by
                    x1, y1 = x0 + tdx + sw * h * 0.8, y0 - h * (1 - 0.15 * abs(sw))
                    if d == D_FLOWERS:
                        pygame.draw.line(s, c, (x0, y0 + 2), (x1, y1), 1)
                        if tip:                  # (en el mundo podrido, las flores muertas no tienen flor)
                            pygame.draw.circle(s, tip, (x1, y1), 2)
                            s.set_at((int(x1), int(y1)), (255, 255, 200))
                    else:
                        pygame.draw.line(s, c, (x0, y0), (x1, y1), wdt)
                        if tip:
                            pygame.draw.line(s, tip, (x1, y1), (x1 - (x1 - x0) * 0.25, y1 + 4), 2)
