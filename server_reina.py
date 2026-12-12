# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-g2, opcional): la Reina Ahogada, Nerea de Aguaclara, en el servidor (mixin de World, junto
a server_jefes.py).

Pelea en el Salón del Trono de la Ciudad hundida (jefes.ARENAS['trono']; hundida.TRONO), con el agua por los tobillos. Se
tragó el Resquicio del lago y le mandó al agua que subiera; el agua le obedece todavía. Lleva el cántaro de la estatua de
la Plaza. Lo que hace (HUNDIDA.md):
- cantaro: un golpe de cántaro a un lado y, a veces, de vuelta.
- ola: vuelca el cántaro y sale una ola en fila hacia ti, que empuja (con rabia, tres en abanico).
- remolino: señala el suelo y se abre un remolino debajo de ti, que tira hacia el centro; al final el centro revienta.
- agarre: abre los brazos y te abraza. Si te coge, te mete la cabeza en el agua: casi no te mueves y te ahogas un poco
  cada medio segundo, hasta que te suelta de un empujón.
- hundirse: se mete en el agua y no se le puede dar. Se ven las ondas que van hacia ti, y sale debajo de tus pies.
- llamada: le canta a la gente de Aguaclara, y los ahogados se levantan del agua del salón (como mucho MAX_ADDS). Al
  acabar la pelea vuelven al agua (rn_clear, desde server_jefes.j_end y j_reset_boss).
- barrido: si te pones detrás, gira y el pelo y la cola del vestido barren alrededor.
- marea (rabia, jefes.P2_MOVES): respira hondo y sube el agua de todo el salón. Solo se salva quien se arrima a una de
  las seis columnas.
