# -*- coding: utf-8 -*-
"""Animaciones con más peso (solo cliente, solo visual).

- Personajes: pies que caminan, respiración en reposo, polvo y huellas al pisar (nieve, arena, ceniza,
  barro), retroceso y destello rojo al recibir daño.
- Golpes: el enemigo retrocede y se aplasta al recibir el golpe; estrella de impacto; los críticos
  hacen un parón breve de los efectos y un pequeño temblor.
- Muertes: el cuerpo sale despedido, se inclina y se deshace en ceniza desde abajo; deja una mancha
  en el suelo (sangre, icor, huesos o escarcha según el enemigo) que se desvanece poco a poco.
"""
import math
import random
import pygame
import ajustes
from data import *
from gfx import shade, mix, add_glow

TAU = math.tau
W_, H_ = 1280, 720

PRINT_TILES = {T_SNOW: (200, 208, 225), T_SAND: (176, 150, 100), T_DESERT: (170, 140, 90), T_ASH: (40, 36, 36),
               T_SWAMP: (40, 52, 30), T_ICE: (170, 200, 225)}
DUST_COL = {T_SNOW: (245, 248, 255), T_SAND: (225, 205, 150), T_DESERT: (220, 190, 130), T_ASH: (110, 100, 96),
            T_SWAMP: (90, 110, 60), T_GRASS: (120, 150, 80), T_FOREST: (90, 120, 60), T_ROAD: (170, 150, 110),
            T_SHALLOW: (190, 220, 255), T_CURSED: (110, 90, 120), T_CRYSTAL: (200, 170, 255), T_ICE: (220, 240, 255)}


STEP_SFX = {T_GRASS: 'step_grass', T_FOREST: 'step_grass', T_CURSED: 'step_grass', T_SWAMP: 'step_water', T_SHALLOW: 'step_water',
            T_SAND: 'step_sand', T_DESERT: 'step_sand', T_ASH: 'step_sand', T_SNOW: 'step_snow', T_ICE: 'step_stone',
            T_ROAD: 'step_stone', T_FLOOR: 'step_stone', T_CRYSTAL: 'step_stone', T_ROCK: 'step_stone', T_BRIDGE: 'step_wood'}


