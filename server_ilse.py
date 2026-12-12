# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-e3): Madre Ilse, la Santa de Cera, en el servidor (mixin de World, junto a
server_jefes.py).

Pelea en el presbiterio de la Catedral (jefes.ARENAS['presbiterio']; catedral.py), adonde se sube por la escalera de la
Santa desde el Coro de Cera. Es enorme y lenta. Lleva en la mano derecha el cirial, un candelero alto con una vela que
gotea, y en la cabeza una corona de velas que nunca se apagan. Lo que hace (HISTORIA.md: «lenta y enorme; la cera te
pega los pies; velas que estallan»):
- abrazo: abre los brazos y los cierra delante. Si te coge, te sella en cera: casi no te puedes mover un momento.
- manotazo: un barrido largo del brazo a un lado y, a veces, de vuelta.
- pisotón: levanta un pie y lo deja caer; salpica cera alrededor.
- goteo: inclina el cirial y te llueve cera caliente encima y alrededor; deja charcos.
- velas: planta velas encendidas a tu alrededor. La mecha tarda, pero estallan.
- arrastre: si estás lejos, se echa hacia delante y resbala sobre su propia cera, dejando un reguero.
- barrido: si te pones detrás, gira sobre sí misma con la falda de cera.
- nana (rabia, jefes.P2_MOVES): se arrodilla y canta. La cera le sale del cuerpo y cubre el suelo a su alrededor, un
  anillo de velas prende más allá, y al final de la nana la corona estalla en llamas. Hay que salir de la cera a tiempo,
  entre las velas.