"""
import math
import jefes as J

MAX_ADDS = 4
HOLD_T = 1.5           # lo que te tiene con la cabeza debajo del agua
HOLD_SLOW = 0.05
PILLAR_SAFE = 140      # en la marea, no sube el agua a menos de esto del centro de una columna


class ReinaMixin:
    # ================================================================ los suyos, que se levantan del agua
    def rn_adds(self, k):
        return [e for e in self.ents.values() if getattr(e, 'j_add', None) == k and e.alive]

    def rn_clear(self, k):
        """Se acaba la pelea (ganes o pierdas): los ahogados vuelven al agua, se cierran los remolinos y te suelta."""
        if J.ARENAS.get(k, {}).get('boss') != 'reina':
            return
        for e in list(self.ents.values()):
            if getattr(e, 'j_add', None) == k:
                if e.alive:
                    self.ev('rnond', int(e.x), int(e.y), 40)
                e.alive = False
                self.ents.pop(e.id, None)
        bid = self.j_boss.get(k)
        if bid is not None:
            self.hazards = [h for h in self.hazards if h.get('owner') != bid]
        for p in self.plist():
            p.rn_hold = 0.0

    def rn_speed(self, b):
        return 0.85 + 0.25 * math.sin(self.time * 1.2)        # anda como en el agua: se mece

    def rn_pillars(self, b):
        """El centro, en píxeles, de las columnas del salón que quedan dentro de la arena."""
        if getattr(self, '_rn_pil', None) is None:
            import hundida as HU
            from data import TILE
            a = J.ARENAS[b.arena]
            self._rn_pil = [(x * TILE + TILE // 2, y * TILE + TILE // 2) for (x, y) in HU.tiles('P')
                            if J.inside(a, x * TILE + TILE // 2, y * TILE + TILE // 2)]
        return self._rn_pil

    def rn_water(self, b, x, y, t, r=52, mult=0.8, vis=False):
        """Un golpe de agua en (x, y) al cabo de t segundos (dentro de la arena). vis: solo se ve (el daño lo pone
        quien lo llama, una vez por jugador: las olas y la marea son muchos círculos que se tocan)."""
        a = J.ARENAS.get(b.arena)
        if a and not J.inside(a, x, y, 8):
            return False
        if vis:
            self.circle(x, y, r, t, 0, '', owner=b.id, agua=1, vis=1)
        else:
            self.circle(x, y, r, t, b.dmg * mult, '', owner=b.id, agua=1)
        return True

    def rn_soak(self, b, pts, hit, mult, kb=0.0, ang=None):
        """Lo que pilla el agua en esos círculos (x, y, r), una vez por jugador (hit: los ya pillados)."""
        for (x, y, r) in pts:
            for v in self.victims_of_enemy(x, y, r):
                if not hasattr(v, 'pev') or id(v) in hit:
                    continue
                hit.add(id(v))
                a = math.atan2(v.y - y, v.x - x) if ang is None else ang
                self.hurt_player(v, b.dmg * mult, '', b, math.cos(a) * kb, math.sin(a) * kb)

    # ================================================================ cada fotograma de la pelea
    def rn_tick(self, b, dt):
        F = self.j_fight.get(b.arena)
        if not F:
            return
        pools = [h for h in self.hazards if h['k'] == 'field' and h.get('kind') == 'remolino' and h.get('owner') == b.id]
        b.rn_pull = getattr(b, 'rn_pull', 0.0) - dt
        pull = b.rn_pull <= 0
        if pull:
            b.rn_pull = 0.2
        for pid in F['ps']:
            p = self.players.get(pid)
            if p is None or not p.alive or getattr(p, 'dead', False):
                continue
            hold = getattr(p, 'rn_hold', 0.0)
            if hold > self.time:
                # con la cabeza debajo del agua: casi quieto, y se ahoga un poco cada medio segundo
                p.status['slow'] = [0.15, HOLD_SLOW]
                if self.time - getattr(p, 'rn_gulp', -9.0) > 0.5:
                    p.rn_gulp = self.time
                    self.hurt_player(p, b.dmg * 0.22, '', b, 0, 0)
                continue
            if hold and hold <= self.time:
                # te suelta de un empujón
                p.rn_hold = 0.0
                ang = math.atan2(p.y - b.y, p.x - b.x)
                p.pev.append(['kb', round(math.cos(ang) * 520), round(math.sin(ang) * 520)])
                self.ev('rnond', int(p.x), int(p.y), 30)
            if pull and p.iframe <= 0:
                for h in pools:
                    dx, dy = h['x'] - p.x, h['y'] - p.y
                    d = math.hypot(dx, dy) + 1e-6
                    if d < h['r']:
                        f = min(240.0, d * 2.4)
                        p.pev.append(['kb', round(dx / d * f), round(dy / d * f)])
                        b.rn_pulls = getattr(b, 'rn_pulls', 0) + 1           # (lo miran las pruebas)
                        break

    def rn_snap_me(self, p):
        left = getattr(p, 'rn_hold', 0.0) - self.time
        return {'rnh': round(left, 1)} if left > 0 else {}

    # ================================================================ qué hace
    def j_choose_reina(self, b, tgt, dist, behind):
        if getattr(tgt, 'flask_cd', 0) > 0.5 and dist < 600 and self.rnd.random() < 0.85:
            self.j_say(b, 'heal', 0.6)
            return 'agarre' if dist < 230 else ('hundirse' if dist > 360 else 'remolino')
        if b.p2 and self.time - getattr(b, 'p2mv_t', -99.0) > 12.0 and self.rnd.random() < 0.28:
            b.p2mv_t = self.time
            return 'marea'
        if behind and dist < 200 and self.rnd.random() < 0.7:
            return 'barrido'
        if len(self.rn_adds(b.arena)) < 2 and self.time - getattr(b, 'rn_call_t', -99.0) > 16.0 and \
                self.rnd.random() < 0.3:
            return 'llamada'
        if dist > 340:
            opts = ['ola', 'remolino', 'hundirse', 'ola'] + (['hundirse', 'remolino'] if b.p2 else [])
        else:
            opts = ['cantaro', 'cantaro', 'agarre', 'ola', 'remolino'] + (['agarre', 'hundirse', 'cantaro'] if b.p2 else [])
        opts = [o for o in opts if o != b.last_mv] or opts
        return self.rnd.choice(opts)

    # ================================================================ ataques
    def jm_cantaro(self, b):
        """Un golpe de cántaro a un lado y, a veces, de vuelta: salpica."""
        n = 2 if b.p2 or self.rnd.random() < 0.5 else 1
        for i in range(n):
            w, s_ = ('side_w', 'side_s') if i == 0 else ('back_w', 'back_s')
            yield self.j_pose_set(b, w, self.j_delay(b, 0.6) if i == 0 else 0.4, 2.6)
            b.track = 0
            self.j_pose_set(b, s_, 0.24)
            self.j_lunge(b, 160, 0.12)
            yield 0.08
            self.j_arc(b, 150, 1.1, 1.15, kb=420, off=0.35 if i == 0 else -0.35)
            fx, fy = self.j_front(b, 90)
            self.ev('rnond', int(fx), int(fy), 26)
            yield 0.18
        yield from self.j_recover(b, 0.8)

    def jm_ola(self, b):
        """Vuelca el cántaro: sale una ola en fila hacia ti, que empuja (con rabia, tres en abanico)."""
        yield self.j_pose_set(b, 'thr_w', self.j_delay(b, 0.7), 2.4)
        b.track = 0
        self.j_pose_set(b, 'thr_s', 1.2)
        self.j_say(b, 'ola', 0.4)
        a0 = b.face
        rows = [[] for _ in range(9)]
        for off in ([0.0] if not b.p2 else [-0.42, 0.0, 0.42]):
            a = a0 + off
            ca, sa = math.cos(a), math.sin(a)
            for i in range(9):
                d = 80 + i * 56
                for w_ in ((-56, 0, 56) if off == 0.0 else (0,)):
                    x, y = b.x + ca * d - sa * w_, b.y + sa * d + ca * w_
                    if self.rn_water(b, x, y, 0.42 + i * 0.075, r=44, vis=True):
                        rows[i].append((x, y, 44))
        self.ev('rnond', int(b.x + math.cos(a0) * 60), int(b.y + math.sin(a0) * 60), 50)
        hit = set()
        yield 0.42
        for i in range(9):
            self.rn_soak(b, rows[i], hit, 0.95, kb=380, ang=a0)
            yield 0.075
        yield from self.j_recover(b, 0.7)

    def jm_reina_remolino(self, b):
        """Señala el suelo y se abre un remolino debajo de ti, que tira hacia el centro; al final el centro revienta."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'summon', 0.7, 2.0)
        b.track = 0
        self.j_say(b, 'remolino', 0.5)
        pts = []
        if tgt is not None:
            pts.append((tgt.x, tgt.y))
            if b.p2:
                ang = self.rnd.random() * math.tau
                pts.append((tgt.x + math.cos(ang) * 260, tgt.y + math.sin(ang) * 260))
        a = J.ARENAS[b.arena]
        for (x, y) in pts:
            x, y = J.clamp_in(a, x, y, 110)
            self.hazards.append({'k': 'field', 'kind': 'remolino', 'x': x, 'y': y, 'r': 150, 'dur': 3.0,
                                 'dps': b.dmg * 0.05, 'team': 'e', 'elem': '', 'owner': b.id, 'tick': 0})
            self.rn_water(b, x, y, 3.0, r=72, mult=1.4)
        yield self.j_pose_set(b, 'summon', 0.6)
        yield from self.j_recover(b, 0.8)

    def jm_agarre(self, b):
        """Abre los brazos y te abraza: si te coge, te mete la cabeza en el agua."""
        yield self.j_pose_set(b, 'cross_w', self.j_delay(b, 0.8), 2.4)
        b.track = 0
        self.j_pose_set(b, 'cross_s', 0.3)
        self.j_lunge(b, 200, 0.16)
        yield 0.12
        hit = []
        for v in self.victims_of_enemy(b.x, b.y, 160):
            ang = math.atan2(v.y - b.y, v.x - b.x)
            dd = math.hypot(v.x - b.x, v.y - b.y)
            if hasattr(v, 'pev') and getattr(v, 'iframe', 0) <= 0 and \
                    (dd < b.r + 22 or abs((ang - b.face + math.pi) % math.tau - math.pi) < 1.0):
                hit.append(v)
                self.hurt_player(v, b.dmg * 0.7, '', b, 0, 0)
        self.ev('jsw', int(b.x), int(b.y), round(b.face, 2), 160, 1.0, b.kind, 1 if b.p2 else 0)
        if hit:
            self.j_say(b, 'agarre')
            for v in hit:
                v.rn_hold = self.time + HOLD_T
                v.rn_gulp = self.time
                v.status['slow'] = [HOLD_T, HOLD_SLOW]
                self.ev('rnahoga', int(v.x), int(v.y), v.id)
            yield self.j_pose_set(b, 'cross_s', HOLD_T)
        else:
            yield 0.3
        yield from self.j_recover(b, 1.0)

    def jm_hundirse(self, b):
        """Se mete en el agua (no se le puede dar), las ondas van hacia ti y sale debajo de tus pies."""
        yield self.j_pose_set(b, 'vanish', 0.6, 1.0)
        b.invuln = True
        b.track = 0
        self.ev('rnond', int(b.x), int(b.y), 60)
        self.j_pose_set(b, 'gone', 1.6)
        a = J.ARENAS[b.arena]
        for i in range(6 if not b.p2 else 4):
            tgt = self.players.get(b.target)
            if tgt is not None and tgt.alive:
                dx, dy = tgt.x - b.x, tgt.y - b.y
                d = math.hypot(dx, dy) + 1e-6
                st = min(d, 120.0)
                b.x, b.y = J.clamp_in(a, b.x + dx / d * st, b.y + dy / d * st, 30)
            self.ev('rnond', int(b.x), int(b.y), 34)
            yield 0.22
        tgt = self.players.get(b.target)
        if tgt is not None and tgt.alive:
            b.x, b.y = J.clamp_in(a, tgt.x, tgt.y, 30)
        self.rn_water(b, b.x, b.y, 0.6, r=110, mult=1.3)
        yield 0.6
        self.ev('rnond', int(b.x), int(b.y), 90)
        self.ev('shake', b.x, b.y, 10)
        b.invuln = False
        tgt = self.players.get(b.target)
        if tgt is not None:
            b.face = math.atan2(tgt.y - b.y, tgt.x - b.x)
        yield self.j_pose_set(b, 'appear', 0.5)
        yield from self.j_recover(b, 0.9)

    def jm_llamada(self, b):
        """Le canta a la gente de Aguaclara: los ahogados se levantan del agua del salón."""
        b.rn_call_t = self.time
        yield self.j_pose_set(b, 'gold_w', 0.8, 2.0)
        b.track = 0
        self.j_say(b, 'llamada', 0.9)
        a = J.ARENAS[b.arena]
        n = min(MAX_ADDS - len(self.rn_adds(b.arena)), 3 if b.p2 else 2)
        import hundida as HU
        for i in range(max(0, n)):
            ang = b.face + math.pi + (i - (n - 1) / 2) * 1.2
            x, y = b.x + math.cos(ang) * 170, b.y + math.sin(ang) * 170
            if not J.inside(a, x, y, 40):
                x, y = (b.x + a['x']) / 2 + self.rnd.uniform(-80, 80), (b.y + a['y']) / 2 + self.rnd.uniform(-80, 80)
            x, y = self.free_spot_near(x, y, 14, 80)
            self.ev('rnond', int(x), int(y), 40)
            e = self.spawn_enemy('ahogado', x, y, HU.GLEVEL)
            e.j_add = b.arena
            e.runes = 0                       # los de Aguaclara no llevan nada encima
            e.target = b.target
        yield self.j_pose_set(b, 'gold_w', 0.7)
        yield self.j_pose_set(b, 'rise', 0.4)

    def jm_reina_barrido(self, b):
        """Gira, y el pelo y la cola del vestido barren alrededor: dos vueltas (tres con rabia)."""
        yield self.j_pose_set(b, 'spin_w', self.j_delay(b, 0.55), 1.4)
        b.track = 0
        for i in range(3 if b.p2 else 2):
            self.j_pose_set(b, 'spin_s', 0.42)
            self.j_slam_spin(b, 160, 0.95)
            yield 0.44
        yield from self.j_recover(b, 0.9)

    def jm_marea(self, b):
        """(Rabia) Respira hondo y sube el agua de todo el salón: solo se salva quien se arrima a una columna."""
        yield self.j_pose_set(b, 'gold_w', 0.6, 0.5)
        b.track = 0
        self.j_say(b, 'marea')
        T = 3.2
        a = J.ARENAS[b.arena]
        x0, y0, x1, y1 = a['box']
        pil = self.rn_pillars(b)
        self.ev('rnmarea', int(a['x']), int(a['y']), T)
        step = 92
        y = y0 + step / 2
        while y < y1:
            x = x0 + step / 2
            while x < x1:
                if all((x - px) ** 2 + (y - py) ** 2 > PILLAR_SAFE ** 2 for px, py in pil):
                    self.rn_water(b, x, y, T, r=66, vis=True)
                x += step
            y += step
        yield self.j_pose_set(b, 'gold_w', T)
        F = self.j_fight.get(b.arena) or {'ps': ()}
        for pid in F['ps']:
            p = self.players.get(pid)
            if p is None or not p.alive or not J.inside(a, p.x, p.y, -40):
                continue
            if all((p.x - px) ** 2 + (p.y - py) ** 2 > (PILLAR_SAFE - 30) ** 2 for px, py in pil):
                self.hurt_player(p, b.dmg * 1.9, '', b, 0, 0)          # el agua te cubre
                self.ev('rnond', int(p.x), int(p.y), 50)
        self.ev('shake', b.x, b.y, 16)
        yield self.j_pose_set(b, 'rise', 0.6)
        yield from self.j_recover(b, 0.8)
