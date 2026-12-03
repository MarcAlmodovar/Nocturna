# -*- coding: utf-8 -*-
"""Cliente: despertares cinemáticos de los Señores de la Noche, su dibujo, ambiente por fases y mazmorras como mundo aparte."""
import math
import pygame
from data import *
import gfx
import gfx_finals as gf
from gfx import shade, mix, add_glow

TAU = math.tau


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _seg(t, a, b):
    return _ease((t - a) / (b - a)) if b > a else (1.0 if t >= b else 0.0)


def _bump(t, a, b):
    if t < a or t > b:
        return 0.0
    return math.sin((t - a) / (b - a) * math.pi)


# momentos de cada despertar en los que se lanzan efectos (segundo, nombre)
FINTRO_FX = {
    'rey_empalado': [(0.2, 'rumble'), (1.2, 'rise'), (3.0, 'grip'), (3.8, 'blood'), (4.3, 'scream')],
    'madre_abismo': [(0.2, 'bubble'), (1.5, 'tentacles'), (3.4, 'rise'), (4.9, 'scream')],
    'bestia_eclipse': [(0.2, 'darken'), (2.2, 'impact'), (3.8, 'eclipse'), (4.0, 'scream')],
    'nocturnus': [(0.2, 'sun'), (2.0, 'descend'), (3.2, 'wings'), (4.5, 'scream')],
}
FINAL_SUBS = {
    'nocturnus': 'Señor de la Noche Eterna', 'rey_empalado': 'El Rey Empalado', 'madre_abismo': 'Madre del Abismo',
    'bestia_eclipse': 'La Bestia que Devora el Sol',
}


