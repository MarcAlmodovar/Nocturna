# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-d): Osric, el Sepulturero Mayor, en el servidor (mixin de World, junto a server_jefes.py).

Guarda la explanada de las Puertas de la Necrópolis (jefes.ARENAS['puertas']; el sitio 'explanada_sepulturero' de
sitios.py) y la llave de la verja (atajos.GATES['necropolis'], need 'jd:osric'). Es enorme y lento; pega con la pala
de sepulturero y lleva a la espalda un ataúd pequeño. Lo que hace (HISTORIA.md: «entierra la arena y saca muertos»):
- palada: levanta la pala con las dos manos y la clava delante; barrido: un tajo de pala a un lado y, a veces, de vuelta.
- tierra: echa una palada de tierra en abanico (terrones que te frenan).
- fosa: clava la pala y el suelo se abre en fila hacia ti, fosa tras fosa (círculos 'grave': el cliente abre el hoyo).
- muertos: golpea una lápida y se levantan los viejos muertos de la Necrópolis (esqueletos; como mucho MAX_ADDS a la
  vez). Se los lleva la tierra cuando acaba la pelea (os_clear, desde server_jefes.j_end y j_reset_boss).
- ataud (rabia, jefes.P2_MOVES): se descuelga el ataúd de la espalda y lo hace girar con la cadena: dos vueltas y un
  golpe que abre fosas alrededor.
