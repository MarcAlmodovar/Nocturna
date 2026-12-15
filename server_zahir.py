# -*- coding: utf-8 -*-
"""Modo historia, Acto III (III-b): Zahir, el Jinete del Simún, en el servidor (mixin de World, junto a server_jefes.py).

Pelea en la Garganta del Simún (jefes.ARENAS['garganta']), dentro de la tormenta: él va a caballo y tú a pie. Guiaba
caravanas; hace treinta y cuatro años abrió un cofre con un Resquicio para que el viento parase a los que se llevaban a su
hijo Hamid, y el viento no ha parado desde entonces. Para a todo el que pasa y le mira la cara (HISTORIA.md 2.7).

A caballo (b.mount) da vueltas alrededor de ti y:
- carga: la yegua escarba y se lanza; te atraviesa la arena entera (con rabia, vuelve otra vez y deja surcos que revientan).
- pasada: te pasa al galope por un lado y corta con la lanza.
- jabalinas: tres (cuatro con rabia), una detrás de otra, mientras galopa de costado.
- encabritar: la yegua se levanta y cae con los cascos. coces: si te pones detrás.
- mirar: se te acerca al paso y se agacha a mirarte la cara. «No eres tú.» Y el lanzazo, tarde.
- simun (rabia, jefes.P2_MOVES): se mete en la tormenta y cruza la arena a todo galope varias veces, desde donde no lo ves.
Si le rompes la postura, se cae (zh_fall) y pelea a pie con la cimitarra un rato: es cuando más daño se le hace. Luego
silba (tres notas), la yegua vuelve y se monta de un salto (montar).
Con rabia, además, rachas de viento que te empujan (zh_tick).
"""
import math
import jefes as J

TAU = math.tau
FOOT_T = (15.0, 11.0)      # lo que aguanta a pie antes de silbar (sin rabia, con rabia)
RIDE_R = 300               # a qué distancia da vueltas alrededor de ti
CROSS = 0.85               # lo que se ve venir cada cruce del simún


def _ad(a, b):
    return (a - b + math.pi) % TAU - math.pi


