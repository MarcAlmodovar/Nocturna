# -*- coding: utf-8 -*-
"""Modo historia (H3): jefes «de verdad» en el servidor (mixin de World).

- Arenas con muro de niebla: se entra con [E]; dentro no se puede salir hasta ganar o morir. Si caen todos, el jefe vuelve
  a su sitio con la vida entera.
- Ataques como poses con duración: preparación (el jefe sigue al jugador), espera variable (golpes retrasados), golpe
  (instantáneo, sin aviso en el suelo) y recuperación (la ventana para castigarle).
- Cadenas que cambian cada vez, lectura del jugador (si bebes te castiga, si te alejas cierra distancia, si ruedas mucho
  retrasa más los golpes, si te pones detrás gira con un tajo), fases con frases y postura (la de la fase D).
"""
import math
import random

from data import *
import jefes as J
from server_sanguijuela import SG

TAU = math.tau


def _adiff(a, b):
    return (a - b + math.pi) % TAU - math.pi


class JefesMixin:
    def j_init(self, done=(), seen=()):
        self.j_done = set(k for k in done if k in J.DEFS)     # jefes vencidos (se guarda)
        self.j_seen = set(k for k in seen if k in J.DEFS) | self.j_done     # jefes ya presentados (se guarda)
        self.j_boss = {}       # arena -> id del jefe puesto
        self.j_pair = {}       # arena -> id del segundo jefe, si pelean dos (server_sanguijuela.py)
        self.j_fight = {}      # arena -> {'ps': ids de jugadores dentro, 't': tiempo}
        self.j_dag = []        # dagas de luz que esperan para lanzarse
        self.j_reward = []     # almas y runas pendientes de dar (al terminar la animación de muerte)

    # ================================================================ arenas
    def j_arena_state(self, k):
        a = J.ARENAS[k]
        if a['boss'] in self.j_done:
            return 2
        return 1 if k in self.j_fight else 0

    def j_spawn(self, k):
        a = J.ARENAS[k]
        b = self.j_make(k, a['boss'], a['x'], a['y'] - 60)
        self.j_boss[k] = b.id
        if a.get('pair'):
            self.j_spawn_pair(k)
        return b

    def j_make(self, k, kind, x, y):
        D = J.DEFS[kind]
        import sys
        Ent = sys.modules[type(self).__module__].Ent
        b = Ent(self.nid(), kind, x, y, 1, BOSSES[kind], 'e', boss=True)
        b.home = (x, y)
        b.sb = True
        b.arena = k
        b.base_hp, b.base_dmg = D['hp'], D['dmg']
        hs, ds = self.j_scale()
        b.mhp = b.hp = b.base_hp * hs
        b.dmg = b.base_dmg * ds
        b.face = math.pi / 2
        b.active = True
        self.j_reset_boss(b)
        self.ents[b.id] = b
        return b

    def j_scale(self):
        n = max(1, self.nplayers())
        return 1 + 0.6 * (n - 1), 1 + 0.08 * (n - 1)

    def j_reset_boss(self, b):
        a = J.ARENAS[b.arena]
        if hasattr(self, 'os_clear'):
            self.os_clear(b.arena)
            self.bs_clear(b.arena)
            self.il_clear(b.arena)
            self.rn_clear(b.arena)
        if b.kind == 'zahir':
            self.zh_reset(b)
        b.x, b.y = getattr(b, 'home', (a['x'], a['y'] - 60))
        b.hp = b.mhp
        b.p2 = False
        b.first = []
        b.gen = None
        b.wait = 0.0
        b.awake = False
        b.invuln = True
        b.status.clear()
        b.post = 0.0
        b.broken = 0
        b.face = math.pi / 2
        b.pose, b.pt, b.pdur = J.POSE_ID['idle'], self.time, 1.0
        b.track = 0.0
        b.lt = 0.0
        b.lvx = b.lvy = 0.0
        b.idle_t = 1.0
        b.intro_t = 0.0
        b.last_mv = ''
        b.rolls = 0.0
        b.said = {}
        b.hitset = set()
        b.combo = 0
        b.skip = False
        b.in_scene = False

    def j_get(self, k):
        bid = self.j_boss.get(k)
        b = self.ents.get(bid) if bid is not None else None
        return b if b is not None and b.alive else None

    def j_tick(self, dt):
        """Cada fotograma en el modo historia: poner o quitar jefes, la niebla, las dagas y los reinicios."""
        pl = [p for p in self.plist() if p.alive and not p.dead]
        for k, a in J.ARENAS.items():
            if a['boss'] in self.j_done:
                continue
            if not self.j_open(a):
                # todavía no toca (la historia no ha llegado): ni jefe ni niebla
                if self.j_members(k) and k not in self.j_fight:
                    self.j_drop(k)
                continue
            ax, ay, R = a['x'], a['y'], a['r']
            near = any(abs(p.x - ax) < R + 1800 and abs(p.y - ay) < R + 1800 for p in pl)
            mem = self.j_members(k)
            b = mem[0] if mem else None
            F = self.j_fight.get(k)
            if near and b is None and F is None:
                b = self.j_spawn(k)
                mem = self.j_members(k)
            elif not near and b is not None and F is None:
                self.j_drop(k)
                continue
            if b is None:
                continue
            for m in mem:
                m.active = True
            if F is None:
                if a.get('close') == 'niebla':
                    # nadie dentro: la niebla no deja pasar sin [E]
                    for p in pl:
                        if J.inside(a, p.x, p.y, -4):
                            self.j_place(p, *J.push_out(a, p.x, p.y, 6))
                else:
                    # se entra andando: cuando alguien está bien dentro, el jefe lo ve y la pelea se cierra
                    ins = [p for p in pl if J.inside(a, p.x, p.y, 48)]
                    if ins and not self.j_hold(k):
                        self.j_begin(k, b, ins)
                continue
            # pelea: los de dentro no salen, los de fuera no entran
            F['ps'] = [pid for pid in F['ps'] if pid in self.players and self.players[pid].alive and not self.players[pid].dead]
            if not F['ps']:
                self.j_end(k, b, won=False)
                continue
            for p in pl:
                if p.id in F['ps']:
                    if not J.inside(a, p.x, p.y, 10):
                        self.j_place(p, *J.clamp_in(a, p.x, p.y, 12))
                elif J.inside(a, p.x, p.y, -4):
                    self.j_place(p, *J.push_out(a, p.x, p.y, 6))
        self.j_daggers(dt)
        if self.j_reward:
            self.j_rewards()

    def j_place(self, p, nx, ny):
        if math.hypot(nx - p.x, ny - p.y) > 24:
            self.tp(p, nx, ny)          # el cliente manda su posición: si se ha colado del todo, se le recoloca
        else:
            p.x, p.y = nx, ny

    def j_open(self, a):
        """¿Ya está el jefe en su arena? Algunos esperan a la historia (need: etapa de molino.py)."""
        need = a.get('need')
        if not need:
            return True
        if need.startswith('pe:'):                   # puertas de la Perrera Real (perrera.py)
            return need[3:] in self.pe_opened() if hasattr(self, 'pe_opened') else False
        if need.startswith('cg>='):                  # etapas del castillo (castillo.py)
            import castillo as CG
            return hasattr(self, 'cg') and CG.IDX[self.cg] >= CG.IDX[need[4:]]
        if need.startswith('a2>='):                  # etapas del Acto II (llama.py)
            import llama as LL
            return hasattr(self, 'a2_stage') and LL.IDX[self.a2_stage()] >= LL.IDX[need[4:]]
        return self.mol_reached(need) if hasattr(self, 'mol_reached') else False

    def j_hold(self, k):
        """¿Hay que esperar para empezar aunque haya alguien dentro? (en el prólogo, Ulric habla antes)"""
        if k == 'cosecha' and self.pr_on():
            import prologo as PR
            pr = self.pr
            return 'ulric_pre' not in pr['flags'] or pr['t'] < PR.dlg_time('plaza') + PR.dlg_time('ulric_pre') + 1.0
        return False

    def j_near_fog(self, x, y):
        """La arena en cuyo borde estás, si [E] sirve ahí: cruzar la niebla, o unirte a una pelea que ya ha empezado."""
        for k, a in J.ARENAS.items():
            if a['boss'] in self.j_done or not self.j_open(a):
                continue
            if a.get('close') != 'niebla' and k not in self.j_fight:
                continue
            if -70 < J.edge(a, x, y) < 30:
                return k
        return None

    def j_interact(self, p):
        """[E] junto a la niebla: entrar en la arena (empieza la pelea o te unes a ella)."""
        k = self.j_near_fog(p.x, p.y)
        if k is None:
            return False
        a = J.ARENAS[k]
        b = self.j_get(k) or self.j_get_pair(k) or self.j_spawn(k)
        F = self.j_fight.get(k)
        if F and p.id in F['ps']:
            return False
        self.tp(p, *J.clamp_in(a, p.x, p.y, 70))
        self.ev('jfogin', int(p.x), int(p.y), a.get('close', 'niebla'))
        if F is None:
            self.j_begin(k, b, [p])
        else:
            F['ps'].append(p.id)
        return True

    def j_begin(self, k, b, ps):
        """Empieza la pelea con los que están dentro: se cierra la arena y, la primera vez, el jefe se presenta."""
        a = J.ARENAS[k]
        p = ps[0]
        self.j_fight[k] = {'ps': [q.id for q in ps], 't': self.time}
        if a.get('close') != 'niebla':
            self.ev('jclose', k)
        b.awake = True
        b.invuln = False
        b.target = p.id
        self.ev('jfight', k, b.id, 1)
        if b.kind not in self.j_seen and b.kind in J.CINE and J.scene(b.kind, True):
            # la primera vez: cinemática (en el prólogo, Ulric ya ha hablado antes)
            self.j_seen.add(b.kind)
            lines = not (b.kind == 'ulric' and self.pr_on())
            dur = J.intro_time(b.kind, lines)
            self.ev('jintro', k, b.id, 1 if lines else 0)
            for q in ps:
                q.iframe = max(q.iframe, dur)
            b.gen = self.jm_scene(b, J.scene(b.kind, lines))
            b.skip = False
            self.j_pair_begin(b, ps, J.scene(b.kind, lines))
        else:
            if b.kind not in self.j_seen:
                # la primera vez, sin cinemática: dice sus frases de presentación mientras pelea (j_first)
                self.j_seen.add(b.kind)
                b.first = list(J.first_lines(b.kind))
                b.first_t = self.time + 0.4
            else:
                self.j_say(b, 'start')
            b.gen = self.jm_intro(b)
            self.j_pair_begin(b, ps, None)
        b.wait = 0.0

    def j_end(self, k, b, won):
        self.j_fight.pop(k, None)
        self.os_clear(k)                # los muertos que levantó Osric vuelven a la tierra (server_osric.py)
        self.bs_clear(k)                # se borra la marca del hereje de Bastian (server_bastian.py)
        self.il_clear(k)                # se recoge la cera de la Madre Ilse (server_ilse.py)
        self.rn_clear(k)                # los ahogados vuelven al agua y la Reina te suelta (server_reina.py)
        self.j_dag = [d for d in self.j_dag if d.get('arena') != k]
        self.ev('jfight', k, b.id if b else 0, 0)
        if not won and J.ARENAS[k].get('pair'):
            self.j_drop(k)              # en pareja vuelven los dos, aunque uno hubiera caído (se ponen otra vez al acercarte)
        elif not won and b is not None and b.alive:
            self.j_reset_boss(b)

    def j_on_player_dead(self, p):
        for k, F in self.j_fight.items():
            if p.id in F['ps']:
                b = self.j_get(k) or self.j_get_pair(k)
                if b:
                    self.j_say(b, 'kill', 0.7)

    # ================================================================ frases
    def j_first(self, b):
        """Las frases de presentación de un jefe sin cinemática, una detrás de otra mientras pelea (j_begin)."""
        if not getattr(b, 'first', None) or self.time < b.first_t:
            return
        kind, text = b.first.pop(0)
        who = b
        if kind != b.kind:
            who = self.j_get_pair(b.arena) or b
        self.ev('jsay', kind, text, who.id)
        b.said['_'] = self.time
        b.first_t = self.time + J.line_time(text) + 0.8

    def j_say(self, b, what, chance=1.0):
        lead = self.j_get(b.arena) if getattr(b, 'arena', None) else None     # en pareja, la presentación es del principal
        for q in {id(x): x for x in (b, lead) if x is not None}.values():
            if getattr(q, 'first', None):
                if what in ('p2', 'die', 'kill'):
                    q.first = []                   # lo que pasa corta la presentación
                else:
                    return
        lines = J.DEFS[b.kind]['say'].get(what)
        if b.kind == 'ulric' and what == 'start' and self.pr_night():
            import prologo
            lines = prologo.ULRIC_START
        if not lines or self.rnd.random() > chance:
            return
        if self.time - b.said.get('_', -99) < 4.0 and what not in ('start', 'p2', 'die'):
            return
        b.said['_'] = self.time
        self.ev('jsay', b.kind, self.rnd.choice(lines), b.id)

    # ================================================================ inteligencia
    def j_update(self, b, dt):
        k = b.arena
        F = self.j_fight.get(k)
        if getattr(b, 'freeze', False):
            return
        if F is None or not b.awake:
            b.pose = J.POSE_ID['idle']
            return
        self.j_first(b)
        if b.kind == 'ilse':
            self.il_tick(b, dt)         # la cera que pega los pies (server_ilse.py)
        elif b.kind == 'reina':
            self.rn_tick(b, dt)         # el remolino que tira y el agarre que ahoga (server_reina.py)
        elif b.kind == 'zahir':
            self.zh_tick(b, dt)         # lo que aguanta a pie y las rachas de viento (server_zahir.py)
        tgt = self.j_target(b, F)
        if tgt is None:
            return
        D = J.DEFS[b.kind]
        dx, dy = tgt.x - b.x, tgt.y - b.y
        dist = math.hypot(dx, dy) + 1e-6
        if tgt.iframe > 0:
            b.rolls = min(6.0, b.rolls + dt * 3)
        b.rolls = max(0.0, b.rolls - dt * 0.6)
        # cambio de fase (no en mitad de un golpe)
        if not b.p2 and b.hp < b.mhp * D['p2'] and getattr(b, 'interrupt', True):
            b.p2 = True
            b.gen = self.jm_phase(b)
            b.wait = 0.0
        # seguir al objetivo mientras prepara
        if b.track > 0:
            want = math.atan2(dy, dx)
            b.face += max(-b.track * dt, min(b.track * dt, _adiff(want, b.face)))
        # embestidas y saltos
        if b.lt > 0:
            b.lt -= dt
            self.j_move(b, b.lvx * dt, b.lvy * dt)
            if getattr(b, 'lhit', 0) and b.lt > 0:
                for v in self.victims_of_enemy(b.x + math.cos(b.face) * 26, b.y + math.sin(b.face) * 26, 34):
                    if id(v) not in b.hitset:
                        b.hitset.add(id(v))
                        self.enemy_hits(b, v, b.dmg * b.lhit, math.cos(b.face) * 380, math.sin(b.face) * 380)
        if b.gen is not None:
            b.wait -= dt
            while b.gen is not None and b.wait <= 0:
                try:
                    b.wait += next(b.gen)
                except StopIteration:
                    b.gen = None
                    b.track = 0.0
                    b.interrupt = True
                    b.idle_t = self.rnd.uniform(0.18, 0.6) * (0.6 if b.p2 else 1.0)
            return
        # entre ataques: andar hacia el jugador o rodearlo
        b.track = 0.0
        b.face += max(-4 * dt, min(4 * dt, _adiff(math.atan2(dy, dx), b.face)))
        spd = b.spd * (1.15 if b.p2 else 1.0)
        if b.kind == 'gaspar':
            spd *= 0.55 + 0.6 * abs(math.sin(self.time * 3.2))      # cojea
        elif b.kind == 'bestia':
            spd *= 0.75 + 0.45 * abs(math.sin(self.time * 2.6))     # anda a trompicones, como un oso
        elif b.kind == 'ciervo':
            spd *= 0.7 + 0.5 * abs(math.sin(self.time * 4.0))      # trota
        elif b.kind == 'lisandro' and not b.p2:
            spd *= 0.8                                              # la cadena le pesa
        elif b.kind in SG:
            spd *= self.j_sg_speed(b)
        elif b.kind == 'osric':
            spd *= self.os_speed(b)
        elif b.kind == 'bastian':
            spd *= self.bs_speed(b)
        elif b.kind == 'ilse':
            spd *= self.il_speed(b)
        elif b.kind == 'reina':
            spd *= self.rn_speed(b)
        elif b.kind == 'zahir':
            spd *= self.zh_speed(b)
        ux, uy = dx / dist, dy / dist
        if b.kind == 'zahir' and b.mount:
            self.zh_ride(b, tgt, dist, dt)          # a caballo, da vueltas alrededor
        elif dist > 150:
            self.j_move(b, ux * spd * dt, uy * spd * dt)
            self.j_pose_set(b, 'walk', 0.6)
        elif dist < 70:
            self.j_move(b, -ux * spd * 0.6 * dt, -uy * spd * 0.6 * dt)
            self.j_pose_set(b, 'walk', 0.6)
        else:
            if self.rnd.random() < 0.01:
                b.strafe *= -1
            self.j_move(b, -uy * b.strafe * spd * 0.45 * dt, ux * b.strafe * spd * 0.45 * dt)
            self.j_pose_set(b, 'walk', 0.6)
        b.idle_t -= dt
        if b.idle_t <= 0:
            mv = self.j_choose(b, tgt, dist)
            b.last_mv = mv
            b.combo = 0
            b.gen = self.j_move_fn(b, mv)(b)
            b.wait = 0.0

    def j_target(self, b, F):
        cand = [self.players[i] for i in F['ps'] if i in self.players]
        cand = [p for p in cand if p.alive and not p.dead]
        if not cand:
            return None
        cur = self.players.get(b.target)
        if cur in cand and self.rnd.random() > 0.004:
            return cur
        p = min(cand, key=lambda q: (q.x - b.x) ** 2 + (q.y - b.y) ** 2)
        b.target = p.id
        return p

    def j_move(self, b, mx, my):
        a = J.ARENAS[b.arena]
        nx, ny = b.x + mx, b.y + my
        d = math.hypot(nx - a['x'], ny - a['y'])
        if not J.inside(a, nx, ny, b.r + 6):
            return True
        ch = J.DEFS[b.kind].get('chain')
        if ch and not b.p2 and d > ch and d > math.hypot(b.x - a['x'], b.y - a['y']):
            return True                 # encadenado al poste: no se aleja más que la cadena
        x0, y0 = b.x, b.y
        hit = self.move_ent(b, mx, my)
        if hit and math.hypot(b.x - x0, b.y - y0) < 0.4 * math.hypot(mx, my):
            # algo le corta el paso (una roca, un carro): lo rodea por un lado
            sd = getattr(b, 'strafe', 1) or 1
            self.move_ent(b, -my * sd, mx * sd)
        return hit

    def j_move_fn(self, b, mv):
        """El ataque mv de este jefe: primero el suyo (jm_<jefe>_<ataque>), luego el común (jm_<ataque>). Los mixins de
        cada jefe comparten nombres de ataque ('barrido', 'remolino'): sin el nombre del jefe se pisaban unos a otros."""
        return getattr(self, 'jm_%s_%s' % (b.kind, mv), None) or getattr(self, 'jm_' + mv)

    def j_choose(self, b, tgt, dist):
        """Qué ataque toca: lee al jugador."""
        D = J.DEFS[b.kind]
        behind = abs(_adiff(math.atan2(tgt.y - b.y, tgt.x - b.x), b.face)) > 2.0
        if b.kind in SG:
            return self.j_choose_sg(b, tgt, dist, behind)
        if b.kind == 'bastian':
            return self.j_choose_bastian(b, tgt, dist, behind)       # la curación la mira él (server_bastian.py)
        if b.kind == 'ilse':
            return self.j_choose_ilse(b, tgt, dist, behind)          # (server_ilse.py)
        if b.kind == 'reina':
            return self.j_choose_reina(b, tgt, dist, behind)         # (server_reina.py)
        if b.kind == 'zahir':
            return self.j_choose_zahir(b, tgt, dist, behind)         # (server_zahir.py)
        healing = getattr(tgt, 'flask_cd', 0) > 0.5
        if healing and dist < 560 and self.rnd.random() < 0.85:
            self.j_say(b, 'heal', 0.5)
            if b.kind == 'bestia':
                return 'charge' if dist > 160 else 'claws'
            if b.kind == 'corvina':
                return 'vanish' if dist > 200 else 'thrusts'
            if b.kind == 'ciervo':
                return 'dcharge' if dist > 200 else 'gore'
            if b.kind == 'lisandro':
                return 'howl' if dist > 260 else 'bite'
            if b.kind == 'osric':
                return 'fosa' if dist > 200 else 'palada'
            return 'lunge' if b.kind == 'ulric' else self.rnd.choice(['stab', 'daggers'])
        # con rabia, su ataque propio (jefes.P2_MOVES), no más de una vez cada ocho segundos
        p2m = J.P2_MOVES.get(b.kind)
        if b.p2 and p2m and self.time - getattr(b, 'p2mv_t', -99.0) > 8.0 and self.rnd.random() < 0.24:
            b.p2mv_t = self.time
            return p2m
        if b.kind == 'bestia':
            return self.j_choose_bestia(b, tgt, dist, behind)
        if b.kind == 'corvina':
            return self.j_choose_corvina(b, tgt, dist, behind)
        if b.kind == 'ciervo':
            return self.j_choose_ciervo(b, tgt, dist, behind)
        if b.kind == 'lisandro':
            return self.j_choose_lisandro(b, tgt, dist, behind)
        if b.kind == 'osric':
            return self.j_choose_osric(b, tgt, dist, behind)
        if dist > 360:
            if b.kind == 'ulric':
                return 'harvest' if b.p2 and self.rnd.random() < 0.6 else 'lunge'
            if self.rnd.random() < 0.25 and b.last_mv != 'taunt':
                return 'taunt'
            return self.rnd.choice(['leap', 'daggers', 'daggers' if b.p2 else 'leap'])
        if behind and self.rnd.random() < 0.7:
            return 'reap' if b.kind == 'ulric' else 'turn'
        if b.kind == 'ulric':
            opts = ['cross', 'chain', 'chain', 'reap', 'lunge'] + (['harvest', 'chain'] if b.p2 else [])
        else:
            opts = ['overhead', 'overhead', 'sweep', 'sweep', 'stab', 'daggers'] + (['gold', 'gold', 'light'] if b.p2 else [])
        opts = [o for o in opts if o != b.last_mv] or opts
        return self.rnd.choice(opts)

    # ================================================================ ayudas de los ataques
    NOFOLLOW = {'taunt', 'weep', 'beg', 'howl', 'roar', 'thicket', 'stomp', 'roots', 'murder', 'daggers', 'marca', 'velas', 'montar', 'mirar'} | set(J.P2_MOVES.values())

    def j_recover(self, b, dur):
        """Final de un ataque: a veces no se recupera y enlaza otro (eligiéndolo según dónde estés: si ruedas a su espalda,
        se gira; si te alejas, te persigue); si no, se queda un momento (más corto con rabia). Hasta dos enlaces seguidos."""
        tgt = self.players.get(b.target)
        if tgt is not None and tgt.alive and not getattr(tgt, 'dead', False) and b.combo < (3 if b.p2 else 2):
            dist = math.hypot(tgt.x - b.x, tgt.y - b.y)
            pc = (0.55 if b.p2 else 0.35) * (1.25 if dist < 200 else 0.7)
            if getattr(tgt, 'flask_cd', 0) > 0.3:
                pc = 0.95                                   # te estás curando: no te deja
            if self.rnd.random() < pc:
                mv = None
                for _ in range(4):
                    mv = self.j_choose(b, tgt, dist)
                    if mv not in self.NOFOLLOW and mv != b.last_mv:
                        break
                    mv = None
                if mv is not None:
                    b.combo += 1
                    b.last_mv = mv
                    yield self.j_pose_set(b, 'walk', 0.06 if b.p2 else 0.12)
                    yield from self.j_move_fn(b, mv)(b)
                    return
        yield self.j_pose_set(b, 'over_r', dur * (0.6 if b.p2 else 0.78))

    def j_pose_set(self, b, name, dur, track=None):
        pid = J.POSE_ID[name]
        if b.pose != pid or name not in ('walk', 'idle'):
            b.pose, b.pt, b.pdur = pid, self.time, max(0.05, dur)
        if track is not None:
            b.track = track
        return dur

    def j_delay(self, b, base):
        """Retraso variable: más largo y más impredecible si el jugador rueda mucho."""
        r = self.rnd.random()
        extra = 0.0
        if r < 0.3 + 0.08 * b.rolls:
            extra = self.rnd.uniform(0.35, 0.8)
        elif r < 0.55:
            extra = self.rnd.uniform(0.1, 0.3)
        return base + extra

    def j_arc(self, b, rng, half, mult, kb=320, off=0.0):
        a = b.face + off
        b.hitset = set()
        for v in self.victims_of_enemy(b.x, b.y, rng + 10):
            ang = math.atan2(v.y - b.y, v.x - b.x)
            dd = math.hypot(v.x - b.x, v.y - b.y)
            if dd < b.r + 20 or abs(_adiff(ang, a)) <= half + math.atan2(getattr(v, 'r', 14), max(dd, 1)):
                self.enemy_hits(b, v, b.dmg * mult, math.cos(ang) * kb, math.sin(ang) * kb)
        self.ev('jsw', int(b.x), int(b.y), round(a, 2), int(rng), round(half, 2), b.kind, 1 if b.p2 else 0)

    def j_slam(self, b, x, y, r, mult, kb=360):
        for v in self.victims_of_enemy(x, y, r):
            ang = math.atan2(v.y - y, v.x - x)
            self.enemy_hits(b, v, b.dmg * mult, math.cos(ang) * kb, math.sin(ang) * kb)
        self.ev('slam', int(x), int(y), int(r), 'luz' if (b.kind == 'gaspar' and b.p2) else 'roca')
        self.ev('shake', x, y, 10)

    def j_lunge(self, b, spd, t, hit=0.0):
        b.lvx, b.lvy = math.cos(b.face) * spd, math.sin(b.face) * spd
        b.lt = t
        b.lhit = hit
        b.hitset = set()

    def j_front(self, b, d):
        return b.x + math.cos(b.face) * d, b.y + math.sin(b.face) * d

    def j_daggers(self, dt):
        keep = []
        for d in self.j_dag:
            d['t'] -= dt
            pr = d['pr']
            if d['t'] <= 0:
                tgt = self.players.get(d['tgt'])
                if tgt is not None and tgt.alive:
                    a = math.atan2(tgt.y - pr['y'], tgt.x - pr['x'])
                    pr['vx'], pr['vy'] = math.cos(a) * 980, math.sin(a) * 980
                    self.ev('jdag', int(pr['x']), int(pr['y']))
                continue
            keep.append(d)
        self.j_dag = keep

    # ================================================================ ataques comunes
    def j_action(self, p, a):
        """['jskip']: saltar la escena de presentación del jefe (cualquiera de los que están dentro)."""
        if not (isinstance(a, list) and a and a[0] == 'jskip'):
            return False
        for k, F in self.j_fight.items():
            b = self.j_get(k)
            if p.id in F['ps'] and b is not None and getattr(b, 'in_scene', False):
                b.skip = True
                self.ev('jskip', k)
        return True

    def j_face(self, b, face):
        a = J.ARENAS[b.arena]
        tgt = self.players.get(b.target)
        if face == 'player' and tgt is not None:
            b.face = math.atan2(tgt.y - b.y, tgt.x - b.x)
        elif face == 'away' and tgt is not None:
            b.face = math.atan2(b.y - tgt.y, b.x - tgt.x)
        elif isinstance(face, (int, float)):
            b.face = float(face)

    def jm_scene(self, b, beats):
        """Presentación (jefes.SCENES): el jefe aparece, anda, se gira y hace sus poses mientras habla; al salir su nombre,
        se burla y se levanta. Con [E] (j_action) se salta: va adonde acaba la escena y sale el nombre."""
        b.interrupt = False
        b.invuln = True
        b.in_scene = True
        a = J.ARENAS[b.arena]
        end = None
        for bt in beats:
            if bt.get('at'):
                end = bt['at']
            if bt.get('walk'):
                end = bt['walk']
        for bt in beats:
            if b.skip:
                break
            if bt.get('at'):
                b.x, b.y = a['x'] + bt['at'][0], a['y'] + bt['at'][1]
            if bt.get('you'):                          # te pone en tu marca, delante de él (en pareja, uno al lado del otro)
                ids = self.j_fight.get(b.arena, {}).get('ps', ())
                for n_, pid in enumerate(ids):
                    q = self.players.get(pid)
                    if q is not None:
                        self.tp(q, a['x'] + bt['you'][0] + (n_ - (len(ids) - 1) / 2) * 56, a['y'] + bt['you'][1])
            if bt.get('face') is not None:
                self.j_face(b, bt['face'])
            dur = bt['t']
            if bt.get('walk'):
                tx, ty = a['x'] + bt['walk'][0], a['y'] + bt['walk'][1]
                n = max(1, int(dur / 0.05))
                x0, y0 = b.x, b.y
                walk_n = max(1, int(n * 0.7))                # anda la primera parte del plano y se para
                for i in range(n):
                    if b.skip:
                        break
                    if i < walk_n:
                        u = (i + 1) / walk_n
                        b.x, b.y = x0 + (tx - x0) * u, y0 + (ty - y0) * u
                        self.j_pose_set(b, 'walk', 0.6)
                        if bt.get('face') == 'player':
                            self.j_face(b, 'player')
                    else:
                        self.j_pose_set(b, 'idle' if bt.get('pose', 'walk') == 'walk' else bt['pose'], dur)
                    yield 0.05
                continue
            self.j_pose_set(b, bt.get('pose', 'idle'), dur)
            t = 0.0
            while t < dur and not b.skip:
                yield 0.05
                t += 0.05
        if b.skip:
            if end is not None:
                b.x, b.y = a['x'] + end[0], a['y'] + end[1]
            self.j_face(b, 'player')
            for pid in self.j_fight.get(b.arena, {}).get('ps', ()):
                q = self.players.get(pid)
                if q is not None:
                    q.iframe = max(q.iframe, 4.6)
        b.in_scene = False
        self.j_face(b, 'player')
        # su nombre (el cliente lo pone): se burla y se levanta
        yield self.j_pose_set(b, 'idle', 1.7)
        yield self.j_pose_set(b, 'taunt', 2.2, 1.0)
        b.invuln = False
        yield self.j_pose_set(b, 'rise', 0.5)
        b.interrupt = True

    def jm_intro(self, b):
        b.interrupt = False
        yield self.j_pose_set(b, 'taunt', 2.2, 1.0)
        yield self.j_pose_set(b, 'rise', 0.5)
        b.interrupt = True

    def jm_phase(self, b):
        """Cambio de fase: se para, dice su frase y vuelve más fuerte."""
        b.interrupt = False
        b.lt = 0
        b.invuln = True
        b.track = 0
        self.j_say(b, 'p2')
        self.ev('btrans', b.x, b.y, b.kind, 1, 0, b.id)
        yield self.j_pose_set(b, 'kneel', 0.8)
        yield self.j_pose_set(b, 'summon', 1.3)
        self.ev('shake', b.x, b.y, 16)
        self.j_slam(b, b.x, b.y, 150, 0.7, kb=520)
        if b.kind == 'lisandro':
            self.ev('jchain', int(b.x), int(b.y))       # arranca la cadena del poste
        b.dmg *= 1.12
        b.spd *= 1.1
        b.invuln = False
        yield self.j_pose_set(b, 'rise', 0.5)
        b.interrupt = True

    def jm_taunt(self, b):
        self.j_say(b, 'taunt', 0.8)
        yield self.j_pose_set(b, 'taunt', 1.3, 1.5)

    # ================================================================ Ulric, el Cosechador (hoces gemelas)
    def jm_cross(self, b):
        """Corte en cruz: abre los brazos y cierra las dos hoces delante."""
        yield self.j_pose_set(b, 'cross_w', 0.75 if not b.p2 else 0.6, 3.2)
        b.track = 0
        self.j_pose_set(b, 'cross_s', 0.22)
        self.j_lunge(b, 260, 0.12)
        yield 0.07
        self.j_arc(b, 100, 0.95, 1.0, off=0.25)
        yield 0.1
        self.j_arc(b, 100, 0.95, 0.8, off=-0.25)
        yield from self.j_recover(b, 0.85)

    def jm_chain(self, b):
        """Cadena de tajos alternos: de dos a cuatro (cinco con rabia), el último retrasado."""
        n = self.rnd.randint(2, 4) + (1 if b.p2 else 0)
        for i in range(n):
            last = i == n - 1
            w = 'side_w' if i % 2 == 0 else 'back_w'
            s_ = 'side_s' if i % 2 == 0 else 'back_s'
            wu = 0.5 if i == 0 else 0.3
            if last:
                wu = self.j_delay(b, 0.4)
            yield self.j_pose_set(b, w, wu, 3.0 if i == 0 else 2.0)
            b.track = 0
            self.j_pose_set(b, s_, 0.16)
            self.j_lunge(b, 300, 0.12)
            yield 0.06
            self.j_arc(b, 104, 1.15, 0.85 if not last else 1.15, off=0.0)
            yield 0.12
        yield from self.j_recover(b, 0.75)

    def jm_reap(self, b):
        """La Siega: se agacha y gira con las dos hoces abiertas."""
        yield self.j_pose_set(b, 'reap_w', 0.85, 1.0)
        b.track = 0
        self.j_pose_set(b, 'reap_s', 0.7)
        for i in range(2 if not b.p2 else 3):
            yield 0.18
            self.j_slam_spin(b, 128, 0.8)
        yield 0.2
        yield self.j_pose_set(b, 'stagger', 0.9)

    def j_slam_spin(self, b, r, mult):
        for v in self.victims_of_enemy(b.x, b.y, r):
            ang = math.atan2(v.y - b.y, v.x - b.x)
            self.enemy_hits(b, v, b.dmg * mult, math.cos(ang) * 300, math.sin(ang) * 300)
        self.ev('jspin', int(b.x), int(b.y), int(r), b.kind)

    def jm_lunge(self, b):
        """Embestida: cruza la distancia con las hoces por delante."""
        yield self.j_pose_set(b, 'hook_w', 0.55, 4.0)
        b.track = 0.6
        self.j_pose_set(b, 'hook_s', 0.4)
        self.j_lunge(b, 620, 0.34, hit=1.1)
        yield 0.4
        b.track = 0
        yield from self.j_recover(b, 0.8)

    def jm_harvest(self, b):
        """(Rabia) Salta sobre ti y siega al caer."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'jump_w', 0.5, 4.0)
        b.track = 0
        tx, ty = (tgt.x, tgt.y) if tgt else self.j_front(b, 200)
        t = 0.55
        d = math.hypot(tx - b.x, ty - b.y)
        b.face = math.atan2(ty - b.y, tx - b.x)
        self.j_pose_set(b, 'jump_a', t)
        self.j_lunge(b, min(900, d / t), t)
        yield t
        self.j_pose_set(b, 'jump_s', 0.25)
        self.j_slam(b, b.x, b.y, 130, 1.4)
        yield 0.25
        if self.rnd.random() < 0.5:
            yield from self.jm_reap(b)
        else:
            yield from self.j_recover(b, 1.0)

    # ================================================================ Lisandro, el Lobo de la Corona (garras, saltos, cadena y aullido)
    def j_choose_lisandro(self, b, tgt, dist, behind):
        if b.p2 and b.last_mv not in ('beg', 'phase') and self.rnd.random() < 0.12:
            return 'beg'
        if behind and dist < 150 and self.rnd.random() < 0.6:
            return 'lclaws'
        if dist > 300:
            opts = ['whip', 'leap', 'howl'] + (['leap', 'frenzy', 'bite'] if b.p2 else ['whip'])
        else:
            opts = ['lclaws', 'lclaws', 'bite', 'whip', 'leap'] + (['frenzy', 'howl', 'lclaws'] if b.p2 else [])
        opts = [o for o in opts if o != b.last_mv] or opts
        return self.rnd.choice(opts)

    def jm_lclaws(self, b):
        """Zarpazos rapidísimos, alternos: de tres a cinco (seis con rabia)."""
        n = self.rnd.randint(3, 5) + (1 if b.p2 else 0)
        for i in range(n):
            last = i == n - 1
            w, s_ = ('side_w', 'side_s') if i % 2 == 0 else ('back_w', 'back_s')
            yield self.j_pose_set(b, w, 0.34 if i == 0 else (self.j_delay(b, 0.2) if last else 0.15), 4.0)
            b.track = 0
            self.j_pose_set(b, s_, 0.12)
            self.j_lunge(b, 360, 0.1)
            yield 0.05
            self.j_arc(b, 84, 1.0, 0.65 if not last else 1.0, kb=200)
            yield 0.08
        yield from self.j_recover(b, 0.55)

    def jm_bite(self, b):
        """Embestida a ras de suelo con un mordisco al final. Muy rápida."""
        yield self.j_pose_set(b, 'stab_w', self.j_delay(b, 0.4), 4.0)
        b.track = 0.5
        self.j_pose_set(b, 'stab_s', 0.32)
        self.j_lunge(b, 900, 0.3, hit=1.3)
        yield 0.32
        b.track = 0
        self.j_arc(b, 70, 0.6, 0.8, kb=300)
        yield from self.j_recover(b, 0.6)

    def jm_lisandro_leap(self, b):
        """Salta sobre ti y cae con las garras (dos veces seguidas con rabia)."""
        for i in range(2 if b.p2 else 1):
            tgt = self.players.get(b.target)
            yield self.j_pose_set(b, 'jump_w', 0.42 if i == 0 else 0.25, 5.0)
            b.track = 0
            tx, ty = (tgt.x, tgt.y) if tgt else self.j_front(b, 220)
            t = 0.45
            d = math.hypot(tx - b.x, ty - b.y)
            b.face = math.atan2(ty - b.y, tx - b.x)
            self.j_pose_set(b, 'jump_a', t)
            self.j_lunge(b, min(1000, d / t), t)
            yield t
            self.j_pose_set(b, 'jump_s', 0.22)
            self.j_slam(b, b.x, b.y, 100, 1.2, kb=380)
            yield 0.25
        yield from self.j_recover(b, 0.7)

    def jm_whip(self, b):
        """La cadena del collar: la agarra y la suelta como un látigo, muy lejos y en línea."""
        yield self.j_pose_set(b, 'over_w', self.j_delay(b, 0.5), 3.0)
        b.track = 0
        self.j_pose_set(b, 'over_s', 0.2)
        yield 0.06
        self.j_arc(b, 200 if b.p2 else 180, 0.28, 1.1, kb=360)
        self.ev('jwhip', int(b.x), int(b.y), round(b.face, 2), 200 if b.p2 else 180)
        yield 0.15
        if b.p2 and self.rnd.random() < 0.5:
            yield self.j_pose_set(b, 'back_w', 0.3, 3.0)
            self.j_pose_set(b, 'back_s', 0.18)
            self.j_arc(b, 190, 1.4, 0.9, kb=300)
            self.ev('jwhip', int(b.x), int(b.y), round(b.face, 2), 190)
            yield 0.15
        yield from self.j_recover(b, 0.6)

    def jm_howl(self, b):
        """Aúlla: a quien esté cerca le tiemblan las piernas (va más lento un rato). Detrás suele venir un salto."""
        yield self.j_pose_set(b, 'summon', 0.6, 2.0)
        b.track = 0
        self.ev('jroar', int(b.x), int(b.y), 1)
        self.ev('jhowl', int(b.x), int(b.y))
        for v in self.victims_of_enemy(b.x, b.y, 430):
            if hasattr(v, 'status'):
                v.status['slow'] = [2.6, 0.55]
        yield self.j_pose_set(b, 'summon', 0.7)
        if self.rnd.random() < 0.6:
            yield from self.jm_leap(b)
            return
        yield self.j_pose_set(b, 'rise', 0.4)

    def jm_frenzy(self, b):
        """(Rabia) Gira con la cadena rota: tres vueltas, cada una más ancha, y una embestida al final."""
        yield self.j_pose_set(b, 'flurry_w', 0.5, 3.0)
        b.track = 0
        self.j_pose_set(b, 'flurry_s', 0.8)
        for i in range(3):
            r = 110 + i * 24
            self.j_slam_spin(b, r, 0.7)
            yield 0.26
        yield from self.jm_bite(b)

    def jm_beg(self, b):
        """Se acuerda de algo: se arrodilla, se tapa la cara y suplica. Es tu ventana."""
        b.lt = 0
        self.j_say(b, 'beg')
        yield self.j_pose_set(b, 'kneel', 2.2)
        yield self.j_pose_set(b, 'rise', 0.45)

    # ================================================================ El Ciervo de Musgo (cornamenta y raíces)
    def j_choose_ciervo(self, b, tgt, dist, behind):
        if behind and dist < 150 and self.rnd.random() < 0.75:
            return 'kick'
        if dist > 330:
            opts = ['dcharge', 'roots', 'dcharge'] + (['bound', 'thicket', 'roots'] if b.p2 else [])
        else:
            opts = ['gore', 'antlers', 'antlers', 'stomp', 'roots'] + (['bound', 'thicket', 'gore'] if b.p2 else [])
        opts = [o for o in opts if o != b.last_mv] or opts
        return self.rnd.choice(opts)

    def j_root(self, b, x, y, t, r=40, mult=0.9):
        """Una raíz que sale del suelo en (x, y) al cabo de t segundos (dentro de la arena)."""
        a = J.ARENAS.get(b.arena)
        if a and not J.inside(a, x, y, 10):
            return
        self.circle(x, y, r, t, b.dmg * mult, '', owner=b.id, root=1)

    def jm_gore(self, b):
        """Cornada: baja la cabeza siguiéndote, embiste un paso y levanta la cornamenta."""
        yield self.j_pose_set(b, 'stab_w', self.j_delay(b, 0.45), 3.4)
        b.track = 0
        self.j_pose_set(b, 'stab_s', 0.22)
        self.j_lunge(b, 520, 0.2, hit=1.2)
        yield 0.2
        self.j_arc(b, 100, 0.7, 0.9, kb=420)
        yield from self.j_recover(b, 0.7)

    def jm_antlers(self, b):
        """Barrido de cornamenta a un lado y, a veces, de vuelta al otro."""
        n = 2 if self.rnd.random() < 0.55 or b.p2 else 1
        for i in range(n):
            w, s_ = ('side_w', 'side_s') if i == 0 else ('back_w', 'back_s')
            yield self.j_pose_set(b, w, 0.5 if i == 0 else self.j_delay(b, 0.25), 3.0)
            b.track = 0
            self.j_pose_set(b, s_, 0.2)
            self.j_lunge(b, 220, 0.1)
            yield 0.07
            self.j_arc(b, 124, 1.3, 1.0, kb=380, off=0.4 if i == 0 else -0.4)
            yield 0.15
        yield from self.j_recover(b, 0.6)

    def jm_kick(self, b):
        """Te has puesto detrás: coz con las patas de atrás."""
        yield self.j_pose_set(b, 'thr_w', 0.32)
        self.j_pose_set(b, 'thr_s', 0.2)
        self.j_arc(b, 100, 1.0, 1.1, kb=560, off=math.pi)
        yield 0.25
        yield from self.j_recover(b, 0.5)

    def jm_dcharge(self, b):
        """Embestida: rasca el suelo, brama y cruza el claro con la cornamenta por delante. Con rabia, vuelve a por ti."""
        for i in range(2 if b.p2 else 1):
            yield self.j_pose_set(b, 'stab_w', 0.75 if i == 0 else 0.45, 4.0)
            self.ev('jroar', int(b.x), int(b.y), 0)
            b.track = 0.6
            self.j_pose_set(b, 'stab_s', 0.6)
            self.j_lunge(b, 720, 0.55, hit=1.35)
            yield 0.6
            b.track = 0
        yield from self.j_recover(b, 0.9)

    def jm_stomp(self, b):
        """Se encabrita y cae con las patas de delante: el suelo tiembla y salen raíces en corro."""
        yield self.j_pose_set(b, 'over_w', 0.6, 2.4)
        yield self.j_pose_set(b, 'over_h', self.j_delay(b, 0.15), 1.0)
        b.track = 0
        self.j_pose_set(b, 'over_s', 0.22)
        yield 0.08
        fx, fy = self.j_front(b, 60)
        self.j_slam(b, fx, fy, 104, 1.3, kb=420)
        n = 8 if b.p2 else 6
        for i in range(n):
            a = b.face + i / n * math.tau
            self.j_root(b, b.x + math.cos(a) * 170, b.y + math.sin(a) * 170, 0.5)
        yield 0.15
        yield from self.j_recover(b, 0.9)

    def jm_roots(self, b):
        """Brama y las raíces salen del suelo en fila hacia ti (en abanico, con rabia); la última, donde estás."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'summon', 0.6, 3.0)
        self.ev('jroar', int(b.x), int(b.y), 0)
        b.track = 0
        a0 = b.face
        lines = [0.0] if not b.p2 else [-0.38, 0.0, 0.38]
        for off in lines:
            a = a0 + off
            for i in range(9):
                d = 70 + i * 46
                self.j_root(b, b.x + math.cos(a) * d, b.y + math.sin(a) * d, 0.3 + i * 0.07)
        if tgt is not None:
            self.j_root(b, tgt.x, tgt.y, 1.05, r=52, mult=1.0)
        yield self.j_pose_set(b, 'summon', 0.5)
        yield self.j_pose_set(b, 'rise', 0.4)

    def jm_bound(self, b):
        """(Rabia) Salta por encima de ti y cae con las cuatro patas: raíces alrededor de donde cae."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'jump_w', 0.45, 4.0)
        b.track = 0
        tx, ty = (tgt.x, tgt.y) if tgt else self.j_front(b, 220)
        t = 0.55
        d = math.hypot(tx - b.x, ty - b.y)
        b.face = math.atan2(ty - b.y, tx - b.x)
        self.j_pose_set(b, 'jump_a', t)
        self.j_lunge(b, min(900, d / t), t)
        yield t
        self.j_pose_set(b, 'jump_s', 0.25)
        self.j_slam(b, b.x, b.y, 120, 1.3)
        for i in range(6):
            a = i / 6 * math.tau + 0.3
            self.j_root(b, b.x + math.cos(a) * 140, b.y + math.sin(a) * 140, 0.45)
        yield 0.3
        yield from self.j_recover(b, 0.8)

    def jm_thicket(self, b):
        """(Rabia) La espesura: tres corros de raíces, cada uno más ancho, con huecos para pasar rodando."""
        yield self.j_pose_set(b, 'summon', 0.7, 2.0)
        self.ev('jroar', int(b.x), int(b.y), 1)
        b.track = 0
        rot = self.rnd.uniform(0, math.tau)
        for k, (R, n, t) in enumerate(((120, 7, 0.55), (210, 11, 0.95), (300, 15, 1.35))):
            for i in range(n):
                if i % 4 == k % 4:
                    continue            # el hueco
                a = rot + i / n * math.tau + k * 0.3
                self.j_root(b, b.x + math.cos(a) * R, b.y + math.sin(a) * R, t, r=44)
        yield self.j_pose_set(b, 'summon', 0.9)
        yield self.j_pose_set(b, 'rise', 0.5)

    # ================================================================ Lady Corvina, la Castellana Cuervo (estoque y cuervos)
    def j_choose_corvina(self, b, tgt, dist, behind):
        if dist > 330:
            opts = ['vanish', 'murder', 'thrusts'] + (['murder', 'vanish'] if b.p2 else [])
        elif behind and self.rnd.random() < 0.6:
            opts = ['vanish', 'fence']
        else:
            opts = ['fence', 'fence', 'thrusts', 'vanish'] + (['flurry', 'murder', 'vanish', 'thrusts'] if b.p2 else [])
            if self.rnd.random() < 0.12 and b.last_mv != 'taunt':
                return 'taunt'
        opts = [o for o in opts if o != b.last_mv] or opts
        return self.rnd.choice(opts)

    def jm_fence(self, b):
        """Esgrima: de dos a cuatro cortes rápidos y alternos (cinco con rabia); el último, retrasado."""
        n = self.rnd.randint(2, 4) + (1 if b.p2 else 0)
        for i in range(n):
            last = i == n - 1
            w, s_ = ('side_w', 'side_s') if i % 2 == 0 else ('back_w', 'back_s')
            wu = 0.38 if i == 0 else 0.2
            if last:
                wu = self.j_delay(b, 0.36)
            yield self.j_pose_set(b, w, wu, 4.0 if i == 0 else 3.0)
            b.track = 0
            self.j_pose_set(b, s_, 0.14)
            self.j_lunge(b, 300, 0.1)
            yield 0.05
            self.j_arc(b, 86, 0.85, 0.75 if not last else 1.0, kb=220)
            yield 0.1
        yield from self.j_recover(b, 0.55)

    def jm_thrusts(self, b):
        """Estocadas a fondo: cruza media sala con cada una. Dos o tres (cuatro con rabia)."""
        n = self.rnd.randint(2, 3) + (1 if b.p2 else 0)
        for i in range(n):
            yield self.j_pose_set(b, 'stab_w', 0.42 if i == 0 else self.j_delay(b, 0.24), 5.0)
            b.track = 0.4
            self.j_pose_set(b, 'stab_s', 0.18)
            self.j_lunge(b, 640, 0.18, hit=0.95)
            yield 0.2
            b.track = 0
        yield from self.j_recover(b, 0.6)

    def j_crow_spot(self, b, tgt):
        """Dónde vuelve a aparecer: a la espalda de quien persigue (del otro lado de donde estaba ella), dentro de la sala."""
        a = math.atan2(tgt.y - b.y, tgt.x - b.x) + self.rnd.uniform(-0.5, 0.5)
        x, y = tgt.x + math.cos(a) * 84, tgt.y + math.sin(a) * 84
        ar = J.ARENAS.get(b.arena)
        if ar:
            x, y = J.clamp_in(ar, x, y, 40)
        return self.free_spot_near(x, y, b.r, 60)

    def jm_vanish(self, b):
        """Se deshace en cuervos, desaparece y vuelve a tu espalda con una estocada."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'vanish', 0.45, 2.0)
        self.ev('jcrows', int(b.x), int(b.y), 0)
        b.invuln = True
        b.track = 0
        self.j_pose_set(b, 'gone', 0.75)
        yield 0.75 if not b.p2 else 0.5
        tgt = self.players.get(b.target) or tgt
        if tgt is not None and tgt.alive:
            b.x, b.y = self.j_crow_spot(b, tgt)
            b.face = math.atan2(tgt.y - b.y, tgt.x - b.x)
        self.ev('jcrows', int(b.x), int(b.y), 1)
        if self.rnd.random() < 0.4:
            self.j_say(b, 'vanish')
        yield self.j_pose_set(b, 'appear', 0.3 if not b.p2 else 0.22)
        b.invuln = False
        self.j_pose_set(b, 'stab_s', 0.18)
        self.j_lunge(b, 420, 0.14, hit=1.1)
        yield 0.2
        if b.p2 and self.rnd.random() < 0.6:
            yield from self.jm_fence(b)
            return
        yield from self.j_recover(b, 0.5)

    def jm_murder(self, b):
        """Una bandada: los cuervos esperan en el aire a su alrededor y se lanzan, uno detrás de otro, a por ti."""
        yield self.j_pose_set(b, 'summon', 0.55, 3.0)
        b.track = 0
        n = 3 + (2 if b.p2 else 0)
        for i in range(n):
            a = b.face + math.pi + (i - (n - 1) / 2) * 0.7
            x, y = b.x + math.cos(a) * 60, b.y + math.sin(a) * 60
            pr = dict(id=self.nid(), x=x, y=y, vx=math.cos(a) * 2, vy=math.sin(a) * 2, r=9, dmg=b.dmg * 0.5, team='e',
                      owner=b.id, kind='cuervo', life=2.6, pierce=0, hit=set(), elem='sangrado', boom=0, homing=0, slow=False, ox=x, oy=y,
                      frz=0.45 + 0.24 * i + self.rnd.uniform(0, 0.1))
            self.projs.append(pr)
            self.j_dag.append({'pr': pr, 't': pr['frz'], 'tgt': b.target, 'arena': b.arena})
        self.ev('jcrows', int(b.x), int(b.y), 2)
        yield 0.4
        yield from self.j_recover(b, 0.5)

    def jm_flurry(self, b):
        """(Rabia) Remolino de plumas: gira con el estoque y los cuervos alrededor; tres vueltas, cada una más ancha."""
        yield self.j_pose_set(b, 'flurry_w', 0.5, 3.0)
        b.track = 0
        self.j_pose_set(b, 'flurry_s', 0.75)
        for i in range(3):
            r = 96 + i * 18
            self.j_slam_spin(b, r, 0.6)
            yield 0.25
        yield self.j_pose_set(b, 'stagger', 0.7)

    # ================================================================ Ruperto, la Bestia del Molino (garras)
    def j_choose_bestia(self, b, tgt, dist, behind):
        if dist > 340:
            return 'pounce' if b.p2 and self.rnd.random() < 0.55 else 'charge'
        if behind and self.rnd.random() < 0.7:
            return 'bturn'
        # a veces el molinero vuelve un momento y se para a llorar: es tu ventana
        if b.p2 and b.last_mv != 'weep' and self.rnd.random() < 0.13:
            return 'weep'
        opts = ['claws', 'claws', 'maul', 'charge'] + (['pounce', 'roar', 'claws'] if b.p2 else [])
        opts = [o for o in opts if o != b.last_mv] or opts
        return self.rnd.choice(opts)

    def jm_claws(self, b):
        """Zarpazos: de dos a cuatro (cinco con rabia), alternos, el último retrasado y más fuerte."""
        n = self.rnd.randint(2, 4) + (1 if b.p2 else 0)
        for i in range(n):
            last = i == n - 1
            w, s_ = ('side_w', 'side_s') if i % 2 == 0 else ('back_w', 'back_s')
            wu = 0.5 if i == 0 else 0.28
            if last:
                wu = self.j_delay(b, 0.42)
            yield self.j_pose_set(b, w, wu, 3.2 if i == 0 else 2.2)
            b.track = 0
            self.j_pose_set(b, s_, 0.16)
            self.j_lunge(b, 260, 0.12)
            yield 0.06
            self.j_arc(b, 96, 1.05, 0.8 if not last else 1.2)
            yield 0.12
        yield from self.j_recover(b, 0.8)

    def jm_charge(self, b):
        """Embestida a cuatro patas: se agacha, rasca el suelo y cruza la pradera. Al final se queda resoplando."""
        yield self.j_pose_set(b, 'stab_w', 0.7, 3.0)
        self.ev('jroar', int(b.x), int(b.y), 0)
        b.track = 0.5
        self.j_pose_set(b, 'stab_s', 0.55)
        self.j_lunge(b, 660, 0.5, hit=1.3)
        yield 0.55
        b.track = 0
        yield from self.j_recover(b, 1.0)

    def jm_maul(self, b):
        """Se levanta sobre las patas de atrás y cae con las dos zarpas. Espera a que ruedes antes de tiempo."""
        yield self.j_pose_set(b, 'over_w', 0.55, 2.6)
        yield self.j_pose_set(b, 'over_h', self.j_delay(b, 0.2), 1.4)
        b.track = 0
        self.j_pose_set(b, 'over_s', 0.22)
        self.j_lunge(b, 200, 0.1)
        yield 0.08
        fx, fy = self.j_front(b, 70)
        self.j_slam(b, fx, fy, 104, 1.5, kb=440)
        yield 0.15
        yield from self.j_recover(b, 0.95)

    def jm_pounce(self, b):
        """(Rabia) Salta sobre ti desde lejos y te aplasta al caer."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'jump_w', 0.55, 4.0)
        b.track = 0
        tx, ty = (tgt.x, tgt.y) if tgt else self.j_front(b, 220)
        t = 0.5
        d = math.hypot(tx - b.x, ty - b.y)
        b.face = math.atan2(ty - b.y, tx - b.x)
        self.j_pose_set(b, 'jump_a', t)
        self.j_lunge(b, min(950, d / t), t)
        yield t
        self.j_pose_set(b, 'jump_s', 0.25)
        self.j_slam(b, b.x, b.y, 124, 1.4)
        yield 0.25
        if self.rnd.random() < 0.5:
            yield from self.jm_claws(b)
            return
        yield from self.j_recover(b, 0.9)

    def jm_roar(self, b):
        """(Rabia) Ruge: empuja a todos y les quita el equilibrio. Lo que viene detrás suele ser una embestida."""
        yield self.j_pose_set(b, 'summon', 0.8)
        self.ev('jroar', int(b.x), int(b.y), 1)
        for v in self.victims_of_enemy(b.x, b.y, 200):
            ang = math.atan2(v.y - b.y, v.x - b.x)
            self.enemy_hits(b, v, b.dmg * 0.35, math.cos(ang) * 640, math.sin(ang) * 640)
        yield self.j_pose_set(b, 'summon', 0.5)
        if self.rnd.random() < 0.6:
            yield from self.jm_charge(b)
            return
        yield self.j_pose_set(b, 'rise', 0.4)

    def jm_weep(self, b):
        """Se acuerda de quién era: se arrodilla y se tapa la cara. Llora un rato. Es tu ventana para pegarle."""
        b.lt = 0
        self.j_say(b, 'weep')
        yield self.j_pose_set(b, 'kneel', 2.0)
        yield self.j_pose_set(b, 'rise', 0.5)

    def jm_bturn(self, b):
        """Te has puesto detrás: se revuelve con un zarpazo que lo barre todo."""
        yield self.j_pose_set(b, 'back_w', 0.38, 6.0)
        b.track = 0
        self.j_pose_set(b, 'back_s', 0.2)
        self.j_arc(b, 104, 2.4, 1.0)
        yield 0.2
        yield from self.j_recover(b, 0.6)

    # ================================================================ Sir Gaspar, el Heraldo Cojo (martillo y daga)
    def jm_overhead(self, b):
        """Martillazo retrasado: alza el martillo y espera a que ruedes antes de tiempo."""
        yield self.j_pose_set(b, 'over_w', 0.6, 3.0)
        hold = self.j_delay(b, 0.12)
        yield self.j_pose_set(b, 'over_h', hold, 1.6)
        b.track = 0
        self.j_pose_set(b, 'over_s', 0.18)
        self.j_lunge(b, 220, 0.1)
        yield 0.07
        self.j_arc(b, 112, 0.55, 1.6, kb=420)
        fx, fy = self.j_front(b, 84)
        self.j_slam(b, fx, fy, 58, 0.6)
        yield 0.1
        if self.rnd.random() < 0.3 + (0.2 if b.p2 else 0):
            yield from self.jm_stab(b)
            return
        yield from self.j_recover(b, 0.95)

    def jm_sweep(self, b):
        """Barridos con el martillo: ida, vuelta y, a veces, un martillazo para rematar."""
        n = self.rnd.randint(2, 3)
        for i in range(n):
            w = 'side_w' if i % 2 == 0 else 'back_w'
            s_ = 'side_s' if i % 2 == 0 else 'back_s'
            wu = 0.55 if i == 0 else self.j_delay(b, 0.28)
            yield self.j_pose_set(b, w, wu, 2.6)
            b.track = 0
            self.j_pose_set(b, s_, 0.18)
            self.j_lunge(b, 240, 0.12)
            yield 0.07
            self.j_arc(b, 114, 1.2, 1.1)
            yield 0.12
        if self.rnd.random() < 0.45:
            yield from self.jm_overhead(b)
            return
        yield from self.j_recover(b, 0.85)

    def jm_stab(self, b):
        """Puñalada rápida con la daga: castiga al que se queda pegado."""
        yield self.j_pose_set(b, 'stab_w', 0.34, 5.0)
        b.track = 0
        self.j_pose_set(b, 'stab_s', 0.25)
        self.j_lunge(b, 640, 0.2, hit=0.95)
        yield 0.3
        yield from self.j_recover(b, 0.6)

    def jm_daggers(self, b):
        """Dagas de luz: aparecen en el aire y se lanzan a destiempo, para cortarte la voltereta."""
        yield self.j_pose_set(b, 'thr_w', 0.45, 3.0)
        b.track = 0
        self.j_pose_set(b, 'thr_s', 0.3)
        n = 3 + (2 if b.p2 else 0)
        for i in range(n):
            o = (i - (n - 1) / 2) * 0.42
            a = b.face + o
            x, y = b.x + math.cos(a) * 50, b.y + math.sin(a) * 50
            pr = dict(id=self.nid(), x=x, y=y, vx=math.cos(b.face) * 2, vy=math.sin(b.face) * 2, r=8, dmg=b.dmg * 0.55, team='e',
                      owner=b.id, kind='daga_luz', life=2.4, pierce=0, hit=set(), elem='sagrado', boom=0, homing=0, slow=False, ox=x, oy=y,
                      frz=0.5 + 0.22 * i + self.rnd.uniform(0, 0.15))
            self.projs.append(pr)
            self.j_dag.append({'pr': pr, 't': pr['frz'], 'tgt': b.target, 'arena': b.arena})
        yield 0.3
        yield from self.j_recover(b, 0.5)

    def jm_leap(self, b):
        """Salta con el martillo en alto y aplasta donde estabas."""
        tgt = self.players.get(b.target)
        yield self.j_pose_set(b, 'jump_w', 0.5, 4.0)
        b.track = 0
        tx, ty = (tgt.x + tgt.vx * 0.25 if hasattr(tgt, 'vx') else tgt.x, tgt.y) if tgt else self.j_front(b, 200)
        t = 0.6
        d = math.hypot(tx - b.x, ty - b.y)
        b.face = math.atan2(ty - b.y, tx - b.x)
        self.j_pose_set(b, 'jump_a', t)
        self.j_lunge(b, min(820, d / t), t)
        yield t
        self.j_pose_set(b, 'jump_s', 0.3)
        self.j_slam(b, b.x + math.cos(b.face) * 30, b.y + math.sin(b.face) * 30, 125, 1.5)
        yield 0.3
        yield from self.j_recover(b, 1.05)

    def jm_turn(self, b):
        """Si te pones a su espalda: se gira con un barrido de martillo."""
        yield self.j_pose_set(b, 'back_w', 0.3, 6.0)
        b.track = 0
        self.j_pose_set(b, 'back_s', 0.18)
        yield 0.06
        self.j_arc(b, 110, 1.4, 0.9)
        yield from self.j_recover(b, 0.6)

    def jm_gold(self, b):
        """(Luz del Heraldo) Martillo de luz: golpe enorme y, tras él, una onda de luz más grande."""
        yield self.j_pose_set(b, 'gold_w', 0.85, 2.6)
        yield self.j_pose_set(b, 'over_h', self.j_delay(b, 0.05), 1.2)
        b.track = 0
        self.j_pose_set(b, 'gold_s', 0.22)
        yield 0.08
        fx, fy = self.j_front(b, 90)
        self.j_arc(b, 120, 0.6, 1.5, kb=460)
        self.j_slam(b, fx, fy, 95, 1.0)
        self.circle(fx, fy, 230, 0.55, b.dmg * 0.8, 'sagrado', owner=b.id)
        yield from self.j_recover(b, 1.1)

    def jm_light(self, b):
        """(Luz del Heraldo) Cadena larga alternando martillo y martillo de luz."""
        seq = [('side_w', 'side_s', 0.45), ('back_w', 'back_s', 0.25), ('side_w', 'side_s', None), ('gold_w', 'gold_s', None)]
        if self.rnd.random() < 0.4:
            seq = seq[:2] + seq[3:]
        for w, s_, wu in seq:
            if wu is None:
                wu = self.j_delay(b, 0.3)
            yield self.j_pose_set(b, w, wu, 2.6)
            b.track = 0
            self.j_pose_set(b, s_, 0.18)
            self.j_lunge(b, 240, 0.12)
            yield 0.07
            if w == 'gold_w':
                fx, fy = self.j_front(b, 90)
                self.j_arc(b, 120, 0.6, 1.4, kb=460)
                self.j_slam(b, fx, fy, 95, 0.9)
            else:
                self.j_arc(b, 114, 1.2, 1.0)
            yield 0.12
        yield from self.j_recover(b, 1.0)

    # ================================================================ los ataques de la fase 2 (jefes.P2_MOVES)
    def jm_gransiega(self, b):
        """Ulric: la Gran Siega. Tres embestidas seguidas, girando con las hoces al final de cada una, y un corte en cruz."""
        self.j_say(b, 'p2', 0.3)
        yield self.j_pose_set(b, 'summon', 0.45, 2.0)
        for i in range(3):
            yield self.j_pose_set(b, 'hook_w', 0.42 if i == 0 else self.j_delay(b, 0.22), 5.0)
            b.track = 0.9
            self.j_pose_set(b, 'hook_s', 0.32)
            self.j_lunge(b, 700, 0.3, hit=1.0)
            yield 0.32
            b.track = 0
            self.j_slam_spin(b, 118, 0.75)
            yield 0.14
        yield from self.jm_cross(b)

    def jm_juicio(self, b):
        """Gaspar: el Juicio del Heraldo. Alza el martillo y caen columnas de luz donde estás, una tras otra (cinco), y
        remata con el martillo de luz."""
        yield self.j_pose_set(b, 'gold_w', 0.6, 2.0)
        self.j_pose_set(b, 'summon', 2.3)
        b.track = 0
        for i in range(5):
            tgt = self.players.get(b.target)
            if tgt is not None and tgt.alive:
                lead = 0.22 if i % 2 else 0.0                    # una de cada dos, adelantada a donde vas
                self.circle(tgt.x + getattr(tgt, 'vx', 0) * lead, tgt.y + getattr(tgt, 'vy', 0) * lead, 74, 0.7,
                            b.dmg * 0.85, 'sagrado', owner=b.id, pillar=1)
            yield 0.36 if not b.p2 else 0.32
        yield 0.3
        yield from self.jm_gold(b)

    def jm_hambre(self, b):
        """La Bestia: hambre. Ruge bajito y se lanza a zarpazos sin parar (seis o siete, cada vez más rápidos), avanzando,
        y acaba cayendo con las dos zarpas."""
        self.j_say(b, 'p2', 0.3)
        self.ev('jroar', int(b.x), int(b.y), 0)
        n = self.rnd.randint(6, 7)
        for i in range(n):
            w, s_ = ('side_w', 'side_s') if i % 2 == 0 else ('back_w', 'back_s')
            yield self.j_pose_set(b, w, max(0.12, 0.4 - i * 0.05), 4.0)
            b.track = 0
            self.j_pose_set(b, s_, 0.13)
            self.j_lunge(b, 380, 0.12)
            yield 0.05
            self.j_arc(b, 98, 1.05, 0.7)
            yield 0.07
        yield from self.jm_maul(b)

    def jm_tormenta(self, b):
        """Corvina: la tormenta de plumas. Se deshace en cuervos tres veces seguidas, cada vez a tu espalda con una
        estocada, y suelta la bandada al final."""
        for i in range(3):
            yield self.j_pose_set(b, 'vanish', 0.3 if i else 0.4, 2.0)
            self.ev('jcrows', int(b.x), int(b.y), 0)
            b.invuln = True
            b.track = 0
            self.j_pose_set(b, 'gone', 0.4)
            yield 0.4 + self.rnd.uniform(0, 0.25)
            tgt = self.players.get(b.target)
            if tgt is not None and tgt.alive:
                b.x, b.y = self.j_crow_spot(b, tgt)
                b.face = math.atan2(tgt.y - b.y, tgt.x - b.x)
            self.ev('jcrows', int(b.x), int(b.y), 1)
            yield self.j_pose_set(b, 'appear', 0.24)
            b.invuln = False
            self.j_pose_set(b, 'stab_s', 0.18)
            self.j_lunge(b, 460, 0.14, hit=1.0)
            yield 0.2
        yield from self.jm_murder(b)

    def jm_estampida(self, b):
        """El Ciervo: estampida. Cruza el claro tres veces, y por donde pasa salen raíces detrás de él."""
        for i in range(3):
            yield self.j_pose_set(b, 'stab_w', 0.7 if i == 0 else 0.38, 5.0)
            self.ev('jroar', int(b.x), int(b.y), 0)
            x0, y0 = b.x, b.y
            b.track = 0.5
            self.j_pose_set(b, 'stab_s', 0.55)
            self.j_lunge(b, 760, 0.5, hit=1.3)
            yield 0.52
            b.track = 0
            for k in range(6):
                u = (k + 0.5) / 6
                self.j_root(b, x0 + (b.x - x0) * u, y0 + (b.y - y0) * u, 0.3 + k * 0.06, r=38, mult=0.8)
        yield from self.jm_stomp(b)

    def jm_caceria(self, b):
        """Lisandro: la cacería. Aúlla (te tiemblan las piernas), salta sobre ti tres veces y remata con un mordisco."""
        yield self.j_pose_set(b, 'summon', 0.5, 2.0)
        self.ev('jroar', int(b.x), int(b.y), 1)
        self.ev('jhowl', int(b.x), int(b.y))
        for v in self.victims_of_enemy(b.x, b.y, 430):
            if hasattr(v, 'status'):
                v.status['slow'] = [2.0, 0.6]
        for i in range(3):
            tgt = self.players.get(b.target)
            yield self.j_pose_set(b, 'jump_w', 0.34 if i == 0 else 0.2, 5.0)
            b.track = 0
            tx, ty = (tgt.x, tgt.y) if tgt else self.j_front(b, 220)
            t = 0.42
            d = math.hypot(tx - b.x, ty - b.y)
            b.face = math.atan2(ty - b.y, tx - b.x)
            self.j_pose_set(b, 'jump_a', t)
            self.j_lunge(b, min(1000, d / t), t)
            yield t
            self.j_pose_set(b, 'jump_s', 0.2)
            self.j_slam(b, b.x, b.y, 100, 1.1, kb=360)
            yield 0.18
        yield from self.jm_bite(b)

    # ================================================================ muerte
    def j_death(self, e, p):
        if self.j_pair_down(e, p):
            return                       # cae uno de la pareja: el otro sigue (y se enfurece)
        k = e.arena
        D = J.DEFS[e.kind]
        self.j_done.add(e.kind)
        main = J.PAIR_OF.get(e.kind, e.kind)       # en pareja, el alma, las runas y el cartel son los del principal
        if main != e.kind:
            self.j_done.add(main)
        elif main in J.PAIRS:
            self.j_done.add(J.PAIRS[main])
        F = self.j_fight.get(k) or {'ps': []}
        fighters = [self.players[i] for i in F['ps'] if i in self.players] or ([p] if p else [])
        self.j_say(e, 'die')
        self.j_end(k, e, won=True)
        self.j_boss.pop(k, None)
        self.j_pair.pop(k, None)
        if e.kind == 'zahir':
            self.zh_open()               # se para el viento: se abre el paso a Arena Eterna (server_zahir.py)
        self.ev('shake', e.x, e.y, 18)
        # el jefe no desaparece: el cliente lo anima cayendo (y deshaciéndose en cenizas o, si se retira, en luz)
        self.ev('jdown', e.kind, int(e.x), int(e.y), 1 if D['retreat'] else 0, round(e.face, 2), 1 if e.p2 else 0,
                [q.id for q in fighters])
        # el alma y las runas llegan cuando termina de caer, directamente (como en los Souls)
        self.j_reward.append([self.time + J.DEATH_T, main, [q.id for q in fighters], e.x, e.y])
        self.story_save()

    def j_rewards(self):
        keep = []
        for r in self.j_reward:
            t, kind, ids, x, y = r
            if self.time < t:
                keep.append(r)
                continue
            D = J.DEFS[kind]
            self.banner('GRAN ENEMIGO ABATIDO', D.get('pair_n', D['n']))
            if kind in J.LORE:
                self.ev('jepi', kind)
            for i in ids:
                q = self.players.get(i)
                if q is None:
                    continue
                self.give_runes(q, D['runes'], q.x, q.y)
                q.rs['bosses'] = q.rs.get('bosses', 0) + 1
                self.mg_give_soul(q, kind)
                self.dn_from_boss(q, kind)          # el gran Resquicio de uno de los hijos: un Don divino
            self.story_save()
        self.j_reward = keep
