# -*- coding: utf-8 -*-
"""Cliente: mazmorras únicas. Despertares de sus jefes, fondos animados de cada arena,
cambio de escenario en la fase 2, clima propio y proyectiles nuevos."""
import math
import random
import pygame
from data import *
import gfx
import gfx_dungeon as gd
from gfx import shade, mix, add_glow, puff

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


# momentos de cada despertar (segundo, efecto)
DINTRO_FX = {
    'rey_ceniza': [(0.2, 'rumble'), (1.4, 'rise'), (2.2, 'grab'), (3.0, 'ignite')],
    'dragon_trueno': [(0.6, 'bolt'), (1.6, 'rumble'), (2.6, 'bolt'), (3.4, 'rise')],
    'kagetsu': [(0.2, 'petals'), (1.5, 'eyes'), (2.4, 'rise'), (3.2, 'iai')],
    'reina_glacial': [(0.3, 'frost'), (1.2, 'crack'), (2.2, 'crack'), (3.4, 'shatter')],
    'conde_carmesi': [(0.2, 'bats'), (1.4, 'bats'), (2.6, 'form'), (3.4, 'cape')],
    'astrologo': [(0.2, 'stars'), (1.2, 'align'), (2.4, 'stars'), (3.4, 'eye')],
    'devoradora': [(0.2, 'suck'), (1.0, 'rumble'), (2.0, 'suck'), (3.0, 'maw')],
    'dragon_ancestral': [(1.0, 'fall'), (1.8, 'impact'), (2.6, 'wings'), (3.6, 'breath')],
}


def dpose(kind, it):
    """Pose del jefe en el segundo `it` de su despertar (it=0 → dormido)."""
    if kind == 'rey_ceniza':
        return dict(sit=1 - _seg(it, 1.4, 2.2), sword=_seg(it, 2.2, 3.0), blaze=_seg(it, 3.0, 3.6), roar=_bump(it, 4.7, 6.0))
    if kind == 'dragon_trueno':
        return dict(coil=1 - _seg(it, 1.6, 3.4), eyes=_seg(it, 0.6, 1.2))
    if kind == 'kagetsu':
        return dict(seiza=1 - _seg(it, 2.4, 3.0), drawn=1.0 if it >= 3.2 else 0.0)
    if kind == 'reina_glacial':
        return dict(frozen=1.0 if it < 3.4 else 0.0, crack=_seg(it, 1.2, 3.4), rise=_seg(it, 3.4, 4.4))
    if kind == 'conde_carmesi':
        return dict(form=_seg(it, 0.3, 2.6), cape=_seg(it, 2.6, 3.4), bow=_bump(it, 3.6, 4.6))
    if kind == 'astrologo':
        return dict(rings=_seg(it, 1.0, 2.8), eye=_seg(it, 3.4, 3.9))
    if kind == 'devoradora':
        return dict(grow=_seg(it, 0.2, 3.0), maw=_seg(it, 3.0, 4.2))
    if kind == 'dragon_ancestral':
        if it < 1.0:
            h = 99999
        elif it < 1.8:
            f = (it - 1.0) / 0.8
            h = 900 * (1 - f * f)
        else:
            h = 0
        return dict(height=h, wings=_seg(it, 2.6, 3.4), breath=_bump(it, 3.6, 4.8))
    return {}


# bordes de cada arena: (color, brillo o None)
RIM = {'lava': ((34, 24, 24), (255, 100, 30)), 'nubes': ((112, 106, 100), None), 'luna': ((70, 60, 48), None),
       'hielo': ((225, 238, 250), (150, 220, 255)), 'catedral': ((64, 56, 62), None), 'espacio': ((80, 74, 130), (150, 170, 255)),
       'agujero': ((24, 12, 34), (170, 80, 255)), 'atardecer': ((130, 98, 74), None)}
GRAD = {'lava': (((40, 10, 8), (96, 26, 10)), ((12, 4, 10), (64, 12, 34))),
        'nubes': (((70, 82, 112), (130, 140, 170)), ((18, 20, 36), (48, 48, 74))),
        'luna': (((6, 10, 28), (18, 30, 62)), ((26, 4, 12), (60, 12, 24))),
        'hielo': (((140, 172, 205), (198, 218, 238)), ((50, 66, 96), (100, 120, 150))),
        'catedral': (((14, 10, 14), (30, 22, 28)), ((22, 4, 8), (44, 10, 16))),
        'espacio': (((2, 2, 8), (12, 8, 28)), ((8, 2, 14), (30, 6, 30))),
        'agujero': (((2, 0, 4), (10, 4, 18)), ((10, 0, 4), (30, 4, 12))),
        'atardecer': (((255, 150, 96), (130, 62, 96)), ((90, 30, 20), (36, 10, 10)))}