class ZahirMixin:
    # ================================================================ estado
    def zh_reset(self, b):
        """Al ponerlo en su sitio: montado y sin nada suyo por el suelo (server_jefes.j_reset_boss)."""
        b.mount = True
        b.r = J.DEFS['zahir']['r']
        b.foot_t = 0.0
        b.zh_gust = 8.0
        b.zh_wind = None
        self.hazards = [h for h in self.hazards if h.get('owner') != b.id]
        self.projs = [q for q in self.projs if q.get('owner') != b.id]

    def zh_boss(self):
        b = self.j_get('garganta')
        return b if b is not None and b.kind == 'zahir' else None

    def zh_snap_me(self, p):
        b = self.zh_boss()
        return {'zh': 1 if b.mount else 0} if b is not None else {}

    def zh_fall(self, b):
        """Le has roto la postura a caballo: se cae, la yegua se espanta y él se queda a pie (server_d.d_post_hurt)."""
        if not getattr(b, 'mount', False):
            return
        b.mount = False
        b.r = 20
        b.foot_t = FOOT_T[1 if b.p2 else 0]
        b.lt = 0.0
        b.track = 0.0
        b.invuln = False
        b.interrupt = True
        self.ev('zhcae', int(b.x), int(b.y), round(b.face, 2))
        self.j_say(b, 'caida')

    def zh_open(self):
        """Ha caído: el viento se para y la tormenta que cerraba la Garganta se deshace (atajos.GATES['simun'])."""
        import atajos as AT
        if hasattr(self, 'at_open') and 'simun' not in self.at_open:
            self.at_open.add('simun')
            self.at_apply()
            x, y = AT.center('simun')
            self.ev('at', 'open', 'simun', int(x), int(y))

    # ================================================================ cada fotograma de la pelea
    def zh_tick(self, b, dt):
        if not b.mount:
            b.foot_t -= dt
        F = self.j_fight.get(b.arena)
        if not F or not b.p2:
            return
        # rachas: avisan un poco antes (zhracha) y luego empujan a todos hacia el mismo lado
        w = b.zh_wind
        if w is None:
            b.zh_gust -= dt
            if b.zh_gust <= 0 and b.gen is not None and b.last_mv != 'simun':
                a = self.rnd.uniform(0, TAU)
                b.zh_wind = [a, self.time + 0.9, self.time + 2.9, 0.0]
                self.ev('zhracha', round(a, 2), 0.9, 2.0)
            return
        a, t0, t1, nxt = w
        if self.time > t1:
            b.zh_wind = None
            b.zh_gust = self.rnd.uniform(7.0, 11.0)
        elif self.time > t0 and self.time > nxt:
            w[3] = self.time + 0.2
            for pid in F['ps']:
                p = self.players.get(pid)
                if p is not None and p.alive and not getattr(p, 'dead', False) and p.iframe <= 0:
                    p.pev.append(['kb', round(math.cos(a) * 115), round(math.sin(a) * 115)])
                    b.zh_pushes = getattr(b, 'zh_pushes', 0) + 1         # (lo miran las pruebas)

    def zh_speed(self, b):
        return 1.0 if b.mount else 0.62

    def zh_ride(self, b, tgt, dist, dt):
        """Entre ataques, a caballo: da vueltas al trote alrededor de ti, siempre hacia delante (un caballo no anda de lado)."""
        if J.edge(J.ARENAS[b.arena], b.x, b.y) < 90 and getattr(b, 'zh_turn', 0) < self.time:
            b.strafe = -(getattr(b, 'strafe', 1) or 1)
            b.zh_turn = self.time + 1.5
        sd = getattr(b, 'strafe', 1) or 1
        out = math.atan2(b.y - tgt.y, b.x - tgt.x)
        k = max(-1.0, min(1.0, (dist - RIDE_R) / 160))
        want = out + sd * (math.pi / 2 + k * 1.2)
        b.face += max(-5.0 * dt, min(5.0 * dt, _ad(want, b.face)))
        spd = b.spd * (1.15 if b.p2 else 1.0)
        if self.j_move(b, math.cos(b.face) * spd * dt, math.sin(b.face) * spd * dt):
            a = J.ARENAS[b.arena]
            b.face = math.atan2(a['y'] - b.y, a['x'] - b.x) + sd * 0.5
        self.j_pose_set(b, 'walk', 0.6)

    # ================================================================ qué hace
    def j_choose_zahir(self, b, tgt, dist, behind):
        healing = getattr(tgt, 'flask_cd', 0) > 0.5
        if healing and dist < 700 and self.rnd.random() < 0.85:
            self.j_say(b, 'heal', 0.6)
            return ('carga' if dist > 200 else 'pasada') if b.mount else ('zarpazo' if dist > 150 else 'tajos')
        if not b.mount:
            if b.foot_t <= 0:
                return 'montar'
            opts = ['zarpazo', 'arena', 'zarpazo'] if dist > 230 else ['tajos', 'tajos', 'arena', 'media_luna']
            if behind and dist < 190:
                opts = ['media_luna', 'media_luna', 'tajos']
        else:
            if b.p2 and self.time - getattr(b, 'p2mv_t', -99.0) > 15.0 and self.rnd.random() < 0.35:
                return 'simun'
            away = abs(_ad(math.atan2(tgt.y - b.y, tgt.x - b.x), b.face)) > 2.4
            if away and dist < 170 and self.rnd.random() < 0.75:
                return 'coces'
            if dist > 330:
                opts = ['carga', 'jabalinas', 'pasada', 'carga']
            else:
                opts = ['pasada', 'pasada', 'encabritar', 'carga', 'jabalinas']
                if self.time - getattr(b, 'zh_mira', -99.0) > 20.0:
                    opts += ['mirar', 'mirar']
        opts = [o for o in opts if o != b.last_mv] or opts
        return self.rnd.choice(opts)

    # ================================================================ ayudas
    def zh_aim(self, b, lead=0.0):
        """Se gira hacia su presa (adelantándose un poco a donde va)."""
        t = self.players.get(b.target)
        if t is None:
            return None, 300.0
        x, y = t.x + getattr(t, 'vx', 0) * lead, t.y + getattr(t, 'vy', 0) * lead
        b.face = math.atan2(y - b.y, x - b.x)
        return t, math.hypot(x - b.x, y - b.y)

    def zh_gallop(self, b, spd, t, hit):
        """Galopa recto t segundos; se para si llega al borde. Cada 0,1 s devuelve el control (para cortar, dejar surco...)."""
        a = J.ARENAS[b.arena]
        self.j_lunge(b, spd, t, hit=hit)
        n = 0
        while n * 0.05 < t:
            n += 1
            if J.edge(a, b.x + math.cos(b.face) * 60, b.y + math.sin(b.face) * 60) < 30:
                break
            yield 0.05
        b.lt = 0.0

    # ================================================================ a caballo
    def jm_zahir_carga(self, b):
        """La yegua escarba y se lanza en línea recta (con rabia, da la vuelta y vuelve, y el surco revienta detrás)."""
        n = 2 if b.p2 or self.rnd.random() < 0.3 else 1
        for i in range(n):
            self.ev('zhgal', int(b.x), int(b.y), 0)
            yield self.j_pose_set(b, 'stab_w', self.j_delay(b, 0.75) if i == 0 else 0.55, 5.5)
            b.track = 0
            _, d = self.zh_aim(b, 0.12)
            T = min(1.25, (d + 320) / 840)
            self.j_pose_set(b, 'stab_s', T)
            self.ev('zhgal', int(b.x), int(b.y), 1)
            last = (b.x, b.y)
            for w in self.zh_gallop(b, 840, T, 1.25):
                yield w
                if b.p2 and math.hypot(b.x - last[0], b.y - last[1]) > 120:
                    last = (b.x, b.y)
                    self.circle(b.x, b.y, 46, 0.75, b.dmg * 0.6, '', owner=b.id, arena=1)
            yield self.j_pose_set(b, 'over_r', 0.3, 3.0)
        yield from self.j_recover(b, 0.8)

    def jm_zahir_pasada(self, b):
        """Te pasa al galope por un lado y corta con la lanza al llegar a tu altura."""
        yield self.j_pose_set(b, 'side_w', self.j_delay(b, 0.5), 4.0)
        b.track = 0
        tgt = self.players.get(b.target)
        if tgt is None:
            return
        sd = 1 if self.rnd.random() < 0.5 else -1
        d = math.hypot(tgt.x - b.x, tgt.y - b.y) + 1e-6
        base = math.atan2(tgt.y - b.y, tgt.x - b.x)
        b.face = base + sd * math.atan2(84, max(d, 90))          # apunta a pasar a 84 píxeles de ti
        T = min(1.1, (d + 260) / 760)
        self.ev('zhgal', int(b.x), int(b.y), 1)
        cut = False
        for w in self.zh_gallop(b, 760, T, 0):
            yield w
            ahead = (tgt.x - b.x) * math.cos(b.face) + (tgt.y - b.y) * math.sin(b.face)
            if not cut and ahead < 60:
                cut = True
                self.j_pose_set(b, 'side_s', 0.35)
                self.j_arc(b, 168, 1.15, 1.1, kb=380, off=-sd * 1.1)
        yield from self.j_recover(b, 0.7)

    def jm_zahir_jabalinas(self, b):
        """Galopa de costado y tira jabalinas, una detrás de otra."""
        sd = getattr(b, 'strafe', 1) or 1
        n = 4 if b.p2 else 3
        for i in range(n):
            tgt, d = self.zh_aim(b, 0.0)
            yield self.j_pose_set(b, 'thr_w', self.j_delay(b, 0.5) if i == 0 else 0.34, 6.0)
            b.track = 0
            tgt, d = self.zh_aim(b, 0.28 if i % 2 else 0.1)
            if tgt is None:
                return
            a = b.face
            x, y = b.x + math.cos(a) * 34, b.y + math.sin(a) * 34
            self.projs.append(dict(id=self.nid(), x=x, y=y, vx=math.cos(a) * 780, vy=math.sin(a) * 780, r=9, dmg=b.dmg * 0.75,
                                   team='e', owner=b.id, kind='jabalina', life=1.5, pierce=0, hit=set(), elem='', boom=0,
                                   homing=0, slow=False, ox=x, oy=y))
            self.ev('jdag', int(x), int(y))
            self.j_pose_set(b, 'thr_s', 0.26)
            b.lvx, b.lvy = math.cos(a + sd * 1.5) * 260, math.sin(a + sd * 1.5) * 260
            b.lt, b.lhit = 0.24, 0
            yield 0.26
        yield from self.j_recover(b, 0.6)

    def jm_zahir_encabritar(self, b):
        """La yegua se levanta de manos y cae con los cascos delante (con rabia, la arena salta en corro)."""
        self.ev('zhgal', int(b.x), int(b.y), 0)
        yield self.j_pose_set(b, 'jump_w', self.j_delay(b, 0.75), 2.6)
        b.track = 0
        self.j_pose_set(b, 'jump_s', 0.3)
        self.j_lunge(b, 300, 0.1)
        yield 0.1
        x, y = self.j_front(b, 60)
        self.j_slam(b, x, y, 118, 1.3, kb=440)
        if b.p2:
            for i in range(7):
                a = b.face + i / 7 * TAU
                self.circle(x + math.cos(a) * 175, y + math.sin(a) * 175, 56, 0.6, b.dmg * 0.7, '', owner=b.id, arena=1)
        yield from self.j_recover(b, 1.0)

    def jm_zahir_coces(self, b):
        """Te has puesto detrás de la yegua: cocea."""
        yield self.j_pose_set(b, 'back_w', 0.42)
        b.track = 0
        self.j_pose_set(b, 'back_s', 0.3)
        self.j_arc(b, 140, 0.95, 1.05, kb=620, off=math.pi)
        yield 0.35
        yield from self.j_recover(b, 0.5)

    def jm_zahir_mirar(self, b):
        """Se acerca al paso y se agacha a mirarte la cara. No eres él. El lanzazo llega tarde, cuando ya te has confiado."""
        b.zh_mira = self.time
        for _ in range(16):
            _, d = self.zh_aim(b)
            if d < 120:
                break
            self.j_pose_set(b, 'walk', 0.6)
            self.j_lunge(b, 230, 0.1)
            yield 0.1
        b.lt = 0.0
        self.j_say(b, 'mirar')
        yield self.j_pose_set(b, 'taunt', 1.1, 3.0)
        self.j_say_now(b, 'no_eres')
        yield self.j_pose_set(b, 'side_w', self.rnd.choice([0.35, 0.7, 1.0]), 2.6)
        b.track = 0
        self.j_pose_set(b, 'side_s', 0.28)
        self.j_arc(b, 172, 1.2, 1.35, kb=460)
        yield from self.j_recover(b, 0.9)

    def j_say_now(self, b, what):
        """Una frase aunque acabe de decir otra."""
        b.said['_'] = -99.0
        self.j_say(b, what)

    def jm_zahir_simun(self, b):
        """(Rabia) Se mete en la tormenta y cruza la arena a todo galope, desde donde no lo ves. Al final se para cerca."""
        b.p2mv_t = self.time
        self.j_say(b, 'simun')
        yield self.j_pose_set(b, 'summon', 0.8, 1.0)
        b.track = 0
        n = 4 if b.hp < b.mhp * 0.25 else 3
        self.ev('zhtorm', int(b.x), int(b.y), round(1.4 + n * 1.9, 1))
        yield self.j_pose_set(b, 'vanish', 0.45)
        b.invuln = True
        b.interrupt = False
        self.j_pose_set(b, 'gone', 0.5)
        yield 0.4
        a = J.ARENAS[b.arena]
        R = a['r'] - 46
        for i in range(n):
            tgt = self.players.get(b.target)
            if tgt is None:
                break
            ang = self.rnd.uniform(0, TAU)
            ca, sa = math.cos(ang), math.sin(ang)
            # la recta que pasa por ti con ese ángulo, de borde a borde
            rx, ry = tgt.x - a['x'], tgt.y - a['y']
            m = rx * ca + ry * sa
            q = max(0.0, R * R - (rx * rx + ry * ry - m * m)) ** 0.5
            x0, y0 = tgt.x - ca * (m + q), tgt.y - sa * (m + q)
            b.x, b.y = J.clamp_in(a, x0, y0, 40)
            b.face = ang
            L = 2 * q
            self.ev('zhraya', int(b.x), int(b.y), round(ang, 3), int(L), CROSS)
            yield CROSS if i else CROSS + 0.15
            self.j_pose_set(b, 'stab_s', L / 1250)
            self.ev('zhgal', int(b.x), int(b.y), 1)
            yield from self.zh_gallop(b, 1250, L / 1250, 1.15)
            self.j_pose_set(b, 'gone', 0.5)
            yield 0.2
        # sale de la tormenta a un lado de ti y frena: es el momento de pegarle
        tgt = self.players.get(b.target)
        if tgt is not None:
            ang = self.rnd.uniform(0, TAU)
            b.x, b.y = J.clamp_in(a, tgt.x + math.cos(ang) * 210, tgt.y + math.sin(ang) * 210, 60)
            self.zh_aim(b)
        b.invuln = False
        b.interrupt = True
        self.ev('zhgal', int(b.x), int(b.y), 0)
        yield self.j_pose_set(b, 'appear', 0.35)
        yield self.j_pose_set(b, 'over_r', 1.3)

    # ================================================================ a pie, con la cimitarra
    def jm_zahir_tajos(self, b):
        """Tres tajos de cimitarra, avanzando (el último, de arriba abajo)."""
        seq = [('side_w', 'side_s', 0.45), ('back_w', 'back_s', 0.22), ('over_w', 'over_s', None)]
        if self.rnd.random() < 0.3 and not b.p2:
            seq = seq[:2]
        for w, s_, wu in seq:
            yield self.j_pose_set(b, w, self.j_delay(b, 0.32) if wu is None else wu, 3.6)
            b.track = 0
            self.j_pose_set(b, s_, 0.18)
            self.j_lunge(b, 300, 0.12)
            yield 0.07
            self.j_arc(b, 122, 1.1 if w != 'over_w' else 0.6, 0.85 if w != 'over_w' else 1.15)
            yield 0.12
        yield from self.j_recover(b, 0.9)

    def jm_zahir_media_luna(self, b):
        """Gira sobre sí con la cimitarra, agachado."""
        yield self.j_pose_set(b, 'spin_w', self.j_delay(b, 0.42), 2.0)
        b.track = 0
        self.j_pose_set(b, 'spin_s', 0.35)
        self.j_slam_spin(b, 136, 1.0)
        yield 0.35
        yield from self.j_recover(b, 0.7)

    def jm_zahir_zarpazo(self, b):
        """Cruza la distancia de un salto, con la cimitarra por delante."""
        yield self.j_pose_set(b, 'stab_w', self.j_delay(b, 0.5), 4.0)
        _, d = self.zh_aim(b, 0.08)
        b.track = 0
        T = min(0.45, max(0.18, (d + 30) / 900))
        self.j_pose_set(b, 'stab_s', T + 0.1)
        self.j_lunge(b, 900, T, hit=1.1)
        yield T
        self.j_arc(b, 112, 0.8, 0.8)
        yield from self.j_recover(b, 0.8)

    def jm_zahir_arena(self, b):
        """Te echa un puñado de arena a los ojos (no ves y vas más lento) y entra detrás."""
        yield self.j_pose_set(b, 'thr_w', 0.5, 3.0)
        b.track = 0
        self.j_pose_set(b, 'thr_s', 0.3)
        self.ev('zharena', int(b.x), int(b.y), round(b.face, 2))
        for v in self.victims_of_enemy(b.x, b.y, 230):
            ang = math.atan2(v.y - b.y, v.x - b.x)
            if abs(_ad(ang, b.face)) > 0.65 or getattr(v, 'iframe', 0) > 0 or not hasattr(v, 'pev'):
                continue
            self.enemy_hits(b, v, b.dmg * 0.25, 0, 0)
            v.status['slow'] = [1.5, 0.6]
            v.pev.append(['zhciego', 2.2])
        yield 0.28
        yield from self.jm_zahir_tajos(b)

    def jm_zahir_montar(self, b):
        """Silba tres notas; la yegua sale de la tormenta y se monta de un salto."""
        self.j_say_now(b, 'silba')
        yield self.j_pose_set(b, 'summon', 0.5)
        b.track = 0
        a = J.ARENAS[b.arena]
        ang = math.atan2(b.y - a['y'], b.x - a['x']) + self.rnd.uniform(-0.6, 0.6)
        x0, y0 = J.clamp_in(a, a['x'] + math.cos(ang) * a['r'], a['y'] + math.sin(ang) * a['r'], 20)
        self.ev('zhsilba', int(x0), int(y0), int(b.x), int(b.y), 1.0)
        yield self.j_pose_set(b, 'taunt', 1.0)
        self.j_pose_set(b, 'jump_a', 0.35)
        b.mount = True
        b.r = J.DEFS['zahir']['r']
        b.post = 0.0
        yield 0.35
        self.j_pose_set(b, 'jump_s', 0.3)
        self.j_slam(b, b.x, b.y, 130, 0.9, kb=480)
        yield 0.35
        if b.p2 or self.rnd.random() < 0.5:
            yield from self.jm_zahir_carga(b)
