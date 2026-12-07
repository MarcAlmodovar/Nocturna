# -*- coding: utf-8 -*-
"""Cliente de la fase D: postura, élites con rasgos y demás contenido nuevo (solo dibujo y efectos)."""
import math
import pygame

import ui
from data import *
from contenido_d import *
import gfx
from client_menus import ui_wrap
import meta
from gfx import shade, mix, add_glow

TAU = math.tau
W_, H_ = 1280, 720
D_EVENTS = ('wxch', 'throw', 'quaff', 'ping', 'forge', 'pbreak', 'crush', 'shbreak', 'blink', 'wev', 'meteor', 'wave', 'wevok', 'wevfail', 'fade', 'zone', 'spore', 'goldshroom', 'rise', 'shell', 'drain', 'enrage', 'qready', 'qnew', 'qdone', 'qitem', 'trap')


_cicons = {}


def cons_icon(key, size=44):
    """Icono dibujado de un consumible o invocación."""
    k2 = (key, size)
    ic = _cicons.get(k2)
    if ic:
        return ic
    S = 64
    s = pygame.Surface((S, S), pygame.SRCALPHA)
    col = CONSUMABLES[key][2]
    if key == 'bomba':
        pygame.draw.circle(s, (30, 26, 30), (30, 38), 18)
        pygame.draw.circle(s, (70, 64, 70), (25, 32), 6)
        pygame.draw.rect(s, (110, 90, 60), (27, 14, 8, 8))
        pygame.draw.line(s, (200, 170, 120), (31, 14), (40, 6), 3)
        pygame.draw.circle(s, (255, 200, 80), (41, 5), 4)
    elif key == 'cuchillos':
        for i, a in enumerate((-0.5, 0, 0.5)):
            cx, cy = 32 + i * 0 - 0, 34
            ca, sa = math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)
            tip = (cx + ca * 26, cy + sa * 26)
            base = (cx + ca * 2, cy + sa * 2)
            pygame.draw.polygon(s, (220, 225, 235), [tip, (base[0] - sa * 4, base[1] + ca * 4), (base[0] + sa * 4, base[1] - ca * 4)])
            pygame.draw.line(s, (90, 60, 40), base, (cx - ca * 12, cy - sa * 12), 5)
    elif key.startswith('aceite_'):
        pygame.draw.rect(s, (200, 200, 210), (26, 8, 12, 10), border_radius=2)
        pygame.draw.rect(s, (110, 80, 50), (27, 4, 10, 6), border_radius=2)
        pygame.draw.polygon(s, (220, 230, 240), [(22, 18), (42, 18), (50, 54), (14, 54)])
        pygame.draw.polygon(s, col, [(19, 32), (45, 32), (49, 52), (15, 52)])
        pygame.draw.polygon(s, (255, 255, 255), [(22, 18), (42, 18), (50, 54), (14, 54)], 2)
    elif key in ('furia', 'piedra', 'viento'):
        pygame.draw.rect(s, (200, 200, 210), (28, 6, 8, 12))
        pygame.draw.rect(s, (110, 80, 50), (27, 3, 10, 5))
        pygame.draw.circle(s, (220, 230, 240), (32, 38), 18)
        pygame.draw.circle(s, col, (32, 40), 15)
        pygame.draw.circle(s, shade(col, 1.4), (26, 34), 5)
        pygame.draw.circle(s, (255, 255, 255), (32, 38), 18, 2)
    else:
        add_glow(s, 32, 30, 30, col)
        pygame.draw.polygon(s, (60, 54, 66), [(20, 58), (44, 58), (48, 30), (16, 30)])
        pygame.draw.ellipse(s, (90, 84, 100), (14, 24, 36, 12))
        pygame.draw.ellipse(s, (20, 16, 24), (20, 26, 24, 7))
        pygame.draw.polygon(s, (230, 200, 120), [(20, 44), (44, 44), (45, 48), (19, 48)])
        for i in range(3):
            pygame.draw.circle(s, col, (26 + i * 6, 18 - i * 4), 3)
    ic = pygame.transform.smoothscale(s, (size, size))
    _cicons[k2] = ic
    return ic


