# -*- coding: utf-8 -*-
"""Modo historia, H4b: la Bestia del Molino en el cliente (mixin de GameClient). Datos e historia en molino.py.

- La opción de Benita («Iré a ver a Ruperto») en su diálogo y las frases de los vecinos según la etapa (vecinos.py, 'by').
- El aviso de la puerta del molino y lo que se ve al usarla.
- La escena al abrir: rugido, temblor, la cámara se va al prado del norte con bandas negras y los gritos de Benita.
- El objetivo arriba y el rombo dorado que marca adónde ir.
"""
import math
import pygame
import molino as MO
import mundo
import jefes
from ui import GOLD

W, H = 1280, 720


class MolinoUI:
    def mol_stage(self):
        return self.me.get('mol', 'rumor') if self.story else None

    def mol_door(self):
        x, y = mundo.place_pt('brezal', 'X')
        return x, y + 26

    # ------------------------------------------------------------ vecinos
    def mol_lines(self, n):
        """Las frases de un vecino según la etapa (si tiene frases para ella)."""
        by = n.get('by') or {}
        st = self.mol_stage()
        lines = by.get(st)
        if lines is None and st == 'hecho':
            lines = by.get('prado')
        key = st if lines is not None else None
        if n.get('_by') != key:
            n['_by'] = key
            n['talks'] = 0
        return lines or n['lines']

    def mol_vc_option(self, n):
        if n.get('k') == 'benita' and self.mol_stage() == 'rumor':
            return ('mol', 'acepto')
        return None

    # ------------------------------------------------------------ puerta y eventos
    def mol_prompt(self, x, y):
        st = self.mol_stage()
        if not st:
            return None
        dx, dy = self.mol_door()
        if (x - dx) ** 2 + (y - dy) ** 2 > 70 ** 2:
            return None
        return {'rumor': '[E] Llamar a la puerta del molino', 'llave': '[E] Abrir el molino con la llave de Benita',
                'prado': '[E] Mirar dentro del molino', 'hecho': '[E] Mirar dentro del molino'}[st]

    def mol_pev(self, pe):
        if pe[1] == 'llave':
            self.notify('Benita te ha dado la llave del molino', (255, 220, 150))
            self.sfx.play('pickup', 0.7)
        elif pe[1] == 'puerta':
            txt = MO.DOOR.get(pe[2])
            if txt:
                self.ca_say('El molino', txt)

    def mol_ev(self, ev):
        if ev[1] == 'rompe':
            ax, ay = ev[2], ev[3]
            self.sfx.play('roar_big', 1.0)
            self.sfx.play('crush', 0.8)
            self.shake = max(self.shake, 16)
            mx, my = mundo.place_pt('brezal', 'X')
            self.parts.burst(mx, my - 90, 60, (236, 230, 214), spd=260, life=1.4, size=5)      # una nube de harina
            self.pr_cam = {'x': ax, 'y': ay, 't': 0.0, 'dur': 6.0}
            self.vc_dlg = None
            for who, text in MO.BREAK:
                self.pr_dlg.append([who, text, 2.6 + len(text) * 0.05])

    # ------------------------------------------------------------ objetivo
    def mol_draw_hud(self, s, ox, oy):
        st = self.mol_stage()
        if st not in MO.GOALS or self.pr_cam or (self.pr() or {}).get('s', 'hecho') != 'hecho':
            return
        fight = any(k == 'molino' and state == 1 for k, state, _ in (self.me.get('ja') or []))
        goal = 'Derrota a la Bestia del Molino' if fight else MO.GOALS[st]
        F = self.F
        tw = F.f['ui'].size(goal)[0] + 46
        bg = pygame.Surface((tw, 30), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 130))
        s.blit(bg, (W / 2 - tw / 2, 10))
        pygame.draw.polygon(s, GOLD, [(W / 2 - tw / 2 + 14, 25), (W / 2 - tw / 2 + 20, 19), (W / 2 - tw / 2 + 26, 25), (W / 2 - tw / 2 + 20, 31)])
        F.blit(s, 'ui', goal, W / 2 + 12, 25, (240, 230, 205), 'c')
        if fight:
            return
        a = jefes.ARENAS['molino']
        gx, gy = self.mol_door() if st == 'llave' else (a['x'], a['y'] + a['r'] - 20)
        sx, sy = gx - ox, gy - oy - 70
        b = 4 * math.sin(self.t * 3)
        if 30 < sx < W - 30 and 60 < sy < H - 60:
            pygame.draw.polygon(s, (60, 40, 10), [(sx, sy + b + 10), (sx - 8, sy + b), (sx, sy + b - 10), (sx + 8, sy + b)])
            pygame.draw.polygon(s, GOLD, [(sx, sy + b + 8), (sx - 6, sy + b), (sx, sy + b - 8), (sx + 6, sy + b)])