class DungeonFX:
    def dungeon_init(self):
        self.dg_p2t = {}       # id de mazmorra -> momento en que empezó la fase 2
        self.dg_clear = {}     # id -> momento en que se liberó
        self.dg_bg = pygame.Surface((W_, H_))
        self.dg_bg.set_colorkey((255, 0, 255))
        self.dg_ov = pygame.Surface((W_, H_), pygame.SRCALPHA)
        self.dg_grad = {}
        self.dg_geo = {}
        self.dg_flash = 0.0
        self.dg_bolt = None

    # ------------------------------------------------------------ estado
    def dg_state(self, dg):
        """(fase2 0..1, liberada) de la mazmorra."""
        did = dg['id']
        st = self.me.get('dgs')
        stage = st[1] if st and st[0] == did else 0
        if did in self.dg_clear or stage == 3:
            c0 = self.dg_clear.get(did, self.t - 9)
            return max(0.0, 1 - (self.t - c0) / 3.0) * (1 if did in self.dg_p2t else 0), True
        if stage >= 2:
            t0 = self.dg_p2t.setdefault(did, self.t - 9)
            return _ease((self.t - t0) / 2.5), False
        return 0.0, False

    # ------------------------------------------------------------ eventos
    def on_dungeon_ev(self, ev):
        k = ev[0]
        P = self.parts
        if k == 'dphase':
            x, y, arena, did = ev[1:5]
            self.dg_p2t[did] = self.t
            A = DUNGEON_ARENAS.get(arena, {})
            self.banner(A.get('name', ''), A.get('p2', ''), 3.0)
            self.sflash = [0.6, 0.6, (255, 255, 255)]
            self.shake = max(self.shake, 16)
            self.sfx.play('boom', 1.0)
            self.sfx.play('magic', 0.8)
        elif k == 'dclear':
            did, arena = ev[1], ev[2]
            self.dg_clear[did] = self.t
            A = DUNGEON_ARENAS.get(arena, {})
            self.banner('DOMINIO LIBERADO', A.get('name', ''), 4.0)
            self.sfx.play('lvl', 0.9)
            self.sfx.play('bell', 0.7)
        elif k == 'iai':
            x, y, a = ev[1:4]
            P.burst(x, y, 10, (220, 235, 255), 120, 0.4, 3, 1)
            self.sfx.play('swing', 0.5)
        elif k == 'islash':
            x, y, a, L = ev[1:5]
            self.fx.append(['lblast', x - math.cos(a) * L, y - math.sin(a) * L, a, L, 6, 0.0, 0.3, (230, 240, 255)])
            for i in range(14):
                d_ = self.rng.uniform(0, L)
                P.add(x - math.cos(a) * d_, y - math.sin(a) * d_, self.rng.uniform(-40, 40), self.rng.uniform(-40, 40), 0.6, 3, (255, 190, 210), 0)
            self.sfx.play('hit', 0.8)
        elif k == 'bats':
            x, y = ev[1], ev[2]
            for i in range(30):
                a = self.rng.random() * TAU
                sp = self.rng.uniform(80, 300)
                P.add(x, y, math.cos(a) * sp, math.sin(a) * sp, 0.7, 4, (40, 10, 20), 0)
            P.burst(x, y, 12, (230, 30, 60), 200, 0.5, 4, 1)
            self.sfx.play('magic', 0.6)
        elif k == 'gust':
            x, y = ev[1], ev[2]
            for i in range(3):
                self.fx.append(['ring', x, y, 300 + i * 180, -i * 0.1, 0.7, (240, 210, 170)])
            P.burst(x, y, 40, (200, 180, 150), 600, 0.8, 7, 3)
            self.shake = max(self.shake, 10)
            self.sfx.play('roll', 1.0)
        else:
            return False
        return True

    # ------------------------------------------------------------ actualización
    def dungeon_update(self, dt):
        F = self.fintro
        if F and F['kind'] in DBOSSES:
            it = self.t - F['t0']
            for (tm, name) in DINTRO_FX.get(F['kind'], []):
                key = (tm, name)
                if it >= tm and key not in F['done']:
                    F['done'].add(key)
                    self.dintro_fx(F, name)
        self.dg_flash = max(0.0, self.dg_flash - dt * 2.5)
        dg = self.cur_dungeon()
        if not dg or 'arena' not in dg:
            return
        sky = DUNGEON_ARENAS[dg['arena']]['sky']
        p2, clear = self.dg_state(dg)
        P, rng = self.parts, self.rng
        cx, cy = self.camx, self.camy
        rx, ry = W_ / 2 + 60, H_ / 2 + 60

        def around():
            return cx + rng.uniform(-rx, rx), cy + rng.uniform(-ry, ry)
        n = 1 if clear else 1 + int(2 * p2)
        for _ in range(n):
            x, y = around()
            if sky == 'hielo':
                P.add(x, y - 200, rng.uniform(-30, 30) + 160 * p2, rng.uniform(40, 90) + 60 * p2, 3.0, rng.uniform(1.5, 3), (240, 248, 255), 0)
            elif sky == 'luna':
                if rng.random() < 0.6:
                    c = (255, 180, 200) if p2 < 0.5 else (200, 30, 50)
                    P.add(x, y - 200, rng.uniform(10, 50), rng.uniform(30, 60), 4.0, rng.uniform(2, 3.5), c, 0)
            elif sky in ('lava', 'atardecer'):
                if sky == 'lava' or p2 > 0.3:
                    P.add(x, y + 100, rng.uniform(-15, 15), -rng.uniform(40, 90), 2.0, rng.uniform(2, 4), (255, 140, 50), 1)
            elif sky == 'nubes':
                if p2 > 0.3:
                    P.add(x, y - 300, -80, 900, 0.5, 2, (170, 190, 230), 2)
            elif sky == 'espacio':
                if rng.random() < 0.3:
                    P.add(x, y, 0, 0, 1.5, 2, (200, 210, 255), 1)
            elif sky == 'agujero':
                a = rng.random() * TAU
                d = rng.uniform(500, 800)
                ox_, oy_ = dg['cx'] + math.cos(a) * d, dg['cy'] + math.sin(a) * d
                v = 200 + 300 * p2
                P.add(ox_, oy_, -math.cos(a + 0.5) * v, -math.sin(a + 0.5) * v, 1.6, 3, (170, 90, 255) if p2 < 0.5 else (255, 120, 90), 1, 0, 0.3)
            elif sky == 'catedral':
                if rng.random() < 0.4:
                    P.add(x, y, 0, -15, 2.5, 2, (255, 220, 160) if p2 < 0.5 else (255, 60, 70), 1)
        # rayos de la tormenta
        if sky == 'nubes' and not clear and rng.random() < (0.004 + 0.02 * p2):
            self.dg_flash = 1.0
            self.dg_bolt = (rng.uniform(0.1, 0.9) * W_, rng.random() * 1000)
            self.sfx.play('bolt', 0.3)

    def dintro_fx(self, F, name):
        x, y = F['x'], F['y']
        P = self.parts
        kind = F['kind']
        col2 = BOSSES[kind]['col2']
        if name == 'rumble':
            self.shake = max(self.shake, 6)
            self.sfx.play('roll', 0.7)
        elif name in ('rise', 'cape', 'wings'):
            self.shake = max(self.shake, 8)
            P.burst(x, y, 30, shade(col2, 0.7), 260, 0.9, 6, 1)
            self.sfx.play('swing', 0.8)
        elif name == 'grab':
            self.sfx.play('swing', 1.0)
            P.burst(x, y + 20, 25, (120, 100, 90), 200, 0.7, 7, 3)
        elif name == 'ignite':
            self.fx.append(['flash', x, y, 300, 0.0, 0.4, (255, 140, 40)])
            for i in range(60):
                a = self.rng.random() * TAU
                P.add(x, y, math.cos(a) * 200, math.sin(a) * 200 - 150, 1.0, 6, (255, 130, 40), 1, -100)
            self.sfx.play('boom', 0.8)
        elif name == 'bolt':
            for j in range(3):
                a = -math.pi / 2 + self.rng.uniform(-0.3, 0.3)
                self.fx.append(['lblast', x, y, a, 700, 8, 0.0, 0.3, (255, 250, 180)])
            self.sflash = [0.25, 0.25, (110, 110, 80)]
            self.shake = max(self.shake, 12)
            self.sfx.play('bolt', 1.0)
        elif name == 'petals':
            for i in range(50):
                a = self.rng.random() * TAU
                P.add(x + math.cos(a) * 200, y + math.sin(a) * 200, -math.sin(a) * 160, math.cos(a) * 160, 2.5, 3, (255, 180, 205), 0, 0, 0.5)
        elif name == 'eyes':
            self.fx.append(['flash', x, y - 10, 60, 0.0, 0.3, (170, 200, 255)])
        elif name == 'iai':
            self.fx.append(['lblast', x - 700, y, 0.0, 1400, 6, 0.0, 0.35, (255, 255, 255)])
            self.sflash = [0.3, 0.3, (220, 235, 255)]
            self.shake = max(self.shake, 10)
            self.sfx.play('hit', 1.0)
            self.sfx.play('swing', 1.0)
        elif name == 'frost':
            P.burst(x, y, 40, (220, 240, 255), 200, 1.5, 6, 3)
        elif name == 'crack':
            self.shake = max(self.shake, 10)
            self.add_crack(x, y, 90)
            self.sfx.play('hit', 0.6)
        elif name == 'shatter':
            for i in range(70):
                a = self.rng.random() * TAU
                sp = self.rng.uniform(150, 520)
                P.add(x, y, math.cos(a) * sp, math.sin(a) * sp - 120, 1.0, self.rng.uniform(3, 7), (200, 240, 255), 0, 500, 1)
            self.fx.append(['flash', x, y, 260, 0.0, 0.4, (200, 240, 255)])
            self.sfx.play('boom', 0.9)
        elif name == 'bats':
            self.on_dungeon_ev(['bats', x, y])
        elif name == 'form':
            self.fx.append(['ring', x, y, 220, 0.0, 0.5, (230, 30, 60)])
            self.sfx.play('magic', 0.8)
        elif name in ('stars', 'align'):
            for i in range(40):
                a = self.rng.random() * TAU
                d = self.rng.uniform(60, 300)
                P.add(x + math.cos(a) * d, y + math.sin(a) * d, 0, 0, 1.4, 4, (180, 200, 255), 1)
            self.sfx.play('magic', 0.6)
        elif name == 'eye':
            self.fx.append(['flash', x, y - 10, 160, 0.0, 0.4, (160, 190, 255)])
            self.sfx.play('bell', 0.8)
        elif name == 'suck':
            for i in range(60):
                a = self.rng.random() * TAU
                d = self.rng.uniform(300, 700)
                P.add(x + math.cos(a) * d, y + math.sin(a) * d, -math.cos(a) * d / 1.3, -math.sin(a) * d / 1.3, 1.3, 4, (170, 80, 255), 1)
            self.sfx.play('magic', 0.7)
        elif name == 'maw':
            self.fx.append(['ring', x, y, 300, 0.0, 0.5, (170, 80, 255)])
            self.sfx.play('roar', 0.6)
        elif name == 'fall':
            self.sfx.play('roll', 1.0)
        elif name == 'impact':
            self.shake = max(self.shake, 26)
            self.add_crack(x, y, 260)
            self.fx.append(['ring', x, y, 460, 0.0, 0.6, (255, 170, 80)])
            P.burst(x, y, 60, (140, 110, 80), 420, 0.9, 12, 3)
            self.sfx.play('boom', 1.0)
        elif name == 'breath':
            for i in range(50):
                P.add(x + self.rng.uniform(-20, 20), y - 40, self.rng.uniform(-80, 80), -self.rng.uniform(300, 600), 1.0, 7, (255, 140, 40), 1)
            self.sfx.play('roar', 0.9)

    # ------------------------------------------------------------ jefes
    def draw_dboss_ent(self, s, v, kind, data, sx, sy, x, y, face, r, fl, flash, lights, glows):
        if kind not in DBOSSES:
            return False
        dormant = bool(fl & 32768)
        F = self.fintro if (self.fintro and self.fintro['id'] == v.d[0]) else None
        it = (self.t - F['t0']) if F else None
        stage = 1 if fl & 1024 else 0
        if dormant:
            pose = dpose(kind, 0.0)
        elif it is not None and it < F['dur']:
            pose = dpose(kind, it)
        else:
            pose = {}
        col, col2 = data['col'], data['col2']
        if stage:
            col2 = mix(col2, (255, 255, 255), 0.15)
        k = r / gd.KSCALE.get(kind, 30)
        t = self.t
        if it is not None and it < F['dur'] + 0.3:
            lights.append((x, y, 480, (255, 245, 235)))
        if kind == 'dragon_ancestral' and pose.get('height', 0) > 1:
            h = pose['height']
            f = 0.0 if h > 2000 else 1 - h / 900
            gfx.shadow(s, sx + 6, sy + 8, 30 + 90 * f, 12 + 40 * f, int(40 + 130 * f))
            if h < 2000:
                gd.draw_dragon_ancestral(s, sx, sy - h, face, col, col2, t, k, flash, 0, dict(wings=1.0))
            return True
        gd.DRAW[kind](s, sx, sy, face, col, col2, t, k, flash, stage, pose)
        lc = {'rey_ceniza': (255, 120, 40), 'dragon_trueno': (250, 240, 140), 'kagetsu': (170, 200, 255), 'reina_glacial': (150, 220, 255),
              'conde_carmesi': (255, 50, 70), 'astrologo': (150, 170, 255), 'devoradora': (170, 80, 255), 'dragon_ancestral': (255, 160, 60)}[kind]
        if not dormant:
            lights.append((x, y, 300 + 80 * stage, lc))
            glows.append((x, y, r * (1.0 + 0.4 * stage), shade(lc, 0.35)))
        else:
            glows.append((x, y, r * 0.8, shade(lc, 0.2)))
        rng = self.rng
        if kind == 'rey_ceniza' and rng.random() < 0.5:
            self.parts.add(x + rng.uniform(-r, r) * 0.6, y - r * 0.3, 0, -70, 0.8, 4, (255, 120, 40) if not stage else (140, 60, 200), 1)
        elif kind == 'reina_glacial' and rng.random() < 0.4:
            self.parts.add(x + rng.uniform(-r, r), y + rng.uniform(-r, r) * 0.5, 0, 25, 1.0, 2, (220, 245, 255), 0)
        elif kind == 'devoradora' and rng.random() < 0.6:
            a = rng.random() * TAU
            self.parts.add(x + math.cos(a) * r * 2, y + math.sin(a) * r * 2, -math.cos(a) * r * 2.5, -math.sin(a) * r * 2.5, 0.7, 3, col2, 1)
        elif kind == 'dragon_trueno' and rng.random() < 0.15 * (1 + stage):
            glows.append((x + rng.uniform(-r, r), y + rng.uniform(-r, r), 30, (250, 250, 160)))
        return True

    # ------------------------------------------------------------ proyectiles nuevos
    def draw_dg_proj(self, s, pid, kind, x, y, sx, sy, a, vx, vy, glows, lights):
        t = self.t
        ca, sa = math.cos(a), math.sin(a)
        if kind in ('onda_f', 'luna_e'):
            big = 30 if kind == 'onda_f' else 26
            col = (255, 120, 30) if kind == 'onda_f' else (170, 200, 255)
            pts = [(sx + math.cos(a + o) * big * 0.6 - ca * 8, sy + math.sin(a + o) * big * 0.6 - sa * 8) for o in [(-1.3 + i * 0.26) for i in range(11)]]
            pts2 = [(sx + math.cos(a + o) * big * 1.1, sy + math.sin(a + o) * big * 1.1) for o in [(1.3 - i * 0.26) for i in range(11)]]
            pygame.draw.polygon(s, col, pts + pts2)
            pygame.draw.lines(s, mix(col, (255, 255, 255), 0.6), False, pts2, 2)
            glows.append((x, y, big * 1.6, shade(col, 0.6)))
            lights.append((x, y, 140, col))
            return True
        if kind == 'rayo_e':
            pygame.draw.circle(s, (255, 250, 190), (sx, sy), 7)
            for j in range(3):
                aa = t * 20 + j * 2.1
                p1 = (sx + math.cos(aa) * 9, sy + math.sin(aa) * 9)
                p2 = (p1[0] + math.cos(aa + 1.2) * 7, p1[1] + math.sin(aa + 1.2) * 7)
                pygame.draw.lines(s, (250, 240, 110), False, [(sx, sy), p1, p2], 1)
            glows.append((x, y, 30, (200, 190, 80)))
            lights.append((x, y, 120, (250, 240, 140)))
            return True
        if kind == 'petalo':
            ang = t * 4 + pid
            pygame.draw.polygon(s, (255, 170, 200), gfx.epoly(sx, sy, 7, 3.5, ang, 8))
            pygame.draw.polygon(s, (255, 230, 240), gfx.epoly(sx, sy, 3, 1.5, ang, 6))
            return True
        if kind == 'lanza_hielo':
            tip = (sx + ca * 16, sy + sa * 16)
            back = (sx - ca * 16, sy - sa * 16)
            pygame.draw.polygon(s, (170, 230, 255), [tip, (sx - sa * 5, sy + ca * 5), back, (sx + sa * 5, sy - ca * 5)])
            pygame.draw.line(s, (255, 255, 255), back, tip, 1)
            glows.append((x, y, 20, (90, 150, 200)))
            return True
        if kind == 'murcielago':
            flap = math.sin(t * 25 + pid) * 5
            for sd in (-1, 1):
                pygame.draw.polygon(s, (40, 12, 22), [(sx, sy), (sx - sa * sd * 11 - ca * 4, sy + ca * sd * 11 - sa * 4 + flap),
                                                      (sx - sa * sd * 6 - ca * 7, sy + ca * sd * 6 - sa * 7)])
            pygame.draw.circle(s, (60, 20, 30), (sx, sy), 4)
            pygame.draw.circle(s, (255, 40, 60), (sx + ca * 3, sy + sa * 3), 1)
            glows.append((x, y, 14, (120, 10, 30)))
            return True
        if kind == 'estrella_e':
            r = 8 + math.sin(t * 10 + pid) * 2
            pts = [(sx + math.cos(j / 8 * TAU + t * 3) * (r if j % 2 == 0 else r * 0.35), sy + math.sin(j / 8 * TAU + t * 3) * (r if j % 2 == 0 else r * 0.35))
                   for j in range(8)]
            pygame.draw.polygon(s, (230, 235, 255), pts)
            glows.append((x, y, 26, (110, 120, 220)))
            lights.append((x, y, 100, (160, 170, 255)))
            return True
        return False

    # ------------------------------------------------------------ escenario
    def dg_ambient(self, dg):
        A = DUNGEON_ARENAS.get(dg.get('arena'))
        if not A:
            return None
        p2, clear = self.dg_state(dg)
        a0, a1 = A['amb']
        if clear:
            a0 = tuple(min(255, int(c * 1.15)) for c in a0)
        f = 0.25 if self.dg_flash > 0 else 0
        return tuple(min(255, int(a0[i] + (a1[i] - a0[i]) * p2 + 255 * f * self.dg_flash)) for i in range(3))

    def _grad(self, key, top, bot):
        g = self.dg_grad.get(key)
        if g is None:
            g = pygame.Surface((W_, H_))
            for yy in range(0, H_, 4):
                pygame.draw.rect(g, mix(top, bot, yy / H_), (0, yy, W_, 4))
            self.dg_grad[key] = g
        return g

    def _geo(self, dg):
        g = self.dg_geo.get(dg['id'])
        if g is None:
            r = random.Random(dg['id'] * 977 + 13)
            R = dg['r']
            g = {
                'pts': [(r.random() * TAU, r.uniform(1.15, 2.8), r.uniform(0.5, 1.0), r.random()) for _ in range(60)],
                'cracks': [],
                'stars': [(r.uniform(-1, 1), r.uniform(-1, 1), r.random(), r.uniform(0.5, 2)) for _ in range(160)],
            }
            for i in range(18):
                a = r.random() * TAU
                d = r.uniform(0.1, 0.9) * R
                pts = [(math.cos(a) * d, math.sin(a) * d)]
                for q in range(5):
                    a += r.uniform(-0.7, 0.7)
                    d2 = r.uniform(20, 70)
                    pts.append((pts[-1][0] + math.cos(a) * d2, pts[-1][1] + math.sin(a) * d2))
                g['cracks'].append(pts)
            self.dg_geo[dg['id']] = g
        return g

    def draw_dg_world(self, s, ox, oy, dg, lights, glows):
        """Fondo animado fuera de la arena + borde + detalles del suelo."""
        A = DUNGEON_ARENAS.get(dg.get('arena'))
        if not A:
            return False
        sky = A['sky']
        p2, clear = self.dg_state(dg)
        t = self.t
        cxs, cys = dg['cx'] - ox, dg['cy'] - oy
        R = dg['r']
        Rh = R + int(1.7 * TILE)
        bg = self.dg_bg
        g0, g1 = GRAD[sky]
        bg.blit(self._grad((sky, 0), *g0), (0, 0))
        if p2 > 0.01:
            gs = self._grad((sky, 1), *g1)
            gs.set_alpha(int(255 * p2))
            bg.blit(gs, (0, 0))
            gs.set_alpha(None)
        ov = self.dg_ov
        ov.fill((0, 0, 0, 0))
        geo = self._geo(dg)

        def par(dx, dy, f):
            return W_ / 2 + (cxs - W_ / 2) * f + dx * f, H_ / 2 + (cys - H_ / 2) * f + dy * f
        getattr(self, '_bg_' + sky)(bg, ov, par, geo, cxs, cys, R, t, p2, lights, dg)
        bg.blit(ov, (0, 0))
        pygame.draw.circle(bg, (255, 0, 255), (cxs, cys), Rh)
        s.blit(bg, (0, 0))
        rim, rglow = RIM[sky]
        pygame.draw.circle(s, shade(rim, 0.6), (cxs, cys), Rh + 4, 10)
        pygame.draw.circle(s, rim, (cxs, cys), Rh - 2, 16)
        pygame.draw.circle(s, shade(rim, 1.3), (cxs, cys), Rh - 16, 2)
        if rglow:
            gc = rglow if p2 < 0.5 or sky != 'lava' else (170, 60, 255)
            pygame.draw.circle(s, gc, (cxs, cys), Rh + 8, 2)
            for i in range(8):
                a = i / 8 * TAU + t * 0.05
                lights.append((dg['cx'] + math.cos(a) * Rh, dg['cy'] + math.sin(a) * Rh, 260, gc))
        self._dg_floor(s, dg, sky, cxs, cys, R, t, p2, clear, lights, glows, geo)
        return True

    # ---- fondos
    def _bg_lava(self, bg, ov, par, geo, cxs, cys, R, t, p2, lights, dg):
        for i in range(16):
            yy = (i * 61 + t * 14) % (H_ + 80) - 40
            pts = [(xx, yy + math.sin(xx * 0.012 + t * 1.3 + i) * 10) for xx in range(-20, W_ + 40, 40)]
            c = mix((255, 120, 30), (120, 30, 160), p2)
            pygame.draw.lines(bg, shade(c, 0.5 + 0.3 * math.sin(t + i)), False, pts, 3)
        for i in range(10):
            ph = (t * 0.7 + i * 0.37) % 1.0
            x_, y_ = par(math.cos(i * 2.3) * R * (1.3 + i % 4 * 0.3), math.sin(i * 2.3) * R * (1.3 + i % 4 * 0.3), 0.9)
            pygame.draw.circle(bg, mix((255, 200, 80), (200, 80, 255), p2), (x_, y_), 3 + ph * 14, 2)
        for (a, d, h, ph) in geo['pts'][:12]:
            x_, y_ = par(math.cos(a) * R * d, math.sin(a) * R * d, 0.85)
            w = 26 + h * 30
            pygame.draw.polygon(bg, (24, 16, 18), [(x_ - w, y_ + 30), (x_ - w * 0.5, y_ - 60 * h), (x_ + w * 0.4, y_ - 70 * h), (x_ + w, y_ + 30)])
            pygame.draw.line(bg, mix((255, 110, 30), (160, 60, 255), p2), (x_ - w * 0.5, y_ - 60 * h), (x_ + w * 0.4, y_ - 70 * h), 2)
        sx_, sy_ = par(R * 0.4, -R * 2.0, 0.3)
        if p2 < 0.98:
            add_glow(bg, sx_, sy_, 170, shade((255, 140, 40), 1 - p2))
        pygame.draw.circle(bg, mix((255, 190, 90), (8, 2, 10), p2), (sx_, sy_), 70)
        if p2 > 0.02:
            for i in range(18):
                a = i / 18 * TAU + t * 0.3
                L = 90 + 20 * math.sin(t * 3 + i)
                pygame.draw.line(bg, mix((60, 20, 80), (200, 90, 255), p2), (sx_ + math.cos(a) * 74, sy_ + math.sin(a) * 74),
                                 (sx_ + math.cos(a) * L, sy_ + math.sin(a) * L), 3)
            pygame.draw.circle(bg, (200, 90, 255), (sx_, sy_), 72, 2)

    def _bg_nubes(self, bg, ov, par, geo, cxs, cys, R, t, p2, lights, dg):
        for layer, (f, col, n) in enumerate(((0.3, (150, 160, 190), 14), (0.55, (190, 196, 215), 14), (0.8, (225, 228, 238), 16))):
            c = mix(col, shade(col, 0.35), p2)
            for i in range(n):
                a, d, h, ph = geo['pts'][(i + layer * 17) % 60]
                dx = ((math.cos(a) * R * d * 1.6 + t * (12 + layer * 10)) % (R * 6)) - R * 3
                x_, y_ = par(dx, math.sin(a) * R * d * 1.4, f)
                rr = 50 + 50 * h + layer * 14
                puff(ov, x_, y_, rr, c, 170)
                puff(ov, x_ + rr * 0.6, y_ + 8, rr * 0.7, c, 170)
        if self.dg_flash > 0 and self.dg_bolt:
            bx, seed = self.dg_bolt
            rr = random.Random(int(seed))
            pts = [(bx, 0)]
            for q in range(8):
                pts.append((pts[-1][0] + rr.uniform(-40, 40), pts[-1][1] + H_ / 9))
            pygame.draw.lines(bg, (255, 255, 230), False, pts, 3)
            puff(ov, bx, H_ * 0.4, 260, (255, 255, 230), int(110 * self.dg_flash))

    def _bg_luna(self, bg, ov, par, geo, cxs, cys, R, t, p2, lights, dg):
        mx, my = par(R * 1.0, -R * 1.3, 0.35)
        mc = mix((230, 236, 255), (220, 40, 50), p2)
        add_glow(bg, mx, my, 200, shade(mc, 0.5))
        pygame.draw.circle(bg, mc, (mx, my), 80)
        for j in range(6):
            yy = my + 90 + j * 18
            w = 70 - j * 8 + math.sin(t * 2 + j) * 8
            pygame.draw.line(bg, shade(mc, 0.6 - j * 0.07), (mx - w, yy), (mx + w, yy), 2)
        for i in range(6):
            ph = (t * 0.25 + i / 6) % 1
            x_, y_ = par(math.cos(i * 1.9) * R * 1.6, math.sin(i * 1.9) * R * 1.5, 0.95)
            pygame.draw.ellipse(bg, shade((150, 170, 220), 0.6 * (1 - ph)), (x_ - 80 * ph, y_ - 30 * ph, 160 * ph, 60 * ph), 1)
        for (a, d, h, ph) in geo['pts'][:14]:
            x_, y_ = par(math.cos(a) * R * d, math.sin(a) * R * d, 0.98)
            pygame.draw.ellipse(bg, (30, 70, 44), (x_ - 16 - h * 10, y_ - 8 - h * 5, 32 + h * 20, 16 + h * 10))
            pygame.draw.polygon(bg, shade((30, 70, 44), 0.6), [(x_, y_), (x_ + 18, y_ - 3), (x_ + 18, y_ + 3)])
            if h > 0.85:
                pygame.draw.circle(bg, (255, 200, 220), (x_ - 4, y_ - 2), 4)
        for i in range(9):
            a, d, h, ph = geo['pts'][20 + i]
            dx = math.cos(a + t * 0.02) * R * (1.2 + d * 0.5)
            dy = math.sin(a + t * 0.02) * R * (1.2 + d * 0.5)
            x_, y_ = par(dx, dy, 0.97)
            y_ += math.sin(t * 1.5 + i) * 4
            lc = (255, 170, 80) if p2 < 0.5 else (255, 60, 60)
            pygame.draw.rect(bg, lc, (x_ - 5, y_ - 7, 10, 14), border_radius=3)
            add_glow(bg, x_, y_, 30, shade(lc, 0.6))

    def _bg_hielo(self, bg, ov, par, geo, cxs, cys, R, t, p2, lights, dg):
        if p2 < 0.9:
            for j in range(3):
                pts = [(xx, 60 + j * 34 + math.sin(xx * 0.006 + t * 0.6 + j) * 30) for xx in range(-20, W_ + 60, 60)]
                pygame.draw.lines(ov, (*mix((120, 255, 200), (140, 160, 255), j / 2), int(70 * (1 - p2))), False, pts, 14)
        cc = mix((235, 245, 255), (120, 230, 255), p2)
        for (a, d, h, ph) in geo['pts']:
            x0, y0 = par(math.cos(a) * R * d, math.sin(a) * R * d, 1.0)
            pts = [(x0, y0)]
            aa = a
            for q in range(4):
                aa += (ph - 0.5) * 1.5
                pts.append((pts[-1][0] + math.cos(aa) * 40 * h, pts[-1][1] + math.sin(aa) * 40 * h))
            pygame.draw.lines(bg, cc, False, pts, 1 + int(p2 * 2))
        for (a, d, h, ph) in geo['pts'][:16]:
            x_, y_ = par(math.cos(a) * R * d * 1.05, math.sin(a) * R * d * 1.05, 0.92)
            hh = 30 + 50 * h
            pygame.draw.polygon(bg, (200, 228, 250), [(x_ - 12, y_), (x_, y_ - hh), (x_ + 12, y_)])
            pygame.draw.line(bg, (255, 255, 255), (x_, y_ - hh), (x_ - 5, y_ - 4), 1)

    def _bg_catedral(self, bg, ov, par, geo, cxs, cys, R, t, p2, lights, dg):
        step = 64
        x0 = (cxs % step) - step
        y0 = (cys % step) - step
        lc = shade((60, 46, 54), 0.7)
        for xx in range(int(x0), W_ + step, step):
            pygame.draw.line(bg, lc, (xx, 0), (xx, H_), 1)
        for yy in range(int(y0), H_ + step, step):
            pygame.draw.line(bg, lc, (0, yy), (W_, yy), 1)
        for i in range(10):
            a = i / 10 * TAU + 0.31
            x_, y_ = par(math.cos(a) * R * 1.38, math.sin(a) * R * 1.38, 1.0)
            pygame.draw.circle(bg, (40, 32, 38), (x_ + 6, y_ + 8), 34)
            pygame.draw.circle(bg, (78, 66, 74), (x_, y_), 32)
            pygame.draw.circle(bg, (110, 96, 104), (x_ - 8, y_ - 8), 14)
        cols = [(200, 60, 80), (70, 100, 220), (230, 190, 80), (120, 60, 180)]
        for i in range(5):
            x_ = W_ * (0.1 + i * 0.2) + (cxs - W_ / 2) * 0.2
            c = mix(cols[i % 4], (230, 20, 40), p2)
            pygame.draw.polygon(ov, (*c, 34), [(x_ - 30, 0), (x_ + 30, 0), (x_ + 160, H_), (x_ + 40, H_)])
        rx, ry = par(0, -R * 1.7, 0.3)
        rc = mix((200, 180, 230), (230, 30, 50), p2)
        pygame.draw.circle(bg, shade(rc, 0.5), (rx, ry), 90)
        for i in range(12):
            a = i / 12 * TAU
            pygame.draw.line(bg, (30, 20, 26), (rx, ry), (rx + math.cos(a) * 90, ry + math.sin(a) * 90), 4)
        pygame.draw.circle(bg, (30, 20, 26), (rx, ry), 90, 6)
        pygame.draw.circle(bg, rc, (rx, ry), 22)
        for i in range(14):
            a = i / 14 * TAU
            x_, y_ = par(math.cos(a) * R * 1.18, math.sin(a) * R * 1.18, 1.0)
            fl_ = 4 + math.sin(t * 9 + i) * 1.5
            pygame.draw.rect(bg, (220, 210, 190), (x_ - 2, y_ - 2, 4, 10))
            pygame.draw.circle(bg, (255, 200, 110), (x_, y_ - 4), fl_)
            if i % 3 == 0:
                lights.append((dg['cx'] + math.cos(a) * R * 1.18, dg['cy'] + math.sin(a) * R * 1.18, 160, (255, 190, 120)))
        if p2 > 0.05:
            for i in range(10):
                x_ = (i * 137 + (cxs * 0.6)) % W_
                L = (t * 40 + i * 50) % H_
                pygame.draw.line(bg, (120, 0, 16), (x_, 0), (x_, L * p2), 3)

    def _bg_espacio(self, bg, ov, par, geo, cxs, cys, R, t, p2, lights, dg):
        for (u, v, ph, sz) in geo['stars']:
            f = 0.2 + 0.6 * ph
            x_ = (u * W_ + (cxs - W_ / 2) * f) % W_
            y_ = (v * H_ + (cys - H_ / 2) * f) % H_
            tw = 0.5 + 0.5 * math.sin(t * 2 + ph * 20)
            c = int(130 + 120 * tw)
            pygame.draw.circle(bg, (c, c, min(255, c + 30)), (x_, y_), sz)
        for i in range(4):
            a, d, h, ph = geo['pts'][i]
            x_, y_ = par(math.cos(a) * R * 1.5, math.sin(a) * R * 1.2, 0.4)
            puff(ov, x_, y_, 180 + 80 * h, mix([(90, 40, 160), (40, 80, 170), (150, 40, 120), (40, 120, 140)][i], (180, 30, 60), p2), 60)
        planets = [(1.45, 0.08, (200, 140, 90), 26, True), (1.9, -0.05, (110, 160, 230), 18, False), (2.4, 0.04, (190, 90, 160), 34, True),
                   (2.9, -0.03, (220, 210, 170), 14, False)]
        for i, (d, sp, c, rr, ring) in enumerate(planets):
            a = t * sp + i * 1.7
            x_, y_ = par(math.cos(a) * R * d, math.sin(a) * R * d * 0.8, 0.9)
            pygame.draw.circle(bg, shade(c, 0.5), (x_ + 4, y_ + 4), rr)
            pygame.draw.circle(bg, c, (x_, y_), rr)
            pygame.draw.circle(bg, shade(c, 1.3), (x_ - rr * 0.35, y_ - rr * 0.35), rr * 0.4)
            if ring:
                pygame.draw.ellipse(bg, shade(c, 1.2), (x_ - rr * 1.8, y_ - rr * 0.45, rr * 3.6, rr * 0.9), 2)
        if p2 > 0.05:
            for i in range(6):
                ph = (t * 0.7 + i * 0.29) % 1
                x_ = (i * 211 + 400) % W_ - ph * 300
                y_ = ph * H_ * 0.8
                pygame.draw.line(bg, (255, 240, 200), (x_, y_), (x_ + 60, y_ - 50), 2)

    def _bg_agujero(self, bg, ov, par, geo, cxs, cys, R, t, p2, lights, dg):
        sp = 0.25 + 0.5 * p2
        for arm in range(4):
            pts = []
            for j in range(40):
                f = j / 39
                rr = R * (1.08 + 2.4 * f)
                a = arm / 4 * TAU + t * sp + f * 4.0
                pts.append(par(math.cos(a) * rr, math.sin(a) * rr * 0.85, 1.0))
            c = mix((150, 70, 255), (255, 110, 80), p2)
            pygame.draw.lines(bg, shade(c, 0.6), False, pts, 6)
            pygame.draw.lines(bg, mix(c, (255, 255, 255), 0.3), False, pts, 2)
        for i in range(3):
            ph = (t * 0.4 + i / 3) % 1
            pygame.draw.circle(bg, shade(mix((170, 80, 255), (255, 90, 60), p2), 1 - ph), (cxs, cys), R * (2.8 - 1.7 * ph), 2)

    def _bg_atardecer(self, bg, ov, par, geo, cxs, cys, R, t, p2, lights, dg):
        sx_, sy_ = par(-R * 0.6, -R * 1.9, 0.2)
        add_glow(bg, sx_, sy_, 220, shade((255, 170, 90), 1 - 0.7 * p2))
        pygame.draw.circle(bg, mix((255, 220, 150), (200, 50, 20), p2), (sx_, sy_), 90)
        for j in range(3):
            f = 0.35 + j * 0.2
            pts = [(-50, H_ + 50)]
            for i in range(14):
                a, d, h, ph = geo['pts'][i + j * 14]
                x_ = -50 + i * (W_ + 100) / 13 + (cxs - W_ / 2) * f * 0.5
                pts.append((x_, H_ * (0.45 + 0.15 * j) - h * 120 + (cys - H_ / 2) * f * 0.5))
            pts.append((W_ + 50, H_ + 50))
            pygame.draw.polygon(bg, mix(mix((120, 60, 100), (40, 20, 40), j / 2), (30, 10, 10), p2), pts)
        for i in range(12):
            a, d, h, ph = geo['pts'][30 + i]
            dx = ((math.cos(a) * R * 3 + t * 25) % (R * 6)) - R * 3
            x_, y_ = par(dx, math.sin(a) * R * 1.6, 0.6)
            puff(ov, x_, y_, 60 + 40 * h, mix((255, 190, 200), (60, 40, 40), p2), 140)
        for i in range(5):
            bx = (t * 40 + i * 260) % (W_ + 200) - 100
            by = 120 + i * 30 + math.sin(t + i) * 10
            w = math.sin(t * 6 + i) * 5
            pygame.draw.lines(bg, (40, 20, 30), False, [(bx - 8, by - w), (bx, by), (bx + 8, by - w)], 2)
        if p2 > 0.05:
            for i in range(6):
                a, d, h, ph = geo['pts'][45 + i]
                x_, y_ = par(math.cos(a) * R * 1.4, math.sin(a) * R * 1.3, 0.9)
                for q in range(4):
                    yy = y_ - ((t * 30 + q * 40) % 160)
                    puff(ov, x_ + math.sin(t + q) * 10, yy, 24 + q * 6, (40, 30, 30), int(120 * p2))

    # ---- suelo de la arena
    def _dg_floor(self, s, dg, sky, cxs, cys, R, t, p2, clear, lights, glows, geo):
        if not (-R < cxs < W_ + R and -R < cys < H_ + R):
            return
        if sky in ('lava', 'hielo'):
            c = mix((255, 110, 30), (190, 80, 255), p2) if sky == 'lava' else mix((200, 235, 255), (90, 220, 255), p2)
            n = int(8 + 10 * p2) if not clear else 6
            for pts in geo['cracks'][:n]:
                pygame.draw.lines(s, c, False, [(cxs + x, cys + y) for x, y in pts], 2 if sky == 'lava' else 1)
            if sky == 'lava':
                for pts in geo['cracks'][:n:3]:
                    glows.append((dg['cx'] + pts[-1][0], dg['cy'] + pts[-1][1], 40, shade(c, 0.4)))
        elif sky == 'catedral':
            pygame.draw.rect(s, (110, 20, 30), (cxs - 40, cys - 60, 80, R + 60))
            pygame.draw.rect(s, (200, 160, 70), (cxs - 40, cys - 60, 80, R + 60), 2)
            pygame.draw.circle(s, (90, 70, 80), (cxs, cys - 64), 70, 3)
        elif sky == 'espacio':
            rr = R * 0.55
            pygame.draw.circle(s, (120, 130, 200), (cxs, cys), rr, 2)
            pygame.draw.circle(s, (120, 130, 200), (cxs, cys), rr * 0.6, 1)
            for i in range(12):
                a = i / 12 * TAU + t * 0.05
                pygame.draw.line(s, (150, 160, 230), (cxs + math.cos(a) * rr * 0.6, cys + math.sin(a) * rr * 0.6),
                                 (cxs + math.cos(a) * rr, cys + math.sin(a) * rr), 1)
                pygame.draw.circle(s, (200, 210, 255), (cxs + math.cos(a) * rr * 0.8, cys + math.sin(a) * rr * 0.8), 3)
        elif sky == 'agujero':
            for arm in range(3):
                pts = [(cxs + math.cos(arm / 3 * TAU - t * 0.4 + f * 3) * R * (0.95 - f * 0.85),
                        cys + math.sin(arm / 3 * TAU - t * 0.4 + f * 3) * R * (0.95 - f * 0.85)) for f in [j / 20 for j in range(21)]]
                pygame.draw.lines(s, mix((60, 30, 90), (120, 30, 40), p2), False, pts, 2)
        elif sky == 'luna':
            for j in range(1, 6):
                pygame.draw.circle(s, (100, 120, 80), (cxs, cys), R * j / 6, 1)
        elif sky == 'atardecer':
            for i in range(30):
                a = i / 30 * TAU
                r1, r2 = 70 + (i % 3) * 10, 120 + (i % 4) * 8
                pygame.draw.line(s, (120, 90, 50), (cxs + math.cos(a) * r1, cys + math.sin(a) * r1),
                                 (cxs + math.cos(a + 0.3) * r2, cys + math.sin(a + 0.3) * r2), 3)
        elif sky == 'nubes':
            for i in range(8):
                a = i / 8 * TAU
                pygame.draw.line(s, (140, 135, 125), (cxs + math.cos(a) * 60, cys + math.sin(a) * 60),
                                 (cxs + math.cos(a) * R * 0.5, cys + math.sin(a) * R * 0.5), 2)

    # ============================================================ arenas únicas de los Señores de la Noche
    FIN_GRAD = {'nocturnus': (((10, 4, 20), (40, 14, 60)), ((4, 0, 10), (60, 10, 70))),
                'rey_empalado': (((30, 6, 10), (70, 14, 20)), ((20, 2, 4), (110, 10, 20))),
                'madre_abismo': (((2, 10, 14), (8, 30, 36)), ((0, 2, 4), (4, 10, 12))),
                'bestia_eclipse': (((200, 110, 60), (110, 50, 40)), ((40, 14, 10), (16, 6, 6)))}
    FIN_TINT = {'nocturnus': (60, 20, 100, 40), 'rey_empalado': (110, 20, 24, 55), 'madre_abismo': (10, 50, 50, 70),
                'bestia_eclipse': (220, 170, 100, 70)}
    FIN_RIM = {'nocturnus': (190, 80, 255), 'rey_empalado': (230, 40, 50), 'madre_abismo': (60, 230, 190), 'bestia_eclipse': (255, 150, 50)}

    def draw_final_world(self, s, ox, oy):
        """Sustituye el vacío genérico de la fase final por el mundo propio de cada Señor."""
        if not self.fk or self.fk[0] not in self.FIN_GRAD:
            return False
        kind, stage = self.fk
        sm = self.storm
        cx, cy, r = sm[0], sm[1], sm[2]
        cxs, cys = cx - ox, cy - oy
        far = max(math.hypot(cxs - px_, cys - py_) for px_, py_ in ((0, 0), (W_, 0), (0, H_), (W_, H_)))
        if far <= r:
            return True
        t = self.t
        bg = self.dg_bg
        g0, g1 = self.FIN_GRAD[kind]
        bg.blit(self._grad(('f' + kind, 0), *g0), (0, 0))
        if stage >= 1:
            gs = self._grad(('f' + kind, 1), *g1)
            gs.set_alpha(120 if stage == 1 else 255)
            bg.blit(gs, (0, 0))
            gs.set_alpha(None)
        ov = self.dg_ov
        ov.fill((0, 0, 0, 0))
        R = getattr(self.gm, 'final_r', 30) * TILE
        geo = self._geo({'id': 900 + FINALS.index(kind), 'r': R})

        def par(dx, dy, f):
            return W_ / 2 + (cxs - W_ / 2) * f + dx * f, H_ / 2 + (cys - H_ / 2) * f + dy * f
        getattr(self, '_fin_' + kind)(bg, ov, par, geo, cxs, cys, R, t, stage)
        bg.blit(ov, (0, 0))
        pygame.draw.circle(bg, (255, 0, 255), (cxs, cys), r)
        s.blit(bg, (0, 0))
        rc = self.FIN_RIM[kind]
        for i in range(3):
            pygame.draw.circle(s, shade(rc, 0.9 - i * 0.25), (cxs, cys), r + 3 + i * 9, 3)
        if r < self.prev_storm_r - 0.5:
            for i in range(4):
                a = self.rng.random() * TAU
                self.parts.add(cx + math.cos(a) * r, cy + math.sin(a) * r, math.cos(a) * 60, math.sin(a) * 60, 1.2, 9, shade(rc, 0.4), 3, 0, 1)
        self.prev_storm_r = r
        return True

    def draw_final_floor(self, A, ox, oy):
        if not self.fk or self.fk[0] not in self.FIN_TINT:
            return False
        kind, stage = self.fk
        fx, fy = self.gm.final_arena
        sx, sy = fx - ox, fy - oy
        R = getattr(self.gm, 'final_r', 30) * TILE
        if not (-R < sx < W_ + R and -R < sy < H_ + R):
            return True
        t = self.t
        pygame.draw.circle(A, self.FIN_TINT[kind], (sx, sy), R)
        r_ = random.Random(77 + FINALS.index(kind))
        if kind == 'nocturnus':
            for k, (rr, n, sp) in enumerate(((180, 12, 0.2), (430, 24, -0.12), (700, 36, 0.07))):
                pygame.draw.circle(A, (150, 80, 220, 70), (sx, sy), rr, 2)
                for i in range(n):
                    a = i / n * TAU + t * sp
                    pygame.draw.line(A, (200, 140, 255, 110), (sx + math.cos(a) * (rr - 10), sy + math.sin(a) * (rr - 10)),
                                     (sx + math.cos(a + 0.05) * (rr + 10), sy + math.sin(a + 0.05) * (rr + 10)), 2)
            if stage >= 2:
                for j in range(10):
                    a = r_.random() * TAU
                    pts = [(sx, sy)]
                    for q in range(6):
                        a += r_.uniform(-0.4, 0.4)
                        pts.append((pts[-1][0] + math.cos(a) * 110, pts[-1][1] + math.sin(a) * 110))
                    pygame.draw.lines(A, (220, 120, 255, 200), False, pts, 3)
        elif kind == 'rey_empalado':
            for j in range(46):
                a = r_.random() * TAU
                d = math.sqrt(r_.random()) * R * 0.92
                bx, by = sx + math.cos(a) * d, sy + math.sin(a) * d
                if d < 140:
                    continue
                tilt = r_.uniform(-0.35, 0.35)
                if r_.random() < 0.35:
                    pygame.draw.ellipse(A, (120, 10, 20, 120), (bx - 22, by - 6, 44, 16))
                tx, ty = bx + math.sin(tilt) * 34, by - math.cos(tilt) * 34
                pygame.draw.line(A, (40, 30, 34, 160), (bx + 4, by + 2), (tx + 10, ty + 4), 4)
                pygame.draw.line(A, (200, 200, 215, 255), (bx, by), (tx, ty), 4)
                gx, gy = bx + math.sin(tilt) * 24, by - math.cos(tilt) * 24
                pygame.draw.line(A, (180, 140, 70, 255), (gx - 8, gy), (gx + 8, gy), 3)
                pygame.draw.line(A, (60, 30, 30, 255), (gx, gy), (tx, ty), 3)
        elif kind == 'madre_abismo':
            grow = 0.35 + 0.3 * stage
            for j in range(16):
                a = r_.random() * TAU
                d = r_.uniform(0.3, 0.95) * R
                rr = r_.uniform(50, 130) * grow * (1 + 0.06 * math.sin(t * 1.5 + j))
                px_, py_ = sx + math.cos(a) * d, sy + math.sin(a) * d
                pygame.draw.circle(A, (4, 14, 18, 200), (px_, py_), rr)
                pygame.draw.circle(A, (60, 230, 190, 90), (px_, py_), rr, 2)
        elif kind == 'bestia_eclipse':
            for j in range(26):
                a = r_.random() * TAU
                d = r_.uniform(0.15, 0.95) * R
                px_, py_ = sx + math.cos(a) * d, sy + math.sin(a) * d
                w = r_.uniform(40, 110)
                pygame.draw.arc(A, (170, 120, 70, 120), (px_ - w, py_ - w * 0.3, w * 2, w * 0.6), 0.2, 2.9, 2)
            for j in range(14):
                a = r_.random() * TAU
                d = r_.uniform(0.2, 0.9) * R
                px_, py_ = sx + math.cos(a) * d, sy + math.sin(a) * d
                pygame.draw.line(A, (230, 220, 200, 200), (px_ - 10, py_), (px_ + 10, py_ + 3), 3)
                pygame.draw.circle(A, (230, 220, 200, 200), (px_ - 11, py_), 3)
                pygame.draw.circle(A, (230, 220, 200, 200), (px_ + 11, py_ + 3), 3)
        return True

    def _fin_nocturnus(self, bg, ov, par, geo, cxs, cys, R, t, stage):
        for (u, v, ph, sz) in geo['stars']:
            f = 0.2 + 0.5 * ph
            x_ = (u * W_ + (cxs - W_ / 2) * f) % W_
            y_ = (v * H_ + (cys - H_ / 2) * f) % H_
            c = int(110 + 100 * (0.5 + 0.5 * math.sin(t * 2 + ph * 20)))
            pygame.draw.circle(bg, (c, int(c * 0.8), 255), (x_, y_), sz)
        ex, ey = par(0, -R * 1.25, 0.25)
        cor = 120 + 40 * stage + 10 * math.sin(t * 2)
        add_glow(bg, ex, ey, int(cor * 1.6), (110, 40, 180))
        for i in range(24):
            a = i / 24 * TAU + t * 0.15
            L = cor * (1 + 0.15 * math.sin(t * 3 + i))
            pygame.draw.line(bg, (200, 120, 255), (ex + math.cos(a) * 100, ey + math.sin(a) * 100), (ex + math.cos(a) * L, ey + math.sin(a) * L), 3)
        pygame.draw.circle(bg, (4, 0, 8), (ex, ey), 100)
        pygame.draw.circle(bg, (220, 160, 255), (ex, ey), 100, 2)
        if stage >= 1:
            for i in range(5):
                ph = (t * 0.6 + i * 0.23) % 1
                x_ = (i * 263 + 200) % W_ - ph * 260
                pygame.draw.line(bg, (230, 200, 255), (x_, ph * H_), (x_ + 50, ph * H_ - 40), 2)
        if stage >= 2:
            r_ = random.Random(5)
            for j in range(7):
                pts = [(r_.uniform(0, W_), r_.uniform(0, H_))]
                a = r_.random() * TAU
                for q in range(5):
                    a += r_.uniform(-0.5, 0.5)
                    pts.append((pts[-1][0] + math.cos(a) * 80, pts[-1][1] + math.sin(a) * 80))
                pygame.draw.lines(bg, (200, 100, 255), False, pts, 2)

    def _fin_rey_empalado(self, bg, ov, par, geo, cxs, cys, R, t, stage):
        for i, (a, d, h, ph) in enumerate(geo['pts'][:22]):
            x_, y_ = par(math.cos(a) * R * (d * 0.9 + 0.2), math.sin(a) * R * (d * 0.9 + 0.2), 0.7 + 0.2 * h)
            y_ += math.sin(t * 1.2 + i) * 8
            L = 70 + 90 * h
            tilt = math.sin(t * 0.5 + i) * 0.15 + (0.0 if stage < 2 else math.atan2(cys - y_, cxs - x_) - math.pi / 2)
            tip = (x_ + math.sin(tilt) * L * 0.5, y_ + math.cos(tilt) * L * 0.5)
            hilt = (x_ - math.sin(tilt) * L * 0.5, y_ - math.cos(tilt) * L * 0.5)
            blade = (190, 190, 205) if stage < 2 else (230, 60, 70)
            pygame.draw.line(bg, shade(blade, 0.5), (hilt[0] + 6, hilt[1] + 6), (tip[0] + 6, tip[1] + 6), int(6 + 4 * h))
            pygame.draw.line(bg, blade, hilt, tip, int(5 + 4 * h))
            gx, gy = x_ - math.sin(tilt) * L * 0.3, y_ - math.cos(tilt) * L * 0.3
            pygame.draw.line(bg, (170, 130, 60), (gx - math.cos(tilt) * 14, gy + math.sin(tilt) * 14), (gx + math.cos(tilt) * 14, gy - math.sin(tilt) * 14), 4)
        if stage >= 1:
            for i in range(30):
                x_ = (i * 97 + t * 60) % W_
                y_ = (i * 53 + t * 700) % H_
                pygame.draw.line(bg, (150, 10, 20), (x_, y_), (x_ - 4, y_ + 22), 2)

    def _fin_madre_abismo(self, bg, ov, par, geo, cxs, cys, R, t, stage):
        for i in range(12):
            yy = (i * 67 + t * 8) % (H_ + 60) - 30
            pts = [(xx, yy + math.sin(xx * 0.01 + t + i) * 12) for xx in range(-20, W_ + 40, 40)]
            pygame.draw.lines(bg, (10, 50, 52) if stage < 2 else (6, 20, 22), False, pts, 3)
        for i, (a, d, h, ph) in enumerate(geo['pts'][:10]):
            bx_, by_ = par(math.cos(a) * R * (1.15 + d * 0.5), math.sin(a) * R * (1.15 + d * 0.5), 0.9)
            pts = []
            for j in range(10):
                f = j / 9
                pts.append((bx_ + math.sin(t * 1.3 + i + f * 3) * 30 * f, by_ - f * (140 + 80 * h)))
            pygame.draw.lines(bg, (6, 18, 22), False, pts, 16)
            pygame.draw.lines(bg, (30, 90, 80), False, pts, 3)
        for i, (a, d, h, ph) in enumerate(geo['pts'][20:34]):
            op = math.sin(t * 0.8 + i * 1.7)
            if op < 0.2:
                continue
            ex, ey = par(math.cos(a) * R * (1.3 + d), math.sin(a) * R * (1.3 + d), 0.8)
            c = (70, 255, 200) if stage < 2 else (255, 60, 90)
            for sd in (-1, 1):
                pygame.draw.ellipse(bg, c, (ex + sd * 14 - 6, ey - 3 * op, 12, 6 * op + 1))

    def _fin_bestia_eclipse(self, bg, ov, par, geo, cxs, cys, R, t, stage):
        sx_, sy_ = par(R * 0.5, -R * 1.3, 0.2)
        eat = (0.0, 0.55, 1.0)[stage]
        add_glow(bg, sx_, sy_, int(260 * (1 - 0.6 * eat)), (255, 170, 80))
        pygame.draw.circle(bg, (255, 220, 140), (sx_, sy_), 110)
        pygame.draw.circle(bg, (12, 6, 6), (sx_ + 220 * (1 - eat), sy_ - 40 * (1 - eat)), 112)
        if eat >= 1:
            for i in range(28):
                a = i / 28 * TAU + t * 0.2
                L = 150 + 25 * math.sin(t * 4 + i)
                pygame.draw.line(bg, (255, 150, 60), (sx_ + math.cos(a) * 114, sy_ + math.sin(a) * 114), (sx_ + math.cos(a) * L, sy_ + math.sin(a) * L), 3)
        for j in range(3):
            f = 0.4 + j * 0.2
            pts = [(-50, H_ + 50)]
            for i in range(12):
                a, d, h, ph = geo['pts'][i + j * 12]
                pts.append((-50 + i * (W_ + 100) / 11 + (cxs - W_ / 2) * f * 0.4, H_ * (0.55 + 0.12 * j) - h * 60 + (cys - H_ / 2) * f * 0.4))
            pts.append((W_ + 50, H_ + 50))
            pygame.draw.polygon(bg, mix(mix((190, 120, 70), (120, 60, 40), j / 2), (20, 8, 6), eat * 0.85), pts)
        for i in range(6):
            yy = 200 + i * 70 + math.sin(t * 2 + i) * 4
            pts = [(xx, yy + math.sin(xx * 0.05 + t * 6 + i) * 3) for xx in range(0, W_, 30)]
            pygame.draw.lines(ov, (255, 230, 180, 30), False, pts, 2)

    def draw_dg_overlay(self, s, dg):
        """Clima por encima de todo (lluvia, ventisca, destello de rayo)."""
        A = DUNGEON_ARENAS.get(dg.get('arena'))
        if not A:
            return
        sky = A['sky']
        p2, clear = self.dg_state(dg)
        if sky == 'nubes' and self.dg_flash > 0:
            f = pygame.Surface((W_, H_))
            f.fill(shade((200, 210, 255), 0.35 * self.dg_flash))
            s.blit(f, (0, 0), special_flags=pygame.BLEND_ADD)
        if sky == 'hielo' and p2 > 0.05 and not clear:
            f = pygame.Surface((W_, H_))
            f.fill(shade((60, 70, 90), 0.6 * p2))
            s.blit(f, (0, 0), special_flags=pygame.BLEND_ADD)


W_, H_ = 1280, 720
