# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-e): la Catedral de la Llama Velada en el cliente (mixin de GameClient). Datos en catedral.py.

- Las puertas abiertas se aplican a la capa 'catedral' del mapa (me['ct']).
- Los avisos de [E]: la Puerta Grande, las rejas, el rastrillo de atrás y lo que se mira (catedral.LOOKS).
- La Puerta Grande que se abre desde el Nártex y la reja de la sacristía que se abre con la llave de Bastian.
"""
import catedral as CT
from server_catedral import door_pts, FLOOR_MARKS, from_side

LOOK_PROMPT = {'libro': '[E] Leer el libro', 'pedidos': '[E] Leer el libro', 'herejes': '[E] Leer el libro',
               'santos': '[E] Mirar las estatuas', 'santo': '[E] Mirar el santo', 'camas': '[E] Mirar las camas',
               'celda': '[E] Mirar la mesa', 'moldes': '[E] Mirar el molde', 'organo': '[E] Mirar el órgano',
               'campanas': '[E] Mirar las campanas', 'nombres': '[E] Mirar la pared', 'tinas': '[E] Mirar la tina',
               'sangre': '[E] Mirar los barriles', 'lucan': '[E] Leer la carta', 'tilo': '[E] Mirar el santo',
               'hueco': '[E] Mirar el molde', 'viejos': '[E] Mirar el carro', 'coro': '[E] Mirar el altar',
               'altar': '[E] Mirar el altar'}
DOOR_PROMPT = {'servicio': ('[E] Descorrer el cerrojo', '[E] Mirar la portezuela'),
               'osario': ('[E] Descorrer el pasador', '[E] Mirar la reja')}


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
            self._ct_pts = door_pts()
            self._ct_looks = CT.look_pts()
        return self._ct_pts

    def ct_prompt(self, x, y):
        if not self.story:
            return None
        pts = self.ct_pts()
        best, bd, bq = None, 62 ** 2, None
        for (key, qx, qy) in self._ct_looks:
            d2 = (qx - x) ** 2 + (qy - y) ** 2
            if d2 < bd:
                best, bd, bq = 'look:' + key, d2, (qx, qy)
        for ch, ps in pts.items():
            for (qx, qy) in ps:
                d2 = (qx - x) ** 2 + (qy - y) ** 2
                if d2 < bd:
                    best, bd, bq = ch, d2, (qx, qy)
        if best is None:
            return None
        if best.startswith('look:'):
            return LOOK_PROMPT.get(best[5:], '[E] Mirar')
        op = self.ct_opened()
        if best == 'R':
            if 'puerta' in op:
                return None
            return '[E] Quitar la tranca' if x > bq[0] + 8 else '[E] Mirar la puerta'
        if best == 'D':
            if 'sacristia' in op:
                return None
            jd = self.me.get('jd') or []
            return '[E] Abrir la sacristía con la llave de Bastian' if 'bastian' in jd else '[E] Mirar la reja'
        if best == 'Q':
            return None if 'atras' in op else '[E] Mirar el rastrillo'
        if best == 'V' and 'presbiterio' in op:
            return None
        if best in FLOOR_MARKS:
            k, side = FLOOR_MARKS[best]
            if k in op:
                return None
            return DOOR_PROMPT[k][0 if from_side(side, x, y, *bq) else 1]
        return '[E] Mirar la reja'

    def ct_pev(self, pe):
        if pe[1] == 'txt' and pe[2] == 'tilo' and self.me.get('a2t', 0) >= 2:
            import llama as LL
            self.ca_say(*LL.TILO_VACIO)                  # II-f2: ya no tararea nadie
        elif pe[1] == 'txt' and pe[2] in CT.LOOK:
            self.ca_say(*CT.LOOK[pe[2]])

    def ct_ev(self, ev):
        if ev[1] == 'sacristia':
            self.sfx.play('crush', 0.5)
            self.parts.burst(ev[2], ev[3], 12, (150, 140, 130), spd=90, life=0.7, size=3)
            self.notify('La llave de Bastian abre la sacristía. Al fondo, una escalera baja hacia el calor', (230, 200, 160))
        elif ev[1] == 'abre':
            self.sfx.play('crush', 0.5)
            self.parts.burst(ev[3], ev[4], 12, (120, 110, 100), spd=90, life=0.7, size=3)
            self.notify({'servicio': 'La portezuela se abre: da a la escalera de la sacristía',
                         'osario': 'El pasador cede: el pasadizo sigue hasta el Osario de Lázaro'}[ev[2]], (230, 200, 160))
        elif ev[1] == 'puerta':
            self.sfx.play('crush', 0.6)
            self.parts.burst(ev[2], ev[3], 16, (120, 90, 60), spd=110, life=0.8, size=3)
            self.notify('Quitas la tranca: la Puerta Grande se abre al Atrio', (230, 200, 160))