class DClient:
    def dc_init(self):
        self.wevs = []
        self.wev_rt = 0.0
        self._beams = {}
        self.dmods = [[], 0]
        self.table_sub = False
        self.smiths = []
        self.smith = None
        self.smith_rects = []
        self.pings = []
        self.wx = 'despejado'
        self.obras_menu = False
        self.obras_rects = []
        self.npc_dlg = None
        self.npc_rects = []
        self.nquests = []
        self.rain = []
        self._fogs = {}

    def d_on_snap(self, m):
        if 'nq' in m:
            self.nquests = m['nq']
        if 'zs' in m:
            self.zst = {z[0]: z for z in m['zs']}
        if 'wv' in m:
            self.wevs = m['wv']
            self.wev_rt = self.t
        if 'dm' in m:
            self.dmods = m['dm']
        if 'smi' in m:
            self.smiths = m['smi']
        if 'wx' in m:
            self.wx = m['wx']
        if 'tm' in m:
            self.srv_tm, self.srv_tm_at = m['tm'], self.t

    def d_blind(self):
        return 'ciego' in self.dmods[0] and not self.hub

    # ------------------------------------------------------------------ eventos
    def on_d_ev(self, ev):
        k = ev[0]
        P = self.parts
        R = self.rng
        if k == 'pbreak':
            x, y, r = ev[1], ev[2], ev[3]
            self.impacts.append([x, y, self.t, 0.45, (255, 230, 140), r * 2.5 + 40, 0.0])
            self.float_text(x, y - r - 30, '¡GUARDIA ROTA!', (255, 225, 120), 'dmgc', -40, 1.3)
            P.burst(x, y, 18, (255, 220, 120), 260, 0.5, 3, 0, 0, 1)
            self.sfx.play('break', 0.9)
            if math.hypot(x - self.px, y - self.py) < 700:
                self.shake = max(self.shake, 5)
                self.fx_freeze = max(self.fx_freeze, 0.08)
        elif k == 'crush':
            x, y, r = ev[1], ev[2], ev[3]
            self.impacts.append([x, y, self.t, 0.5, (255, 255, 255), r * 3 + 70, 0.4])
            self.impacts.append([x, y, self.t, 0.35, (255, 120, 80), r * 2 + 40, 0.0])
            self.float_text(x, y - r - 46, '¡GOLPE CRÍTICO!', (255, 120, 90), 'dmgc', -30, 1.4)
            P.burst(x, y, 30, (255, 200, 160), 380, 0.6, 4, 0, 0, 1)
            P.burst(x, y, 14, (150, 20, 20), 200, 0.8, 5, 0, 120, 3)
            self.sfx.play('crush', 1.0)
            if math.hypot(x - self.px, y - self.py) < 800:
                self.shake = max(self.shake, 11)
                self.fx_freeze = max(self.fx_freeze, 0.14)
                self.sflash = [0.12, 0.12, (90, 70, 60)]
        elif k == 'shbreak':
            x, y, r = ev[1], ev[2], ev[3]
            P.burst(x, y, 22, (190, 230, 255), 300, 0.6, 4, 0, 200, 3)
            self.float_text(x, y - r - 24, 'Escudo roto', (170, 220, 255), 'small', -40, 1.0)
            self.sfx.play('ice', 0.7)
        elif k == 'wxch':
            if ev[1] != self.wx and not self.hub:
                self.notify(WEATHERS[ev[1]][1], (190, 210, 230))
            self.wx = ev[1]
        elif k == 'throw':
            self.throws = getattr(self, 'throws', []) + [[ev[1], ev[2], ev[3], ev[4], self.t, ev[5]]]
            self.sfx.play('swing_light', 0.6)
        elif k == 'quaff':
            x, y, kk = ev[1], ev[2], ev[3]
            col = CONSUMABLES.get(kk, ('', '', (255, 255, 255)))[2]
            P.burst(x, y - 10, 18, col, 140, 0.7, 3, 0, -80, 1)
            self.sfx.play('heal', 0.5)
        elif k == 'ping':
            self.d_on_ping(ev)
        elif k == 'forge':
            x, y, r = ev[1], ev[2], ev[3]
            P.burst(x + 18, y - 4, 30, RARITY_COLORS[r], 260, 0.7, 3, 0, 300, 1)
            P.burst(x + 18, y - 4, 16, (255, 200, 100), 160, 0.5, 2, 0, 400, 1)
            self.sfx.play('hit_metal', 0.8)
            self.sfx.play('chest', 0.5)
        elif k == 'wev':
            self.sfx.play('bell', 0.7)
        elif k == 'meteor':
            x, y = ev[1], ev[2]
            self.impacts.append([x, y, self.t, 0.7, (255, 200, 120), 420, 0.3])
            self.impacts.append([x, y, self.t, 0.5, (255, 90, 30), 260, 0.0])
            P.burst(x, y, 60, (255, 160, 60), 520, 1.0, 5, 0, 200, 3)
            P.burst(x, y, 40, (90, 80, 80), 300, 1.6, 6, 0, 60, 3)
            self.sfx.play('boom', 1.0)
            self.sfx.play('fire', 0.6)
            if math.hypot(x - self.px, y - self.py) < 1200:
                self.shake = max(self.shake, 16)
                self.sflash = [0.25, 0.25, (160, 110, 60)]
        elif k == 'wave':
            x, y, n, kind = ev[1], ev[2], ev[3], ev[4]
            self.float_text(x, y - 70, f'Oleada {n}/3', (255, 220, 140) if kind == 'caravana' else (200, 150, 255), 'big', -20, 1.8)
            self.sfx.play('roar_big', 0.5)
        elif k == 'zone':
            zk, st, x, y = ev[1], ev[2], ev[3], ev[4]
            if st == 1:
                self.sfx.play('roar', 0.7)
                self.shake = max(self.shake, 8)
            elif st == 2:
                self.sfx.play('lvl', 0.9)
                P.burst(x, y, 60, ZONE_INFO[zk][2], 340, 1.2, 4, 0, -60, 1)
                self.float_text(x, y - 80, '¡Zona superada!', ZONE_INFO[zk][2], 'big', -20, 2.2)
        elif k == 'spore':
            x, y = ev[1], ev[2]
            self.sfx.play('poison', 0.6)
            for i in range(26):
                a = self.rng.random() * TAU
                v = self.rng.uniform(30, 110)
                P.add(x, y - 20, math.cos(a) * v, math.sin(a) * v - 20, self.rng.uniform(1.2, 2.4), self.rng.uniform(4, 8),
                      self.rng.choice(((170, 220, 90), (200, 140, 230), (140, 200, 120))), 0)
        elif k == 'goldshroom':
            self.sfx.play('heal', 0.7)
            P.burst(ev[1], ev[2], 30, (255, 220, 110), 220, 0.9, 3, 0, -80, 1)
        elif k == 'shell':
            self.sfx.play('hit_metal', 0.5)
            P.burst(ev[1], ev[2], 8, (230, 230, 210), 160, 0.35, 2, 0, 0, 0)
        elif k == 'drain':
            self.sfx.play('blood', 0.4)
            P.burst(ev[1], ev[2], 10, (220, 40, 60), 90, 0.6, 3, 0, -50, 1)
        elif k == 'enrage':
            self.sfx.play('roar', 0.6)
            self.float_text(ev[1], ev[2] - ev[3] - 30, '¡Furia!', (255, 90, 60), 'uib', -30, 1.4)
            P.burst(ev[1], ev[2], 30, (255, 80, 40), 220, 0.8, 4, 0, -40, 1)
        elif k == 'trap':
            self.sfx.play('arrow', 0.6)
        elif k == 'qnew':
            self.sfx.play('ui_open', 0.6)
        elif k == 'qready':
            self.sfx.play('lvl', 0.6)
        elif k == 'qitem':
            self.sfx.play('pickup', 0.8)
            P.burst(ev[1], ev[2], 26, (255, 230, 150), 200, 0.8, 3, 0, -60, 1)
        elif k == 'qdone':
            self.sfx.play('lvl', 0.9)
            P.burst(ev[3], ev[4], 40, (255, 220, 120), 260, 1.0, 4, 0, -60, 1)
        elif k == 'rise':
            self.sfx.play('splash', 0.5)
            P.burst(ev[1], ev[2], 18, (120, 180, 210), 160, 0.7, 3, 0, -40, 0)
        elif k == 'wevok':
            self.sfx.play('lvl', 0.8)
            P.burst(ev[2], ev[3], 40, (255, 230, 150), 300, 1.0, 4, 0, -60, 1)
        elif k == 'wevfail':
            self.notify(f'{EVENT_NAMES.get(ev[1], "Evento")}: has llegado tarde', (220, 140, 120))
        elif k == 'fade':
            self.sfx.play('death_ghost', 0.4)
            P.burst(ev[1], ev[2], 40, (60, 40, 70), 200, 1.2, 6, 0, -40, 1)
        elif k == 'blink':
            for (x, y) in ((ev[1], ev[2]), (ev[3], ev[4])):
                P.burst(x, y, 14, (190, 130, 255), 180, 0.45, 4, 0, 0, 1)
            self.sfx.play('swing', 0.4)

    # ------------------------------------------------------------------ dibujo sobre enemigos
    @staticmethod
    def d_extra(d):
        """(postura, rasgos, escudo) de la instantánea de un enemigo."""
        if len(d) >= 14:
            return d[11], d[12], d[13]
        return 0, '', 0

    def d_scale(self, d):
        return 1.35 if 'g' in (d[12] if len(d) > 12 else '') else 1.0

    def draw_enemy_d(self, s, d, sx, sy, r, boss, ally, hp, mhp, shape, glows):
        post, acode, sh = self.d_extra(d)
        t = self.t
        if d[1] == 'enredadera':
            for i in range(7):
                a = i / 7 * TAU + 0.3 * math.sin(t * 1.3 + i)
                ex, ey = sx + math.cos(a) * (r + 10), sy + math.sin(a) * (r + 8)
                pygame.draw.line(s, (50, 100, 40), (sx, sy), (ex, ey), 4)
                pygame.draw.circle(s, (90, 150, 60), (ex, ey), 4)
            pygame.draw.circle(s, (60, 120, 50), (sx, sy), r + 1)
            for i in range(5):
                a = i / 5 * TAU + t * 0.4
                pygame.draw.ellipse(s, (170, 60, 90), (sx + math.cos(a) * r * 0.5 - 6, sy + math.sin(a) * r * 0.5 - 4, 12, 8))
            pygame.draw.circle(s, (240, 220, 90), (sx, sy), r * 0.35)
        if acode:
            if 'e' in acode and sh > 0:
                k = 0.6 + 0.4 * sh
                pygame.draw.circle(s, (170, 220, 255), (sx, sy), r + 7, max(1, int(3 * k)))
                for i in range(6):
                    a = t * 0.8 + i / 6 * TAU
                    pygame.draw.polygon(s, (220, 245, 255), [(sx + math.cos(a) * (r + 4), sy + math.sin(a) * (r + 4)),
                                                             (sx + math.cos(a + 0.12) * (r + 13), sy + math.sin(a + 0.12) * (r + 13)),
                                                             (sx + math.cos(a + 0.24) * (r + 4), sy + math.sin(a + 0.24) * (r + 4))])
            if 'a' in acode:
                glows.append((sx + self.ox, sy + self.oy, r * 1.8, (255, 90, 20)))
            if d[1] in HUNTERS:
                glows.append((sx + self.ox, sy + self.oy, r * 2.4, (200, 30, 60)))
                if self.rng.random() < 0.25:
                    self.parts.add(sx + self.ox + self.rng.uniform(-r, r), sy + self.oy + r * 0.5, 0, -24, 0.8, 4, (60, 10, 30), 3)
            if 'm' in acode and self.rng.random() < 0.15:
                self.parts.add(sx + self.ox + self.rng.uniform(-r, r), sy + self.oy, 0, -30, 0.6, 3, (220, 40, 70), 1)
            if 'v' in acode and self.rng.random() < 0.3:
                self.parts.add(sx + self.ox + self.rng.uniform(-r, r), sy + self.oy + self.rng.uniform(-r, r), 0, 0, 0.25, 3, (120, 230, 255), 1)
        # barra de postura (solo si hay algo acumulado o está rota)
        if not boss and not ally and (post > 0.02 or post == -1):
            bw = max(26, r * 2.2)
            by = sy - r - 7 - (8 if shape == 'flyer' else 0)
            if post == -1:
                c = (255, 240, 160) if int(t * 10) % 2 else (255, 200, 80)
                pygame.draw.rect(s, c, (sx - bw / 2, by, bw, 2))
            else:
                pygame.draw.rect(s, (20, 16, 8), (sx - bw / 2 - 1, by - 1, bw + 2, 4))
                pygame.draw.rect(s, mix((200, 160, 60), (255, 250, 200), post), (sx - bw / 2, by, bw * post, 2))
        if acode and not boss:
            names = [AFFIXES[AFFIX_BY_CODE[c]] for c in acode if c in AFFIX_BY_CODE]
            y0 = sy - r - 46 - (8 if shape == 'flyer' else 0)
            kind = d[1]
            if kind in HUNTERS:
                self.F.blit(s, 'small', HUNTER_NAMES[d[0] % len(HUNTER_NAMES)], sx, y0 - 30, (255, 90, 110), 'tc')
            self.F.blit(s, 'tiny', ENEMIES[kind]['n'], sx, y0 - 14, (250, 215, 130), 'tc')
            total = sum(self.F.f['tiny'].size(a[1])[0] for a in names) + 8 * (len(names) - 1)
            x = sx - total / 2
            for a in names:
                w_, _ = self.F.blit(s, 'tiny', a[1], x, y0, a[2])
                x += w_ + 8

    def draw_boss_posture(self, s, d, x, y, bw):
        post, acode, sh = self.d_extra(d)
        if post == -1:
            c = (255, 240, 160) if int(self.t * 10) % 2 else (255, 190, 70)
            pygame.draw.rect(s, c, (x, y + 15, bw, 4))
            self.F.blit(s, 'tiny', 'GUARDIA ROTA', x + bw / 2, y + 21, c, 'tc')
        elif post > 0.01:
            pygame.draw.rect(s, (20, 16, 8), (x - 1, y + 14, bw + 2, 6))
            w = bw * post
            pygame.draw.rect(s, mix((190, 150, 50), (255, 250, 210), post), (x + bw / 2 - w / 2, y + 15, w, 4))

    # ------------------------------------------------------------------ eventos del mundo
    def _wev_left(self, w):
        return max(0.0, w[4] - (self.t - self.wev_rt))

    def d_luna_on(self):
        return any(w[1] == 'luna' for w in self.wevs)

    def _beam(self, col):
        b = self._beams.get(col)
        if b is None:
            b = pygame.Surface((36, 360))
            for yy in range(360):
                k = (yy / 360) ** 1.6
                for xx in range(36):
                    e = max(0.0, 1 - abs(xx - 17.5) / 18) ** 2 * k
                    b.set_at((xx, yy), (int(col[0] * e), int(col[1] * e), int(col[2] * e)))
            self._beams[col] = b
        return b

    def draw_d_ground(self, s, ox, oy):
        self.draw_d_zones(s, ox, oy)
        self.draw_d_world(s, ox, oy, True)
        self.draw_d_traps(s, ox, oy)

    def draw_d_world(self, s, ox, oy, ground=False):
        if not self.wevs:
            return
        t = self.t
        for w in self.wevs:
            wid, k, x, y, _, st, wave = w[:7]
            if k == 'luna':
                continue
            sx, sy = x - ox, y - oy
            if not (-400 < sx < W_ + 400 and -400 < sy < H_ + 500):
                continue
            col = WORLD_EVENTS[k][2]
            left = self._wev_left(w)
            if not ground:
                if k == 'meteoro' and st == 0 and left < 2.0:
                    f = 1 - left / 2.0
                    mx, my = sx + 500 * (1 - f), sy - 700 * (1 - f)
                    for i in range(8):
                        pygame.draw.circle(s, mix((255, 240, 200), (255, 80, 20), i / 8),
                                           (mx + i * 22 * 0.58, my - i * 22 * 0.82), max(2, 18 - i * 2))
                    add_glow(s, mx, my, 70, (255, 140, 60))
                if st < 2 and k not in ('errante', 'cazador'):
                    b = self._beam(col)
                    s.blit(b, (sx - 18, sy - 360), special_flags=pygame.BLEND_ADD)
                if k not in ('errante', 'cazador'):
                    self.F.blit(s, 'small', EVENT_NAMES[k], sx, sy - 80 - 6 * math.sin(t * 2), col, 'tc')
                continue
            if k == 'meteoro' and st == 0:
                k_ = 1 - min(1.0, left / 14)
                rr = 170
                pygame.draw.circle(s, (255, 90, 40), (sx, sy), rr, 2)
                pygame.draw.circle(s, (255, 160, 80), (sx, sy), int(rr * k_), 1)
            elif k == 'meteoro':
                pygame.draw.ellipse(s, (40, 30, 28), (sx - 90, sy - 50, 180, 100))
                pygame.draw.ellipse(s, (70, 50, 40), (sx - 90, sy - 50, 180, 100), 3)
                pygame.draw.circle(s, (255, 120 + int(40 * math.sin(t * 4)), 50), (sx, sy), 14)
                add_glow(s, sx, sy, 60, (255, 110, 40))
            elif k == 'caravana':
                pygame.draw.ellipse(s, (0, 0, 0), (sx - 46, sy + 10, 92, 20))
                pygame.draw.rect(s, (110, 70, 40), (sx - 40, sy - 14, 80, 26), border_radius=3)
                pygame.draw.rect(s, (70, 44, 26), (sx - 40, sy - 14, 80, 26), 2, border_radius=3)
                pygame.draw.ellipse(s, (225, 215, 185), (sx - 36, sy - 40, 72, 44))
                pygame.draw.rect(s, (110, 70, 40), (sx - 40, sy - 16, 80, 6))
                for wx in (-26, 26):
                    pygame.draw.circle(s, (60, 40, 24), (sx + wx, sy + 14), 10)
                    pygame.draw.circle(s, (150, 110, 60), (sx + wx, sy + 14), 10, 2)
                pygame.draw.line(s, (90, 60, 30), (sx + 40, sy + 4), (sx + 66, sy + 8), 3)
            elif k == 'grieta':
                for i in range(4):
                    a = t * (1.5 + i * 0.4) + i
                    rw, rh = 70 - i * 12 + 6 * math.sin(a), 28 - i * 5
                    pygame.draw.ellipse(s, mix((180, 110, 255), (40, 10, 60), i / 4), (sx - rw, sy - rh, rw * 2, rh * 2), 0 if i == 3 else 3)
                add_glow(s, sx, sy, 110, (140, 70, 255))
                if self.rng.random() < 0.4:
                    a = self.rng.random() * TAU
                    self.parts.add(x + math.cos(a) * 60, y + math.sin(a) * 24, 0, -40, 0.9, 3, (190, 130, 255), 1)

    def draw_d_luna(self, s):
        if self.d_luna_on():
            s.fill((255, 175, 175), special_flags=pygame.BLEND_MULT)

    def draw_d_throws(self, s, ox, oy):
        keep = []
        for th in getattr(self, 'throws', []):
            x0, y0, x1, y1, t0, dur = th
            k = (self.t - t0) / dur
            if k >= 1:
                continue
            keep.append(th)
            x = x0 + (x1 - x0) * k - ox
            y = y0 + (y1 - y0) * k - oy - math.sin(k * math.pi) * 120
            pygame.draw.circle(s, (30, 26, 30), (x, y), 7)
            pygame.draw.circle(s, (255, 200, 80), (x + 4, y - 6), 3)
            if self.rng.random() < 0.6:
                self.parts.add(x + ox + 4, y + oy - 6, 0, -20, 0.3, 2, (255, 200, 120), 1)
        self.throws = keep

    def draw_d_quick(self, s):
        me = self.me
        cs = me.get('cs') if me else None
        if not cs or self.hub or self.over or self.story:
            return
        sel = me.get('csel')
        cur = next((c for c in cs if c[0] == sel), cs[0])
        k, n, cd = cur
        F = self.F
        x, y = 930, 646
        r = pygame.Rect(x, y, 60, 60)
        ui.panel(s, r, 200, border=CONSUMABLES[k][2], shadow=False)
        s.blit(cons_icon(k, 48), (x + 6, y + 6))
        if cd > 0:
            sh = pygame.Surface((56, 56), pygame.SRCALPHA)
            sh.fill((0, 0, 0, 160))
            s.blit(sh, (x + 2, y + 2))
            F.blit(s, 'uib', f'{cd:.0f}', x + 30, y + 30, (255, 255, 255), 'c')
        if not CONSUMABLES[k][5]:
            F.blit(s, 'uib', str(n), x + 56, y + 40, (255, 255, 255), 'tr')
        ui.keycap(s, F, '4', x - 2, y - 14)
        if len(cs) > 1:
            F.blit(s, 'tiny', f'[5] {len(cs)} objetos', x + 64, y + 44, (180, 170, 160))
        F.blit(s, 'tiny', CONSUMABLES[k][0], x + 64, y + 4, CONSUMABLES[k][2])
        oil = me.get('oil')
        if oil:
            F.blit(s, 'tiny', f'Aceite: {ELEM_NAMES.get(oil[0], oil[0])} {oil[1]} s', x + 64, y + 24, ELEM_COLORS.get(oil[0], (255, 255, 255)))

    def draw_d_talset(self, s):
        me = self.me
        if not me or self.over:
            return
        fam = tal_pair(me.get('ta', []))
        if fam:
            n, col, txt, _ = TAL_FAMILIES[fam]
            self.F.blit(s, 'tiny', f'Pareja {n}: {txt}', 16, 624, col)

    def draw_d_hud(self, s):
        self.draw_d_quick(s)
        self.draw_d_talset(s)
        self.draw_d_wx_hud(s)
        if self.over:
            return
        self.draw_d_quests_hud(s, 262 + (44 * len(self.wevs) + 4 if self.wevs else 0))
        x = W_ - 14
        y = 262
        F = self.F
        for w in self.wevs:
            wid, k, ex, ey, _, st, wave = w[:7]
            col = WORLD_EVENTS[k][2]
            left = self._wev_left(w)
            tm = f'{int(left) // 60}:{int(left) % 60:02d}'
            if k == 'luna':
                txt = f'Runas x2 · {tm}'
            elif k == 'meteoro':
                txt = f'Impacto en {tm}' if st == 0 else 'Cráter con botín'
            elif k in ('caravana', 'grieta'):
                txt = (f'Ve allí · {tm}' if st == 0 else f'Oleada {min(3, wave + 1)}/3 · {tm}') if st < 2 else '¡Superado!'
            elif k == 'cazador':
                txt = f'Te persigue · {tm}' if st < 2 else 'Derrotado'
            else:
                txt = f'Vaga por la isla · {tm}' if st < 2 else 'Derrotado'
            ww = max(F.f['small'].size(EVENT_NAMES[k])[0], F.f['tiny'].size(txt)[0]) + 34
            ui.panel(s, pygame.Rect(x - ww, y, ww, 38), alpha=170, border=shade(col, 0.7), shadow=False)
            F.blit(s, 'small', EVENT_NAMES[k], x - 8, y + 3, col, 'tr')
            F.blit(s, 'tiny', txt, x - 8, y + 21, (220, 210, 190), 'tr')
            if k != 'luna':
                a = math.atan2(ey - self.py, ex - self.px)
                cx, cy = x - ww + 14, y + 19
                pygame.draw.polygon(s, col, [(cx + math.cos(a) * 8, cy + math.sin(a) * 8), (cx + math.cos(a + 2.4) * 6, cy + math.sin(a + 2.4) * 6),
                                             (cx + math.cos(a - 2.4) * 6, cy + math.sin(a - 2.4) * 6)])
            else:
                pygame.draw.circle(s, (220, 40, 50), (x - ww + 14, y + 19), 7)
                pygame.draw.circle(s, (120, 10, 20), (x - ww + 17, y + 17), 5)
            y += 44

    def draw_d_map(self, mm, f, ox, oy, k):
        t = self.t
        qby = {q[0]: q for q in self.nquests}
        for npc in getattr(self.gm, 'npcs', ()):
            X, Y = npc['x'] * f - ox, npc['y'] * f - oy
            q = qby.get(npc['id'])
            col = (255, 220, 90) if q and q[2] == 2 else (230, 210, 170)
            pygame.draw.circle(mm, (20, 16, 14), (X, Y), 4.5 * k)
            pygame.draw.circle(mm, col, (X, Y), 3.2 * k)
        for q in self.nquests:
            if q[6]:
                X, Y = q[6][0] * f - ox, q[6][1] * f - oy
                r_ = (4 + math.sin(t * 4)) * k
                pygame.draw.circle(mm, (255, 230, 120), (X, Y), r_, max(1, int(k)))
        for z in getattr(self.gm, 'zones', ()):
            X, Y = z['x'] * f - ox, z['y'] * f - oy
            col = ZONE_INFO[z['k']][2]
            done = getattr(self, 'zst', {}).get(z['id'], [0, 0])[1] == 2
            pygame.draw.circle(mm, (16, 14, 18), (X, Y), 5 * k)
            pygame.draw.circle(mm, shade(col, 0.5) if done else col, (X, Y), 5 * k, max(1, int(k)))
            pygame.draw.circle(mm, shade(col, 0.5) if done else col, (X, Y), 1.6 * k)
        for c in getattr(self.gm, 'catas', ()):
            X, Y = c['x'] * f - ox, c['y'] * f - oy
            pygame.draw.rect(mm, (20, 18, 22), (X - 4 * k, Y - 4 * k, 8 * k, 8 * k))
            pygame.draw.rect(mm, (190, 180, 160), (X - 3 * k, Y - 3 * k, 6 * k, 6 * k), max(1, int(k)))
            pygame.draw.circle(mm, (190, 180, 160), (X, Y), 1.2 * k)
        self.draw_d_map_pings(mm, f, ox, oy, k)
        for sid, x, y in self.smiths:
            X, Y = x * f - ox, y * f - oy
            pygame.draw.polygon(mm, (20, 16, 16), [(X - 5 * k, Y - 3 * k), (X + 5 * k, Y - 3 * k), (X + 3 * k, Y + 1 * k), (X - 3 * k, Y + 1 * k)])
            pygame.draw.polygon(mm, (255, 150, 90), [(X - 4 * k, Y - 2.5 * k), (X + 4 * k, Y - 2.5 * k), (X + 2.5 * k, Y + 0.5 * k),
                                                     (X - 2.5 * k, Y + 0.5 * k)])
            pygame.draw.rect(mm, (255, 150, 90), (X - 1 * k, Y, 2 * k, 3 * k))
        for w in self.wevs:
            wid, kind, x, y, _, st, wave = w[:7]
            if kind == 'luna':
                continue
            X, Y = x * f - ox, y * f - oy
            col = WORLD_EVENTS[kind][2]
            pr = (5 + 1.5 * math.sin(t * 5)) * k
            pygame.draw.circle(mm, (0, 0, 0), (X, Y), pr + 2 * k)
            pygame.draw.circle(mm, col, (X, Y), pr)
            pygame.draw.circle(mm, (255, 255, 255), (X, Y), pr, 1)
            if kind == 'errante':
                pygame.draw.circle(mm, (0, 0, 0), (X - 1.5 * k, Y - 0.5 * k), 1.2 * k)
                pygame.draw.circle(mm, (0, 0, 0), (X + 1.5 * k, Y - 0.5 * k), 1.2 * k)

    # ------------------------------------------------------------------ pactos y niveles de Noche (mesa redonda)
    def _cfg_pacts(self):
        if self.cfg.get('daily'):
            return daily_pacts(self.cfg['daily']), 0
        return list(self.cfg.get('pacts', []) or []), int(self.cfg.get('nl', 0) or 0)

    def d_draw_daily_button(self, s, r, hov):
        F = self.F
        on = bool(self.cfg.get('daily'))
        r = pygame.Rect(r)
        pygame.draw.rect(s, (24, 34, 48) if on else ((30, 30, 40) if hov else (18, 18, 26)), r)
        pygame.draw.rect(s, (140, 200, 255) if on else ((120, 140, 170) if hov else (70, 80, 100)), r, 2 if on else 1)
        bx = pygame.Rect(r.x + 12, r.y + 12, 16, 16)
        pygame.draw.rect(s, (12, 14, 20), bx)
        pygame.draw.rect(s, (140, 200, 255), bx, 1)
        if on:
            pygame.draw.lines(s, (200, 230, 255), False, [(bx.x + 3, bx.y + 8), (bx.x + 7, bx.y + 12), (bx.x + 13, bx.y + 3)], 2)
        day = daily_today()
        F.blit(s, 'uib', 'Reto diario', r.x + 38, r.y + 3, (200, 225, 255))
        best = self.save.get('daily', {}).get(day, 0)
        F.blit(s, 'tiny', 'Misma isla y pactos para todos hoy' + (f'  ·  Récord de hoy: {best}' if best else ''), r.x + 38, r.y + 22,
               (170, 185, 210))
        F.blit(s, 'tiny', day, r.right - 10, r.y + 4, (130, 150, 180), 'tr')

    def d_draw_pacts_button(self, s, r, hov):
        F = self.F
        pacts, nl = self._cfg_pacts()
        r = pygame.Rect(r)
        pygame.draw.rect(s, (46, 20, 24) if hov else (26, 12, 16), r)
        pygame.draw.rect(s, (230, 120, 110) if hov else (150, 70, 70), r, 1)
        F.blit(s, 'uib', 'Pactos y Noche', r.x + 14, r.y + 5, (255, 190, 170))
        txt = (f'{len(pacts)} pacto' + ('s' if len(pacts) != 1 else '')) if pacts else 'Sin pactos'
        txt += f'  ·  Noche {ROMAN[nl]}' if nl else '  ·  Noche normal'
        F.blit(s, 'tiny', txt, r.x + 14, r.y + 26, (210, 180, 170))
        F.blit(s, 'uib', f'Ecos x{ecos_mult(pacts, nl):.2f}', r.right - 14, r.y + 13, (255, 220, 150), 'tr')

    def _sub_geom(self):
        return W_ / 2 - 360, H_ / 2 - 300

    def d_sub_buttons(self):
        x0, y0 = self._sub_geom()
        b = {}
        for i, k in enumerate(PACT_ORDER):
            b['p:' + k] = (x0 + 24, y0 + 74 + i * 38, 672, 34)
        yy = y0 + 74 + len(PACT_ORDER) * 38 + 18
        b['nl-'] = (x0 + 24, yy + 26, 40, 40)
        b['nl+'] = (x0 + 236, yy + 26, 40, 40)
        b['ok'] = (x0 + 260, y0 + 538, 200, 44)
        return b

    def d_sub_event(self, ev, host):
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_e, pygame.K_RETURN):
            self.table_sub = False
            return
        if not (ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1):
            return
        for key, r in self.d_sub_buttons().items():
            if not pygame.Rect(r).collidepoint(ev.pos):
                continue
            self.sfx.play('ui')
            if key == 'ok':
                self.table_sub = False
                return
            if not host:
                self.notify('Solo el anfitrión puede elegir pactos y nivel de Noche', (255, 190, 160))
                return
            if self.cfg.get('daily'):
                self.notify('En el reto diario los pactos son fijos', (190, 210, 255))
                return
            pacts, nl = self._cfg_pacts()
            if key.startswith('p:'):
                k = key[2:]
                pacts = [x for x in pacts if x != k] if k in pacts else pacts + [k]
            elif key == 'nl-':
                nl = max(0, nl - 1)
            elif key == 'nl+':
                top = int(self.save.get('noche_max', 0))
                if nl + 1 > top:
                    self.notify(f'Gana una expedición en {"Noche " + ROMAN[nl] if nl else "la Noche normal"} para desbloquear la siguiente',
                                (255, 190, 160))
                    return
                nl = min(NOCHE_MAX, nl + 1)
            self.cfg['pacts'], self.cfg['nl'] = pacts, nl
            self.conn.send({'t': 'cfg', 'pacts': pacts, 'nl': nl})
            return

    def d_draw_sub(self, s):
        F = self.F
        ui.dim(s, 120)
        x0, y0 = self._sub_geom()
        ui.panel(s, pygame.Rect(x0, y0, 720, 600), 245, border=(190, 90, 90), F=F)
        F.blit(s, 'big', 'Pactos y Noche', W_ / 2, y0 + 12, (255, 190, 170), 'tc')
        F.blit(s, 'small', 'Haz la expedición más difícil a cambio de más Ecos', W_ / 2, y0 + 50, (200, 185, 180), 'tc')
        pacts, nl = self._cfg_pacts()
        mpos = pygame.mouse.get_pos()
        bt = self.d_sub_buttons()
        for i, k in enumerate(PACT_ORDER):
            r = pygame.Rect(bt['p:' + k])
            on = k in pacts
            hov = r.collidepoint(mpos)
            pygame.draw.rect(s, (60, 22, 26) if on else ((34, 22, 26) if hov else (20, 14, 18)), r)
            pygame.draw.rect(s, (240, 120, 110) if on else ((170, 110, 100) if hov else (80, 50, 54)), r, 1)
            bx = pygame.Rect(r.x + 10, r.y + 9, 16, 16)
            pygame.draw.rect(s, (16, 10, 12), bx)
            pygame.draw.rect(s, (220, 130, 120), bx, 1)
            if on:
                pygame.draw.lines(s, (255, 210, 190), False, [(bx.x + 3, bx.y + 8), (bx.x + 7, bx.y + 12), (bx.x + 13, bx.y + 3)], 2)
            name, desc, pct, _ = PACTS[k]
            F.blit(s, 'uib', name, r.x + 36, r.y + 7, (255, 215, 200) if on else (220, 200, 195))
            F.blit(s, 'small', desc, r.x + 210, r.y + 9, (210, 190, 185) if on else (160, 145, 145))
            F.blit(s, 'uib', f'+{pct} %', r.right - 12, r.y + 7, (255, 220, 150) if on else (150, 135, 110), 'tr')
        yy = y0 + 74 + len(PACT_ORDER) * 38 + 18
        F.blit(s, 'uib', 'Nivel de Noche', x0 + 24, yy, (220, 180, 255))
        top = int(self.save.get('noche_max', 0))
        for key, d_ in (('nl-', -1), ('nl+', 1)):
            r = pygame.Rect(bt[key])
            ok = (nl > 0) if d_ < 0 else (nl < min(NOCHE_MAX, top))
            pygame.draw.rect(s, (40, 30, 54) if r.collidepoint(mpos) else (22, 16, 30), r)
            pygame.draw.rect(s, (200, 160, 255) if ok else (80, 70, 90), r, 1)
            cx, cy = r.centerx, r.centery
            c = (230, 210, 255) if ok else (90, 80, 100)
            pygame.draw.polygon(s, c, [(cx + 8 * d_, cy), (cx - 6 * d_, cy - 9), (cx - 6 * d_, cy + 9)])
        F.blit(s, 'med', f'Noche {ROMAN[nl]}' if nl else 'Normal', x0 + 150, yy + 46, (240, 220, 255), 'c')
        tx = x0 + 300
        if nl:
            F.blit(s, 'small', NOCHE_LEVELS[nl - 1][1], tx, yy + 28, (220, 205, 240))
            F.blit(s, 'tiny', ('y todo lo de los niveles anteriores  ·  ' if nl > 1 else '') + f'+{nl * 10} % de Ecos', tx, yy + 50,
                   (170, 155, 190))
        else:
            F.blit(s, 'small', 'Sin modificadores.', tx, yy + 28, (200, 190, 210))
        if top < NOCHE_MAX:
            F.blit(s, 'tiny', f'Desbloqueada hasta Noche {ROMAN[top]}' if top else 'Gana una expedición para desbloquear la Noche I',
                   tx, yy + 68, (150, 140, 160))
        r = pygame.Rect(bt['ok'])
        pygame.draw.rect(s, (50, 40, 28) if r.collidepoint(mpos) else (26, 20, 16), r)
        pygame.draw.rect(s, (255, 220, 150), r, 1)
        F.blit(s, 'uib', f'Hecho  ·  Ecos x{ecos_mult(pacts, nl):.2f}', r.centerx, r.centery, (255, 235, 200), 'c')

    def draw_d_runinfo(self, s):
        pacts, nl = self.dmods
        if self.hub or (not pacts and not nl):
            return
        txt = ([f'Noche {ROMAN[nl]}'] if nl else []) + [PACTS[k][0] for k in pacts if k in PACTS]
        self.F.blit(s, 'tiny', '  ·  '.join(txt), W_ / 2, 68, (230, 150, 140), 'tc')

    # ------------------------------------------------------------------ herrero (D5)
    def d_on_pev(self, pe):
        if pe[0] == 'npc':
            nid, k, q = pe[1], pe[2], pe[3]
            if len(pe) > 4 and self.npc_dlg is None:
                return True
            if self.npc_dlg is None or self.npc_dlg.get('nid') != nid:
                known = self.save.get('npcs', {}).get(k, 0)
                N = NPCS[k]
                self.npc_dlg = {'nid': nid, 'k': k, 'q': q, 'line': self.rng.choice(N['known'] if known else N['lines'])}
                self.sfx.play('ui', 0.6)
            else:
                if q and self.npc_dlg['q'] and q['st'] == 3 and self.npc_dlg['q']['st'] == 2:
                    self.npc_dlg['line'] = NPCS[k]['thanks']
                self.npc_dlg['q'] = q
            self.lmb = self.rmb = False
            return True
        if pe[0] == 'smith':
            if self.smith is None:
                self.sfx.play('chest', 0.6)
                self.smith = {'sid': pe[1], 'c': pe[2], 'sel': 0, 'line': self.rng.choice(SMITH_LINES)}
            else:
                self.smith['c'] = pe[2]
            self.lmb = self.rmb = False
            return True
        return False

    def draw_d_smiths(self, s, ox, oy, lights, glows):
        t = self.t
        for sid, mx, my in self.smiths:
            sx, sy = mx - ox, my - oy
            if not (-90 < sx < W_ + 90 and -90 < sy < H_ + 90):
                continue
            ax, ay = sx + 22, sy + 2
            pygame.draw.ellipse(s, (0, 0, 0), (ax - 20, ay + 6, 40, 10))
            pygame.draw.polygon(s, (70, 72, 80), [(ax - 18, ay - 8), (ax + 16, ay - 8), (ax + 10, ay - 2), (ax - 12, ay - 2)])
            pygame.draw.rect(s, (55, 56, 64), (ax - 7, ay - 2, 12, 10))
            pygame.draw.line(s, (150, 150, 160), (ax - 18, ay - 8), (ax + 16, ay - 8), 2)
            fx = sx - 26
            pygame.draw.rect(s, (60, 46, 40), (fx - 10, sy - 6, 20, 18), border_radius=3)
            fl = 0.6 + 0.4 * math.sin(t * 9 + sid)
            pygame.draw.circle(s, mix((255, 90, 20), (255, 220, 120), fl), (fx, sy - 6), 6)
            glows.append((mx - 26, my - 6, 34, (255, 110, 30)))
            lights.append((mx - 10, my, 200, (255, 150, 80)))
            face = math.atan2(self.py - my, self.px - mx)
            gfx.draw_humanoid(s, sx, sy, face, (80, 70, 66), (160, 110, 80), 'bandido', t, 1.1, None, None, False, False)
            k = (t * 1.4 + sid) % 1.0
            hy = sy - 10 - (abs(math.sin(k * math.pi)) * 10)
            pygame.draw.line(s, (90, 70, 50), (sx + 8, sy - 4), (ax, hy), 3)
            pygame.draw.rect(s, (150, 150, 160), (ax - 5, hy - 4, 10, 7))
            if k > 0.95 and self.rng.random() < 0.5:
                self.parts.burst(mx + 22, my - 8, 5, (255, 200, 100), 120, 0.3, 2, 0, 300, 1)
            self.F.blit(s, 'small', 'Herrera', sx, sy + 22, (255, 170, 110), 'tc')

    def d_smith_prompt(self, x, y):
        for sid, mx, my in self.smiths:
            if (mx - x) ** 2 + (my - y) ** 2 < 80 ** 2:
                return '[E] Hablar con la herrera'
        return None

    def smith_event(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_e):
            self.smith = None
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for r, act in self.smith_rects:
                if pygame.Rect(r).collidepoint(ev.pos):
                    if act == 'close':
                        self.smith = None
                    elif act[0] == 'sel':
                        self.smith['sel'] = act[1]
                        self.sfx.play('ui')
                    else:
                        self.pending_ev.append(['smith', self.smith['sid']] + list(act))
                        self.sfx.play('ui')
                    break

    def draw_smith(self, s, me):
        F = self.F
        S = self.smith
        R = self.smith_rects = []
        mpos = pygame.mouse.get_pos()
        ui.dim(s, 170)
        x0, y0, w_, h_ = 110, 60, W_ - 220, H_ - 120
        ui.panel(s, pygame.Rect(x0, y0, w_, h_), 240, border=(220, 130, 80))
        F.blit(s, 'big', 'Fragua de la herrera', x0 + 20, y0 + 10, (255, 190, 140))
        F.blit(s, 'small', S['line'], x0 + 22, y0 + 54, (190, 175, 160))
        ru = me['ru']
        F.blit(s, 'uib', f"◈ {ru} runas", x0 + w_ - 20, y0 + 18, (255, 214, 120), 'tr')
        F.blit(s, 'tiny', '[Esc] cerrar', x0 + w_ - 20, y0 + 44, (160, 150, 140), 'tr')
        c = S['c']
        ws = me['ws']

        def button(rect, text, act, enabled=True, col=(255, 240, 210), key='small'):
            hov = pygame.Rect(rect).collidepoint(mpos) and enabled
            pygame.draw.rect(s, (60, 40, 28) if hov else (22, 17, 20), rect)
            pygame.draw.rect(s, (255, 170, 110) if hov else shade((220, 140, 90), 0.6 if enabled else 0.3), rect, 1)
            F.blit(s, key, text, rect[0] + rect[2] / 2, rect[1] + rect[3] / 2, col if enabled else (110, 100, 95), 'c')
            if enabled:
                R.append((rect, act))
        # armas
        F.blit(s, 'uib', 'Tus armas', x0 + 20, y0 + 84, (255, 200, 150))
        sel = S['sel'] if S['sel'] < 3 and ws[S['sel']] else next((i for i in range(3) if ws[i]), 0)
        for i in range(3):
            w = ws[i]
            r = pygame.Rect(x0 + 20, y0 + 110 + i * 74, 470, 66)
            on = i == sel
            pygame.draw.rect(s, (44, 30, 26) if on else (24, 20, 24), r)
            pygame.draw.rect(s, RARITY_COLORS[w['r']] if w else (60, 56, 60), r, 2 if on else 1)
            if not w:
                F.blit(s, 'small', f'{i + 1}. (vacío)', r.x + 12, r.y + 24, (120, 110, 105))
                continue
            s.blit(gfx.weapon_icon(w['c'], 52, w['r'], w['e']), (r.x + 7, r.y + 7))
            F.blit(s, 'ui', w['n'], r.x + 68, r.y + 6, RARITY_COLORS[w['r']])
            F.blit(s, 'tiny', f"{RARITY_NAMES[w['r']]}  ·  Daño {w['d']:.0f}" + (f"  ·  {ELEM_NAMES[w['e']]}" if w['e'] else ''),
                   r.x + 68, r.y + 28, (200, 190, 180))
            F.blit(s, 'tiny', '   '.join(f"+{v}{STAT_NAMES[k]}" for k, v in w['a']) or 'Sin atributos', r.x + 68, r.y + 45, (170, 200, 170))
            R.append((r, ('sel', i)))
        # servicios sobre el arma elegida
        w = ws[sel] if sel < 3 else None
        yy = y0 + 340
        F.blit(s, 'uib', 'Reforjar atributos', x0 + 20, yy, (255, 200, 150))
        F.blit(s, 'tiny', 'Nuevos atributos al azar, algo mejores.', x0 + 20, yy + 22, (170, 160, 150))
        cost = c['reforge'][sel] if w else None
        if cost is None:
            F.blit(s, 'tiny', 'No disponible para esta arma', x0 + 490, yy + 6, (130, 120, 110), 'tr')
        else:
            button((x0 + 360, yy, 130, 32), f'◈ {cost}', ('reforge', sel), ru >= cost, (255, 214, 120), 'uib')
        yy += 60
        F.blit(s, 'uib', 'Infundir elemento', x0 + 20, yy, (255, 200, 150))
        cost = c['infuse'][sel] if w else None
        if cost is None:
            F.blit(s, 'tiny', 'Esta arma no admite otro elemento', x0 + 490, yy + 6, (130, 120, 110), 'tr')
        else:
            F.blit(s, 'tiny', f'◈ {cost} cada uno · sustituye el elemento actual', x0 + 20, yy + 22, (170, 160, 150))
            for j, el in enumerate(ELEMENTS):
                r = (x0 + 20 + j * 78, yy + 42, 72, 30)
                okk = ru >= cost and w['e'] != el
                button(r, ELEM_NAMES[el], ('infuse', sel, el), okk, ELEM_COLORS[el], 'tiny')
        # fundición
        fx = x0 + 530
        F.blit(s, 'uib', 'Fundir dos armas', fx, y0 + 84, (255, 200, 150))
        for j, ln in enumerate(ui_wrap('Dos armas de la misma clase y rareza se funden en una de la rareza siguiente.', F.f['tiny'], w_ - 560)):
            F.blit(s, 'tiny', ln, fx, y0 + 108 + j * 15, (170, 160, 150))
        yy = y0 + 148
        if not c['fuse']:
            F.blit(s, 'small', 'Ahora no llevas dos armas iguales.', fx, yy + 8, (140, 130, 125))
        for i, j, cost in c['fuse']:
            a, b = ws[i], ws[j]
            if not a or not b:
                continue
            r = pygame.Rect(fx, yy, w_ - 550, 84)
            pygame.draw.rect(s, (26, 20, 24), r)
            pygame.draw.rect(s, RARITY_COLORS[min(4, a['r'] + 1)], r, 1)
            s.blit(gfx.weapon_icon(a['c'], 40, a['r'], a['e']), (r.x + 8, r.y + 8))
            F.blit(s, 'big', '+', r.x + 62, r.y + 26, (220, 210, 200), 'c')
            s.blit(gfx.weapon_icon(b['c'], 40, b['r'], b['e']), (r.x + 76, r.y + 8))
            F.blit(s, 'big', '→', r.x + 136, r.y + 26, (255, 210, 150), 'c')
            s.blit(gfx.weapon_icon(a['c'], 48, a['r'] + 1, a['e']), (r.x + 156, r.y + 4))
            F.blit(s, 'small', f"{WEAPON_CATS[a['c']]['name']} {RARITY_NAMES[a['r'] + 1].lower()}", r.x + 214, r.y + 10,
                   RARITY_COLORS[a['r'] + 1])
            F.blit(s, 'tiny', f'Ranuras {i + 1} y {j + 1}', r.x + 214, r.y + 32, (170, 160, 150))
            button((r.right - 140, r.y + 46, 128, 30), f'◈ {cost}', ('fuse', i, j), ru >= cost, (255, 214, 120), 'uib')
            yy += 92
        pygame.draw.circle(s, (240, 220, 170), mpos, 8, 1)
        pygame.draw.circle(s, (255, 255, 255), mpos, 2)

    # ------------------------------------------------------------------ bestiario (D13)
    def _jgeom(self):
        return 90, 40, W_ - 180, H_ - 80

    def _jtabs(self):
        x0, y0, w_, h_ = self._jgeom()
        return {'gestas': (x0 + w_ - 300, y0 + 14, 135, 32), 'best': (x0 + w_ - 158, y0 + 14, 135, 32)}

    def d_journal_tabs_event(self, ev):
        J = self.journal
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_TAB:
            J['tab'] = 'best' if J.get('tab') != 'best' else 'gestas'
            J['scroll'] = 0
            self.sfx.play('ui')
            return True
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for k, r in self._jtabs().items():
                if pygame.Rect(r).collidepoint(ev.pos):
                    if J.get('tab', 'gestas') != k:
                        J['tab'] = k
                        J['scroll'] = 0
                        self.sfx.play('ui')
                    return True
        return False

    def d_draw_journal_tabs(self, s):
        cur = self.journal.get('tab', 'gestas')
        mpos = pygame.mouse.get_pos()
        for k, r in self._jtabs().items():
            r = pygame.Rect(r)
            on = k == cur
            hov = r.collidepoint(mpos)
            pygame.draw.rect(s, (60, 46, 26) if on else ((36, 30, 26) if hov else (20, 17, 22)), r)
            pygame.draw.rect(s, (255, 220, 150) if on else (130, 110, 80), r, 2 if on else 1)
            self.F.blit(s, 'uib' if on else 'ui', 'Gestas' if k == 'gestas' else 'Bestiario', r.centerx, r.centery,
                        (255, 235, 190) if on else (190, 175, 150), 'c')
        x0, y0, w_, h_ = self._jgeom()
        self.F.blit(s, 'tiny', '[Tab] cambiar página', x0 + w_ - 30, y0 + h_ - 26, (150, 140, 130), 'tr')

    def d_bestiary_event(self, ev):
        J = self.journal
        n = len(bestiary_pages())
        page = J.get('bp', 0)
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_ESCAPE, pygame.K_e):
                self.journal = None
            elif ev.key in (pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT, pygame.K_d):
                J['bp'] = (page + 1) % n
            elif ev.key in (pygame.K_UP, pygame.K_w, pygame.K_LEFT, pygame.K_a):
                J['bp'] = (page - 1) % n
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button in (4, 5):
            J['bp'] = (page + (1 if ev.button == 5 else -1)) % n
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for i, r in enumerate(getattr(self, '_bp_rects', [])):
                if pygame.Rect(r).collidepoint(ev.pos):
                    J['bp'] = i
                    self.sfx.play('ui')

    def _bestiary_portrait(self, s, kind, cx, cy, known):
        from client import View
        tmp = pygame.Surface((100, 50), pygame.SRCALPHA)
        v = View(50 + 10000, 30 + 10000, [0, kind, 0, 0, 1, 1, 0, 0, 0, 0, 1])
        v.face = math.pi / 2 + 0.35 * math.sin(self.t * 0.6)
        v.mv = 1.0
        r = ENEMIES[kind]['r']
        k = 2 if r <= 18 else (1.5 if r <= 26 else 1)
        self.draw_enemy(tmp, v, 10000, 10000, [], [])
        if not known:
            m = pygame.mask.from_surface(tmp)
            tmp = m.to_surface(setcolor=(10, 8, 14, 255), unsetcolor=(0, 0, 0, 0))
        big = pygame.transform.scale(tmp, (int(100 * k), int(50 * k)))
        s.blit(big, (cx - 50 * k, cy - 30 * k))
        if not known:
            self.F.blit(s, 'big', '?', cx, cy - 4, (90, 80, 100), 'c')

    def d_draw_bestiary(self, s):
        F = self.F
        ui.dim(s, 170)
        x0, y0, w_, h_ = self._jgeom()
        ui.panel(s, pygame.Rect(x0, y0, w_, h_), 242)
        B = self.save.get('best', {})
        pages = bestiary_pages()
        J = self.journal
        page = J.get('bp', 0) % len(pages)
        allk = [k for _, ks in pages for k in ks]
        reg = sum(1 for k in allk if B.get(k, 0) > 0)
        full = len(self.save.get('bpages', []))
        F.blit(s, 'big', 'Bestiario', x0 + 30, y0 + 14, (255, 225, 160))
        F.blit(s, 'small', f'Registrados {reg}/{len(allk)}   ·   Páginas completas {full}/{len(pages)}   ·   '
                           f'Con {BESTIARY_LORE_KILLS} bajas descubres su historia y su debilidad; completa una página: +{BESTIARY_PAGE_ECOS} Ecos',
               x0 + 30, y0 + 58, (210, 200, 185))
        # índice de páginas
        R = self._bp_rects = []
        mpos = pygame.mouse.get_pos()
        for i, (title, ks) in enumerate(pages):
            r = pygame.Rect(x0 + 20, y0 + 92 + i * 52, 230, 46)
            R.append(r)
            on = i == page
            done = title in self.save.get('bpages', [])
            nk = sum(1 for k in ks if B.get(k, 0) >= BESTIARY_LORE_KILLS)
            pygame.draw.rect(s, (52, 40, 26) if on else ((32, 28, 26) if r.collidepoint(mpos) else (20, 18, 22)), r)
            pygame.draw.rect(s, (255, 215, 140) if on else ((200, 170, 90) if done else (80, 70, 66)), r, 2 if on else 1)
            F.blit(s, 'small', title, r.x + 10, r.y + 5, (255, 230, 180) if on else (210, 200, 185))
            pygame.draw.rect(s, (14, 12, 14), (r.x + 10, r.y + 28, 150, 7))
            pygame.draw.rect(s, (230, 190, 90) if done else (150, 130, 90), (r.x + 10, r.y + 28, 150 * nk / len(ks), 7))
            F.blit(s, 'tiny', f'{nk}/{len(ks)}' + ('  ✓' if done else ''), r.x + 170, r.y + 25, (230, 210, 160) if done else (170, 160, 150))
        # fichas
        title, ks = pages[page]
        nc = 4 if len(ks) <= 8 else 5
        cw, ch = (200, 250) if nc == 4 else (158, 250)
        gx = x0 + 270
        for i, k in enumerate(ks):
            cx = gx + (i % nc) * (cw + 8)
            cy = y0 + 92 + (i // nc) * (ch + 8)
            n = B.get(k, 0)
            known = n > 0
            lore = n >= self.d_lore_kills()
            r = pygame.Rect(cx, cy, cw, ch)
            pygame.draw.rect(s, (28, 24, 26) if known else (16, 14, 18), r)
            pygame.draw.rect(s, (200, 170, 100) if lore else ((120, 105, 85) if known else (60, 54, 60)), r, 1)
            old = s.get_clip()
            s.set_clip(pygame.Rect(cx + 2, cy + 2, cw - 4, 96))
            pygame.draw.rect(s, (36, 32, 30) if known else (20, 18, 22), (cx + 2, cy + 2, cw - 4, 96))
            self._bestiary_portrait(s, k, cx + cw / 2, cy + 64, known)
            s.set_clip(old)
            e = ENEMIES[k]
            nm = e['n'] if known else '???'
            F.blit(s, 'uib' if F.f['uib'].size(nm)[0] <= cw - 16 else 'small', nm, cx + 10, cy + 102 if F.f['uib'].size(nm)[0] <= cw - 16 else cy + 105,
                   (255, 225, 170) if known else (130, 120, 120))
            F.blit(s, 'tiny', f'Bajas: {n}' if known else 'Derrota a uno para registrarlo', cx + 10, cy + 123,
                   (190, 180, 160) if known else (120, 110, 110))
            if not lore:
                if known:
                    F.blit(s, 'tiny', f'Historia a las {self.d_lore_kills()} bajas', cx + 10, cy + 140, (130, 120, 115))
                continue
            yy = cy + 142
            for ln in ui_wrap(ENEMY_LORE.get(k, ''), F.f['tiny'], cw - 20)[:4]:
                F.blit(s, 'tiny', ln, cx + 10, yy, (210, 200, 185))
                yy += 14
            yy += 3
            ee = e.get('elem', '')
            if ee:
                wk = WEAKNESS.get(ee)
                txt = (f'Débil: {ELEM_NAMES.get(wk, wk)}  ·  ' if wk else '') + f'Resiste: {ELEM_NAMES.get(ee, ee)}'
                F.blit(s, 'tiny', txt, cx + 10, yy, ELEM_COLORS.get(wk or ee, (220, 220, 220)))
                yy += 15
            elif e.get('undead'):
                F.blit(s, 'tiny', 'Débil: Sagrado (x1,5)', cx + 10, yy, ELEM_COLORS['sagrado'])
                yy += 15
            for ln in ui_wrap(ENEMY_TIPS.get(k) or ENEMY_TIPS.get(e['ai'], ''), F.f['tiny'], cw - 20)[:3]:
                F.blit(s, 'tiny', ln, cx + 10, yy, (160, 200, 170))
                yy += 14
        F.blit(s, 'tiny', 'Flechas o rueda: cambiar de bioma   ·   [Esc] cerrar', x0 + 30, y0 + h_ - 26, (150, 140, 130))

    # ------------------------------------------------------------------ señales y gestos (D19)
    def d_ping_key(self, key):
        if self.hub and key != pygame.K_z:
            return
        mx, my = self.mouse_world
        if key == pygame.K_t:
            self.pending_ev.append(['ping', 'ayuda', 0, 0])
        elif key == pygame.K_z:
            self.pending_ev.append(['ping', 'vamos', 0, 0])
        else:
            kind = 'aqui'
            best = 55 ** 2
            for v in self.ents.values():
                if v.d[8] & 128:
                    continue
                d2 = (v.x - mx) ** 2 + (v.y - my) ** 2
                if d2 < best:
                    best, kind, mx, my = d2, 'enemigo', v.x, v.y
            if kind == 'aqui':
                for l in self.loot or ():
                    lx, ly = l[1], l[2]
                    if (lx - mx) ** 2 + (ly - my) ** 2 < 40 ** 2:
                        kind, mx, my = 'botin', lx, ly
                        break
            self.pending_ev.append(['ping', kind, round(mx), round(my)])

    def d_share_mark(self):
        mk = getattr(self, 'map_mark', None)
        if self.hub:
            return
        if mk:
            self.pending_ev.append(['ping', 'marca', round(mk[0]), round(mk[1])])
        else:
            self.pending_ev.append(['ping', 'quitar', 0, 0])

    def _pinger(self, pid):
        if pid == self.myid:
            return 'Tú', shade(self.my_col(), 1.1)
        v = self.others.get(pid)
        if v is None:
            return '?', (220, 220, 220)
        ch = v.d[6]
        return v.d[10], CHARACTERS[ch]['col'] if ch in CHARACTERS else (220, 220, 220)

    def d_on_ping(self, ev):
        _, pid, kind, x, y = ev[:5]
        if self.mode == 'pvp' and pid != self.myid:
            return
        if kind in ('marca', 'quitar'):
            self.pings = [q for q in self.pings if not (q[0] == pid and q[1] == 'marca')]
            if kind == 'quitar' or pid == self.myid:
                return
        name, col = self._pinger(pid)
        if kind == 'vamos':
            self.float_text(x, y - 46, f'{name}: ¡Vamos!' if pid != self.myid else '¡Vamos!', PINGS['vamos'][1], 'uib', -24, 2.0)
            self.sfx.play('lvl', 0.25)
            return
        self.pings = [q for q in self.pings if not (q[0] == pid and q[1] != 'marca')] + [[pid, kind, x, y, self.t]]
        self.sfx.play('bell' if kind == 'ayuda' else 'ui', 0.5 if kind == 'ayuda' else 0.7)
        if pid != self.myid and kind != 'marca':
            self.notify(f'{name}: {PINGS[kind][0]}', PINGS[kind][1])

    def _ping_alive(self):
        self.pings = [q for q in self.pings if self.t - q[4] < PINGS[q[1]][2]]
        return self.pings

    def draw_d_pings(self, s, ox, oy):
        if not self.pings or self.hub:
            return
        t = self.t
        F = self.F
        for pid, kind, x, y, t0 in self._ping_alive():
            txt, col, life = PINGS[kind]
            age = t - t0
            name, pc = self._pinger(pid)
            sx, sy = x - ox, y - oy
            if -20 < sx < W_ + 20 and -20 < sy < H_ + 20:
                if age < 0.6:
                    rr = 10 + age / 0.6 * 60
                    pygame.draw.circle(s, col, (sx, sy), rr, 2)
                pygame.draw.circle(s, col, (sx, sy), 9 + 2 * math.sin(t * 6), 2)
                by = sy - 34 - 4 * math.sin(t * 3)
                pygame.draw.polygon(s, (0, 0, 0), [(sx - 9, by - 9), (sx + 9, by - 9), (sx, by + 4)])
                pygame.draw.polygon(s, col, [(sx - 7, by - 8), (sx + 7, by - 8), (sx, by + 2)])
                F.blit(s, 'small', txt if pid == self.myid else f'{name}: {txt}', sx, by - 28, col, 'tc')
            else:
                a = math.atan2(sy - H_ / 2, sx - W_ / 2)
                m = 46
                k = min((W_ / 2 - m) / max(1e-6, abs(math.cos(a))), (H_ / 2 - m - 70) / max(1e-6, abs(math.sin(a))))
                ex, ey = W_ / 2 + math.cos(a) * k, H_ / 2 + math.sin(a) * k
                pts = [(ex + math.cos(a) * 14, ey + math.sin(a) * 14), (ex + math.cos(a + 2.5) * 10, ey + math.sin(a + 2.5) * 10),
                       (ex + math.cos(a - 2.5) * 10, ey + math.sin(a - 2.5) * 10)]
                pygame.draw.polygon(s, (0, 0, 0), [(px_ + 1, py_ + 1) for px_, py_ in pts])
                pygame.draw.polygon(s, col, pts)
                dist = math.hypot(x - self.px, y - self.py) / TILE
                F.blit(s, 'tiny', f'{txt} · {dist:.0f} m', ex - math.cos(a) * 18, ey - math.sin(a) * 18, col, 'c')

    def draw_d_map_pings(self, mm, f, ox, oy, k):
        for pid, kind, x, y, t0 in self.pings:
            col = PINGS[kind][1]
            X, Y = x * f - ox, y * f - oy
            r = (4 + 1.5 * math.sin(self.t * 6)) * k
            pygame.draw.circle(mm, (0, 0, 0), (X, Y), r + 1.5 * k)
            pygame.draw.circle(mm, col, (X, Y), r)

    # ------------------------------------------------------------------ clima (D17)
    def d_wx_local(self):
        if self.wx in ('lluvia', 'tormenta'):
            b = self.gm.biome_at(self.px, self.py)
            if b in WX_BIOME:
                return WX_BIOME[b][0]
        return self.wx

    def _fog_surf(self, col, inner, amax):
        key = (col, inner, amax)
        f = self._fogs.get(key)
        if f is None:
            sw, sh = W_ // 4, H_ // 4
            f = pygame.Surface((sw, sh), pygame.SRCALPHA)
            for yy in range(sh):
                for xx in range(sw):
                    d = math.hypot(xx - sw / 2, (yy - sh / 2) * 1.3) * 4
                    a = max(0.0, min(1.0, (d - inner) / 380))
                    f.set_at((xx, yy), (*col, int(amax * a ** 0.8)))
            f = pygame.transform.smoothscale(f, (W_, H_))
            self._fogs[key] = f
        return f

    def draw_d_wx(self, s):
        if self.hub or self.wx == 'despejado':
            self.rain = []
            return
        w = self.d_wx_local()
        R = self.rng
        dt = 1 / 60
        if w in ('lluvia', 'tormenta', 'ventisca', 'arena', 'ceniza'):
            n = {'lluvia': 110, 'tormenta': 170, 'ventisca': 160, 'arena': 130, 'ceniza': 90}[w]
            while len(self.rain) < n:
                self.rain.append([R.uniform(-100, W_ + 100), R.uniform(-H_, 0), R.uniform(0.7, 1.3)])
            del self.rain[n:]
            if w in ('lluvia', 'tormenta'):
                vx, vy, col, L = -120, 900, (170, 190, 220), 16
            elif w == 'ventisca':
                vx, vy, col, L = -520, 260, (240, 245, 255), 6
            elif w == 'arena':
                vx, vy, col, L = -700, 80, (220, 180, 120), 10
            else:
                vx, vy, col, L = -30, 90, (90, 84, 84), 3
            for d in self.rain:
                d[0] += vx * dt * d[2]
                d[1] += vy * dt * d[2]
                if d[1] > H_ + 20 or d[0] < -120:
                    d[0], d[1] = R.uniform(0, W_ + 300), R.uniform(-60, -10) if w not in ('arena', 'ventisca') else R.uniform(0, H_)
                    if w in ('arena', 'ventisca'):
                        d[0] = W_ + R.uniform(0, 100)
                x, y = d[0], d[1]
                k = L * d[2]
                if w == 'ceniza':
                    pygame.draw.circle(s, col, (x, y), 2)
                else:
                    pygame.draw.line(s, col, (x, y), (x + vx / 900 * k, y + vy / 900 * k), 1)
                if w in ('lluvia', 'tormenta') and R.random() < 0.004:
                    self.parts.add(x + self.ox, y + self.oy, 0, -20, 0.2, 2, (190, 210, 240), 1)
        if w == 'tormenta':
            s.fill((205, 205, 220), special_flags=pygame.BLEND_MULT)
            if R.random() < 0.002:
                self.sflash = [0.15, 0.15, (120, 120, 140)]
                self.sfx.play('bolt', 0.3)
        elif w == 'lluvia':
            s.fill((228, 230, 240), special_flags=pygame.BLEND_MULT)
        elif w == 'ceniza':
            s.fill((215, 200, 195), special_flags=pygame.BLEND_MULT)
        if w == 'niebla':
            s.blit(self._fog_surf((150, 155, 170), 160, 230), (0, 0))
        elif w == 'arena':
            s.blit(self._fog_surf((190, 150, 100), 220, 200), (0, 0))
        elif w == 'ventisca':
            s.blit(self._fog_surf((220, 228, 240), 260, 170), (0, 0))

    def draw_d_wx_hud(self, s):
        if self.hub or self.wx == 'despejado' or self.over:
            return
        w = self.d_wx_local()
        if w in WEATHERS:
            name, _, eff, _ = WEATHERS[w]
        else:
            b = next(v for v in WX_BIOME.values() if v[0] == w)
            name, eff = b[1], b[2]
        y = 82 if (self.dmods[0] or self.dmods[1]) else 68
        self.F.blit(s, 'tiny', f'{name}: {eff}', W_ / 2, y, (180, 200, 225), 'tc')

    # ------------------------------------------------------------------ obras del Bastión (D16)
    def d_lore_kills(self):
        return 5 if 'biblioteca' in self.save.get('obras', []) else BESTIARY_LORE_KILLS

    def draw_d_station(self, s, poi, sx, sy, lights, glows):
        if poi['k'] != 'obras':
            return False
        t = self.t
        shadow_r = pygame.Rect(sx - 30, sy + 6, 60, 16)
        pygame.draw.ellipse(s, (0, 0, 0), shadow_r)
        pygame.draw.rect(s, (90, 70, 50), (sx - 28, sy - 4, 56, 14), border_radius=2)
        pygame.draw.rect(s, (210, 200, 170), (sx - 24, sy - 14, 48, 12))
        for i in range(3):
            pygame.draw.line(s, (90, 110, 170), (sx - 20 + i * 4, sy - 12), (sx - 6 + i * 10, sy - 4), 1)
        face = math.atan2(self.py - poi['y'], self.px - poi['x'])
        gfx.draw_humanoid(s, sx + 34, sy - 6, face, (120, 90, 60), (230, 190, 110), 'bandido', t, 1.1, None, None, False, False)
        lights.append((poi['x'], poi['y'], 200, (255, 210, 150)))
        n = len(self.save.get('obras', []))
        self.F.blit(s, 'small', 'Maestra de obras', sx + 10, sy + 24, (255, 210, 150), 'tc')
        self.F.blit(s, 'tiny', f'{n}/{len(OBRAS)} obras', sx + 10, sy + 42, (210, 190, 160), 'tc')
        return True

    def draw_d_obras(self, s, ox, oy, lights, glows):
        built = self.save.get('obras', [])
        if not built:
            return
        t = self.t
        for k in built:
            if k not in OBRAS:
                continue
            tx, ty = OBRAS[k][3]
            x, y = tx * TILE + 16, ty * TILE + 16
            sx, sy = x - ox, y - oy
            if not (-160 < sx < W_ + 160 and -160 < sy < H_ + 160):
                continue
            if k == 'jardin':
                pygame.draw.circle(s, (90, 90, 100), (sx, sy), 46)
                pygame.draw.circle(s, (60, 110, 170), (sx, sy), 40)
                for i in range(3):
                    rr = (t * 22 + i * 13) % 40
                    pygame.draw.circle(s, (150, 200, 240), (sx, sy), int(rr), 1)
                pygame.draw.circle(s, (200, 200, 210), (sx, sy), 9)
                for i in range(12):
                    a = i / 12 * TAU
                    pygame.draw.circle(s, [(230, 90, 120), (250, 220, 120), (200, 140, 255)][i % 3],
                                       (sx + math.cos(a) * 58, sy + math.sin(a) * 58), 4)
                glows.append((x, y, 70, (80, 140, 220)))
            elif k == 'taller':
                pygame.draw.rect(s, (70, 56, 50), (sx - 40, sy - 24, 34, 40), border_radius=4)
                fl = 0.6 + 0.4 * math.sin(t * 8)
                pygame.draw.rect(s, mix((255, 90, 20), (255, 220, 120), fl), (sx - 32, sy - 6, 18, 14))
                pygame.draw.polygon(s, (70, 72, 80), [(sx + 4, sy - 4), (sx + 40, sy - 4), (sx + 32, sy + 4), (sx + 12, sy + 4)])
                pygame.draw.rect(s, (55, 56, 64), (sx + 16, sy + 4, 12, 12))
                glows.append((x - 23, y, 40, (255, 110, 30)))
                lights.append((x - 23, y, 220, (255, 150, 80)))
            elif k == 'establo':
                pygame.draw.rect(s, (80, 60, 44), (sx - 60, sy - 34, 120, 60))
                pygame.draw.rect(s, (120, 90, 60), (sx - 60, sy - 34, 120, 60), 3)
                for i in range(3):
                    pygame.draw.line(s, (120, 90, 60), (sx - 60 + i * 40, sy - 34), (sx - 60 + i * 40, sy + 26), 2)
                gfx.draw_horse(s, sx, sy - 4, math.sin(t * 0.4) * 0.3, t, moving=False, k=1.0)
                glows.append((x, y - 4, 40, (90, 235, 225)))
            elif k == 'capilla':
                pygame.draw.rect(s, (90, 86, 100), (sx - 26, sy - 30, 52, 50))
                pygame.draw.polygon(s, (70, 64, 84), [(sx - 32, sy - 30), (sx + 32, sy - 30), (sx, sy - 58)])
                pygame.draw.rect(s, (40, 30, 50), (sx - 8, sy, 16, 20))
                pygame.draw.line(s, (230, 210, 160), (sx, sy - 74), (sx, sy - 56), 3)
                pygame.draw.line(s, (230, 210, 160), (sx - 7, sy - 68), (sx + 7, sy - 68), 3)
                if self.rng.random() < 0.15:
                    self.parts.add(x + self.rng.uniform(-20, 20), y - 20, 0, -30, 1.2, 3, (190, 170, 255), 1)
                glows.append((x, y - 10, 50, (150, 120, 255)))
            elif k == 'observatorio':
                pygame.draw.circle(s, (70, 66, 80), (sx, sy), 24)
                a = -0.8 + 0.2 * math.sin(t * 0.3)
                ex, ey = sx + math.cos(a) * 40, sy + math.sin(a) * 40
                pygame.draw.line(s, (170, 140, 80), (sx, sy), (ex, ey), 8)
                pygame.draw.circle(s, (200, 220, 255), (ex, ey), 5)
                for i in range(5):
                    b = t * 0.5 + i * 1.3
                    pygame.draw.circle(s, (230, 230, 255), (sx + math.cos(b) * 34, sy - 30 + math.sin(b) * 10), 1)
            elif k == 'biblioteca':
                for i in range(4):
                    bx = sx - 60 + i * 36
                    pygame.draw.rect(s, (80, 56, 40), (bx, sy - 20, 30, 36))
                    for j in range(3):
                        for b_ in range(5):
                            pygame.draw.rect(s, [(150, 40, 40), (40, 90, 150), (60, 120, 60), (170, 140, 60)][(i + j + b_) % 4],
                                             (bx + 3 + b_ * 5, sy - 17 + j * 11, 4, 9))
            elif k == 'murallas':
                for dx in (-190, 190):
                    tx_ = sx + dx
                    pygame.draw.rect(s, (80, 78, 90), (tx_ - 22, sy - 60, 44, 70))
                    for j in range(4):
                        pygame.draw.rect(s, (80, 78, 90), (tx_ - 22 + j * 12, sy - 70, 8, 10))
                    pygame.draw.rect(s, (150, 40, 60), (tx_ - 8, sy - 50, 16, 30))
                    lights.append((x + dx, y - 40, 160, (255, 180, 120)))
                    fl = 0.5 + 0.5 * math.sin(t * 9 + dx)
                    pygame.draw.circle(s, mix((255, 120, 40), (255, 220, 120), fl), (tx_, sy - 14), 4)

    def obras_event(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_e):
            self.obras_menu = False
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for r, act in self.obras_rects:
                if pygame.Rect(r).collidepoint(ev.pos):
                    if act == 'close':
                        self.obras_menu = False
                    else:
                        k = act[1]
                        cost = OBRAS[k][2]
                        built = self.save.setdefault('obras', [])
                        if k in built:
                            return
                        if self.save['ecos'] < cost:
                            self.sfx.play('ui', 0.5)
                            self.notify(f'No tienes suficientes {meta.CURRENCY}', (255, 150, 150))
                            return
                        self.save['ecos'] -= cost
                        built.append(k)
                        meta.save(self.save)
                        self.send_meta()
                        self.sfx.play('lvl', 0.8)
                        self.notify(f'Obra terminada: {OBRAS[k][0]}', (255, 210, 150))
                        tx, ty = OBRAS[k][3]
                        self.parts.burst(tx * TILE + 16, ty * TILE + 16, 40, (255, 220, 150), 260, 1.0, 4, 0, -60, 1)
                    break

    def draw_obras(self, s):
        F = self.F
        R = self.obras_rects = []
        mpos = pygame.mouse.get_pos()
        ui.dim(s, 170)
        x0, y0, w_, h_ = W_ / 2 - 400, H_ / 2 - 290, 800, 580
        ui.panel(s, pygame.Rect(x0, y0, w_, h_), 242, border=(220, 170, 110))
        F.blit(s, 'big', 'Obras del Bastión', x0 + 24, y0 + 12, (255, 215, 160))
        F.blit(s, 'small', '«Cada piedra que pongamos aquí es una noche más que resistimos.»', x0 + 26, y0 + 54, (200, 185, 165))
        F.blit(s, 'uib', f"{self.save['ecos']} {meta.CURRENCY}", x0 + w_ - 24, y0 + 20, (200, 170, 255), 'tr')
        F.blit(s, 'tiny', '[Esc] cerrar', x0 + w_ - 24, y0 + 46, (150, 140, 130), 'tr')
        built = self.save.get('obras', [])
        for i, k in enumerate(OBRA_ORDER):
            name, desc, cost, _ = OBRAS[k]
            r = pygame.Rect(x0 + 24, y0 + 84 + i * 68, w_ - 48, 60)
            done = k in built
            hov = r.collidepoint(mpos)
            pygame.draw.rect(s, (40, 34, 24) if done else ((32, 28, 30) if hov else (20, 18, 22)), r)
            pygame.draw.rect(s, (220, 180, 100) if done else (110, 95, 80), r, 1)
            F.blit(s, 'uib', name, r.x + 16, r.y + 8, (255, 225, 170) if done else (220, 205, 190))
            F.blit(s, 'small', desc, r.x + 16, r.y + 32, (200, 190, 175) if done else (170, 160, 150))
            br = pygame.Rect(r.right - 150, r.y + 14, 136, 32)
            if done:
                F.blit(s, 'uib', 'Construida', br.centerx, br.centery, (200, 230, 160), 'c')
            else:
                ok = self.save['ecos'] >= cost
                hb = br.collidepoint(mpos)
                pygame.draw.rect(s, (50, 40, 60) if hb else (24, 20, 30), br)
                pygame.draw.rect(s, (200, 170, 255) if ok else (90, 80, 100), br, 1)
                F.blit(s, 'uib', f'{cost} {meta.CURRENCY}', br.centerx, br.centery, (220, 200, 255) if ok else (120, 110, 130), 'c')
                R.append((br, ('build', k)))
        pygame.draw.circle(s, (240, 220, 170), mpos, 8, 1)

    # ------------------------------------------------------------------ catacumbas y trampas (D3)
    def d_srv_time(self):
        return getattr(self, 'srv_tm', 0.0) + (self.t - getattr(self, 'srv_tm_at', self.t))

    def draw_d_traps(self, s, ox, oy):
        traps = getattr(self.gm, 'traps', None)
        if not traps:
            return
        T = self.d_srv_time()
        F = self.F
        for c in self.gm.catas:
            dx, dy = c['door']
            sx, sy = dx - ox, dy - oy
            if -200 < sx < W_ + 200 and -200 < sy < H_ + 200:
                F.blit(s, 'small', 'Catacumbas', sx, sy + 18, (200, 190, 170), 'tc')
        ups = self.__dict__.setdefault('_trap_up', {})
        for i, tr in enumerate(traps):
            sx, sy = tr['x'] - ox, tr['y'] - oy
            if not (-40 < sx < W_ + 40 and -40 < sy < H_ + 40):
                continue
            per, win = TRAP_TIMING[tr['k']]
            ph = (T + tr['off']) % per
            k = tr['k']
            if k == 'pinchos':
                up_now = ph >= per - win
                if up_now and not ups.get(i):
                    self.sfx.play('spike', 0.5, tr['x'], tr['y'])
                ups[i] = up_now
                pygame.draw.rect(s, (40, 36, 40, 255), (sx - 15, sy - 15, 30, 30))
                pygame.draw.rect(s, (80, 74, 70, 255), (sx - 15, sy - 15, 30, 30), 2)
                up = ph >= per - win
                warn = per - win - 0.45 <= ph < per - win
                for i in range(3):
                    for j in range(3):
                        px_, py_ = sx - 9 + i * 9, sy - 9 + j * 9
                        if up:
                            pygame.draw.polygon(s, (220, 220, 230, 255), [(px_ - 3, py_ + 3), (px_ + 3, py_ + 3), (px_, py_ - 7)])
                        else:
                            pygame.draw.circle(s, (12, 10, 14, 255) if not warn else (120, 60, 40, 255), (px_, py_), 2)
            elif k == 'flechas':
                a = tr['a']
                pygame.draw.rect(s, (30, 26, 30, 255), (sx - 18, sy - 7, 10, 14))
                pygame.draw.rect(s, (110, 100, 90, 255), (sx - 18, sy - 7, 10, 14), 1)
                if per - ph < 0.4:
                    pygame.draw.circle(s, (255, 120, 80, 255), (sx - 13, sy), 3)
            else:
                a = tr['a']
                pygame.draw.circle(s, (50, 40, 36, 255), (sx, sy - 10), 9)
                pygame.draw.circle(s, (120, 90, 60, 255), (sx, sy - 10), 9, 2)
                if per - ph < 0.6:
                    f = 1 - (per - ph) / 0.6
                    pygame.draw.circle(s, (255, int(120 + 100 * f), 40, 255), (sx, sy - 10), int(3 + 4 * f))

    # ------------------------------------------------------------------ zonas especiales (D4)
    def d_zone_check(self):
        """Aviso al entrar en una zona especial."""
        cur = None
        for z in getattr(self.gm, 'zones', ()):
            if (self.px - z['x']) ** 2 + (self.py - z['y']) ** 2 < z['r'] ** 2:
                cur = z['id']
                if getattr(self, 'zone_in', None) != cur:
                    name, desc, col = ZONE_INFO[z['k']]
                    self.notify(name, col)
                    if z['id'] not in self.__dict__.setdefault('zone_seen', set()):
                        self.zone_seen.add(z['id'])
                        self.notify(desc, shade(col, 0.85))
                break
        self.zone_in = cur

    def draw_d_zones(self, s, ox, oy, top=False):
        zs = getattr(self.gm, 'zones', None)
        if not zs:
            return
        if not top:
            self.d_zone_check()
        t = self.t
        F = self.F
        ST = getattr(self, 'zst', {})
        for z in zs:
            sx, sy = z['x'] - ox, z['y'] - oy
            R = z['r']
            if not (-R - 200 < sx < W_ + R + 200 and -R - 200 < sy < H_ + R + 200):
                continue
            st = ST.get(z['id'], [0, 0, 0, 3])
            col = ZONE_INFO[z['k']][2]
            k = z['k']
            if top:
                if k == 'coliseo':
                    rr = R * 0.3
                    # gradas con espectadores fantasma
                    for i in range(48):
                        a = i / 48 * TAU
                        for ring in (1.07, 1.14):
                            px_, py_ = sx + math.cos(a) * R * ring, sy + math.sin(a) * R * ring
                            if min(abs(math.cos(a)), abs(math.sin(a))) < 0.12:
                                continue
                            bob = math.sin(t * (6 if st[1] == 1 else 1.5) + i * 1.7 + ring * 9) * (3 if st[1] == 1 else 1)
                            g = (170, 190, 230) if st[1] == 1 else (110, 118, 140)
                            pygame.draw.ellipse(s, shade(g, 0.7), (px_ - 6, py_ + bob - 2, 12, 14))
                            pygame.draw.circle(s, g, (px_, py_ + bob - 6), 5)
                            if st[1] == 1 and (i + int(ring * 10)) % 3 == 0:
                                pygame.draw.line(s, g, (px_ + 4, py_ + bob - 2), (px_ + 7, py_ + bob - 12 - abs(bob) * 2), 2)
                    if st[1] == 0:
                        F.blit(s, 'small', 'Pisa el círculo para empezar la prueba', sx, sy + rr + 8, (230, 200, 150), 'tc')
                    elif st[1] == 1:
                        F.blit(s, 'uib', f'Oleada {st[2] + 1}/3', sx, sy - rr - 26, (255, 210, 140), 'tc')
                continue
            if k == 'coliseo':
                rr = R * 0.3
                c = mix((120, 90, 50), (255, 160, 80), 0.5 + 0.5 * math.sin(t * 4)) if st[1] == 1 else (120, 96, 60)
                pygame.draw.circle(s, c, (sx, sy), rr, 3)
                pygame.draw.circle(s, (100, 80, 50), (sx, sy), rr * 0.55, 2)
                for i in range(8):
                    a = i / 8 * TAU
                    pygame.draw.line(s, (100, 80, 50), (sx + math.cos(a) * rr * 0.55, sy + math.sin(a) * rr * 0.55),
                                     (sx + math.cos(a) * rr, sy + math.sin(a) * rr), 2)
            elif k == 'torre':
                sealed = st[1] < 2
                for (cx, cy) in z['crys']:
                    if sealed:
                        a_ = 0.5 + 0.5 * math.sin(t * 3 + cx)
                        pygame.draw.line(s, mix((120, 90, 220), (230, 200, 255), a_), (cx - ox, cy - oy), (sx, sy), 2)
                rr = 34
                pygame.draw.circle(s, (60, 50, 90), (sx, sy), rr + 6)
                pygame.draw.circle(s, (170, 140, 255) if sealed else (90, 80, 110), (sx, sy), rr + 6, 2)
                for i in range(6):
                    a = i / 6 * TAU + (t * 0.6 if sealed else 0)
                    b = a + TAU / 3
                    pygame.draw.line(s, (200, 170, 255) if sealed else (110, 100, 130),
                                     (sx + math.cos(a) * rr, sy + math.sin(a) * rr), (sx + math.cos(b) * rr, sy + math.sin(b) * rr), 1)
                if sealed:
                    add_glow(s, sx, sy, 70, (120, 90, 220))
                    F.blit(s, 'small', 'Sello arcano', sx, sy + rr + 10, (210, 190, 255), 'tc')
            elif k == 'hundida':
                for (ix, iy) in z.get('isles', ()):
                    for i in range(2):
                        rr_ = 60 + ((t * 20 + i * 30 + ix) % 60)
                        pygame.draw.circle(s, (120, 180, 210), (ix - ox, iy - oy), rr_, 1)
            elif k == 'setas':
                gold = z.get('gold', ())
                gl = st[3] if len(st) > 3 and isinstance(st[3], list) else [1] * len(gold)
                for j, (gx, gy) in enumerate(z['giants']):
                    X, Y = gx - ox, gy - oy
                    pygame.draw.ellipse(s, (20, 16, 24), (X - 30, Y + 6, 60, 18))
                    pygame.draw.rect(s, (220, 210, 190), (X - 8, Y - 30, 16, 40), border_radius=5)
                    pul = 1 + 0.04 * math.sin(t * 2 + j)
                    cap = pygame.Rect(0, 0, 76 * pul, 40 * pul)
                    cap.center = (X, Y - 34)
                    pygame.draw.ellipse(s, (150, 70, 180), cap)
                    pygame.draw.ellipse(s, (200, 120, 230), cap, 2)
                    for q in range(5):
                        a = q * 1.3 + j
                        pygame.draw.circle(s, (240, 210, 250), (X + math.cos(a) * 22, Y - 36 + math.sin(a) * 9), 4)
                    if self.rng.random() < 0.06:
                        self.parts.add(gx + self.rng.uniform(-30, 30), gy - 40, 0, -15, 2.0, 3, (200, 150, 240), 0)
                for j, (gx, gy) in enumerate(gold):
                    on = j < len(gl) and gl[j]
                    X, Y = gx - ox, gy - oy
                    if not on:
                        pygame.draw.rect(s, (110, 100, 80), (X - 3, Y - 4, 6, 8))
                        continue
                    pygame.draw.rect(s, (230, 220, 190), (X - 3, Y - 8, 6, 12))
                    pygame.draw.ellipse(s, (255, 210, 80), (X - 12, Y - 18, 24, 14))
                    pygame.draw.ellipse(s, (255, 250, 200), (X - 12, Y - 18, 24, 14), 1)
                    add_glow(s, X, Y - 10, 30, (255, 200, 80))

    # ------------------------------------------------------------------ personajes y encargos (D18)
    def d_npc_prompt(self, x, y):
        for npc in getattr(self.gm, 'npcs', ()):
            if (npc['x'] - x) ** 2 + (npc['y'] - y) ** 2 < 85 ** 2:
                N = NPCS[npc['k']]
                return f"[E] Hablar con {N['name']}"
        return None

    def draw_d_npcs(self, s, ox, oy, lights, glows):
        npcs = getattr(self.gm, 'npcs', None)
        if not npcs:
            return
        t = self.t
        qby = {q[0]: q for q in self.nquests}
        for npc in npcs:
            sx, sy = npc['x'] - ox, npc['y'] - oy
            if not (-80 < sx < W_ + 80 and -80 < sy < H_ + 80):
                continue
            N = NPCS[npc['k']]
            face = math.atan2(self.py - npc['y'], self.px - npc['x'])
            pygame.draw.ellipse(s, (0, 0, 0), (sx - 14, sy + 6, 28, 10))
            gfx.draw_humanoid(s, sx, sy, face, N['col'], N['col2'], N['style'], t * 0.3, 1.1, N['wpn'], face + 0.5, False, False)
            lights.append((npc['x'], npc['y'], 170, (255, 210, 160)))
            self.F.blit(s, 'small', N['name'], sx, sy + 20, (240, 220, 180), 'tc')
            self.F.blit(s, 'tiny', N['title'], sx, sy + 37, (190, 175, 150), 'tc')
            q = qby.get(npc['id'])
            mark = None
            if q is None:
                mark = None
            elif q[2] == 2:
                mark = ('?', (255, 220, 90))
            if q is None and npc['id'] not in getattr(self, 'npc_spoken', set()):
                mark = ('!', (255, 220, 90))
            if mark:
                bob = math.sin(t * 3) * 3
                self.F.blit(s, 'big', mark[0], sx, sy - 58 + bob, mark[1], 'tc')
                glows.append((npc['x'], npc['y'] - 44, 26, mark[1]))
        # objetos de los encargos de entrega
        for q in self.nquests:
            if q[6]:
                x, y = q[6]
                sx, sy = x - ox, y - oy
                if -40 < sx < W_ + 40 and -40 < sy < H_ + 40:
                    bob = math.sin(t * 2.5) * 3
                    pygame.draw.ellipse(s, (0, 0, 0), (sx - 10, sy + 4, 20, 8))
                    pygame.draw.rect(s, (150, 110, 70), (sx - 9, sy - 12 + bob, 18, 14), border_radius=3)
                    pygame.draw.rect(s, (230, 200, 130), (sx - 9, sy - 12 + bob, 18, 14), 1, border_radius=3)
                    pygame.draw.line(s, (200, 60, 60), (sx, sy - 12 + bob), (sx, sy + 2 + bob), 2)
                    glows.append((x, y - 6, 34, (255, 220, 120)))

    def npc_event(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_e):
            self.npc_dlg = None
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for r, act in self.npc_rects:
                if pygame.Rect(r).collidepoint(ev.pos):
                    if act == 'close':
                        self.npc_dlg = None
                    else:
                        self.pending_ev.append(['npc', self.npc_dlg['nid'], act])
                        self.sfx.play('ui', 0.6)
                        if act == 'accept':
                            self.npc_dlg = None
                    break

    def draw_npc_dlg(self, s):
        D = self.npc_dlg
        if not D:
            return
        self.__dict__.setdefault('npc_spoken', set()).add(D['nid'])
        F = self.F
        N = NPCS[D['k']]
        q = D['q']
        R = self.npc_rects = []
        mpos = pygame.mouse.get_pos()
        x0, y0, w_, h_ = W_ / 2 - 360, H_ - 300, 720, 250
        ui.panel(s, pygame.Rect(x0, y0, w_, h_), 236, border=(210, 180, 120))
        # retrato
        pr = pygame.Rect(x0 + 18, y0 + 18, 140, 160)
        pygame.draw.rect(s, (30, 26, 24), pr)
        pygame.draw.rect(s, (140, 120, 90), pr, 1)
        tmp = pygame.Surface((70, 80), pygame.SRCALPHA)
        gfx.draw_humanoid(tmp, 35, 77, math.pi / 2 - 0.3, N['col'], N['col2'], N['style'], self.t * 0.3, 1.45, N['wpn'], math.pi / 2 + 0.5, False, False)
        s.blit(pygame.transform.scale(tmp, (140, 160)), pr.topleft)
        known = self.save.get('npcs', {}).get(D['k'], 0)
        F.blit(s, 'sub', N['name'], x0 + 176, y0 + 16, (255, 225, 170))
        F.blit(s, 'small', N['title'] + (f'   ·   encargos cumplidos: {known}' if known else ''), x0 + 178, y0 + 46, (200, 180, 150))
        yy = y0 + 76
        for ln in ui_wrap('«' + D['line'] + '»', F.f['ui'], w_ - 200)[:3]:
            F.blit(s, 'ui', ln, x0 + 178, yy, (235, 225, 210))
            yy += 22
        yy += 6
        btns = []
        if q is None:
            F.blit(s, 'small', 'No tiene ningún encargo para ti ahora.', x0 + 178, yy, (170, 160, 150))
        else:
            st = q['st']
            col = (255, 215, 120)
            if st == 0:
                F.blit(s, 'uib', 'Encargo: ' + q['desc'], x0 + 178, yy, col)
                F.blit(s, 'small', 'Recompensa: runas para todo el grupo, botín y +40 Ecos al acabar la expedición.', x0 + 178, yy + 24, (190, 180, 160))
                btns = [('accept', 'Aceptar'), ('close', 'Ahora no')]
            elif st == 1:
                prog = f"  ({q['have']}/{q['n']})" if q['n'] > 1 else ''
                F.blit(s, 'uib', 'En curso: ' + q['desc'] + prog, x0 + 178, yy, col)
                btns = [('close', 'Seguir')]
            elif st == 2:
                F.blit(s, 'uib', '¡Encargo cumplido! ' + q['desc'], x0 + 178, yy, (170, 240, 150))
                btns = [('claim', 'Entregar'), ('close', 'Luego')]
            else:
                F.blit(s, 'uib', 'Encargo entregado. ¡Gracias!', x0 + 178, yy, (170, 240, 150))
                btns = [('close', 'Adiós')]
        if not btns:
            btns = [('close', 'Adiós')]
        bx = x0 + w_ - 20
        for act, label in reversed(btns):
            r = pygame.Rect(0, 0, 150, 38)
            r.bottomright = (bx, y0 + h_ - 16)
            bx -= 162
            hov = r.collidepoint(mpos)
            pygame.draw.rect(s, (60, 48, 36) if hov else (34, 28, 24), r)
            pygame.draw.rect(s, (230, 190, 120) if act != 'close' else (130, 115, 95), r, 1)
            F.blit(s, 'uib', label, r.centerx, r.centery, (255, 230, 180) if act != 'close' else (210, 200, 185), 'c')
            R.append((r, act))
        F.blit(s, 'tiny', '[Esc] cerrar', x0 + 178, y0 + h_ - 30, (150, 140, 130))
        pygame.draw.circle(s, (240, 220, 170), mpos, 8, 1)

    def d_quests_hud_h(self):
        return 26 + 16 * min(4, len(self.nquests)) if self.nquests and not self.hub else 0

    def draw_d_quests_hud(self, s, y):
        if not self.nquests or self.hub:
            return y
        F = self.F
        x = W_ - 14
        F.blit(s, 'small', 'Encargos', x, y, (230, 200, 140), 'tr')
        y += 20
        for q in self.nquests[:4]:
            N = NPCS[q[1]]
            done = q[2] == 2
            txt = (f"Vuelve con {N['name']}" if done else q[5] + (f'  {q[3]}/{q[4]}' if q[4] > 1 else ''))
            F.blit(s, 'tiny', txt, x, y, (170, 240, 150) if done else (220, 210, 190), 'tr')
            y += 16
        return y + 6

    # ------------------------------------------------------------------ música y ambiente
    AMB_BIOME = {0: 'mar', 1: 'mar', 2: 'viento', 3: 'bosque', 4: 'cienaga', 5: 'desierto', 6: 'nieve', 7: 'volcan', 8: 'cristal',
                 9: 'necro', 10: 'viento'}
    AMB_WX = {'lluvia': 'lluvia', 'tormenta': 'tormenta', 'ventisca': 'nieve', 'arena': 'desierto', 'ceniza': 'volcan'}

    def audio_update(self, dt):
        """Coloca al oyente y elige música y ambiente (cada medio segundo)."""
        sf = self.sfx
        sf.listener = (self.px, self.py)
        self._aud_t = getattr(self, '_aud_t', 0.0) - dt
        if self._aud_t > 0:
            return
        self._aud_t = 0.5
        if getattr(self, 'story', False):
            self.story_audio()
            return
        gm = self.gm
        ph = self.storm[9] if self.storm else 'explora'
        dg = gm.dungeons and gm.in_dungeon(self.px, self.py)
        boss = None
        for v in self.ents.values():
            d = v.d
            if d[8] & 4 and d[8] & 2048 and not d[8] & 32768 and (v.x - self.px) ** 2 + (v.y - self.py) ** 2 < 1300 ** 2:
                boss = d[1]
                break
        if self.hub:
            mus = 'bastion'
        elif boss:
            mus = 'final' if boss in FINALS else 'jefe'
        elif ph in ('noche', 'final') or dg:
            mus = 'noche'
        else:
            mus = 'dia'
        sf.music(mus, 0.85 if mus in ('dia', 'bastion') else 1.0)
        if self.hub:
            sf.ambient('hoguera', None, 0.6)
            return
        if dg:
            sf.ambient('cripta', None, 0.8)
            return
        b = gm.biome_at(self.px, self.py)
        wx = self.AMB_WX.get(self.d_wx_local())
        if wx and wx == self.AMB_BIOME.get(b):
            wx = None
        sf.ambient(self.AMB_BIOME.get(b, 'viento'), wx, 0.55 if wx else 0.8, 0.9)
