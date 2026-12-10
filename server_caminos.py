# -*- coding: utf-8 -*-
"""Modo historia: las patrullas de la Guardia Gris por los caminos (2026-12-09, paso 5b). Mixin de World.

Desde la Cosecha de Espigal la Guardia busca al desertor (tú) por los caminos del Acto I. Cada patrulla recorre su
tramo de camino de ida y vuelta en formación, a paso de marcha, y se da la vuelta antes de llegar a los pueblos
(Brezal te esconde). Su sitio en el camino depende solo del reloj, así que siguen andando aunque nadie las vea; sus
soldados aparecen cuando te acercas y se retiran cuando te alejas. Si te ven (o les pegas) rompen la formación y pelean;
si te pierdes de vista, vuelven a su sitio. Si las acabas, tardan en volver a salir (PATROL_BACK).
Los viajeros amistosos de los caminos son del cliente (vecinos.VIAJEROS, client_vecinos.py).
"""
import math
import mundo
from data import TILE

PATROL_SPD = 62           # px/s, a paso de marcha
PATROL_WAKE = 2000        # a esta distancia del jefe de patrulla aparecen sus soldados
PATROL_FAR = 2800         # más lejos que esto de todos, se retiran (siguen andando sin cuerpo)
PATROL_SEE = 430          # a esta distancia te ven
PATROL_LOSE = 1300        # más lejos que esto, te pierden y vuelven a su sitio
PATROL_BACK = 420.0       # segundos hasta que sale otra patrulla si las matas
# (camino a, camino b, nombre, soldados, frases al verte)
PATROLS = [
    ('brezal', 'castillo_gris', 'la patrulla del camino real', ['gris_soldado', 'gris_lancero', 'gris_lancero'],
     ['¡Alto, en nombre del Rey!', '¡Ahí va quien bajó el arma en Espigal!', '¡A formar! ¡Que no pase!']),
    ('castillo_gris', 'puerta_sol', 'la escolta del camino del Sol', ['gris_soldado', 'gris_soldado', 'gris_ballestero'],
     ['¡La cara del cartel! ¡A formar!', 'El capitán Bertrán paga la cena a quien te lleve.', '¡Ballesta! ¡Apunta a las piernas!']),
    ('castillo_gris', 'ruinas_primeros', 'la ronda del bosque', ['gris_lancero', 'gris_ballestero', 'sabueso_rey'],
     ['¡El perro lo ha olido!', '¡Por aquí! ¡Cortadle el paso!', 'Sin prisa. En el bosque no hay a dónde correr.']),
]


def _route(a, b):
    """El tramo del camino a–b que patrullan, en píxeles: sin entrar en los pueblos ni en sus alrededores."""
    P = mundo.plan()
    for (ra, rb, _), pts in zip(P.road_info, P.roads):
        if {ra, rb} == {a, b}:
            break
    else:
        return None
    if ra != a:
        pts = pts[::-1]
    pts = mundo.road_inside(pts)               # mundo lineal: solo el tramo que queda dentro de las zonas
    if len(pts) < 2:
        return None

    def town(x, y):
        return any(abs(x - q['x']) < 75 and abs(y - q['y']) < 65 for q in mundo.PLACES)
    keep = [i for i, (x, y) in enumerate(pts) if not town(x, y)]
    if len(keep) < 2:
        return None
    out = [(x * TILE + TILE / 2, y * TILE + TILE / 2) for x, y in pts[keep[0]:keep[-1] + 1]]
    cum = [0.0]
    for i in range(1, len(out)):
        cum.append(cum[-1] + math.dist(out[i - 1], out[i]))
    return out, cum


