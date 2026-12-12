# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-g): Aguaclara, la Ciudad hundida, en el servidor (mixin de World). Datos en hundida.py.

- La marea (hundida.TIDE_T): baja, sube (aviso), alta y baja otra vez. Con la alta, las calles (marca 't') son agua
  honda: se anda por las azoteas y los tablones. A quien pilla en la calle, la marea lo arrastra hasta la escalera más
  cercana. Los ahogados de las calles se hunden con ella y vuelven a levantarse cuando baja. Solo corre mientras hay
  alguien dentro; si no, se queda baja.
- Al caer la Reina Ahogada la marea se queda baja para siempre y el puerto se vacía (hundida.cells, low_for_good).
- La guarnición aparece cuando alguien se acerca (1.300 px); los muertos vuelven al descansar en una gracia.
- La reja de la Calle Mayor y la Puerta del Paseo se abren con [E] desde su lado (el oeste): los atajos. Se guardan.
- [E] en lo que se mira (hundida.LOOKS): texto en el cliente.
"""
import math
import hundida as HU
from data import ENEMIES, TILE

DOOR_OF = {ch: (k, side) for k, (ch, side) in HU.DOORS.items()}


def from_side(side, x, y, qx, qy):
    return {'sur': y > qy + 8, 'norte': y < qy - 8, 'este': x > qx + 8, 'oeste': x < qx - 8}[side]


class HundidaMixin:
    def hu_init(self, st=None):
        st = st if isinstance(st, dict) else {}
        self.hu_open = {d for d in st.get('open', []) if d in HU.DOORS}
        self.hu_seen = bool(st.get('visto'))         # alguien ha entrado ya en la ciudad (el Diario lo apunta)
        self.hu_applied = None
        self.hu_t = 0.0
        self.hu_tide = 0                    # fase de la marea (0 baja, 1 sube, 2 alta, 3 bajando)
        self.hu_tt = 0.0                    # cuánto lleva en esa fase
        self.hu_pts = {ch: HU.px(ch) for ch in DOOR_OF}
        self.hu_looks = HU.look_pts()
        self.hu_gar = HU.garrison()
        tset = HU.tide_tiles()
        self.hu_gtide = [(int(x // TILE), int(y // TILE)) in tset for (_k, x, y) in self.hu_gar]
        self.hu_stairs = [(x * TILE + TILE // 2, y * TILE + TILE // 2) for (x, y) in HU.stair_tops()]
        self.hu_rect = HU.rect_px()
        self.hu_live = {}                   # número de la guarnición -> id del enemigo
        self.hu_dead = set()
        self.hu_apply()

    # ------------------------------------------------------------ estado
    def hu_calm(self):
        """Ha caído la Reina Ahogada: el agua ya no sube."""
        return 'reina' in self.j_done

    def hu_high(self):
        return self.hu_tide >= 2 and not self.hu_calm()

    def hu_apply(self):
        key = (frozenset(self.hu_open), self.hu_high(), self.hu_calm())
        if key != self.hu_applied:
            self.hu_applied = key
            self.gm.set_over(HU.cells(*key), 'hundida')

    def hu_save(self):
        return {'hundida': {'open': sorted(self.hu_open), 'visto': self.hu_seen}}

    def hu_snap_me(self, p):
        # [puertas abiertas, fase de la marea, cuánto va de la fase (0..100), ¿calma?]
        frac = min(1.0, self.hu_tt / HU.TIDE_T[self.hu_tide])
        return {'hu': [sorted(self.hu_open), self.hu_tide, int(frac * 100), 1 if self.hu_calm() else 0],
                'huv': 1 if self.hu_seen else 0}

    def hu_rest(self, p):
        self.hu_dead.clear()

    def hu_enemy_died(self, e):
        idx = getattr(e, 'hu', None)
        if idx is not None:
            self.hu_dead.add(idx)

    def hu_inside(self, x, y, m=0):
        x0, y0, x1, y1 = self.hu_rect
        return x0 - m <= x < x1 + m and y0 - m <= y < y1 + m

    def hu_in_tide(self, x, y):
        return (int(x // TILE), int(y // TILE)) in HU.tide_tiles()

    # ------------------------------------------------------------ cada fotograma
    def hu_tick(self, dt):
        pl = [p for p in self.plist() if p.alive and not p.dead]
        here = [p for p in pl if self.hu_inside(p.x, p.y)]
        if here and not self.hu_seen:
            self.hu_seen = True
            self.story_save()
        if here and not self.hu_calm():
            self.hu_tt += dt
            if self.hu_tt >= HU.TIDE_T[self.hu_tide]:
                self.hu_tt = 0.0
                self.hu_tide = (self.hu_tide + 1) % 4
                self.hu_turn()
        elif self.hu_tide:
            self.hu_tide, self.hu_tt = 0, 0.0
            self.hu_apply()
        self.hu_t -= dt
        if self.hu_t > 0:
            return
        self.hu_t = 0.4
        self.hu_apply()
        for idx, eid in list(self.hu_live.items()):
            e = self.ents.get(eid)
            if e is None or not e.alive:
                del self.hu_live[idx]
        if not any(self.hu_inside(p.x, p.y, 1400) for p in pl):
            return
        high = self.hu_high()
        for idx, (k, x, y) in enumerate(self.hu_gar):
            if idx in self.hu_live or idx in self.hu_dead:
                continue
            if high and self.hu_gtide[idx]:
                continue                                    # bajo el agua hasta que baje la marea
            if not any((p.x - x) ** 2 + (p.y - y) ** 2 < 1300 ** 2 for p in pl):
                continue
            if self.hu_gtide[idx]:
                ex, ey = x, y                               # en el agua de la calle, donde estaba
                if self.hu_tide == 0 and self.time > 2.0:
                    self.ev('hu', 'rise', int(x), int(y))
            else:
                ex, ey = self.free_spot_near(x, y, ENEMIES[k]['r'], 40)
            e = self.spawn_enemy(k, ex, ey, HU.GLEVEL + (1 if ENEMIES[k].get('elite') else 0))
            e.st = True
            e.hu = idx
            self.hu_live[idx] = e.id

    def hu_turn(self):
        """La marea cambia de fase."""
        if self.hu_tide == 1:
            self.ev('hu', 'sube')
        elif self.hu_tide == 2:
            self.hu_apply()
            self.hu_flood()
            self.ev('hu', 'alta')
        elif self.hu_tide == 0:
            self.hu_apply()
            self.ev('hu', 'baja')

    def hu_stair_near(self, x, y):
        return min(self.hu_stairs, key=lambda s: (s[0] - x) ** 2 + (s[1] - y) ** 2) if self.hu_stairs else (x, y)

    def hu_flood(self):
        """Sube la marea: a quien pilla en la calle lo arrastra a la escalera más cercana; los ahogados se hunden."""
        for p in self.plist():
            if p.alive and not p.dead and self.hu_in_tide(p.x, p.y):
                sx, sy = self.hu_stair_near(p.x, p.y)
                self.ev('hu', 'sink', int(p.x), int(p.y))
                self.tp(p, sx, sy)
                p.hp = max(1, p.hp - max(1, int(p.mhp * 0.08)))      # el golpe contra la piedra
                p.pev.append(['hu', 'arrastra'])
        for eid, e in list(self.ents.items()):
            if e.team != 'e' or not e.alive or getattr(e, 'boss', False) or not self.hu_in_tide(e.x, e.y):
                continue
            idx = getattr(e, 'hu', None)
            if idx is not None and e.kind in HU.SINKERS:
                self.ev('hu', 'sink', int(e.x), int(e.y))
                e.alive = False                             # se hunde: no cuenta como muerto, vuelve al bajar
                self.ents.pop(eid, None)
                self.hu_live.pop(idx, None)
            else:
                e.x, e.y = self.hu_stair_near(e.x, e.y)

    # ------------------------------------------------------------ [E]
    def hu_near(self, x, y):
        best, bd = None, 62 ** 2
        for (key, qx, qy) in self.hu_looks:
            d2 = (qx - x) ** 2 + (qy - y) ** 2
            if d2 < bd:
                best, bd = ('look:' + key, qx, qy), d2
        for ch, pts in self.hu_pts.items():
            for (qx, qy) in pts:
                d2 = (qx - x) ** 2 + (qy - y) ** 2
                if d2 < bd:
                    best, bd = (ch, qx, qy), d2
        return best

    def hu_interact(self, p):
        if not self.hu_inside(p.x, p.y):
            return False
        hit = self.hu_near(p.x, p.y)
        if not hit:
            return False
        ch, qx, qy = hit
        say = lambda k: p.pev.append(['hu', 'txt', k])
        if ch.startswith('look:'):
            say(ch[5:])
            return True
        k, side = DOOR_OF[ch]
        if k in self.hu_open:
            return False
        if not from_side(side, p.x, p.y, qx, qy):
            say(k)                                          # desde este lado no: el pasador está al otro
            return True
        self.hu_open.add(k)
        self.hu_apply()
        self.ev('hu', 'abre', k, int(qx), int(qy))
        self.story_save()
        return True


def tide_dist(x, y):
    """(para las pruebas) Distancia en casillas a la calle inundable más cercana."""
    tx, ty = int(x // TILE), int(y // TILE)
    return min(math.hypot(a - tx, b - ty) for (a, b) in HU.tide_tiles())
