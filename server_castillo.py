# -*- coding: utf-8 -*-
"""Modo historia, H4c: el Castillo Gris y el diezmo de Brezal en el servidor (mixin de World). Datos en castillo.py.

Desde el 2026-12-12 el castillo es un escenario entero (CASTILLO.md): al caer Sir Gaspar el rastrillo sigue trabado (se
rodea la muralla por el real de los carreteros); la poterna y la barricada de la escalinata se abren desde dentro (atajos);
la reja del cuervo del Patio Alto, la torre y el rastrillo se abren al volver a Brezal con los niños (la nota de la
castellana)."""
import castillo as CG
import mundo
from data import TILE, ENEMIES


class CastilloMixin:
    def cg_init(self, st=None):
        st = st if isinstance(st, dict) else {}
        self.cg = st.get('s') if st.get('s') in CG.IDX else 'antes'
        self.cg_open = {d for d in st.get('open', []) if d in CG.DOORS}
        self.cg_live = {}            # número de la guarnición -> id del enemigo
        self.cg_dead = set()         # los muertos (vuelven al descansar en una gracia, como en los Souls)
        self.cg_applied = None
        self.cg_t = 0.0
        self.cg_pts = {ch: CG.px(ch) for ch in CG.ACT_MARKS}
        self.cg_looks = CG.look_pts()
        self.cg_gar = CG.garrison()
        self.cg_jailer = next(i for i, (k, _, _) in enumerate(self.cg_gar) if k == 'gris_carcelero')
        self.cg_apply()

    # ------------------------------------------------------------ estado
    def cg_opened(self):
        s = set(self.cg_open)
        if CG.IDX[self.cg] >= CG.IDX['vuelta']:
            s |= {'rastrillo', 'alto', 'torre'}     # Lady Corvina te invita a subir (la nota del cuervo)
        return s

    def cg_apply(self):
        op = self.cg_opened()
        if op != self.cg_applied:
            self.cg_applied = op
            self.gm.set_over(CG.cells(op), 'castillo')

    def cg_save(self):
        return {'castillo': {'s': self.cg, 'open': sorted(self.cg_open)}}

    def cg_snap_me(self, p):
        return {'cg': [self.cg] + sorted(self.cg_opened())}

    def cg_center(self):
        sx, sy = CG.origin()
        return (sx + CG.CENTER[0]) * TILE, (sy + CG.CENTER[1]) * TILE

    # ------------------------------------------------------------ la historia
    def cg_rest(self, p):
        """Al descansar en una gracia: vuelve la guarnición y, la primera noche después de la Bestia, baja la Guardia."""
        self.cg_dead.clear()
        if self.cg == 'antes' and getattr(self, 'mol_stage', lambda: '')() == 'hecho':
            self.cg = 'diezmo'
            p.pev.append(['cg', 'noche'])
            self.story_save()

    def cg_enemy_died(self, e):
        idx = getattr(e, 'cg', None)
        if idx is not None:
            self.cg_dead.add(idx)

    def cg_tick(self, dt):
        self.cg_t -= dt
        if self.cg_t > 0:
            return
        self.cg_t = 0.4
        self.cg_apply()
        pl = [p for p in self.plist() if p.alive and not p.dead]
        if self.cg in ('diezmo', 'libres'):
            b = mundo.PLACE_BY_KEY['brezal']
            if any(abs(p.x / TILE - b['x']) < 34 and abs(p.y / TILE - b['y']) < 26 for p in pl):
                if self.cg == 'diezmo':
                    self.cg = 'castillo'
                    self.ev('cg', 'diezmo')
                else:
                    self.cg = 'vuelta'
                    for p in pl:
                        p.runes += CG.REWARD
                    self.ev('cg', 'vuelta', CG.REWARD)
                self.story_save()
        # la guarnición: aparece cuando alguien se acerca al castillo
        for idx, eid in list(self.cg_live.items()):
            e = self.ents.get(eid)
            if e is None or not e.alive:
                del self.cg_live[idx]
        # cada soldado aparece cuando alguien se le acerca (el castillo es grande y tiene plantas)
        for idx, (k, x, y) in enumerate(self.cg_gar):
            if idx in self.cg_live or idx in self.cg_dead:
                continue
            if not any((p.x - x) ** 2 + (p.y - y) ** 2 < 1300 ** 2 for p in pl):
                continue
            ex, ey = self.free_spot_near(x, y, ENEMIES[k]['r'], 40)
            e = self.spawn_enemy(k, ex, ey, CG.GLEVEL + (1 if ENEMIES[k].get('elite') else 0))
            e.st = True
            e.cg = idx
            self.cg_live[idx] = e.id

    # ------------------------------------------------------------ [E]
    def cg_near(self, x, y):
        best, bd = None, 60 ** 2
        for (key, qx, qy) in self.cg_looks:
            d2 = (qx - x) ** 2 + (qy - y) ** 2
            if d2 < bd:
                best, bd = ('look:' + key, qx, qy), d2
        for ch, pts in self.cg_pts.items():
            r2 = 46 ** 2 if ch == '!' else 60 ** 2
            for (qx, qy) in pts:
                d2 = (qx - x) ** 2 + (qy - y) ** 2
                if d2 < min(bd, r2):
                    best, bd = (ch, qx, qy), d2
        return best

    def cg_interact(self, p):
        hit = self.cg_near(p.x, p.y)
        if not hit:
            return False
        ch, qx, qy = hit
        op = self.cg_opened()
        say = lambda k: p.pev.append(['cg', 'txt', k])
        if ch.startswith('look:'):
            say(ch[5:])
        elif ch == 'Q':
            if 'poterna' in op:
                return False
            if p.x < qx + 8:
                say('poterna')                  # desde fuera no se abre: está atrancada por dentro
            else:
                self.cg_open.add('poterna')
                self.cg_apply()
                self.ev('cg', 'poterna', int(qx), int(qy))
                self.story_save()
        elif ch == 'R':
            if 'rastrillo' in op:
                return False
            say('trabado' if 'gaspar' in getattr(self, 'j_done', ()) else 'rastrillo')
        elif ch == 'U':
            if 'alto' in op:
                return False
            say('alto')
        elif ch == 'Z':
            if 'barricada' in op:
                return False
            if p.y > qy - 8:
                say('barricada')                # desde abajo no se mueve: se echa desde el Patio de Armas
            else:
                self.cg_open.add('barricada')
                self.cg_apply()
                self.ev('cg', 'barricada', int(qx), int(qy))
                self.story_save()
        elif ch == 'K':
            if 'torre' in op:
                return False
            say('torre')
        elif ch == 'W':
            if 'reja' in op:
                return False
            say('reja')
        elif ch == '!':
            if p.y > self.cg_pts['W'][0][1] - 16:
                return False            # desde el patio no llegas a la palanca a través de la reja
            if 'reja' in op:
                say('palanca')
            else:
                self.cg_open.add('reja')
                self.cg_apply()
                self.ev('cg', 'reja', int(qx), int(qy))
                self.story_save()
        elif ch == 'D':
            if 'celda' in op:
                say('celda_abierta')
            elif self.cg != 'castillo':
                say('celda_vacia')
            elif self.cg_jailer not in self.cg_dead:
                say('cerrada')
            else:
                self.cg_open.add('celda')
                self.cg = 'libres'
                self.cg_apply()
                self.ev('cg', 'libres', int(qx), int(qy))
                self.story_save()
        return True