class CaminosMixin:
    def pt_init(self):
        self.pt_list = []
        for i, (a, b, name, kinds, says) in enumerate(PATROLS):
            r = _route(a, b)
            if r is None:
                continue
            pts, cum = r
            self.pt_list.append(dict(i=i, name=name, kinds=kinds, says=says, pts=pts, cum=cum, L=cum[-1], ids=[], back=0.0,
                                ph=(i * 0.37) % 1.0))

    def pt_pos(self, pa):
        """Dónde va el jefe de la patrulla ahora (y hacia dónde): ida y vuelta por el tramo según el reloj."""
        L = pa['L']
        s = (self.time * PATROL_SPD + pa['ph'] * 2 * L) % (2 * L)
        back = s > L
        if back:
            s = 2 * L - s
        pts, cum = pa['pts'], pa['cum']
        j = 1
        while j < len(cum) - 1 and cum[j] < s:
            j += 1
        seg = (cum[j] - cum[j - 1]) or 1.0
        f = max(0.0, min(1.0, (s - cum[j - 1]) / seg))
        (x0, y0), (x1, y1) = pts[j - 1], pts[j]
        h = math.atan2(y1 - y0, x1 - x0) + (math.pi if back else 0)
        return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, h

    def pt_slot(self, pa, k):
        """El sitio del soldado k en la formación: el primero delante, los demás de dos en dos detrás."""
        x, y, h = self.pt_pos(pa)
        if k == 0:
            return x, y, h
        row, side = (k + 1) // 2, (1 if k % 2 else -1)
        fx, fy = math.cos(h), math.sin(h)
        return x - fx * 46 * row - fy * side * 26, y - fy * 46 * row + fx * side * 26, h

    def pt_tick(self, pl):
        """Cada segundo (desde story_update): aparecer, retirar y volver a salir."""
        if not hasattr(self, 'pt_list'):
            self.pt_init()
        for pa in self.pt_list:
            live = [self.ents[j] for j in pa['ids'] if j in self.ents and self.ents[j].alive]
            if pa['ids'] and not live:
                pa['ids'] = []
                if pa.get('fought'):
                    pa['back'] = self.time + PATROL_BACK
                    pa['fought'] = False
            x, y, _ = self.pt_pos(pa)
            near = [p for p in pl if abs(p.x - x) < PATROL_FAR and abs(p.y - y) < PATROL_FAR]
            if live and not near and not any(getattr(e, 'pt_fight', False) for e in live):
                for e in live:
                    self.ents.pop(e.id, None)
                pa['ids'] = []
                continue
            if live or self.time < pa['back']:
                continue
            if any((p.x - x) ** 2 + (p.y - y) ** 2 < PATROL_WAKE ** 2 for p in pl) and \
                    not any((p.x - x) ** 2 + (p.y - y) ** 2 < 900 ** 2 for p in pl):
                ids = []
                for k, kind in enumerate(pa['kinds']):
                    if f"p:{pa['i']}:{k}" in self.st_dead:
                        continue                     # muerto hasta que alguien descanse (server_puestos)
                    sx, sy, h = self.pt_slot(pa, k)
                    sx, sy = self.free_spot_near(sx, sy, 15, 40)
                    e = self.spawn_enemy(kind, sx, sy, 2)
                    e.pt_id, e.pt_k, e.pt_fight = pa['i'], k, False
                    e.st_key = f"p:{pa['i']}:{k}"
                    e.aim = e.face = h
                    if not ids:
                        e.st_says = pa['says']       # lo grita al verte (server_story.story_shouts)
                    ids.append(e.id)
                pa['ids'] = ids

    def pt_walk(self, e, dt):
        """Un soldado de patrulla sin pelea: vuelve a su sitio en la formación. True si no hay que hacer nada más."""
        pa = next((q for q in self.pt_list if q['i'] == e.pt_id), None)
        if pa is None:
            return False
        if e.pt_fight:
            seen = any((p.x - e.x) ** 2 + (p.y - e.y) ** 2 < PATROL_LOSE ** 2 for p in self.plist() if p.alive)
            if seen:
                return False
            e.pt_fight = False                       # te han perdido: a formar
            e.target = None
            e.state = 'idle'
        for p in self.plist():
            if p.alive and p.inv <= 0 and (p.x - e.x) ** 2 + (p.y - e.y) ** 2 < PATROL_SEE ** 2:
                self.pt_alarm(pa)
                return False
        if e.hp < e.mhp:
            self.pt_alarm(pa)
            return False
        tx, ty, h = self.pt_slot(pa, e.pt_k)
        dx, dy = tx - e.x, ty - e.y
        d = math.hypot(dx, dy)
        if d > 6:
            spd = PATROL_SPD * (1.0 if d < 60 else 2.2)
            st = min(d, spd * dt)
            if self.move_ent(e, dx / d * st, dy / d * st) and d > 300:
                e.x, e.y = self.free_spot_near(tx, ty, 15, 60)     # atascado lejos de su sitio: se recoloca
            e.aim = e.face = math.atan2(dy, dx)
        else:
            e.aim = e.face = h
        return True

    def pt_alarm(self, pa):
        """Te han visto: toda la patrulla rompe la formación."""
        for j in pa['ids']:
            m = self.ents.get(j)
            if m is not None and m.alive and not m.pt_fight:
                m.pt_fight = True
                m.active = True
                m.target = self.find_target(m)
        pa['fought'] = True