class FinalsFX:
    def finals_init(self):
        self.fintro = None
        self.fk = None
        self.dg_fade = 0.0
        self.dg_prev = None

    # ------------------------------------------------------------ eventos
    def on_final_ev(self, ev):
        k = ev[0]
        P = self.parts
        if k == 'fintro':
            x, y, kind, eid, dur = ev[1:6]
            self.fintro = {'id': eid, 'kind': kind, 't0': self.t, 'x': x, 'y': y, 'dur': dur, 'done': set()}
            b = BOSSES.get(kind, {})
            self.cine = dict(kind='fintro', x=x, y=y - (120 if kind == 'nocturnus' else 0), title=b.get('n', '').upper(),
                             sub=FINAL_SUBS.get(kind, b.get('t', '')), lvl=2, t=0.0, dur=dur, fk=kind)
            self.sfx.play('bell', 1.0)
            return True
        if k == 'fphase':
            x, y, kind, stage = ev[1:5]
            col = BOSSES.get(kind, {}).get('col2', (255, 255, 255))
            if kind == 'madre_abismo' and stage == 2:
                self.sflash = [0.6, 0.6, (0, 0, 0)]
            else:
                self.sflash = [0.5, 0.5, shade(col, 0.6)]
            self.fx.append(['ring', x, y, 1200, 0.0, 1.0, col])
            return True
        if k == 'dive':
            x, y = ev[1], ev[2]
            for i in range(40):
                a = self.rng.random() * TAU
                sp = self.rng.uniform(100, 380)
                P.add(x, y, math.cos(a) * sp, math.sin(a) * sp - 120, 0.8, 6, (20, 40, 50), 3, 400, 1)
                P.add(x, y, math.cos(a) * sp * 0.7, math.sin(a) * sp * 0.7 - 80, 0.6, 3, (70, 255, 200), 1, 300, 1)
            self.fx.append(['ring', x, y, 160, 0.0, 0.5, (70, 255, 200)])
            self.sfx.play('boom', 0.6)
            return True
        if k == 'howl':
            x, y = ev[1], ev[2]
            for i in range(3):
                self.fx.append(['ring', x, y, 300 + i * 200, -i * 0.12, 0.8, (255, 150, 40)])
            self.shake = max(self.shake, 10)
            return True
        if k == 'devour':
            x, y = ev[1], ev[2]
            self.fintro_suck = (x, y, self.t)
            for i in range(80):
                a = self.rng.random() * TAU
                d = self.rng.uniform(400, 900)
                P.add(x + math.cos(a) * d, y + math.sin(a) * d, -math.cos(a) * d / 1.2, -math.sin(a) * d / 1.2, 1.2, 5, (255, 170, 60), 1)
            self.sfx.play('roar', 0.9)
            return True
        return False

    def update_fintro(self):
        F = self.fintro
        if not F:
            return
        it = self.t - F['t0']
        if it > F['dur'] + 0.5:
            self.fintro = None
            return
        x, y = F['x'], F['y']
        P = self.parts
        for (tm, name) in FINTRO_FX.get(F['kind'], []):
            if it >= tm and name not in F['done']:
                F['done'].add(name)
                if name in ('rumble', 'darken', 'bubble', 'sun'):
                    self.shake = max(self.shake, 4)
                    self.sfx.play('roll', 0.6)
                elif name == 'rise':
                    self.shake = max(self.shake, 7)
                    P.burst(x, y, 30, (90, 80, 90), 220, 0.9, 9, 3, -20, 2)
                elif name == 'grip':
                    self.sfx.play('swing', 0.8)
                elif name == 'blood':
                    for i in range(60):
                        a = self.rng.random() * TAU
                        sp = self.rng.uniform(150, 520)
                        P.add(x, y, math.cos(a) * sp, math.sin(a) * sp - 200, 1.0, 5, (200, 20, 40), 0, 600, 1)
                    self.fx.append(['flash', x, y, 200, 0.0, 0.3, (220, 30, 40)])
                    self.add_crack(x, y, 100)
                    self.sfx.play('hit', 1.0)
                    self.sfx.play('death', 0.7)
                elif name == 'tentacles':
                    for i in range(30):
                        a = self.rng.random() * TAU
                        P.add(x, y, math.cos(a) * 300, math.sin(a) * 300 - 200, 0.9, 7, (20, 40, 50), 3, 500, 1)
                    self.sfx.play('boom', 0.6)
                elif name == 'impact':
                    self.shake = max(self.shake, 24)
                    self.add_crack(x, y, 260)
                    self.fx.append(['ring', x, y, 420, 0.0, 0.6, (255, 170, 80)])
                    self.fx.append(['flash', x, y, 400, 0.0, 0.4, (255, 200, 120)])
                    for i in range(50):
                        a = i / 50 * TAU
                        P.add(x + math.cos(a) * 40, y + math.sin(a) * 40, math.cos(a) * 420, math.sin(a) * 420, 0.9, 12, (130, 110, 90), 3, 0, 4)
                    self.sfx.play('boom', 1.0)
                elif name == 'eclipse':
                    self.sflash = [0.5, 0.5, (90, 30, 0)]
                elif name == 'descend':
                    self.sfx.play('magic', 0.9)
                elif name == 'wings':
                    self.fx.append(['ring', x, y, 300, 0.0, 0.6, (190, 60, 255)])
                    P.burst(x, y, 60, (160, 80, 255), 400, 0.9, 5, 1)
                elif name == 'scream':
                    col = BOSSES.get(F['kind'], {}).get('col2', (255, 255, 255))
                    self.shake = max(self.shake, 18)
                    for i in range(4):
                        self.fx.append(['ring', x, y, 250 + i * 180, -i * 0.1, 0.8, col])
                    self.fx.append(['flash', x, y, 500, 0.0, 0.5, col])
                    self.sflash = [0.35, 0.35, shade(col, 0.5)]
                    self.sfx.play('roar', 1.0)

    # ------------------------------------------------------------ poses
    def fintro_pose(self, kind, it):
        if kind == 'rey_empalado':
            return dict(kneel=1 - _seg(it, 1.2, 3.0), head=_seg(it, 0.0, 1.2), sword=_seg(it, 3.0, 4.0) if it >= 3.0 else 0.0,
                        scream=_bump(it, 4.3, 5.7))
        if kind == 'madre_abismo':
            return dict(pool=0.3 + 0.7 * _seg(it, 0, 1.5), tent=_seg(it, 1.5, 3.0), rise=_seg(it, 3.4, 4.8), eye=_seg(it, 4.8, 5.2))
        if kind == 'bestia_eclipse':
            if it < 1.5:
                h = 99999
            elif it < 2.2:
                f = (it - 1.5) / 0.7
                h = 900 * (1 - f * f)
            else:
                h = 0
            return dict(height=h, howl=_bump(it, 4.0, 5.6))
        return dict(desc=1 - _seg(it, 2.0, 3.2) if it >= 2.0 else 1.0, sun=_seg(it, 0, 2.0), wings=_seg(it, 3.2, 4.0), roar=_bump(it, 4.5, 5.5))

    def dormant_pose(self, kind):
        if kind == 'rey_empalado':
            return dict(kneel=1.0, head=0.0, sword=0.0, scream=0.0)
        if kind == 'madre_abismo':
            return dict(pool=0.3, tent=0.0, rise=0.0, eye=0.0)
        if kind == 'bestia_eclipse':
            return dict(height=99999, howl=0.0)
        return dict(desc=1.0, sun=0.15, wings=0.0, roar=0.0)

    # ------------------------------------------------------------ dibujo
    def draw_final_figure(self, s, kind, sx, sy, face, t, k, statue=False, stage=0, pose=None, fl=False):
        d = BOSSES[kind]
        col, col2 = d['col'], d['col2']
        if statue:
            col = mix(col, (150, 140, 160), 0.4)
            col2 = mix(col2, (170, 160, 180), 0.5)
        pose = pose or {}
        if kind == 'rey_empalado':
            gf.draw_impaled(s, sx, sy, face, col, col2, t, k * 3.0, fl, stage, kneel=pose.get('kneel', 0.0), sword=pose.get('sword', 1.0),
                            scream=pose.get('scream', 0.0), head=pose.get('head', 1.0), wang=pose.get('wang'))
        elif kind == 'madre_abismo':
            gf.draw_abyss(s, sx, sy, face, col, col2, t, k * 1.9, fl, stage, rise=pose.get('rise', 1.0), eye=pose.get('eye', 1.0),
                          tent=pose.get('tent', 1.0), pool=pose.get('pool', 1.0))
        elif kind == 'bestia_eclipse':
            gf.draw_sunbeast(s, sx, sy, face, col, col2, t, k * 2.3, fl, stage, height=min(pose.get('height', 0.0), 2000),
                             howl=pose.get('howl', 0.0), moving=not statue)
        else:
            gfx.draw_nightlord(s, sx, sy, face, col, col2, t, k * 1.25, fl, stage >= 1)

    def draw_final_ent(self, s, v, kind, data, sx, sy, x, y, face, r, fl, flash, lights, glows):
        """Devuelve True si se ha encargado de dibujar al jefe."""
        if kind not in FINALS:
            return False
        dormant = bool(fl & 32768)
        F = self.fintro if (self.fintro and self.fintro['id'] == v.d[0]) else None
        it = (self.t - F['t0']) if F else None
        stage = 2 if fl & 4096 else (1 if fl & 1024 else 0)
        t = self.t
        if not dormant and it is None and kind == 'nocturnus':
            return False
        if dormant:
            pose = self.dormant_pose(kind)
        elif it is not None and it < F['dur']:
            pose = self.fintro_pose(kind, it)
        else:
            pose = {}
        col2 = data['col2']
        k = r / 40
        if it is not None and it < F['dur'] + 0.3:
            lights.append((x, y, 520, (255, 245, 235)))
        if kind == 'nocturnus' and (dormant or it is not None):
            sun = pose.get('sun', 1.0)
            desc = pose.get('desc', 0.0)
            sy_sun = sy - 260
            rr = 14 + 50 * sun
            if desc > 0.02:
                pygame.draw.circle(s, (6, 2, 12), (sx, sy_sun), int(rr))
                pygame.draw.circle(s, (190, 80, 255), (sx, sy_sun), int(rr), 3)
                for i in range(12):
                    a = i / 12 * TAU + t * 0.5
                    pygame.draw.line(s, (170, 90, 255), (sx + math.cos(a) * rr * 1.1, sy_sun + math.sin(a) * rr * 1.1),
                                     (sx + math.cos(a) * rr * (1.5 + 0.2 * math.sin(t * 4 + i)), sy_sun + math.sin(a) * rr * (1.5 + 0.2 * math.sin(t * 4 + i))), 2)
                glows.append((x, y - 260, rr * 2.4, (120, 40, 200)))
                lights.append((x, y - 260, 600, (190, 120, 255)))
            if not dormant and it is not None and it >= 2.0:
                yy = sy - 260 * desc
                kk = 1.25 * (0.6 + 0.4 * pose.get('wings', 1.0)) * (1 + 0.15 * pose.get('roar', 0.0))
                gfx.draw_nightlord(s, sx, yy, face, data['col'], col2, t, k * kk, flash, False)
                glows.append((x, y - 260 * desc, r * 1.6, (140, 50, 220)))
                lights.append((x, y, 500, (200, 120, 255)))
            return True
        if kind == 'bestia_eclipse':
            if dormant or (it is not None and it < 1.5):
                f = 0.0 if dormant else it / 1.5
                gfx.shadow(s, sx + 4, sy + 6, 20 + 80 * f, 8 + 34 * f, int(40 + 120 * f))
                return True
            if it is not None and 3.5 < it < F['dur']:
                eat = _seg(it, 3.8, 5.0)
                gf.draw_black_sun(s, sx + 190, sy - 190, 46, t, eat)
                if eat < 0.95:
                    lights.append((x + 190, y - 190, 500, (255, 220, 150)))
        self.draw_final_figure(s, kind, sx, sy, face, t, k, stage=stage, pose=pose, fl=flash)
        if kind == 'madre_abismo':
            e_ = pose.get('eye', 1.0) * pose.get('rise', 1.0)
            if e_ > 0.1:
                lights.append((x, y, 520 if stage < 2 else 760, (120, 255, 210) if stage < 2 else (255, 120, 150)))
                glows.append((x + math.cos(face) * 10, y - 18, 40 * e_, col2 if stage < 2 else (255, 80, 120)))
            else:
                glows.append((x, y, 50, (30, 90, 80)))
        elif kind == 'rey_empalado':
            glows.append((x, y - 10, r * 1.2, (120, 10, 20)))
            lights.append((x, y, 380, (255, 90, 90)))
            if pose.get('scream', 0) > 0:
                glows.append((x, y - 20, 90 * pose['scream'], (255, 40, 40)))
        elif kind == 'bestia_eclipse':
            glows.append((x, y, r * 1.4, (200, 90, 20)))
            lights.append((x, y, 460, (255, 170, 80)))
            if self.rng.random() < 0.6:
                a = self.rng.random() * TAU
                self.parts.add(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.5, 0, -80, 0.6, 5, col2, 1)
        return True

    # ------------------------------------------------------------ ambiente
    def final_ambient(self):
        fk = self.fk
        if self.fintro and self.fintro['kind'] == 'bestia_eclipse':
            it = self.t - self.fintro['t0']
            if 0.2 < it < self.fintro['dur'] + 0.4:
                d = _seg(it, 0.2, 1.4) * 0.5 + _seg(it, 3.8, 5.0) * 0.5
                return (int(120 - 60 * d), int(90 - 66 * d), int(80 - 62 * d))
        if not fk:
            return None
        kind, stage = fk
        tab = {'rey_empalado': [(104, 58, 66), (96, 40, 48), (74, 22, 30)], 'madre_abismo': [(64, 86, 96), (44, 64, 74), (12, 16, 22)],
               'bestia_eclipse': [(120, 88, 66), (110, 60, 42), (62, 22, 16)]}
        if kind in tab:
            return tab[kind][stage]
        return None

    # ------------------------------------------------------------ mazmorras: un mundo aparte
    def cur_dungeon(self):
        if not self.gm.dungeons:
            return None
        return self.gm.in_dungeon(self.px, self.py)

    def draw_dungeon_void(self, s, ox, oy, dg, lights):
        """Oculta todo lo que hay fuera de la mazmorra: allí solo existe la oscuridad."""
        from client import W, H
        x0, y0, x1, y1 = dg['box']
        rx0, ry0 = (x0 - 1) * TILE - ox, (y0 - 1) * TILE - oy
        rx1, ry1 = (x1 + 2) * TILE - ox, (y1 + 2) * TILE - oy
        col = (6, 4, 10)
        if ry0 > 0:
            pygame.draw.rect(s, col, (0, 0, W, ry0))
        if ry1 < H:
            pygame.draw.rect(s, col, (0, ry1, W, H - ry1))
        if rx0 > 0:
            pygame.draw.rect(s, col, (0, max(0, ry0), rx0, min(H, ry1) - max(0, ry0)))
        if rx1 < W:
            pygame.draw.rect(s, col, (rx1, max(0, ry0), W - rx1, min(H, ry1) - max(0, ry0)))
        theme = BIOMES.get(dg.get('theme'), {})
        t = self.t
        for i in range(18):
            a = i * 2.39996
            fx_ = (math.sin(a * 3.1 + t * 0.05) * 0.5 + 0.5) * W
            fy_ = (math.cos(a * 1.7 + t * 0.04) * 0.5 + 0.5) * H
            if not (rx0 < fx_ < rx1 and ry0 < fy_ < ry1):
                pygame.draw.circle(s, (40, 26, 60), (fx_, fy_), 2)
        pygame.draw.rect(s, (60, 40, 90), (rx0, ry0, rx1 - rx0, ry1 - ry0), 2)

    def draw_dungeon_minimap(self, mm, dg, size, f, ox, oy):
        x0, y0, x1, y1 = dg['box']
        mm.fill((6, 4, 10))
        src = pygame.Rect(x0 * 3 - 3, y0 * 3 - 3, (x1 - x0) * 3 + 6, (y1 - y0) * 3 + 6)
        mm.blit(self.mm3, (src.x - ox, src.y - oy), src)
