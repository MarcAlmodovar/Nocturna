# -*- coding: utf-8 -*-
"""Modo historia: las escaleras entre plantas en el servidor (mixin de World). Datos en plantas.py."""
import plantas
from data import TILE


class PlantasMixin:
    def fl_tick(self, dt):
        """Quien pisa una escalera unida a otra aparece delante de la otra (en otra planta o arriba)."""
        pc = plantas.portals()
        if not pc:
            return
        fighting = {i for F in getattr(self, 'j_fight', {}).values() for i in F['ps']}
        for p in self.plist():
            if not p.alive or getattr(p, 'dead', False) or p.id in fighting:     # en una pelea de jefe no se huye por la escalera
                continue
            cell = (int(p.x // TILE), int(p.y // TILE))
            lock = getattr(p, 'fl_lock', None)
            if lock:
                # la escalera por la que has llegado no te devuelve hasta que te alejas de ella (aunque sigas andando hacia ella)
                if all(max(abs(cell[0] - x), abs(cell[1] - y)) > 1 for (x, y) in lock):
                    p.fl_lock = lock = None
                elif cell in lock or cell not in pc:
                    continue
            hit = pc.get(cell)
            if hit is None:
                continue
            side, ch, to, dst, o = hit
            x, y = plantas.arrival(self.gm, dst, o)
            p.mounted = False
            self.tp(p, x, y)
            p.fl_lock = set(dst)
            if hasattr(self, 'st_region'):          # el letrero de la planta ya lo da 'fl': que no salga otro de región
                self.st_region[p.id] = self.gm.region_name(p.x, p.y)
            p.pev.append(['fl', plantas.side_name(to), 1 if to in plantas.FLOORS else 0])