Los charcos de cera (campos 'cera') te frenan; si te quedas en ellos sin rodar, la cera te pega los pies (te sella).
Al acabar la pelea se recoge la cera (il_clear, desde server_jefes.j_end y j_reset_boss).
"""
import math
import jefes as J

WAX_SLOW = 0.45        # lo que te frena un charco de cera
SEAL_SLOW = 0.1        # sellado en cera: casi quieto
SEAL_T = 1.1           # lo que dura el sello
STICK_T = 2.0          # lo que aguantas quieto en la cera antes de que te pegue los pies
MAX_WAX = 12           # charcos a la vez, como mucho


class IlseMixin:
    # ================================================================ la cera
    def il_wax(self, b, x, y, r=70, dur=7.0):
        """Un charco de cera en el suelo (dentro de la arena). Frena y quema un poco."""
        a = J.ARENAS.get(b.arena)
        if a and not J.inside(a, x, y, 10):
            return
        mine = [h for h in self.hazards if h['k'] == 'field' and h.get('kind') == 'cera' and h.get('owner') == b.id]
        if len(mine) >= MAX_WAX:
            self.hazards.remove(min(mine, key=lambda h: h['dur']))          # se seca el más viejo
        self.hazards.append(self.il_wax_h(b, x, y, r, dur))

    def il_wax_h(self, b, x, y, r=70, dur=7.0):
        return {'k': 'field', 'kind': 'cera', 'x': x, 'y': y, 'r': r, 'dur': dur, 'dps': b.dmg * 0.06, 'team': 'e',
                'elem': '', 'owner': b.id, 'tick': 0, 'slow': WAX_SLOW}

    def il_drip(self, b, x, y, t, r=58):
        """Una gota grande de cera caliente que cae en (x, y) al cabo de t segundos y deja un charco."""
        a = J.ARENAS.get(b.arena)
        if a and not J.inside(a, x, y, 12):
            return
        self.circle(x, y, r, t, b.dmg * 0.75, 'fuego', owner=b.id, wax=1, after=self.il_wax_h(b, x, y, r * 1.1, 6.0))

    def il_candle(self, b, x, y, t, r=84):
        """Una vela encendida que planta en el suelo: la mecha tarda t segundos y estalla."""
        a = J.ARENAS.get(b.arena)
        if a and not J.inside(a, x, y, 14):
            return
        self.circle(x, y, r, t, b.dmg * 1.4, 'fuego', owner=b.id, vela=1, after=self.il_wax_h(b, x, y, 56, 4.0))

    def il_seal(self, b, p):
        """La cera te sella: casi no te mueves un momento."""
        p.il_seal = self.time + SEAL_T
        p.il_wax = 0.0
        p.status['slow'] = [SEAL_T, SEAL_SLOW]
        self.ev('ilseal', int(p.x), int(p.y), p.id)

    def il_tick(self, b, dt):
        """Cada fotograma de la pelea: el sello no se va antes de tiempo, y quien se queda en la cera sin rodar se pega."""
        F = self.j_fight.get(b.arena)
        if not F:
            return
        wax = [h for h in self.hazards if h['k'] == 'field' and h.get('kind') == 'cera' and h.get('owner') == b.id]
        for pid in F['ps']:
            p = self.players.get(pid)
            if p is None or not p.alive or getattr(p, 'dead', False):
                continue
            if self.time < getattr(p, 'il_seal', 0.0):
                p.status['slow'] = [0.15, SEAL_SLOW]          # (los charcos no lo pisan con su freno, que es menos)
                continue
            inw = p.iframe <= 0 and any((p.x - h['x']) ** 2 + (p.y - h['y']) ** 2 < h['r'] ** 2 for h in wax)
            w = getattr(p, 'il_wax', 0.0)
            p.il_wax = w + dt if inw else max(0.0, w - dt * 2)
            if p.il_wax >= STICK_T:
                self.il_seal(b, p)

    def il_clear(self, k):
        if J.ARENAS.get(k, {}).get('boss') != 'ilse':
            return
        bid = self.j_boss.get(k)
        self.hazards = [h for h in self.hazards if not (h.get('owner') == bid and bid is not None)]
        for p in self.plist():
            p.il_seal = 0.0
            p.il_wax = 0.0

    def il_speed(self, b):
        return 0.72 + 0.2 * abs(math.sin(self.time * 1.6))     # se mece al andar, como si le pesara todo

    def il_snap_me(self, p):
        left = getattr(p, 'il_seal', 0.0) - self.time
        return {'ils': round(left, 1)} if left > 0 else {}

    def il_arc(self, b, rng, half, mult, kb=320, off=0.0):
        """Como j_arc, pero dice a quién ha dado."""
        a = b.face + off
        out = []
        for v in self.victims_of_enemy(b.x, b.y, rng + 10):
            ang = math.atan2(v.y - b.y, v.x - b.x)
            dd = math.hypot(v.x - b.x, v.y - b.y)
            if dd < b.r + 20 or abs((ang - a + math.pi) % math.tau - math.pi) <= half + math.atan2(getattr(v, 'r', 14), max(dd, 1)):
                if getattr(v, 'iframe', 0) <= 0:
                    out.append(v)
                self.enemy_hits(b, v, b.dmg * mult, math.cos(ang) * kb, math.sin(ang) * kb)
        self.ev('jsw', int(b.x), int(b.y), round(a, 2), int(rng), round(half, 2), b.kind, 1 if b.p2 else 0)
        return out

    # ================================================================ qué hace
    def j_choose_ilse(self, b, tgt, dist, behind):
        if getattr(tgt, 'flask_cd', 0) > 0.5 and dist < 600 and self.rnd.random() < 0.85:
            self.j_say(b, 'heal', 0.6)
            return 'abrazo' if dist < 240 else ('arrastre' if dist > 330 else 'goteo')
        if b.p2 and self.time - getattr(b, 'p2mv_t', -99.0) > 11.0 and self.rnd.random() < 0.26:
            b.p2mv_t = self.time
            return 'nana'
        if behind and dist < 210 and self.rnd.random() < 0.7:
            return 'barrido'
        if dist > 330:
            opts = ['velas', 'goteo', 'arrastre', 'velas'] + (['goteo'] if b.p2 else [])
        else:
            opts = ['abrazo', 'manotazo', 'manotazo', 'pisoton', 'goteo'] + (['velas', 'barrido', 'abrazo'] if b.p2 else [])
        opts = [o for o in opts if o != b.last_mv] or opts
        return self.rnd.choice(opts)

    # ================================================================ ataques
    def jm_abrazo(self, b):
        """Abre los brazos y los cierra delante. Si te coge, te sella en cera."""
        yield self.j_pose_set(b, 'cross_w', self.j_delay(b, 0.85), 2.2)
        b.track = 0
        self.j_pose_set(b, 'cross_s', 0.3)
        self.j_lunge(b, 160, 0.16)
        yield 0.12
        hit = [v for v in self.il_arc(b, 156, 1.0, 1.2, kb=90) if hasattr(v, 'pev')]      # (los jugadores)
        for v in hit:
            self.il_seal(b, v)
        if hit:
            self.j_say(b, 'abrazo')
        yield 0.35
        yield from self.j_recover(b, 1.1)

    def jm_manotazo(self, b):
        """Barrido largo del brazo a un lado y, a veces, de vuelta."""
        n = 2 if b.p2 or self.rnd.random() < 0.5 else 1
        for i in range(n):
            w, s_ = ('side_w', 'side_s') if i == 0 else ('back_w', 'back_s')
            yield self.j_pose_set(b, w, self.j_delay(b, 0.7) if i == 0 else 0.45, 2.4)
            b.track = 0
            self.j_pose_set(b, s_, 0.26)
            self.j_lunge(b, 120, 0.12)
            yield 0.1
            self.j_arc(b, 178, 1.15, 1.1, kb=440, off=0.35 if i == 0 else -0.35)
            yield 0.2
        yield from self.j_recover(b, 0.9)

    def jm_pisoton(self, b):
        """Levanta un pie y lo deja caer: la onda y la cera que salpica alrededor."""
        yield self.j_pose_set(b, 'jump_w', self.j_delay(b, 0.8), 1.6)
        b.track = 0
        self.j_pose_set(b, 'jump_s', 0.3)
        yield 0.08
        self.j_slam(b, b.x, b.y, 150, 1.3, kb=480)
        n = 7 if b.p2 else 5
        off = self.rnd.random() * math.tau
        for i in range(n):
            ang = off + i / n * math.tau
            self.il_drip(b, b.x + math.cos(ang) * 200, b.y + math.sin(ang) * 200, 0.45 + 0.05 * i, r=46)
        yield 0.3
        yield from self.j_recover(b, 1.0)

    def jm_goteo(self, b):
        """Inclina el cirial: te llueve cera caliente encima y alrededor."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'summon', 0.8, 2.0)
        b.track = 0
        if tgt is not None:
            pts = [(tgt.x, tgt.y)]
            n = 6 if b.p2 else 4
            off = self.rnd.random() * math.tau
            for i in range(n):
                ang = off + i / n * math.tau
                d = self.rnd.uniform(90, 170)
                pts.append((tgt.x + math.cos(ang) * d, tgt.y + math.sin(ang) * d))
            for i, (x, y) in enumerate(pts):
                self.il_drip(b, x, y, 0.85 + 0.14 * i)
        yield self.j_pose_set(b, 'summon', 0.7)
        yield from self.j_recover(b, 0.7)

    def jm_velas(self, b):
        """Planta velas encendidas a tu alrededor; la mecha tarda, pero estallan."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'kneel', 0.7, 1.2)
        b.track = 0
        self.j_say(b, 'velas', 0.6)
        if tgt is not None:
            n = 6 if b.p2 else 4
            fuse = 2.0 if b.p2 else 2.4
            off = self.rnd.random() * math.tau
            self.il_candle(b, tgt.x, tgt.y, fuse + 0.4)
            for i in range(n):
                ang = off + i / n * math.tau
                self.il_candle(b, tgt.x + math.cos(ang) * 165, tgt.y + math.sin(ang) * 165, fuse + 0.15 * i)
        yield self.j_pose_set(b, 'kneel', 0.6)
        yield self.j_pose_set(b, 'rise', 0.5)
        yield from self.j_recover(b, 0.6)

    def jm_arrastre(self, b):
        """Se echa hacia delante y resbala sobre su propia cera, dejando un reguero."""
        yield self.j_pose_set(b, 'stab_w', self.j_delay(b, 0.8), 2.6)
        b.track = 0
        x0, y0 = b.x, b.y
        self.j_pose_set(b, 'stab_s', 0.6)
        self.j_lunge(b, 560, 0.55, hit=1.2)
        yield 0.6
        L = math.hypot(b.x - x0, b.y - y0)
        for i in range(1, 5):
            u = i / 4
            self.il_wax(b, x0 + (b.x - x0) * u, y0 + (b.y - y0) * u, 62, 6.0)
        if L < 40:
            self.il_wax(b, b.x, b.y, 62, 6.0)
        yield from self.j_recover(b, 1.2)

    def jm_ilse_barrido(self, b):
        """Gira sobre sí misma con la falda de cera: dos vueltas (tres con rabia)."""
        yield self.j_pose_set(b, 'spin_w', self.j_delay(b, 0.6), 1.4)
        b.track = 0
        for i in range(3 if b.p2 else 2):
            self.j_pose_set(b, 'spin_s', 0.45)
            self.j_slam_spin(b, 168, 1.0)
            yield 0.46
        yield from self.j_recover(b, 1.0)

    def jm_nana(self, b):
        """(Rabia) La nana: la cera cubre el suelo a su alrededor, prende un anillo de velas y al final la corona estalla."""
        yield self.j_pose_set(b, 'kneel', 0.9, 0.5)
        b.track = 0
        self.j_say(b, 'nana')
        self.ev('ilnana', int(b.x), int(b.y), b.id)
        self.il_wax(b, b.x, b.y, 270, 4.6)
        off = self.rnd.random() * math.tau
        for i in range(8):
            ang = off + i / 8 * math.tau
            self.il_candle(b, b.x + math.cos(ang) * 340, b.y + math.sin(ang) * 340, 2.9 + 0.06 * i, r=80)
        self.circle(b.x, b.y, 236, 3.3, b.dmg * 1.6, 'fuego', owner=b.id, pillar=1)
        yield self.j_pose_set(b, 'kneel', 3.3)
        self.ev('shake', b.x, b.y, 16)
        yield self.j_pose_set(b, 'rise', 0.6)
        yield from self.j_recover(b, 0.8)