class AnimFX:
    def anim_init(self):
        self.impacts = []      # [x, y, t0, dur, col, size, ang]
        self.stains = []       # [x, y, t0, dur, col, r, seed, kind]
        self.prints = []       # [x, y, t0, ang, col]
        self.hurt = {}         # pid -> (t0, dir)
        self.step_ph = {}      # pid -> último signo del paso
        self.fx_freeze = 0.0

    # ------------------------------------------------------------------ eventos
    def anim_on_dmg(self, x, y, amt, kind):
        if kind == 'p':
            best, bd = None, 900
            for pid, v in self.others.items():
                px_, py_ = (self.px, self.py) if pid == self.myid else (v.x, v.y)
                d = (px_ - x) ** 2 + (py_ - 20 - y) ** 2
                if d < bd:
                    best, bd = pid, d
            if best is not None:
                self.hurt[best] = (self.t, self.facing if best == self.myid else 0.0)
            return
        if kind == 'h':
            return
        # golpe a un enemigo: buscar a quién
        best, bd = None, 1e9
        for eid, v in self.ents.items():
            data = BOSSES.get(v.d[1]) if v.d[8] & 4 else ENEMIES.get(v.d[1])
            r = data['r'] if data else 16
            d = (v.x - x) ** 2 + (v.y - r - 6 - y) ** 2
            if d < bd:
                best, bd = v, d
        if best is None or bd > 60 * 60:
            return
        v = best
        a = math.atan2(v.y - self.py, v.x - self.px)
        v.hit = self.t
        v.hdir = a
        crit = kind == 'c'
        data = BOSSES.get(v.d[1]) if v.d[8] & 4 else ENEMIES.get(v.d[1])
        r = data['r'] if data else 16
        col = (255, 235, 150) if crit else ELEM_COLORS.get(kind, (255, 255, 255))
        self.impacts.append([v.x - math.cos(a) * r * 0.6, v.y - math.sin(a) * r * 0.6, self.t, 0.16 if not crit else 0.24, col,
                             (22 if not crit else 38) + min(20, amt * 0.15), a])
        if len(self.impacts) > 40:
            self.impacts.pop(0)
        if crit and math.hypot(v.x - self.px, v.y - self.py) < 600:
            self.fx_freeze = max(self.fx_freeze, 0.06)
            self.shake = max(self.shake, 3.5)

    def anim_on_die(self, x, y, kind, boss, eid):
        d = ENEMIES.get(kind) or BOSSES.get(kind) or {}
        r = d.get('r', 16)
        style = d.get('style', '')
        shape = d.get('shape', '')
        col = d.get('col', (150, 30, 30))
        if style in ('esqueleto', 'calavera') or kind.startswith('esquel') or shape == 'skel':
            sk, sc = 'bones', (225, 218, 200)
        elif d.get('elem') == 'hielo' or kind in ('lobo_escarcha',):
            sk, sc = 'frost', (180, 220, 255)
        elif d.get('elem') == 'fuego' or kind in ('brasa', 'golem_magma', 'senor_magma'):
            sk, sc = 'ash', (40, 30, 28)
        elif shape in ('blob', 'slime') or d.get('elem') == 'veneno':
            sk, sc = 'goo', shade(col, 0.6)
        elif kind in ('espectro', 'polilla', 'centinela', 'golem_cristal', 'coloso'):
            sk, sc = 'ash', shade(col, 0.5)
        else:
            sk, sc = 'blood', (110, 14, 18)
        dur = 40.0 if boss else 18.0
        self.stains.append([x, y + r * 0.3, self.t, dur, sc, r * (1.6 if boss else 1.0), random.randrange(1 << 30), sk])
        if len(self.stains) > 70:
            self.stains.pop(0)
        if math.hypot(x - self.px, y - self.py) < 700:
            self.fx_freeze = max(self.fx_freeze, 0.09 if boss else 0.035)
        self.impacts.append([x, y, self.t, 0.3 if not boss else 0.6, (255, 240, 210), r * 2.2 + 20, 0.0])

    # ------------------------------------------------------------------ dibujo de suelo
    def draw_stains(self, A, ox, oy):
        """Manchas y huellas en la capa con alfa (bajo las entidades)."""
        t = self.t
        if not ajustes.get('fx'):
            self.stains.clear()
            self.prints.clear()
            return
        keep = []
        for st in self.stains:
            x, y, t0, dur, col, r, seed, sk = st
            age = t - t0
            if age > dur:
                continue
            keep.append(st)
            sx, sy = x - ox, y - oy
            if not (-r * 3 < sx < W_ + r * 3 and -r * 3 < sy < H_ + r * 3):
                continue
            grow = min(1.0, age / 0.35)
            a = int(200 * min(1.0, (dur - age) / (dur * 0.4)))
            rnd = random.Random(seed)
            if sk == 'bones':
                for i in range(rnd.randint(3, 5)):
                    an = rnd.random() * math.pi
                    bx, by = sx + rnd.uniform(-r, r), sy + rnd.uniform(-r, r) * 0.5
                    L = rnd.uniform(5, 9)
                    pygame.draw.line(A, (*col, a), (bx - math.cos(an) * L, by - math.sin(an) * L), (bx + math.cos(an) * L, by + math.sin(an) * L), 3)
                pygame.draw.circle(A, (*col, a), (sx + rnd.uniform(-4, 4), sy - 2), max(3, int(r * 0.3)))
                pygame.draw.circle(A, (30, 20, 20, a), (sx + rnd.uniform(-4, 4) - 2, sy - 3), 1)
                continue
            if sk == 'frost':
                for i in range(7):
                    an = i / 7 * TAU + rnd.random() * 0.4
                    L = r * rnd.uniform(0.8, 1.5) * grow
                    pygame.draw.line(A, (*col, a), (sx, sy), (sx + math.cos(an) * L, sy + math.sin(an) * L * 0.6), 2)
                pygame.draw.circle(A, (*col, a // 2), (sx, sy), int(r * 0.6 * grow) + 1)
                continue
            main = int(r * 0.9 * grow) + 1
            pygame.draw.ellipse(A, (*col, a), (sx - main, sy - main * 0.55, main * 2, main * 1.1))
            for i in range(rnd.randint(4, 8)):
                an = rnd.random() * TAU
                dd = r * rnd.uniform(0.7, 1.7) * grow
                rr = rnd.uniform(2, 5) * (1 if sk != 'ash' else 1.5)
                pygame.draw.circle(A, (*col, a), (sx + math.cos(an) * dd, sy + math.sin(an) * dd * 0.55), rr)
            if sk in ('blood', 'goo'):
                pygame.draw.ellipse(A, (*shade(col, 1.6), a // 3), (sx - main * 0.5, sy - main * 0.35, main * 0.6, main * 0.3))
        self.stains = keep
        keep = []
        for fp in self.prints:
            x, y, t0, ang, col = fp
            age = t - t0
            if age > 9:
                continue
            keep.append(fp)
            sx, sy = x - ox, y - oy
            if -10 < sx < W_ + 10 and -10 < sy < H_ + 10:
                a = int(120 * (1 - age / 9))
                ca, sa = math.cos(ang), math.sin(ang)
                pts = [(sx + ca * 4, sy + sa * 4), (sx - sa * 2, sy + ca * 2), (sx - ca * 3, sy - sa * 3), (sx + sa * 2, sy - ca * 2)]
                pygame.draw.polygon(A, (*col, a), pts)
        self.prints = keep[-160:]

    def draw_impacts(self, s, ox, oy):
        t = self.t
        keep = []
        for im in self.impacts:
            x, y, t0, dur, col, size, ang = im
            p = (t - t0) / dur
            if p >= 1:
                continue
            keep.append(im)
            sx, sy = x - ox, y - oy
            e = 1 - (1 - p) ** 2
            R = size * (0.4 + 0.8 * e)
            n = 6 if size < 30 else 8
            w = max(1, int(3 * (1 - p)) + 1)
            for i in range(n):
                a = ang + i / n * TAU + (0.2 if i % 2 else 0)
                L = R * (1.0 if i % 2 == 0 else 0.55)
                pygame.draw.line(s, col, (sx + math.cos(a) * R * 0.25, sy + math.sin(a) * R * 0.25), (sx + math.cos(a) * L, sy + math.sin(a) * L), w)
            if p < 0.4:
                add_glow(s, sx, sy, int(size * 0.9), shade(col, 0.5))
                pygame.draw.circle(s, (255, 255, 255), (sx, sy), max(1, int(size * 0.18 * (1 - p / 0.4))))
        self.impacts = keep

    # ------------------------------------------------------------------ personajes
    def body_mods(self, pid, v, x, y, moving, me):
        """Devuelve (dx, dy, escala, tinte_rojo 0..1) y dibuja/genera pasos."""
        t = self.t
        dx = dy = 0.0
        k = 1.0
        red = 0.0
        h = self.hurt.get(pid)
        if h:
            p = (t - h[0]) / 0.22
            if p >= 1:
                self.hurt.pop(pid, None)
            else:
                a = h[1] if me else (v.face if v else 0.0)
                dx -= math.cos(a) * 5 * (1 - p)
                dy -= math.sin(a) * 5 * (1 - p)
                k *= 1 - 0.07 * math.sin(math.pi * p)
                red = 1 - p
        if not moving:
            k *= 1 + 0.022 * math.sin(t * 2.6 + pid)
        return dx, dy, k, red

    def draw_feet(self, s, pid, v, x, y, sx, sy, moving, me, col):
        if not moving:
            return
        if me:
            ang = getattr(self, 'move_ang', 0.0)
        else:
            mvx, mvy = v.x - v.lx, v.y - v.ly
            if abs(mvx) + abs(mvy) > 0.3:
                v.mang = math.atan2(mvy, mvx)
            ang = v.mang
        ph = self.t * 13 + pid
        sn = math.sin(ph)
        ca, sa = math.cos(ang), math.sin(ang)
        boot = shade(col, 0.42)
        feet = []
        for sd in (-1, 1):
            f = sn * sd * 6
            fx, fy = sx + ca * f - sa * sd * 5, sy + 4 + sa * f + ca * sd * 5
            pygame.draw.ellipse(s, boot, (fx - 4, fy - 3, 8, 6))
            feet.append((fx + x - sx, fy + y - sy))
        last = self.step_ph.get(pid, 0)
        cur = 1 if sn > 0 else -1
        if cur != last:
            self.step_ph[pid] = cur
            fx, fy = feet[0 if cur > 0 else 1]
            tt = self.gm.tile(int(fx // TILE), int(fy // TILE))
            snd = STEP_SFX.get(tt)
            if snd:
                if me:
                    self.sfx.play(snd, 0.55)
                else:
                    self.sfx.play(snd, 0.4, x, y)
            dc = DUST_COL.get(tt)
            if dc and self.rng.random() < 0.85:
                for i in range(2 if tt not in (T_SNOW, T_SAND, T_DESERT, T_ASH) else 3):
                    self.parts.add(fx + self.rng.uniform(-3, 3), fy, -ca * 20 + self.rng.uniform(-15, 15), -sa * 20 - 15, 0.4, 3, dc, 3)
            if tt == T_SHALLOW:
                self.impacts.append([fx, fy, self.t, 0.35, (210, 235, 255), 10, 0.0])
            pc = PRINT_TILES.get(tt)
            if pc:
                self.prints.append([fx, fy, self.t, ang, pc])

    def tint_red(self, surf, red):
        if red > 0:
            v = int(150 * red)
            surf.fill((v, 0, 0, 0), special_flags=pygame.BLEND_RGBA_ADD)
