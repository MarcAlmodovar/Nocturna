# -*- coding: utf-8 -*-
"""Modo historia, Acto II «La Llama Velada»: la historia de Odo y Garza en el servidor (mixin de World). Datos en llama.py."""
import llama as LL
import mundo
from data import TILE, ENEMIES


class LlamaMixin:
    def a2_init(self, st=None, tilo=0, origen=False):
        self.a2 = st if st in LL.IDX else 'nada'
        self.a2_origen = bool(origen)         # II-f3: Aldren te ha contado quién eres
        self.a2_tilo = tilo if isinstance(tilo, int) and 0 <= tilo <= 3 else 0     # II-f2 (llama.py)
        self.a2_wave = None                  # II-f: los Hermanos de la emboscada del Atrio (ids) mientras dura

    def a2_stage(self):
        st = getattr(self, 'a2', 'nada')
        if st == 'nada' and 'lisandro' in getattr(self, 'j_done', ()):
            self.a2 = st = 'odo'              # ha caído el perro del Rey: Odo llega a Brezal
        if LL.IDX[st] < LL.IDX['barcas'] and 'abdon' in getattr(self, 'j_done', ()):
            self.a2 = st = 'barcas'           # han caído los Hermanos Sanguijuela (II-b)
        if LL.IDX[st] < LL.IDX['santa'] and 'ilse' in getattr(self, 'j_done', ()):
            self.a2 = st = 'santa'            # ha caído la Madre Ilse (II-e3): Odo tiene que decidir (II-f)
        return st

    def a2_save(self):
        return {'acto2': self.a2_stage(), 'tilo': getattr(self, 'a2_tilo', 0), 'origen': getattr(self, 'a2_origen', False)}

    def a2_snap_me(self, p):
        d = {'a2': self.a2_stage(), 'a2t': getattr(self, 'a2_tilo', 0)}
        if getattr(self, 'a2_origen', False):
            d['a2o'] = 1
        if getattr(self, 'a2_wave', None):
            d['a2w'] = 1
        return d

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
        elif a[1:] == ['atrio'] and st == 'santa' and self.a2_near(p, 'brezal'):
            self.a2_set('atrio')              # II-f: Odo lo leerá en el Atrio
        elif a[1:] == ['huida'] and st == 'santa' and self.a2_near(p, 'brezal'):
            self.a2_set('huida')              # II-f: Odo huye con los Descendientes
        elif a[1:] == ['iglesia'] and st == 'atrio' and not self.a2_wave and self.a2_at_atrio(p):
            self.a2_ambush()
        elif a[1:] == ['origen'] and st in LL.FINAL and not self.a2_origen and self.a2_near(p, 'recodo', 30):
            self.a2_origen = True             # II-f3: Aldren te cuenta tu origen junto a su hoguera
            for q in self.plist():
                q.pev.append(['a2', 'origen'])
            self.story_save()
        elif a[1:] == ['tilo'] and self.a2_tilo == 0 and 'ilse' in self.j_done and self.a2_near(p, 'brezal'):
            self.a2_tilo_set(1)               # II-f2: se lo cuentas a Ébano y te enseña la canción
        elif a[1:] == ['tilo_canta'] and self.a2_tilo == 1 and self.a2_near_tilo(p):
            self.a2_tilo_set(2)               # se la cantas a Tilo: la cera se raja y te quedas su cinta
        elif a[1:] == ['tilo_cinta'] and self.a2_tilo == 2 and self.a2_near(p, 'brezal'):
            self.a2_tilo_set(3)               # le das la cinta a Ébano
        return True

    def a2_tilo_set(self, n):
        self.a2_tilo = n
        for q in self.plist():
            q.pev.append(['a2', 'tilo', n])
        self.story_save()

    def a2_near_tilo(self, p, r=90):
        import catedral as CT
        (x, y), = CT.px('r', ('ct_coro',))[:1]
        return (p.x - x) ** 2 + (p.y - y) ** 2 < r * r

    # ------------------------------------------------------------ II-f: la emboscada del Atrio
    def a2_atrio_px(self, x, y):
        """Píxel del mundo de una casilla (x, y) del plano de la Catedral."""
        import catedral as CT
        ox, oy = CT.origin(CT.SURFACE)
        return (ox + x) * TILE + TILE // 2, (oy + y) * TILE + TILE // 2

    def a2_at_atrio(self, p, r=None):
        x, y = self.a2_atrio_px(*LL.ATRIO_ODO)
        r = (r or LL.ATRIO_R) * TILE
        return (p.x - x) ** 2 + (p.y - y) ** 2 < r * r

    def a2_ambush(self):
        """Los Hermanos de la Llama salen de la Casa de la Inquisición (y uno del Cementerio) a por Odo."""
        ids = []
        lvl = 7
        here = [p for p in self.plist() if p.alive and not p.dead and self.a2_at_atrio(p, 60)]
        for j, (k, x, y) in enumerate(LL.EMBOSCADA):
            px, py = self.a2_atrio_px(x, y)
            ex, ey = self.free_spot_near(px, py, ENEMIES[k]['r'], 50)
            e = self.spawn_enemy(k, ex, ey, lvl)
            e.st = True
            e.a2w = True
            if here:                          # salen a por vosotros: no esperan a veros
                e.target = here[j % len(here)].id
            ids.append(e.id)
        self.a2_wave = ids
        for q in self.plist():
            q.pev.append(['a2', 'iglesia'])

    def a2_tick(self, dt):
        w = getattr(self, 'a2_wave', None)
        if not w:
            return
        live = [i for i in w if i in self.ents and self.ents[i].alive]
        pl = [p for p in self.plist() if p.alive and not p.dead and self.a2_at_atrio(p, 60)]
        if not pl:                            # habéis caído (o os habéis ido): la Iglesia se lleva a Odo y lo vuelve a
            for i in live:                    # intentar cuando volváis
                self.ents.pop(i, None)
            self.a2_wave = None
            return
        if not live:
            self.a2_wave = None
            self.a2_set('martir')             # Odo muere en el Atrio y la gente se levanta

    def a2_set(self, st):
        self.a2 = st
        for q in self.plist():
            q.pev.append(['a2', st])
        self.story_save()
