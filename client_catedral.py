# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-e): la Catedral de la Llama Velada en el cliente (mixin de GameClient). Datos en catedral.py.

- Las rejas abiertas se aplican a la capa 'catedral' del mapa (me['ct']).
- Los avisos de [E]: las rejas, el libro de la sacristía, los santos de cera y de piedra y el rastrillo de atrás.
- La reja de la sacristía que se abre con la llave de Bastian.
"""
import catedral as CT
from server_catedral import LOOKS


class CatedralUI:
    def ct_opened(self):
        return set(self.me.get('ct') or []) if self.story else set()

    def ct_sync(self):
        if not self.story or 'ct' not in self.me:
            return
        key = tuple(self.me.get('ct') or [])
        if key == getattr(self, '_ct_key', None) and getattr(self, '_ct_gm', None) is self.gm:
            return
        self._ct_key, self._ct_gm = key, self.gm
        self.over_refresh(self.gm.set_over(CT.cells(set(key)), 'catedral'))

    def ct_pts(self):
        if getattr(self, '_ct_pts', None) is None:
            self._ct_pts = {ch: CT.px(ch) for ch in LOOKS}
        return self._ct_pts

    def ct_prompt(self, x, y):
        if not self.story:
            return None
        best, bd = None, 62 ** 2
        for ch, pts in self.ct_pts().items():
            for (qx, qy) in pts:
                d2 = (qx - x) ** 2 + (qy - y) ** 2
                if d2 < bd:
                    best, bd = ch, d2
        if best is None:
            return None
        op = self.ct_opened()
        if best == 'D':
            if 'sacristia' in op:
                return None
            jd = self.me.get('jd') or []
            return '[E] Abrir la sacristía con la llave de Bastian' if 'bastian' in jd else '[E] Mirar la reja'
        if best == 'Q':
            return None if 'atras' in op else '[E] Mirar el rastrillo'
        return {'V': '[E] Mirar la reja', 'J': '[E] Leer el libro', 'Z': '[E] Mirar el santo',
                'S': '[E] Mirar las estatuas'}[best]

    def ct_pev(self, pe):
        if pe[1] == 'txt' and pe[2] in CT.LOOK:
            self.ca_say(*CT.LOOK[pe[2]])

    def ct_ev(self, ev):
        if ev[1] == 'sacristia':
            self.sfx.play('crush', 0.5)
            self.parts.burst(ev[2], ev[3], 12, (150, 140, 130), spd=90, life=0.7, size=3)
            self.notify('La llave de Bastian abre la sacristía. Al fondo, una escalera baja hacia el calor', (230, 200, 160))
