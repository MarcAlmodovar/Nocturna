# -*- coding: utf-8 -*-
"""Modo historia, H4f: la Perrera Real en el cliente (mixin de GameClient). Datos en perrera.py.

- El rastrillo del foso abierto se aplica a la capa 'perrera' del mapa (me['pe']).
- Los avisos de [E]: el rastrillo, el libro de la Perrera, la jaula del zapato y el carro de la Cosecha.
- La llave del montero y el foso que se abre.
- El objetivo de arriba para «El perro del Rey» una vez pasado el Ciervo de Musgo.
"""
import perrera as PE
import jefes


class PerreraUI:
    def pe_opened(self):
        return set(self.me.get('pe') or []) if self.story else set()

    def pe_sync(self):
        if not self.story or 'pe' not in self.me:
            return
        key = tuple(self.me.get('pe') or [])
        if key == getattr(self, '_pe_key', None) and getattr(self, '_pe_gm', None) is self.gm:
            return
        self._pe_key, self._pe_gm = key, self.gm
        self.over_refresh(self.gm.set_over(PE.cells(set(key)), 'perrera'))

    def pe_pts(self):
        if getattr(self, '_pe_pts', None) is None:
            self._pe_pts = {ch: PE.px(ch) for ch in 'RLZc'}
        return self._pe_pts

    def pe_prompt(self, x, y):
        if not self.story:
            return None
        best, bd = None, 62 ** 2
        for ch, pts in self.pe_pts().items():
            for (qx, qy) in pts:
                d2 = (qx - x) ** 2 + (qy - y) ** 2
                if d2 < bd:
                    best, bd = ch, d2
        if best is None:
            return None
        if best == 'R':
            if 'foso' in self.pe_opened():
                return None
            return '[E] Abrir el foso con la llave del montero' if self.me.get('pek') else '[E] Mirar el rastrillo'
        return {'L': '[E] Leer el libro', 'Z': '[E] Mirar la jaula', 'c': '[E] Mirar el carro'}[best]

    def pe_pev(self, pe):
        if pe[1] == 'txt' and pe[2] in PE.LOOK:
            self.ca_say(*PE.LOOK[pe[2]])

    def pe_ev(self, ev):
        k = ev[1]
        if k == 'llave':
            self.sfx.play('pickup', 0.7)
            self.notify('Ilario llevaba colgada del cuello la llave del foso', (230, 215, 170))
        elif k == 'foso':
            self.sfx.play('crush', 0.6)
            self.shake = max(self.shake, 6)
            self.parts.burst(ev[2], ev[3], 18, (150, 140, 130), spd=110, life=0.8, size=3)
            self.notify('El rastrillo del foso sube. Abajo, algo arrastra una cadena', (220, 210, 190))

    def pe_goal(self):
        """Lo que toca en la Perrera (después del Ciervo de Musgo)."""
        jd = self.me.get('jd') or []
        if 'lisandro' in jd:
            return None
        a = jefes.ARENAS['foso']
        if 'foso' in self.pe_opened():
            return 'Baja al foso de la Perrera', (a['x'] + a['r'] + 50, a['y'])
        sx, sy = PE.px('c')[0]
        cx, cy = PE.px('4')[0]
        if abs(self.px - cx) < 1200 and abs(self.py - cy) < 1000:
            return 'Busca la llave del foso: la lleva el montero', (cx, cy + 40)
        return 'Entra en la Perrera Real', (sx + 260, sy + 140)
