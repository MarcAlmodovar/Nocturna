# -*- coding: utf-8 -*-
"""Modo historia, Acto II «La Llama Velada»: la historia de Odo y Garza en el servidor (mixin de World). Datos en llama.py."""
import llama as LL
import mundo
from data import TILE


class LlamaMixin:
    def a2_init(self, st=None):
        self.a2 = st if st in LL.IDX else 'nada'

    def a2_stage(self):
        st = getattr(self, 'a2', 'nada')
        if st == 'nada' and 'lisandro' in getattr(self, 'j_done', ()):
            self.a2 = st = 'odo'              # ha caído el perro del Rey: Odo llega a Brezal
        if LL.IDX[st] < LL.IDX['barcas'] and 'abdon' in getattr(self, 'j_done', ()):
            self.a2 = st = 'barcas'           # han caído los Hermanos Sanguijuela (II-b)
        return st

    def a2_save(self):
        return {'acto2': self.a2_stage()}

    def a2_snap_me(self, p):
        return {'a2': self.a2_stage()}

    def a2_near(self, p, place, r=60):
        x, y = mundo.anchor(place)           # un lugar (PLACES) o un sitio diseñado
        return abs(p.x / TILE - x) < r and abs(p.y / TILE - y) < r

    def a2_action(self, p, a):
        if not (isinstance(a, list) and a and a[0] == 'a2'):
            return False
        st = self.a2_stage()
        if a[1:] == ['odo'] and st == 'odo' and self.a2_near(p, 'brezal'):
            self.a2_set('palafitos')
        elif a[1:] == ['marisma'] and st == 'palafitos' and self.a2_near(p, 'palafitos'):
            self.a2_set('camino')
        elif a[1:] == ['barca'] and st == 'barcas' and self.a2_near(p, 'embarcadero', 30):
            self.a2_set('libro')              # sacas a Pardal de la jaula y te llevas el libro de cargas
        return True

    def a2_set(self, st):
        self.a2 = st
        for q in self.plist():
            q.pev.append(['a2', st])
        self.story_save()
