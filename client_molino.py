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
    def vc_beat(self):
        """El momento de la historia en Brezal: las etapas del castillo (castillo.py) y, antes, las del molino."""
        cg = self.cg_stage()
        jd = self.me.get('jd') or []
        a2 = self.a2_stage()
        if a2 and a2 != 'nada':
            return a2                   # Acto II (llama.py): Odo y Garza
        if cg == 'vuelta' and 'lisandro' in jd:
            return 'lisandro'           # H4f: ha caído el perro del Rey
        if cg == 'vuelta' and 'corvina' in jd:
            return 'corvina'            # H4d: ha caído la castellana
        return cg if cg and cg != 'antes' else self.mol_stage()

    # si un vecino no tiene frases para el momento, prueba con estas (y si no, dice las de siempre)
    BEAT_FALL = {'hecho': ['prado'], 'diezmo': ['castillo'], 'castillo': ['diezmo'], 'libres': ['vuelta', 'hecho', 'prado'],
                 'vuelta': ['hecho', 'prado'], 'corvina': ['vuelta', 'hecho', 'prado'],
                 'lisandro': ['corvina', 'vuelta', 'hecho', 'prado'],
                 'odo': ['lisandro', 'corvina', 'vuelta', 'hecho', 'prado'],
                 'palafitos': ['odo', 'lisandro', 'corvina', 'vuelta', 'hecho', 'prado'],
                 'camino': ['palafitos', 'odo', 'lisandro', 'corvina', 'vuelta', 'hecho', 'prado'],
                 'barcas': ['camino', 'palafitos', 'odo', 'lisandro', 'corvina', 'vuelta', 'hecho', 'prado'],
                 'libro': ['barcas', 'camino', 'palafitos', 'odo', 'lisandro', 'corvina', 'vuelta', 'hecho', 'prado']}
    BEAT_FALL['santa'] = ['libro'] + BEAT_FALL['libro']
    BEAT_FALL['atrio'] = ['santa'] + BEAT_FALL['santa']
    BEAT_FALL['martir'] = ['atrio'] + BEAT_FALL['atrio']
    BEAT_FALL['huida'] = ['santa'] + BEAT_FALL['santa']

    def vc_shown(self, n):
        if n.get('after_pro') and self.pr_stage() != 'hecho':
            return False                # Aldren: en el prólogo lo dibuja client_prologo
        if n.get('de_only') and self.de_st(n['de_only'][0]) not in n['de_only'][1]:
            return False                # Acto III: Alondra y Casta, según lo que has hecho (desierto.py)
        b = self.vc_beat()
        if n.get('only') is not None and b not in n['only']:
            return False
        return b not in n.get('hide', ())

    def mol_lines(self, n):
        """Las frases de un vecino según el momento de la historia (si tiene frases para él)."""
        if n.get('by_origen') and self.me.get('a2o'):               # Aldren, después de contarte quién eres (II-f3)
            if n.get('_by') != 'origen':
                n['_by'] = 'origen'
                n['talks'] = 0
                st = dict(n['look_origen'])
                from client_vecinos import _hair
                st['hair_fn'] = _hair(st.pop('hair'))
                n['style'] = st                                          # sin la capucha
                n['face'] = 'aldren_ceniza'
            return n['by_origen']
        if n.get('by_tilo') and self.me.get('a2t', 0) >= 3:      # Ébano, con la cinta de Tilo (II-f2)
            if n.get('_by') != 'tilo':
                n['_by'] = 'tilo'
                n['talks'] = 0
                n['amb'] = n['amb_tilo']
            return n['by_tilo']
        jd = self.me.get('jd') or []
        for boss, lines in (n.get('by_jd') or {}).items():          # después de caer un jefe (Marisma: la reina, II-g)
            if boss in jd:
                if n.get('_by') != 'jd:' + boss:
                    n['_by'] = 'jd:' + boss
                    n['talks'] = 0
                return lines
        by = n.get('by') or {}
        st = self.vc_beat()
        key = st if st in by else next((f for f in self.BEAT_FALL.get(st, ()) if f in by), None)
        if n.get('_by') != key:
            n['_by'] = key
            n['talks'] = 0
        return by[key] if key else n['lines']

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
    def mol_goal(self):
        st = self.mol_stage()
        if st not in MO.GOALS:
            return None
        a = jefes.ARENAS['molino']
        return MO.GOALS[st], (self.mol_door() if st == 'llave' else (a['x'], a['y'] + a['r'] - 20))

    def mol_draw_hud(self, s, ox, oy):
        """El objetivo de la historia después del prólogo (molino.py y castillo.py), con su rombo dorado."""
        if not self.story or self.pr_cam or (self.pr() or {}).get('s', 'hecho') != 'hecho':
            return
        if getattr(self, 'jf_intro', None):     # en la cinemática de un jefe, nada encima
            return
        got = self.qs_tracked_goal()           # la misión que sigues en el Diario (client_misiones.py)
        fight = next((k for k, state, _ in (self.me.get('ja') or []) if state == 1), None)
        if fight:
            D_ = jefes.DEFS[jefes.ARENAS[fight]['boss']]
            got = ('Derrota a ' + (D_['pair_n'][0].lower() + D_['pair_n'][1:] if D_.get('pair_n') else D_['n']), None)
        if not got:
            return
        goal, tgt = got
        F = self.F
        tw = F.f['ui'].size(goal)[0] + 46
        bg = pygame.Surface((tw, 30), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 130))
        s.blit(bg, (W / 2 - tw / 2, 10))
        pygame.draw.polygon(s, GOLD, [(W / 2 - tw / 2 + 14, 25), (W / 2 - tw / 2 + 20, 19), (W / 2 - tw / 2 + 26, 25), (W / 2 - tw / 2 + 20, 31)])
        F.blit(s, 'ui', goal, W / 2 + 12, 25, (240, 230, 205), 'c')
        if not tgt:
            return
        import plantas
        gx, gy = plantas.route_pt((self.px, self.py), tgt)     # en otra planta: la escalera por la que se va
        sx, sy = gx - ox, gy - oy - 70
        b = 4 * math.sin(self.t * 3)
        if 30 < sx < W - 30 and 60 < sy < H - 60:
            pygame.draw.polygon(s, (60, 40, 10), [(sx, sy + b + 10), (sx - 8, sy + b), (sx, sy + b - 10), (sx + 8, sy + b)])
            pygame.draw.polygon(s, GOLD, [(sx, sy + b + 8), (sx - 6, sy + b), (sx, sy + b - 8), (sx + 6, sy + b)])
