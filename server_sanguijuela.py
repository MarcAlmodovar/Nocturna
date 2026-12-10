# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-b): los Hermanos Sanguijuela en el servidor (mixin de World, junto a server_jefes.py).

Pelean juntos en su embarcadero (jefes.ARENAS['embarcadero'], con `pair`):
- Abdón, el Barquero (grande y lento): el garfio de barquero, que te engancha y te sujeta (el cliente no te deja
  moverte: pev 'held'); barridos, el remo, la red (te frena) y, con rabia, la ahogadilla (salta y cae sobre las tablas).
- Senén, el Sangrador (flaco y rápido): lanceta, sanguijuelas que te tira y que le curan cuando te muerden y, cuando
  su hermano te sujeta, corre a sangrarte (cada mordisco te quita vida y se la da a él). Con rabia vuelca una tinaja.
- Si cae uno, el otro se arrodilla junto a él y se levanta enfurecido (más rápido y más fuerte; Senén se bebe una
  tinaja). Solo cuando caen los dos se acaba la pelea (server_jefes.j_death).
"""
import math
import jefes as J

SG = ('abdon', 'senen')


class SanguijuelaMixin:
    # ================================================================ la pareja
    def j_pair_kind(self, k):
        return J.ARENAS[k].get('pair')

    def j_get_pair(self, k):
        bid = self.j_pair.get(k)
        b = self.ents.get(bid) if bid is not None else None
        return b if b is not None and b.alive else None

    def j_members(self, k):
        """Los jefes vivos de la arena k (el principal y, si pelea en pareja, el otro)."""
        return [m for m in (self.j_get(k), self.j_get_pair(k)) if m is not None]

    def j_spawn_pair(self, k):
        a = J.ARENAS[k]
        px, py = a['pair_at']
        b2 = self.j_make(k, a['pair'], a['x'] + px * 32, a['y'] + py * 32)
        self.j_pair[k] = b2.id
        return b2

    def j_drop(self, k):
        """Quita los jefes de la arena (lejos, o al perder: vuelven los dos, como al descansar)."""
        for bid in (self.j_boss.pop(k, None), self.j_pair.pop(k, None)):
            if bid is not None and bid in self.ents:
                del self.ents[bid]

    def j_pair_begin(self, b, ps, intro):
        """Empieza la pelea: el otro hermano se despierta con él; durante la presentación se queda en su sitio."""
        b2 = self.j_get_pair(b.arena)
        if b2 is None:
            return
        b2.awake = True
        b2.invuln = False
        b2.target = ps[0].id
        b2.gen = self.jm_pair_wait(b2, b, intro)
        b2.wait = 0.0

    def jm_pair_wait(self, b2, b, beats):
        """El segundo durante la presentación del primero: quieto, y se burla cuando le toca hablar (cam 'pair')."""
        b2.interrupt = False
        b2.invuln = True
        for bt in beats or ():
            if b.skip:
                break
            self.j_face(b2, 'player')
            self.j_pose_set(b2, 'taunt' if bt.get('cam', ('',))[0] == 'pair' else 'idle', bt['t'])
            t = 0.0
            while t < bt['t'] and not b.skip:
                yield 0.05
                t += 0.05
        yield self.j_pose_set(b2, 'idle', 1.7 if beats else 0.8)
        b2.invuln = False
        yield self.j_pose_set(b2, 'rise', 0.5)
        b2.interrupt = True

    def j_pair_down(self, e, p):
        """Cae uno de la pareja: si queda el otro, la pelea sigue y el otro se enfurece. True si la pelea sigue."""
        k = getattr(e, 'arena', None)
        if k is None or not J.ARENAS[k].get('pair'):
            return False
        others = [m for m in self.j_members(k) if m is not e]
        if not others:
            return False
        self.j_say(e, 'die')
        self.ev('shake', e.x, e.y, 14)
        self.ev('jdown', e.kind, int(e.x), int(e.y), 0, round(e.face, 2), 1 if e.p2 else 0, [])
        o = others[0]
        o.lt = 0
        o.gen = self.jm_sg_rage(o, e)
        o.wait = 0.0
        return True

    def jm_sg_rage(self, b, dead):
        """Se arrodilla junto a su hermano, grita y se levanta enfurecido (Senén, además, se bebe una tinaja)."""
        b.interrupt = False
        b.invuln = True
        b.track = 0
        b.face = math.atan2(dead.y - b.y, dead.x - b.x)
        yield self.j_pose_set(b, 'walk', 0.1)
        self.j_say(b, 'rage')
        yield self.j_pose_set(b, 'kneel', 1.1)
        yield self.j_pose_set(b, 'summon', 1.2)
        self.ev('jroar', int(b.x), int(b.y), 1)
        self.ev('shake', b.x, b.y, 16)
        self.j_slam(b, b.x, b.y, 150, 0.6, kb=520)
        if b.kind == 'senen':
            b.hp = min(b.mhp, b.hp + b.mhp * 0.25)
            self.ev('jdrink', int(b.x), int(b.y))
        b.rage = True
        if not b.p2:
            b.p2 = True
            b.dmg *= 1.12
        b.dmg *= 1.15
        b.spd *= 1.18
        b.invuln = False
        yield self.j_pose_set(b, 'rise', 0.4)
        b.interrupt = True

    # ================================================================ qué hacen
    def j_choose_sg(self, b, tgt, dist, behind):
        rage = getattr(b, 'rage', False)
        if getattr(tgt, 'flask_cd', 0) > 0.5 and dist < 560 and self.rnd.random() < 0.85:
            self.j_say(b, 'heal', 0.5)
            if b.kind == 'abdon':
                return 'red' if dist > 200 else 'barrido'
            return 'sanguijuelas'
        p2m = J.P2_MOVES.get(b.kind)
        if b.p2 and self.time - getattr(b, 'p2mv_t', -99.0) > 8.0 and self.rnd.random() < (0.34 if rage else 0.24):
            b.p2mv_t = self.time
            return p2m
        if b.kind == 'abdon':
            nxt = getattr(b, 'next_mv', None)
            b.next_mv = None
            can_grab = self.time - getattr(b, 'grab_t', -99.0) > (4.0 if rage else 6.5)
            if nxt and (nxt != 'gancho' or can_grab):
                return nxt
            if can_grab and dist < 210 and self.rnd.random() < 0.45:
                return 'gancho'
            if dist > 300:
                opts = ['red', 'embestida', 'embestida'] + (['ahogadilla'] if b.p2 else [])
            elif behind and dist < 170:
                opts = ['barrido']
            else:
                opts = ['remo', 'barrido', 'barrido', 'remo', 'red'] + (['embestida'] if rage else [])
        else:
            if dist < 75 and self.rnd.random() < 0.6:
                return 'retro'
            if dist > 280:
                opts = ['sanguijuelas', 'sanguijuelas', 'sangria']
            else:
                opts = ['lanceta', 'lanceta', 'sanguijuelas', 'sangria'] + (['lanceta'] if rage else [])
        opts = [o for o in opts if o != b.last_mv] or opts
        return self.rnd.choice(opts)

    def j_sg_speed(self, b):
        """Cómo andan: Abdón, pesado, balanceándose; Senén, a saltitos."""
        if b.kind == 'abdon':
            m = 0.8 + 0.3 * abs(math.sin(self.time * 2.2))
        else:
            m = 0.85 + 0.35 * abs(math.sin(self.time * 5.0))
        return m * (1.2 if getattr(b, 'rage', False) else 1.0)

    # ---------------------------------------------------------------- Abdón
    def jm_gancho(self, b):
        """El garfio: lo echa hacia delante, muy lejos y en línea. Si te engancha, te arrastra hasta él y te sujeta; su
        hermano viene a sangrarte (si ya no está, te aprieta él). Luego te tira contra las tablas."""
        b.grab_t = self.time
        yield self.j_pose_set(b, 'hook_w', self.j_delay(b, 0.7), 3.0)
        b.track = 0
        self.j_pose_set(b, 'hook_s', 0.25)
        yield 0.08
        rng, half = 180, 0.3
        self.ev('jsw', int(b.x), int(b.y), round(b.face, 2), rng, half, b.kind, 1 if b.p2 else 0)
        caught = None
        from server import Player
        for v in self.victims_of_enemy(b.x, b.y, rng + 10):
            ang = math.atan2(v.y - b.y, v.x - b.x)
            dd = math.hypot(v.x - b.x, v.y - b.y)
            if abs(J_adiff(ang, b.face)) > half + math.atan2(getattr(v, 'r', 14), max(dd, 1)):
                continue
            if isinstance(v, Player):
                if caught is None and self.hurt_player(v, b.dmg * 0.45, '', b) > 0 and v.alive and not v.dead:
                    caught = v
            else:
                self.enemy_hits(b, v, b.dmg * 0.6, math.cos(ang) * 200, math.sin(ang) * 200)
        if caught is None:
            yield 0.2
            yield from self.j_recover(b, 0.9)
            return
        yield from self.jm_hold(b, caught)

    def jm_hold(self, b, p):
        a = J.ARENAS[b.arena]
        rage = getattr(b, 'rage', False)
        dur = 1.9 if rage else 1.7
        fx, fy = J.clamp_in(a, b.x + math.cos(b.face) * (b.r + 22), b.y + math.sin(b.face) * (b.r + 22), 18)
        self.tp(p, fx, fy)
        p.held_until = self.time + dur
        p.pev.append(['held', dur, b.id])
        self.ev('jgrab', int(b.x), int(b.y), b.id, p.id, dur)
        self.j_say(b, 'grab')
        b2 = self.j_get_pair(b.arena) if b.kind == 'abdon' else None
        if b2 is not None and getattr(b2, 'interrupt', True) and not b2.in_scene:
            b2.gen = self.jm_sangria(b2, p.id, dur)
            b2.wait = 0.0
            b2.lt = 0
        self.j_pose_set(b, 'hook_s', dur)
        b.interrupt = False                    # no cambia de fase con alguien enganchado
        t = 0.0
        sq = 0.0
        while t < dur:
            yield 0.05
            t += 0.05
            if not p.alive or p.dead:
                break
            if b2 is None:
                sq += 0.05
                if sq >= 0.45:                     # sin su hermano, aprieta él
                    sq = 0.0
                    self.hurt_player(p, b.dmg * 0.2, '', b)
        p.held_until = 0.0
        p.pev.append(['held', 0.0, b.id])      # suelta ya en el cliente, antes del golpe que te aparta
        b.interrupt = True
        if p.alive and not p.dead:
            self.j_pose_set(b, 'side_s', 0.25)
            ang = b.face + 1.2
            self.hurt_player(p, b.dmg * 0.4, '', b, math.cos(ang) * 560, math.sin(ang) * 560)
            self.ev('jsw', int(b.x), int(b.y), round(b.face, 2), 90, 1.2, b.kind, 1 if b.p2 else 0)
        yield 0.3
        yield from self.j_recover(b, 0.8)

    def jm_remo(self, b):
        """El remo, de arriba abajo, con las dos manos. Retrasado."""
        yield self.j_pose_set(b, 'over_w', self.j_delay(b, 0.6), 3.0)
        b.track = 0
        self.j_pose_set(b, 'over_s', 0.25)
        yield 0.08
        x, y = self.j_front(b, 72)
        self.j_slam(b, x, y, 82, 1.15, kb=420)
        yield 0.22
        yield from self.j_recover(b, 0.8)

    def jm_barrido(self, b):
        """Barre con el garfio de lado a lado (y de vuelta, con rabia)."""
        yield self.j_pose_set(b, 'side_w', self.j_delay(b, 0.5), 3.5)
        b.track = 0
        self.j_pose_set(b, 'side_s', 0.2)
        yield 0.06
        self.j_arc(b, 150, 1.1, 0.85, kb=340)
        yield 0.16
        if b.p2 and self.rnd.random() < 0.6:
            yield self.j_pose_set(b, 'back_w', 0.28, 3.0)
            self.j_pose_set(b, 'back_s', 0.18)
            yield 0.05
            self.j_arc(b, 150, 1.1, 0.8, kb=340)
            yield 0.15
        yield from self.j_recover(b, 0.6)

    def jm_red(self, b):
        """Te echa una red de pescar: si te pilla, vas más lento un rato... y luego viene el garfio."""
        yield self.j_pose_set(b, 'thr_w', self.j_delay(b, 0.55), 3.0)
        b.track = 0
        self.j_pose_set(b, 'thr_s', 0.3)
        x, y = self.j_front(b, 40)
        pr = dict(id=self.nid(), x=x, y=y, vx=math.cos(b.face) * 470, vy=math.sin(b.face) * 470, r=26, dmg=b.dmg * 0.22,
                  team='e', owner=b.id, kind='red', life=1.3, pierce=0, hit=set(), elem='', boom=0, homing=0, slow=True,
                  ox=x, oy=y)
        self.projs.append(pr)
        b.next_mv = 'gancho'
        yield 0.3
        yield from self.j_recover(b, 0.5)

    def jm_embestida(self, b):
        """Baja el hombro y embiste, como cuando empuja la barca para sacarla del barro."""
        yield self.j_pose_set(b, 'stab_w', self.j_delay(b, 0.55), 3.0)
        b.track = 0.6
        self.j_pose_set(b, 'stab_s', 0.45)
        self.j_lunge(b, 640, 0.45, hit=1.0)
        yield 0.45
        b.track = 0
        yield from self.j_recover(b, 0.8)

    def jm_ahogadilla(self, b):
        """Con rabia: salta sobre ti y cae con todo su peso; las tablas saltan y el agua sale entre ellas."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'jump_w', 0.55, 4.0)
        b.track = 0
        tx, ty = (tgt.x, tgt.y) if tgt else self.j_front(b, 220)
        t = 0.5
        d = math.hypot(tx - b.x, ty - b.y)
        b.face = math.atan2(ty - b.y, tx - b.x)
        self.j_pose_set(b, 'jump_a', t)
        self.j_lunge(b, min(900, d / t), t)
        yield t
        self.j_pose_set(b, 'jump_s', 0.3)
        self.j_slam(b, b.x, b.y, 120, 1.35, kb=460)
        self.ev('jsplash', int(b.x), int(b.y), 120)
        yield 0.3
        yield from self.j_recover(b, 1.0)

    # ---------------------------------------------------------------- Senén
    def jm_lanceta(self, b):
        """Pinchazos rápidos con la lanceta de sangrar, de dos a cuatro."""
        n = self.rnd.randint(2, 3) + (1 if b.p2 or getattr(b, 'rage', False) else 0)
        for i in range(n):
            last = i == n - 1
            yield self.j_pose_set(b, 'stab_w', 0.3 if i == 0 else (self.j_delay(b, 0.16) if last else 0.14), 5.0)
            b.track = 0
            self.j_pose_set(b, 'stab_s', 0.12)
            self.j_lunge(b, 320, 0.1)
            yield 0.05
            self.j_arc(b, 78, 0.55, 0.55 if not last else 0.8, kb=160)
            yield 0.08
        yield from self.j_recover(b, 0.5)

    def j_leeches(self, b, n, spread, spd=430):
        for i in range(n):
            a = b.face + (i - (n - 1) / 2) * spread
            x, y = b.x + math.cos(a) * 24, b.y + math.sin(a) * 24
            self.projs.append(dict(id=self.nid(), x=x, y=y, vx=math.cos(a) * spd, vy=math.sin(a) * spd, r=9, dmg=b.dmg * 0.42,
                                   team='e', owner=b.id, kind='sanguijuela', life=1.7, pierce=0, hit=set(), elem='sangrado',
                                   boom=0, homing=0, slow=False, ox=x, oy=y, drain=1.0))

    def jm_sanguijuelas(self, b):
        """Mete la mano en el zurrón y te tira sanguijuelas, en abanico. Las que te muerden le curan."""
        yield self.j_pose_set(b, 'thr_w', self.j_delay(b, 0.45), 4.0)
        b.track = 0
        self.j_pose_set(b, 'thr_s', 0.25)
        n = 7 if getattr(b, 'rage', False) else 5 if b.p2 else 3
        self.j_leeches(b, n, 0.22)
        yield 0.25
        yield from self.j_recover(b, 0.55)

    def jm_retro(self, b):
        """Si te pegas a él, salta hacia atrás y te tira sanguijuelas."""
        self.j_pose_set(b, 'back_w', 0.2)
        b.lvx, b.lvy = -math.cos(b.face) * 560, -math.sin(b.face) * 560
        b.lt, b.lhit = 0.22, 0
        yield 0.24
        yield from self.jm_sanguijuelas(b)

    def jm_sangria(self, b, pid=None, dur=0.0):
        """La sangría: si su hermano te sujeta, corre a ti y te sangra mientras dure (te quita vida y se la da a él);
        si no, se lanza a pincharte desde lejos."""
        p = self.players.get(pid) if pid is not None else None
        if p is None:
            yield self.j_pose_set(b, 'stab_w', self.j_delay(b, 0.4), 4.0)
            b.track = 0.5
            self.j_pose_set(b, 'stab_s', 0.3)
            self.j_lunge(b, 780, 0.3, hit=0.9)
            yield 0.32
            b.track = 0
            yield from self.j_recover(b, 0.6)
            return
        b.interrupt = False
        b.track = 0
        end = self.time + dur
        # corre hasta ti (rodeando a su hermano si está en medio) y, pegado a ti, te sangra mientras dure el enganche
        said = False
        tick = 0.0
        while self.time < end and getattr(p, 'held_until', 0) > self.time and p.alive and not p.dead:
            dx, dy = p.x - b.x, p.y - b.y
            d = math.hypot(dx, dy) or 1.0
            b.face = math.atan2(dy, dx)
            if d > 52:
                st = min(d - 40, b.spd * 2.4 * 0.05)
                if self.j_move(b, dx / d * st, dy / d * st):
                    sd = getattr(b, 'strafe', 1) or 1
                    self.j_move(b, -dy / d * st * sd, dx / d * st * sd)
                self.j_pose_set(b, 'walk', 0.4)
                yield 0.05
                continue
            self.j_pose_set(b, 'flurry_w', 0.3)
            tick += 0.05
            if tick >= 0.32:
                tick = 0.0
                dmg = self.hurt_player(p, b.dmg * 0.24, 'sangrado', b)
                if dmg > 0:
                    b.hp = min(b.mhp, b.hp + dmg * 3.0)
                    self.ev('jdrain', int(p.x), int(p.y), int(b.x), int(b.y))
                    if not said:
                        said = True
                        self.j_say(b, 'drain', 0.8)
            yield 0.05
        b.interrupt = True
        self.j_pose_set(b, 'back_w', 0.2)
        b.lvx, b.lvy = -math.cos(b.face) * 420, -math.sin(b.face) * 420
        b.lt, b.lhit = 0.2, 0
        yield 0.25
        yield from self.j_recover(b, 0.5)

    def jm_plaga(self, b):
        """Con rabia: vuelca una tinaja y las sanguijuelas salen en corro hacia todos lados."""
        b.track = 0
        yield self.j_pose_set(b, 'summon', 0.8)
        self.ev('jdrink', int(b.x), int(b.y))
        n = 12
        for i in range(n):
            a = b.face + i / n * math.tau
            x, y = b.x + math.cos(a) * 26, b.y + math.sin(a) * 26
            self.projs.append(dict(id=self.nid(), x=x, y=y, vx=math.cos(a) * 300, vy=math.sin(a) * 300, r=9, dmg=b.dmg * 0.42,
                                   team='e', owner=b.id, kind='sanguijuela', life=1.6, pierce=0, hit=set(), elem='sangrado',
                                   boom=0, homing=0, slow=False, ox=x, oy=y, drain=1.0))
        yield 0.3
        yield from self.j_recover(b, 0.7)


def J_adiff(a, b):
    return (a - b + math.pi) % math.tau - math.pi
