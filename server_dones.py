# -*- coding: utf-8 -*-
"""Modo historia: los Dones divinos en el servidor (mixin de World). Datos en dones.py."""
import math
import dones as DN


class DonesMixin:
    def dn_player(self, p):
        """Asegura los campos de los Dones (partidas antiguas)."""
        p.dones = [k for k in (getattr(p, 'dones', None) or []) if k in DN.DONES]
        eq = [k for k in (getattr(p, 'don_eq', None) or []) if k in p.dones][:DN.SLOTS]
        for k in p.dones:
            if len(eq) < DN.SLOTS and k not in eq:
                eq.append(k)
        p.don_eq = eq
        p.don_cd = float(getattr(p, 'don_cd', 0.0) or 0.0)
        p.don_cd2 = float(getattr(p, 'don_cd2', 0.0) or 0.0)      # el del segundo hueco

    def dn_give(self, p, key):
        self.dn_player(p)
        if key in p.dones:
            return
        p.dones.append(key)
        self.dn_player(p)
        p.pev.append(['don', 'got', key])
        self.story_save()

    def dn_from_boss(self, p, kind):
        for k, d in DN.DONES.items():
            if d['boss'] == kind:
                self.dn_give(p, k)

    def dn_tick(self, dt):
        for p in self.plist():
            if getattr(p, 'don_cd', 0) > 0:
                p.don_cd = max(0.0, p.don_cd - dt)
            if getattr(p, 'don_cd2', 0) > 0:
                p.don_cd2 = max(0.0, p.don_cd2 - dt)

    def dn_snap_me(self, p):
        if not hasattr(p, 'dones'):
            self.dn_player(p)
        return {'dn': p.dones, 'dq': p.don_eq, 'dcd': round(p.don_cd, 1), 'dcd2': round(p.don_cd2, 1)}

    def dn_use(self, p, slot=0):
        if not hasattr(p, 'dones'):
            self.dn_player(p)
        cd = 'don_cd2' if slot == 1 else 'don_cd'
        if not p.alive or p.dead or slot >= len(p.don_eq) or getattr(p, cd) > 0:
            return
        key = p.don_eq[slot]
        D = DN.DONES[key]
        setattr(p, cd, D['cd'])
        if key == 'paso_alba':
            self.dn_alba(p, D)
        elif key == 'nana':
            self.dn_nana(p, D)

    def dn_nana(self, p, D):
        """Nana de la Madre: lo que está cerca se duerme (los jefes solo se tambalean) y los tuyos se curan un poco."""
        n = 0
        for e in self.hostiles_of_player(p, p.x, p.y, D['r']):
            if getattr(e, 'boss', False):
                e.status['stun'] = [1.0, 0]
            else:
                e.status['stun'] = [D['sleep'], 0]
                e.status['frost'] = [D['sleep'], 0]
            n += 1
        for q in self.plist():
            if q.alive and not q.dead and (q is p or self.coop()) and (q.x - p.x) ** 2 + (q.y - p.y) ** 2 < D['r'] ** 2:
                self.heal(q, q.mhp * D['heal'], src=p)
        self.ev('jdon', 'nana', int(p.x), int(p.y), int(D['r']), n, p.id)

    def dn_alba(self, p, D):
        """Paso del Alba: cruzas lo que tengas delante hecho luz; lo que atraviesas arde y se tambalea."""
        a = p.aim
        x0, y0 = p.x, p.y
        x1, y1 = self.reachable_point_dir(p, a, D['dist'])
        T = 0.2
        p.pev.append(['dash', (x1 - x0) / T, (y1 - y0) / T, T])
        p.iframe = max(p.iframe, T + 0.25)
        base = 28 + 2.2 * p.lvl
        L = math.hypot(x1 - x0, y1 - y0) or 1
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        hit = 0
        for e in self.hostiles_of_player(p, (x0 + x1) / 2, (y0 + y1) / 2, L / 2 + 60):
            t = max(0.0, min(L, (e.x - x0) * ux + (e.y - y0) * uy))
            if math.hypot(e.x - (x0 + ux * t), e.y - (y0 + uy * t)) < 56 + getattr(e, 'r', 14):
                self.player_hit(p, e, base, 'sagrado', a, 220, stun=0.7)
                hit += 1
        self.ev('jdon', 'alba', int(x0), int(y0), int(x1), int(y1), p.id)