"""
import math
import jefes as J

MAX_ADDS = 4


class OsricMixin:
    # ================================================================ los muertos que levanta
    def os_adds(self, k):
        return [e for e in self.ents.values() if getattr(e, 'j_add', None) == k and e.alive]

    def os_clear(self, k):
        """Se acaba la pelea (ganes o pierdas): los muertos vuelven a la tierra."""
        for e in list(self.ents.values()):
            if getattr(e, 'j_add', None) == k:
                if e.alive:
                    self.ev('jfosa', int(e.x), int(e.y), 30)
                e.alive = False
                self.ents.pop(e.id, None)

    def os_speed(self, b):
        return 0.8 + 0.3 * abs(math.sin(self.time * 2.0))           # arrastra los pies

    # ================================================================ qué hace
    def j_choose_osric(self, b, tgt, dist, behind):
        if behind and dist < 150 and self.rnd.random() < 0.7:
            return 'barrido'
        if len(self.os_adds(b.arena)) < 2 and self.time - getattr(b, 'os_raise_t', -99.0) > 14.0 and \
                self.rnd.random() < 0.35:
            return 'muertos'
        if dist > 320:
            opts = ['tierra', 'fosa', 'tierra'] + (['fosa', 'muertos'] if b.p2 else [])
        else:
            opts = ['palada', 'barrido', 'barrido', 'palada', 'fosa'] + (['tierra'] if dist > 170 else []) + \
                (['tierra', 'palada'] if b.p2 else [])
        opts = [o for o in opts if o != b.last_mv] or opts
        return self.rnd.choice(opts)

    def j_grave(self, b, x, y, t, r=40, mult=0.9):
        """Una fosa que se abre en (x, y) al cabo de t segundos (dentro de la arena)."""
        a = J.ARENAS.get(b.arena)
        if a and not J.inside(a, x, y, 10):
            return
        self.circle(x, y, r, t, b.dmg * mult, '', owner=b.id, grave=1)

    # ================================================================ ataques
    def jm_palada(self, b):
        """Levanta la pala con las dos manos, tiembla arriba y la clava delante: la tierra salta en corro."""
        yield self.j_pose_set(b, 'over_w', 0.62, 2.6)
        yield self.j_pose_set(b, 'over_h', self.j_delay(b, 0.2), 1.2)
        b.track = 0
        self.j_pose_set(b, 'over_s', 0.24)
        yield 0.08
        fx, fy = self.j_front(b, 70)
        self.j_slam(b, fx, fy, 96, 1.35, kb=420)
        yield 0.2
        yield from self.j_recover(b, 0.95)

    def jm_osric_barrido(self, b):
        """Tajo de pala de lado (el filo, no la cara) y, a veces, de vuelta."""
        n = 2 if self.rnd.random() < 0.5 or b.p2 else 1
        for i in range(n):
            w, s_ = ('side_w', 'side_s') if i == 0 else ('back_w', 'back_s')
            yield self.j_pose_set(b, w, 0.55 if i == 0 else self.j_delay(b, 0.3), 2.8)
            b.track = 0
            self.j_pose_set(b, s_, 0.22)
            self.j_lunge(b, 200, 0.1)
            yield 0.08
            self.j_arc(b, 132, 1.25, 1.0, kb=400, off=0.35 if i == 0 else -0.35)
            yield 0.16
        yield from self.j_recover(b, 0.7)

    def jm_tierra(self, b):
        """Hunde la pala, la carga de tierra y te la echa en abanico: los terrones pesan y te frenan."""
        yield self.j_pose_set(b, 'thr_w', self.j_delay(b, 0.55), 3.2)
        b.track = 0
        self.j_pose_set(b, 'thr_s', 0.28)
        n = 7 if b.p2 else 5
        for i in range(n):
            a = b.face + (i - (n - 1) / 2) * 0.17
            x, y = b.x + math.cos(a) * 30, b.y + math.sin(a) * 30
            spd = 470 + self.rnd.uniform(-40, 40)
            self.projs.append(dict(id=self.nid(), x=x, y=y, vx=math.cos(a) * spd, vy=math.sin(a) * spd, r=11,
                                   dmg=b.dmg * 0.45, team='e', owner=b.id, kind='roca', life=1.3, pierce=0, hit=set(),
                                   elem='', boom=0, homing=0, slow=True, ox=x, oy=y))
        self.ev('jfosa', int(b.x + math.cos(b.face) * 40), int(b.y + math.sin(b.face) * 40), 22)
        yield 0.3
        yield from self.j_recover(b, 0.6)

    def jm_fosa(self, b):
        """Clava la pala y el suelo se abre en fila hacia ti (tres filas en abanico, con rabia); la última fosa, a tus pies."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'over_w', 0.5, 3.0)
        b.track = 0
        self.j_pose_set(b, 'over_s', 0.3)
        yield 0.1
        a0 = b.face
        for off in ([0.0] if not b.p2 else [-0.34, 0.0, 0.34]):
            a = a0 + off
            for i in range(8):
                d = 80 + i * 50
                self.j_grave(b, b.x + math.cos(a) * d, b.y + math.sin(a) * d, 0.35 + i * 0.08)
        if tgt is not None:
            self.j_grave(b, tgt.x, tgt.y, 1.1, r=54, mult=1.0)
        yield self.j_pose_set(b, 'over_s', 0.5)
        yield self.j_pose_set(b, 'rise', 0.45)

    def jm_muertos(self, b):
        """Golpea una lápida con la pala y llama a los viejos muertos de la Necrópolis: salen de la tierra a su alrededor."""
        b.os_raise_t = self.time
        yield self.j_pose_set(b, 'summon', 0.7, 2.0)
        b.track = 0
        self.j_say(b, 'muertos', 0.8)
        a = J.ARENAS[b.arena]
        n = min(MAX_ADDS - len(self.os_adds(b.arena)), 3 if b.p2 else 2)
        from data import BIOMES
        bi = self.gm.biome_at(b.x, b.y)
        lvl = BIOMES[bi]['tier'] * 2 - 1 if bi in BIOMES else 3        # como los muertos de la Necrópolis (grupos.py)
        for i in range(max(0, n)):
            ang = b.face + math.pi + (i - (n - 1) / 2) * 1.1
            x, y = b.x + math.cos(ang) * 150, b.y + math.sin(ang) * 150
            if not J.inside(a, x, y, 30):
                x, y = (b.x + a['x']) / 2, (b.y + a['y']) / 2
            self.ev('jfosa', int(x), int(y), 30)
            e = self.spawn_enemy('esqueleto', x, y, lvl)
            e.j_add = b.arena
            e.runes = 0                       # los muertos del Sepulturero no llevan nada encima
            e.target = b.target
        yield self.j_pose_set(b, 'summon', 0.6)
        yield self.j_pose_set(b, 'rise', 0.4)

    def jm_ataud(self, b):
        """(Rabia) Se descuelga el ataúd de la espalda y lo hace girar con la cadena: dos vueltas y un golpe que abre
        fosas en corro."""
        yield self.j_pose_set(b, 'flurry_w', 0.6, 2.0)
        b.track = 0
        self.j_pose_set(b, 'flurry_s', 0.9)
        for i in range(2):
            self.j_slam_spin(b, 130 + i * 30, 0.85)
            yield 0.4
        yield self.j_pose_set(b, 'over_h', 0.3, 1.0)
        b.track = 0
        self.j_pose_set(b, 'over_s', 0.25)
        fx, fy = self.j_front(b, 80)
        self.j_slam(b, fx, fy, 120, 1.4, kb=460)
        for i in range(8):
            ang = b.face + i / 8 * math.tau
            self.j_grave(b, b.x + math.cos(ang) * 190, b.y + math.sin(ang) * 190, 0.55)
        yield 0.3
        yield from self.j_recover(b, 1.0)
