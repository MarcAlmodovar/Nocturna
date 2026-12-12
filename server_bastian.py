# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-e1): el Hermano Bastian, el Inquisidor, en el servidor (mixin de World, junto a
server_jefes.py).

Guarda la nave de la Catedral de la Llama Velada (jefes.ARENAS['nave']; catedral.py). Lleva en la mano derecha el
mangual de la Inquisición y en la izquierda la antorcha con la que enciende las hogueras. Lo que hace (HISTORIA.md:
«mangual y hogueras; te marca y castiga si te curas»):
- mangual: levanta el mangual, la bola gira por encima de su cabeza y cae delante (si estás lejos, avanza antes).
- latigazo: un barrido largo de la cadena a un lado y, a veces, de vuelta.
- remolino: hace girar el mangual a su alrededor, dos vueltas.
- hoguera: levanta la antorcha y señala: donde estás y a tus lados prenden hogueras que siguen ardiendo un rato.
- marca: te señala con la antorcha y te marca como hereje (una llama roja sobre la cabeza, MARK_T segundos).
- castigo: si te curas estando marcado, te cae encima una columna de fuego (sin aviso largo). Si te curas sin marca, te
  marca o se te echa encima con el mangual.
- autodefe (rabia, jefes.P2_MOVES): «auto de fe»: se arrodilla, reza, y el fuego sale de él en tres anillos.
La marca se borra al acabar la pelea (bs_clear, desde server_jefes.j_end y j_reset_boss).
"""
import math
import jefes as J

MARK_T = 16.0          # lo que dura la marca del hereje
MAX_FIRES = 7          # hogueras encendidas a la vez, como mucho


class BastianMixin:
    # ================================================================ la marca del hereje
    def bs_marked(self, p):
        return getattr(p, 'bs_mark', 0.0) > self.time

    def bs_mark(self, b, p):
        p.bs_mark = self.time + MARK_T
        b.bs_mark_t = self.time
        self.ev('jmark', int(p.x), int(p.y), p.id)      # (x, y primero: el servidor reparte los eventos por distancia)

    def bs_clear(self, k):
        if J.ARENAS.get(k, {}).get('boss') != 'bastian':
            return
        for p in self.plist():
            p.bs_mark = 0.0

    def bs_snap_me(self, p):
        left = getattr(p, 'bs_mark', 0.0) - self.time
        return {'bsm': round(left, 1)} if left > 0 else {}

    def bs_speed(self, b):
        return 0.85                    # anda despacio, como en procesión

    # ================================================================ qué hace
    def j_choose_bastian(self, b, tgt, dist, behind):
        marked = self.bs_marked(tgt)
        if getattr(tgt, 'flask_cd', 0) > 0.5 and dist < 700:
            if marked:
                self.j_say(b, 'castigo', 0.9)
                return 'castigo'
            if self.rnd.random() < 0.85:
                self.j_say(b, 'heal', 0.6)
                return 'marca' if b.last_mv != 'marca' else 'mangual'
        p2m = J.P2_MOVES.get(b.kind)
        if b.p2 and self.time - getattr(b, 'p2mv_t', -99.0) > 9.0 and self.rnd.random() < 0.24:
            b.p2mv_t = self.time
            return p2m
        if not marked and self.time - getattr(b, 'bs_mark_t', -99.0) > 20.0 and self.rnd.random() < 0.3:
            return 'marca'
        if behind and dist < 170 and self.rnd.random() < 0.7:
            return 'latigazo'
        if dist > 320:
            opts = ['hoguera', 'mangual', 'hoguera'] + (['hoguera', 'remolino'] if b.p2 else [])
        else:
            opts = ['mangual', 'latigazo', 'latigazo', 'mangual', 'remolino'] + (['hoguera'] if dist > 180 else []) + \
                (['remolino', 'latigazo'] if b.p2 else [])
        opts = [o for o in opts if o != b.last_mv] or opts
        return self.rnd.choice(opts)

    def bs_fire(self, b, x, y, t, r=58, dur=5.0):
        """Una hoguera que prende en (x, y) al cabo de t segundos y sigue ardiendo dur segundos (dentro de la arena)."""
        a = J.ARENAS.get(b.arena)
        if a and not J.inside(a, x, y, 16):
            return
        n = sum(1 for h in self.hazards if h['k'] == 'field' and h.get('owner') == b.id) + \
            sum(1 for h in self.hazards if h['k'] == 'circle' and h.get('owner') == b.id and h.get('after'))
        after = None
        if n < MAX_FIRES:
            after = {'k': 'field', 'kind': 'fuego', 'x': x, 'y': y, 'r': r * 0.9, 'dur': dur, 'dps': b.dmg * 0.4,
                     'team': 'e', 'elem': 'fuego', 'owner': b.id, 'tick': 0}
        self.circle(x, y, r, t, b.dmg * 0.8, 'fuego', owner=b.id, after=after)

    # ================================================================ ataques
    def jm_mangual(self, b):
        """Levanta el mangual, la bola da vueltas por encima de la cabeza y cae delante con todo el peso."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'over_w', 0.55, 2.6)
        yield self.j_pose_set(b, 'over_h', self.j_delay(b, 0.25), 1.4)
        b.track = 0
        if tgt is not None and math.hypot(tgt.x - b.x, tgt.y - b.y) > 200:
            self.j_lunge(b, 420, 0.22)
        self.j_pose_set(b, 'over_s', 0.24)
        yield 0.1
        fx, fy = self.j_front(b, 92)
        self.j_slam(b, fx, fy, 90, 1.4, kb=430)
        if b.p2:
            self.bs_fire(b, fx, fy, 0.05, r=50, dur=3.0)
        yield 0.2
        yield from self.j_recover(b, 0.9)

    def jm_latigazo(self, b):
        """Barrido largo de la cadena del mangual a un lado y, a veces, de vuelta."""
        n = 2 if self.rnd.random() < 0.55 or b.p2 else 1
        for i in range(n):
            w, s_ = ('side_w', 'side_s') if i == 0 else ('back_w', 'back_s')
            yield self.j_pose_set(b, w, 0.5 if i == 0 else self.j_delay(b, 0.28), 2.8)
            b.track = 0
            self.j_pose_set(b, s_, 0.22)
            self.j_lunge(b, 160, 0.1)
            yield 0.08
            self.j_arc(b, 158, 1.15, 1.05, kb=380, off=0.35 if i == 0 else -0.35)
            yield 0.16
        yield from self.j_recover(b, 0.7)

    def jm_bastian_remolino(self, b):
        """Hace girar el mangual a su alrededor: dos vueltas (tres con rabia)."""
        yield self.j_pose_set(b, 'spin_w', self.j_delay(b, 0.6), 1.6)
        b.track = 0
        n = 3 if b.p2 else 2
        for i in range(n):
            self.j_pose_set(b, 'spin_s', 0.4)
            self.j_slam_spin(b, 150, 0.9)
            yield 0.42
        yield from self.j_recover(b, 1.0)

    def jm_hoguera(self, b):
        """Levanta la antorcha y señala: prenden hogueras donde estás y a tus lados (cinco, con rabia)."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'summon', 0.7, 2.2)
        b.track = 0
        self.j_say(b, 'hoguera', 0.5)
        if tgt is not None:
            ang = math.atan2(tgt.y - b.y, tgt.x - b.x)
            px, py = -math.sin(ang), math.cos(ang)          # de lado, respecto a la línea entre él y tú
            for i, sd in enumerate([0, 1, -1] + ([2, -2] if b.p2 else [])):
                self.bs_fire(b, tgt.x + px * sd * 105, tgt.y + py * sd * 105, 0.9 + 0.12 * i)
        yield self.j_pose_set(b, 'summon', 0.6)
        yield from self.j_recover(b, 0.6)

    def jm_marca(self, b):
        """Te señala con la antorcha: hereje. Si te curas mientras te dura la marca, te castiga."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'taunt', 0.55, 3.0)
        if tgt is not None and tgt.alive:
            self.j_say(b, 'marca')
            self.bs_mark(b, tgt)
        yield self.j_pose_set(b, 'taunt', 0.5)
        yield self.j_pose_set(b, 'over_r', 0.3)

    def jm_castigo(self, b):
        """Te has curado con la marca: una columna de fuego te cae encima casi sin aviso, y deja el suelo ardiendo."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'gold_w', 0.25, 4.0)
        if tgt is not None:
            self.circle(tgt.x, tgt.y, 74, 0.55, b.dmg * 1.6, 'fuego', owner=b.id, pillar=1,
                        after={'k': 'field', 'kind': 'fuego', 'x': tgt.x, 'y': tgt.y, 'r': 64, 'dur': 3.0,
                               'dps': b.dmg * 0.4, 'team': 'e', 'elem': 'fuego', 'owner': b.id, 'tick': 0})
            self.bs_mark(b, tgt)                  # la marca se renueva: sigues siendo hereje
        yield self.j_pose_set(b, 'gold_s', 0.4)
        yield from self.j_recover(b, 0.6)

    def jm_autodefe(self, b):
        """(Rabia) Auto de fe: se arrodilla, reza, y el fuego sale de él en tres anillos, uno detrás de otro."""
        yield self.j_pose_set(b, 'kneel', 0.9, 0.5)
        b.track = 0
        self.j_say(b, 'autodefe')
        for ring, (R, n) in enumerate(((120, 8), (220, 12), (320, 16))):
            off = ring * 0.25
            for i in range(n):
                ang = (i + off) / n * math.tau
                self.bs_fire(b, b.x + math.cos(ang) * R, b.y + math.sin(ang) * R, 0.7 + ring * 0.45, r=46, dur=1.6)
        yield self.j_pose_set(b, 'kneel', 1.6)
        yield self.j_pose_set(b, 'rise', 0.5)
        yield from self.j_recover(b, 0.8)
