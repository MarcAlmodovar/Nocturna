# -*- coding: utf-8 -*-
"""Modo historia: la casa del jugador en el servidor (mixin de World). Los datos están en casas.py.

Comprar el terreno de Brezal (a Remedios) o el solar del Puerto (a Maese Ordóñez), encargar módulos a la constructora
del Gremio, y usar los muebles con [E]: la cama (curarse, frascos y despertar aquí al morir), el hogar (curarse y
frascos), el yunque de la forja (reforzar armas como con Anselmo), el altar de la capilla (un frasco más, una vez) y los
bancales del jardín (un frasco, cada cinco minutos). Las estanterías y los trofeos se miran en el cliente.
"""
import casas as CA
import mundo
from data import TILE, D_BED, D_HEARTH, D_ANVIL, D_ALTAR, D_HERBS

GARDEN_CD = 300.0


class CasasMixin:
    def ca_init(self, state=None):
        self.casas = CA.clean(state)
        self.ca_v = 1
        self.ca_garden = {}          # jugador -> tiempo del último frasco del jardín
        self.ca_apply()

    def ca_apply(self):
        self.gm.set_over(CA.cells(self.casas))
        self.ca_furn = CA.furniture(self.casas)

    def ca_save(self):
        return {'casas': self.casas}

    def ca_changed(self):
        self.ca_v += 1
        self.ca_apply()
        self.story_save()

    def ca_near(self, p, kind, rad=62):
        for (x, y, d) in getattr(self, 'ca_furn', ()):
            if d == kind and (x - p.x) ** 2 + (y - p.y) ** 2 < rad * rad:
                return (x, y)
        return None

    # ------------------------------------------------------------ comprar y construir
    def ca_action(self, p, a):
        if not (isinstance(a, list) and a and a[0] == 'casa'):
            return False
        if len(a) == 3 and a[1] == 'buy' and a[2] in CA.PLOTS:
            k = a[2]
            pl = CA.PLOTS[k]
            place = mundo.PLACE_BY_KEY[pl['place']]
            if abs(p.x / TILE - place['x']) > 80 or abs(p.y / TILE - place['y']) > 70:
                return True
            owned = self.casas['brezal'] if k == 'brezal' else self.casas['puerto'] is not None
            if owned:
                p.pev.append(['msg', 'Ya es tuyo'])
                return True
            if p.runes < pl['price']:
                p.pev.append(['msg', f"Te faltan runas: cuesta {pl['price']}"])
                return True
            p.runes -= pl['price']
            if k == 'brezal':
                self.casas['brezal'] = True
            else:
                self.casas['puerto'] = {}
            self.ev('casa', 'buy', k, p.id)
            self.ca_changed()
            return True
        if len(a) == 4 and a[1] == 'mod':
            slot, mk = a[2], a[3]
            if self.casas['puerto'] is None or not isinstance(slot, int) or not (0 <= slot < CA.GRID_W * CA.GRID_H) \
                    or mk not in CA.MODULES:
                return True
            ox, oy = CA.origin('puerto')
            if abs(p.x / TILE - (ox + 19)) > 30 or abs(p.y / TILE - (oy + 11)) > 22:
                return True
            if self.casas['puerto'].get(str(slot)) == mk:
                return True
            price = CA.MODULES[mk]['price']
            if p.runes < price:
                p.pev.append(['msg', f'Te faltan runas: cuesta {price}'])
                return True
            # que nadie se quede emparedado: los que estén en el sitio salen a la calle
            x0, y0, x1, y1 = CA.slot_box(slot)
            for q in self.plist():
                if ox + x0 <= q.x / TILE <= ox + x1 + 1 and oy + y0 <= q.y / TILE <= oy + y1 + 1:
                    self.tp(q, (ox + 19.5) * TILE, (oy + 15.5) * TILE)
            p.runes -= price
            self.casas['puerto'][str(slot)] = mk
            self.ev('casa', 'mod', mk, p.id)
            self.ca_changed()
            return True
        return True

    # ------------------------------------------------------------ los muebles
    def ca_interact(self, p):
        if not getattr(self, 'ca_furn', None):
            return False
        if self.ca_near(p, D_BED):
            p.hp = p.mhp
            self.story_rest(p, (p.x, p.y))
            p.pev.append(['casa_use', 'dormir'])
            self.story_save()
            return True
        if self.ca_near(p, D_HEARTH):
            p.hp = p.mhp
            self.mg_refill(p)
            p.pev.append(['casa_use', 'fuego'])
            return True
        if self.ca_near(p, D_ANVIL):
            p.pev.append(['anselmo'])
            return True
        if self.ca_near(p, D_ALTAR):
            if not self.casas.get('bless'):
                self.casas['bless'] = True
                for q in self.plist():
                    q.mflasks += 1
                    q.flasks += 1
                p.pev.append(['casa_use', 'rezar1'])
                self.ca_changed()
            else:
                p.pev.append(['casa_use', 'rezar'])
            return True
        if self.ca_near(p, D_HERBS, 80):
            last = self.ca_garden.get(p.id, -1e9)
            if self.time - last < GARDEN_CD:
                p.pev.append(['casa_use', 'hierbas_no', int(GARDEN_CD - (self.time - last))])
            elif p.flasks + getattr(p, 'bflasks', 0) >= p.mflasks:
                p.pev.append(['casa_use', 'hierbas_lleno'])
            else:
                self.ca_garden[p.id] = self.time
                p.flasks += 1
                p.pev.append(['casa_use', 'hierbas'])
            return True
        return False

    def ca_snap_me(self, p):
        out = {'jd': sorted(getattr(self, 'j_done', ()))}
        if getattr(p, 'ca_v', -1) != self.ca_v:
            p.ca_v = self.ca_v
            out['casas'] = self.casas
        return out
