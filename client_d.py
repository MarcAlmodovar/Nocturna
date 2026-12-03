# -*- coding: utf-8 -*-
"""Cliente de la fase D: postura, élites con rasgos y demás contenido nuevo (solo dibujo y efectos)."""
import math
import pygame

import ui
from data import *
from contenido_d import *
from gfx import shade, mix, add_glow

TAU = math.tau
W_, H_ = 1280, 720
D_EVENTS = ('pbreak', 'crush', 'shbreak', 'blink', 'wev', 'meteor', 'wave', 'wevok', 'wevfail', 'fade')


class DClient:
    def dc_init(self):
        self.wevs = []
        self.wev_rt = 0.0
        self._beams = {}

    def d_on_snap(self, m):
        if 'wv' in m:
            self.wevs = m['wv']
            self.wev_rt = self.t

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
            self.sfx.play('crit', 0.9)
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
            self.sfx.play('crit', 1.0)
            self.sfx.play('boom', 0.6)
            if math.hypot(x - self.px, y - self.py) < 800:
                self.shake = max(self.shake, 11)
                self.fx_freeze = max(self.fx_freeze, 0.14)
                self.sflash = [0.12, 0.12, (90, 70, 60)]
        elif k == 'shbreak':
            x, y, r = ev[1], ev[2], ev[3]
            P.burst(x, y, 22, (190, 230, 255), 300, 0.6, 4, 0, 200, 3)
            self.float_text(x, y - r - 24, 'Escudo roto', (170, 220, 255), 'small', -40, 1.0)
            self.sfx.play('crit', 0.5)
        elif k == 'wev':
            self.sfx.play('bell', 0.7)
        elif k == 'meteor':
            x, y = ev[1], ev[2]
            self.impacts.append([x, y, self.t, 0.7, (255, 200, 120), 420, 0.3])
            self.impacts.append([x, y, self.t, 0.5, (255, 90, 30), 260, 0.0])
            P.burst(x, y, 60, (255, 160, 60), 520, 1.0, 5, 0, 200, 3)
            P.burst(x, y, 40, (90, 80, 80), 300, 1.6, 6, 0, 60, 3)
            self.sfx.play('boom', 1.0)
            if math.hypot(x - self.px, y - self.py) < 1200:
                self.shake = max(self.shake, 16)
                self.sflash = [0.25, 0.25, (160, 110, 60)]
        elif k == 'wave':
            x, y, n, kind = ev[1], ev[2], ev[3], ev[4]
            self.float_text(x, y - 70, f'Oleada {n}/3', (255, 220, 140) if kind == 'caravana' else (200, 150, 255), 'big', -20, 1.8)
            self.sfx.play('roar', 0.5)
        elif k == 'wevok':
            self.sfx.play('lvl', 0.8)
            P.burst(ev[2], ev[3], 40, (255, 230, 150), 300, 1.0, 4, 0, -60, 1)
        elif k == 'wevfail':
            self.notify(f'{EVENT_NAMES.get(ev[1], "Evento")}: has llegado tarde', (220, 140, 120))
        elif k == 'fade':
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
        self.draw_d_world(s, ox, oy, True)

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
                if st < 2 and k != 'errante':
                    b = self._beam(col)
                    s.blit(b, (sx - 18, sy - 360), special_flags=pygame.BLEND_ADD)
                if k != 'errante':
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

    def draw_d_hud(self, s):
        if not self.wevs or self.over:
            return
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
