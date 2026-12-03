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
D_EVENTS = ('pbreak', 'crush', 'shbreak', 'blink')


class DClient:
    def dc_init(self):
        pass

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
