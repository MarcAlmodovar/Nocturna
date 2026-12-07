# -*- coding: utf-8 -*-
"""Modo historia, H4b: la Bestia del Molino en el servidor (mixin de World). Datos e historia en molino.py."""
import math
import molino as MO
import mundo
from data import TILE


class MolinoMixin:
    def mol_init(self, st=None):
        self.mol = st if st in MO.IDX else 'rumor'

    def mol_stage(self):
        if 'bestia' in getattr(self, 'j_done', ()):
            return 'hecho'
        return getattr(self, 'mol', 'rumor')

    def mol_reached(self, need):
        return MO.IDX[self.mol_stage()] >= MO.IDX.get(need, 0)

    def mol_save(self):
        return {'molino': self.mol_stage()}

    def mol_door(self):
        """La puerta del molino: delante del pie de la torre (marca 'X' del plano de Brezal)."""
        x, y = mundo.place_pt('brezal', 'X')
        return x, y + 26

    def mol_near_door(self, p, r=70):
        dx, dy = self.mol_door()
        return (p.x - dx) ** 2 + (p.y - dy) ** 2 < r * r

    def mol_action(self, p, a):
        if not (isinstance(a, list) and a and a[0] == 'mol'):
            return False
        if a[1:] == ['acepto'] and self.mol_stage() == 'rumor':
            b = mundo.PLACE_BY_KEY['brezal']
            if abs(p.x / TILE - b['x']) < 60 and abs(p.y / TILE - b['y']) < 50:
                self.mol = 'llave'
                p.pev.append(['mol', 'llave'])
                self.story_save()
        return True

    def mol_interact(self, p):
        if not self.mol_near_door(p):
            return False
        st = self.mol_stage()
        if st == 'llave':
            self.mol = 'prado'
            import jefes
            a = jefes.ARENAS['molino']
            self.ev('mol', 'rompe', int(a['x']), int(a['y']))
            self.ev('shake', p.x, p.y, 14)
            self.story_save()
        else:
            p.pev.append(['mol', 'puerta', st])
        return True

    def mol_snap_me(self, p):
        return {'mol': self.mol_stage()}
