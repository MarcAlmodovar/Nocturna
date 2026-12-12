# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-g): Aguaclara, la Ciudad hundida, en el cliente (mixin de GameClient). Datos en
hundida.py; servidor en server_hundida.py.

- me['hu'] = [puertas abiertas, fase de la marea, cuánto va de la fase, ¿calma?]: se aplica a la capa 'hundida' del mapa
  (las calles, agua honda con la marea alta; el puerto, somero cuando ha caído la reina).
- Mientras sube o baja, el agua de las calles se oscurece o se aclara poco a poco (hu_draw_tide).
- Los avisos de la marea, las salpicaduras de los ahogados que se hunden y se levantan, y lo que se mira con [E].
"""
import pygame
import hundida as HU
from data import TILE
from server_hundida import DOOR_OF, from_side

LOOK_PROMPT = {'columna': '[E] Mirar en el agua', 'puerta': '[E] Mirar la puerta', 'tablas': '[E] Mirar los tablones',
               'mesa': '[E] Mirar por el hueco', 'mareas': '[E] Leer el libro', 'regla': '[E] Mirar la pared',
               'estatua': '[E] Mirar la estatua', 'gremio': '[E] Leer la carta', 'campana': '[E] Mirar la campana',
               'banquete': '[E] Mirar la mesa', 'orden': '[E] Leer el pergamino', 'diario': '[E] Leer el diario',
               'piedra': '[E] Mirar la piedra', 'trono': '[E] Mirar el trono', 'primeros': '[E] Mirar la escalera'}
DOOR_PROMPT = {'reja': ('[E] Descorrer el pasador', '[E] Mirar la reja'),
               'paseo': ('[E] Abrir la Puerta del Paseo', '[E] Mirar la puerta')}


class HundidaUI:
    def hu_state(self):
        st = self.me.get('hu') if self.story else None
        return st if isinstance(st, list) and len(st) == 4 else None

    def hu_opened(self):
        st = self.hu_state()
        return set(st[0]) if st else set()

    def hu_sync(self):
        st = self.hu_state()
        if st is None:
            return
        calm = bool(st[3])
        key = (frozenset(st[0]), st[1] >= 2 and not calm, calm)
        if key == getattr(self, '_hu_key', None) and getattr(self, '_hu_gm', None) is self.gm:
            return
        self._hu_key, self._hu_gm = key, self.gm
        self.over_refresh(self.gm.set_over(HU.cells(*key), 'hundida'))

    def hu_in_city(self, x, y, m=0):
        if getattr(self, '_hu_rect', None) is None:
            self._hu_rect = HU.rect_px()
        x0, y0, x1, y1 = self._hu_rect
        return x0 - m <= x < x1 + m and y0 - m <= y < y1 + m

    # ------------------------------------------------------------ [E]
    def hu_pts(self):
        if getattr(self, '_hu_pts', None) is None:
            self._hu_pts = {ch: HU.px(ch) for ch in DOOR_OF}
            self._hu_looks = HU.look_pts()
        return self._hu_pts

    def hu_prompt(self, x, y):
        if not self.story or not self.hu_in_city(x, y):
            return None
        pts = self.hu_pts()
        best, bd, bq = None, 62 ** 2, None
        for (key, qx, qy) in self._hu_looks:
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
        k, side = DOOR_OF[best]
        if k in self.hu_opened():
            return None
        return DOOR_PROMPT[k][0 if from_side(side, x, y, *bq) else 1]

    def hu_pev(self, pe):
        if pe[1] == 'txt' and pe[2] in HU.LOOK:
            self.ca_say(*HU.LOOK[pe[2]])
        elif pe[1] == 'arrastra':
            self.notify('La marea te arrastra contra la piedra, hasta la escalera más cercana', (150, 200, 220))

    def hu_ev(self, ev):
        k = ev[1]
        here = self.hu_in_city(self.px, self.py)
        if k == 'sube':
            if here:
                self.sfx.play('splash', 0.6)
                self.notify('Sube la marea. Las calles se van a cubrir: busca una azotea', (150, 200, 220))
        elif k == 'alta':
            if here:
                self.sfx.play('splash', 0.8)
        elif k == 'baja':
            if here:
                self.sfx.play('splash', 0.4)
                self.notify('Baja la marea: las calles de Aguaclara vuelven a verse', (150, 200, 220))
        elif k in ('sink', 'rise'):
            x, y = ev[2], ev[3]
            self.parts.burst(x, y, 14, (170, 210, 220), spd=120, life=0.7, size=3)
            if here and k == 'rise':
                self.sfx.play('splash', 0.3)
        elif k == 'abre':
            self.sfx.play('crush', 0.5)
            self.parts.burst(ev[3], ev[4], 12, (120, 110, 100), spd=90, life=0.7, size=3)
            self.notify({'reja': 'El pasador cede: la Calle Mayor baja derecha a la Puerta del Lago',
                         'paseo': 'La Puerta del Paseo se abre: el Paseo de la Reina va a la Plaza de la Fuente'}[ev[2]],
                        (230, 200, 160))

    # ------------------------------------------------------------ la marea, en el suelo
    def hu_draw_tide(self, s, ox, oy):
        """Mientras la marea sube (o baja), el agua de las calles se oscurece (o se aclara) poco a poco."""
        st = self.hu_state()
        if not st or st[3] or st[1] not in (1, 3):
            return
        if not self.hu_in_city(self.px, self.py, 800):
            return
        f = st[2] / 100.0
        if st[1] == 1:
            col, a = (20, 44, 86), int(40 + 170 * f)            # se oscurece: va a ser agua honda
        else:
            col, a = (44, 96, 138), int(40 + 170 * f)           # se aclara: va a ser agua somera
        if getattr(self, '_hu_tile', None) is None:
            self._hu_tile = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        t = self._hu_tile
        t.fill(col + (a,))
        sw, sh = s.get_size()
        tset = HU.tide_tiles()
        for ty in range(int(oy // TILE), int((oy + sh) // TILE) + 1):
            for tx in range(int(ox // TILE), int((ox + sw) // TILE) + 1):
                if (tx, ty) in tset:
                    s.blit(t, (tx * TILE - ox, ty * TILE - oy))
