# -*- coding: utf-8 -*-
"""Modo historia: magia tipo Souls, almas de jefe y Mirla (mixin de World).

- Con un catalizador en la mano, el clic izquierdo lanza el hechizo elegido (X cambia de hechizo) y gasta PM.
  El daño sale del hechizo × potencia del catalizador × escalado del catalizador con tus atributos.
- Los hechizos se encuentran por el mundo (magia.PICKUPS) y se memorizan en una gracia (huecos según la Mente).
- Frascos: en la gracia repartes los frascos entre rojos (vida, F) y azules (PM, B).
- Los jefes te dan su alma; Mirla, en Brezal, la transforma en un arma con los ataques del jefe o en un hechizo.
"""
import math

from data import *
import magia as M
import mundo

TAU = math.tau
MG_MOVES = ('mheal', 'mnova', 'mbuff', 'pdaggers', 'tithe', 'focus', 'delayed', 'goldslam', 'harvest', 'howl')
MIRLA_AT = ('brezal', '4')       # Mirla, en su casa de Brezal (marca 4 del plano; ver mundo.place_pt)


def make_catalyst(cat):
    import random
    from data import make_weapon
    return make_weapon(random, 0, cat)


def is_catalyst(w):
    return bool(w) and w['c'] in M.CATALYSTS


class MagiaMixin:
    def mg_init(self, picked=()):
        self.mg_picked = set(k for k in picked if isinstance(k, str))   # objetos del mundo ya recogidos (se guarda)
        self.mg_live = {}         # objeto del mundo -> id del botín puesto
        self.mg_pos = {}          # objeto del mundo -> posición calculada
        self.mg_dag = []          # dagas de luz de los jugadores esperando para salir
        self.mg_t = 0.0
        self.mirla = None

    # ================================================================ personaje
    def mg_player(self, p):
        """Asegura los campos de magia del jugador (partidas antiguas)."""
        for k, v in (('spells', []), ('att', []), ('souls', []), ('w_bag', [])):
            if not isinstance(getattr(p, k, None), list):
                setattr(p, k, list(v))
        p.spells = [s for s in p.spells if s in M.SPELLS]
        p.att = [s for s in p.att if s in p.spells]
        p.souls = [s for s in p.souls if s in M.SOULS]
        p.w_bag = [w for w in p.w_bag if isinstance(w, dict) and w.get('c') in WEAPON_CATS]
        p.spi = int(getattr(p, 'spi', 0) or 0)
        p.fl_blue = max(0, min(int(getattr(p, 'fl_blue', 0) or 0), p.mflasks))
        p.bflasks = max(0, min(int(getattr(p, 'bflasks', p.fl_blue) or 0), p.fl_blue))
        p.flasks = max(0, min(p.flasks, p.mflasks - p.fl_blue))
        p.mfp = self.mg_maxfp(p)
        p.fp = float(getattr(p, 'fp', p.mfp) if getattr(p, 'fp', None) is not None else p.mfp)

    def mg_maxfp(self, p):
        return M.max_fp(p.sc['attrs']['men']) if p.sc else 50

    def mg_slots(self, p):
        return M.slots(p.sc['attrs']['men']) if p.sc else 2

    def mg_new_char(self, p):
        """Equipo de magia inicial según el origen."""
        om = M.ORIGIN_MAGIC.get(p.sc['origin'])
        p.spells, p.att, p.souls, p.w_bag, p.spi = [], [], [], [], 0
        p.fl_blue = 0
        if om:
            import armas_historia as AH
            p.weapons[0] = AH.make(om['cat'], 1 if p.sc.get('memento') == 'afilar' else 0)
            p.spells = list(om['spells'])
            p.att = list(om['spells'])
            p.fl_blue = om['blue']
        self.mg_player(p)
        self.mg_refill(p)

    def mg_refill(self, p):
        """Descansar o reaparecer: frascos repartidos y PM llenos."""
        p.fl_blue = max(0, min(getattr(p, 'fl_blue', 0), p.mflasks))
        p.flasks = p.mflasks - p.fl_blue
        p.bflasks = p.fl_blue
        p.mfp = self.mg_maxfp(p)
        p.fp = p.mfp

    # ================================================================ acciones
    def mg_action(self, p, a):
        """Acciones de la magia que manda el cliente. Devuelve True si la ha tratado."""
        if a == 'spell':
            if p.att:
                p.spi = (p.spi + 1) % len(p.att)
                self.ev('pick', p.x, p.y, 0)
            return True
        if a == 'bf':
            if p.bflasks > 0 and p.flask_cd <= 0 and p.fp < p.mfp:
                p.bflasks -= 1
                p.flask_cd = 1.0
                p.fp = min(p.mfp, p.fp + M.blue_amount(p.mfp))
                self.ev('mgfx', 'azul', int(p.x), int(p.y), 0, 0, 0)
            return True
        if not isinstance(a, list) or not a:
            return False
        k = a[0]
        if k == 'attune' and len(a) == 2 and isinstance(a[1], list):
            if not self.near_grace(p, 140):
                return True
            want = [s for s in a[1] if s in p.spells]
            out, used = [], 0
            for s in dict.fromkeys(want):
                if used + M.SPELLS[s]['sl'] <= self.mg_slots(p):
                    out.append(s)
                    used += M.SPELLS[s]['sl']
            p.att = out
            p.spi = min(p.spi, max(0, len(out) - 1))
            return True
        if k == 'fsplit' and len(a) == 2 and isinstance(a[1], int):
            if self.near_grace(p, 140):
                p.fl_blue = max(0, min(a[1], p.mflasks))
                self.mg_refill(p)
            return True
        if k == 'soul' and len(a) == 3:
            self.mg_transmute(p, a[1], a[2])
            return True
        if k == 'csel' and len(a) == 2 and a[1] in (getattr(p, 'cons', None) or {}):
            p.csel = a[1]
            return True
        if k == 'wbag' and len(a) == 2 and isinstance(a[1], int):
            if 0 <= a[1] < len(p.w_bag) and not p.dead:
                new = p.w_bag.pop(a[1])
                old = p.weapons[p.slot]
                p.weapons[p.slot] = new
                if old:
                    p.w_bag.insert(a[1], old)
                p.combo_i = 0
                p.stats = self.calc_stats(p)
                self.ev('pick', p.x, p.y, 0)
            return True
        return False

    # ================================================================ lanzar
    def mg_attack(self, p, which):
        """Clic izquierdo con un catalizador: lanza el hechizo elegido. Devuelve True si lo ha tratado."""
        w = p.weapons[p.slot]
        if which != 'l' or not is_catalyst(w):
            return False
        if p.atk_cd > 0 or p.st <= 0:
            return True
        cat = M.CATALYSTS[w['c']]
        if not p.att:
            p.pev.append(['msg', 'No tienes hechizos memorizados. Memorízalos en un Lugar de Gracia'])
            p.atk_cd = 0.5
            return True
        key = p.att[p.spi % len(p.att)]
        sp = M.SPELLS[key]
        if sp['school'] != cat['school']:
            p.pev.append(['msg', f"{sp['n']} es un {M.SCHOOL_NAME[sp['school']].lower()}: necesita un "
                                 f"{'bastón' if sp['school'] == 'h' else 'sello'}"])
            p.atk_cd = 0.5
            return True
        at = p.sc['attrs'] if p.sc else {}
        miss = M.meets(at, cat['req']) or M.meets(at, sp['req'])
        if miss:
            import personaje as pj
            a_, v_ = next(iter(miss.items()))
            p.pev.append(['msg', f"Necesitas {pj.ATTR_NAMES[a_]} {v_} para lanzarlo"])
            p.atk_cd = 0.5
            return True
        if p.fp < sp['fp']:
            p.pev.append(['msg', 'No te quedan PM'])
            self.ev('mgfx', 'fallo', int(p.x), int(p.y), 0, 0, 0)
            p.atk_cd = 0.4
            return True
        p.fp -= sp['fp']
        p.st = max(0.0, p.st - 6)
        p.st_delay = 0.4
        mv = sp['mv']
        cd = mv.get('cd', 0.7) / p.stats['aspd']
        p.atk_cd = cd
        if p.inv > 0:
            p.inv = 0
        pot = w['d'] / 10.0 * cat['pot'] / 100.0 * (1 + cat.get('boost', {}).get(sp['fam'], 0.0))
        ws = {'t': 'w', 'c': w['c'], 'n': sp['n'], 'r': w['r'], 'd': sp['dmg'] * pot, 'e': sp.get('elem', ''), 'a': [], 'spell': key}
        self.ev('mgfx', 'cast', int(p.x), int(p.y), round(p.aim, 2), key, p.id)
        self.do_move(p, ws, WEAPON_CATS[w['c']], mv, cd)
        return True

    # ================================================================ movimientos nuevos (hechizos y armas de jefe)
    def mg_move(self, p, w, c, mv, cd):
        t = mv['t']
        a = p.aim
        ca, sa = math.cos(a), math.sin(a)
        base = w['d'] * mv.get('m', 1.0)
        elem = w['e'] or c.get('elem', '')
        cat = w['c']
        kb = c.get('kb', 120)
        D = p.stats['dmg']

        def sw(anim, rng=0, arc=0.0, d=1, du=0.3):
            self.ev('sw', p.id, cat, round(a, 2), anim, int(rng), round(arc, 2), d, round(du, 2))

        if t == 'focus':
            sw('cast', 30)
            p.fp = min(p.mfp, p.fp + p.mfp * mv['amt'])
            self.ev('mgfx', 'azul', int(p.x), int(p.y), 0, 0, 0)
        elif t == 'mheal':
            sw('cast', 30)
            for q in self.plist():
                if q.alive and (q.x - p.x) ** 2 + (q.y - p.y) ** 2 < mv['r'] ** 2:
                    self.heal(q, q.mhp * mv['amt'], src=p)
            self.ev('mgfx', 'cura', int(p.x), int(p.y), mv['r'], 0, 0)
        elif t == 'howl':
            # el Aullido (Lisandro): a lo que esté cerca le tiemblan las piernas
            sw('cast', 30)
            self.ev('jhowl', int(p.x), int(p.y))
            self.ev('mgfx', 'onda', int(p.x), int(p.y), mv['r'], 0, 0)
            for e in self.hostiles_of_player(p, p.x, p.y, mv['r']):
                self.player_hit(p, e, base, elem, math.atan2(e.y - p.y, e.x - p.x), 80, stun=0.25)
                if hasattr(e, 'status'):
                    e.status['slow'] = [mv['dur'], mv['slow']]
        elif t == 'mnova':
            sw('cast', 30)
            self.ev('mgfx', 'onda', int(p.x), int(p.y), mv['r'], 0, 0)
            for e in self.hostiles_of_player(p, p.x, p.y, mv['r']):
                self.player_hit(p, e, base, elem, math.atan2(e.y - p.y, e.x - p.x), mv['kb'], stun=0.3)
        elif t == 'mbuff':
            sw('cast', 30)
            p.oil = (mv['elem'], self.time + mv['dur'])
            self.ev('mgfx', 'bendicion', int(p.x), int(p.y), 0, 0, p.id)
        elif t == 'pdaggers':
            sw('cast', 40)
            n = mv['cnt']
            for i in range(n):
                o = (i - (n - 1) / 2) * 0.5
                x, y = p.x + math.cos(a + math.pi / 2) * o * 44 - ca * 10, p.y + math.sin(a + math.pi / 2) * o * 44 - sa * 10 - 10
                pr = self.add_pproj(p, mv.get('pk', 'daga_luz'), a, 1, base, elem or 'sagrado', life=2.6, r=8)
                pr['x'], pr['y'] = x, y
                if mv.get('drain'):
                    pr['drain'] = mv['drain']
                pr['frz'] = 0.35 + 0.18 * i + self.rnd.uniform(0, 0.12)
                self.mg_dag.append({'pr': pr, 't': pr['frz'], 'p': p.id})
        elif t == 'tithe':
            sw('whirl', mv['r'], TAU, 1, 0.35 * mv['cnt'])
            p.atk_cd = max(p.atk_cd, 0.35 * mv['cnt'])

            def g():
                for i in range(mv['cnt']):
                    self.ev('mgfx', 'diezmo', int(p.x), int(p.y), mv['r'], i, p.id)
                    n = 0
                    for e in self.hostiles_of_player(p, p.x, p.y, mv['r']):
                        self.player_hit(p, e, base, elem, math.atan2(e.y - p.y, e.x - p.x), 160)
                        n += 1
                    if n:
                        self.heal(p, p.mhp * mv['heal'] * min(n, 4))
                    yield 0.35
            p.wgens.append([g(), 0.0])
        elif t == 'delayed':
            # el martillo se queda arriba un momento... y cae cuando ya no lo esperas
            sw('slam', mv['off'], 0, 1, mv['hold'] + 0.15)
            p.atk_cd = max(p.atk_cd, mv['hold'] + 0.35)

            def g():
                yield mv['hold']
                aa = p.aim
                cx, cy = p.x + math.cos(aa) * mv['off'], p.y + math.sin(aa) * mv['off']
                self.ev('slam', cx, cy, mv['aoe'], elem)
                self.ev('shake', cx, cy, 7)
                self.break_area(cx, cy, mv['aoe'], base * 1.5)
                for e in self.hostiles_of_player(p, cx, cy, mv['aoe']):
                    self.player_hit(p, e, base, elem, math.atan2(e.y - cy, e.x - cx), kb * 1.2, stun=0.5)
            p.wgens.append([g(), 0.0])
        elif t == 'goldslam':
            sw('slam', mv['off'], 0, 1, 0.35)
            p.atk_cd = max(p.atk_cd, 0.6)

            def g():
                yield 0.22
                aa = p.aim
                cx, cy = p.x + math.cos(aa) * mv['off'], p.y + math.sin(aa) * mv['off']
                self.ev('slam', cx, cy, mv['aoe'], 'sagrado')
                self.ev('shake', cx, cy, 9)
                self.ev('mgfx', 'martillo', int(cx), int(cy), mv['aoe'], 0, p.id)
                for e in self.hostiles_of_player(p, cx, cy, mv['aoe']):
                    self.player_hit(p, e, base, elem, math.atan2(e.y - cy, e.x - cx), kb * 1.3, stun=0.6)
                # la onda de luz llega después
                self.hazards.append({'k': 'circle', 'x': cx, 'y': cy, 'r': mv['r2'], 't': 0.5, 'tt': 0.5, 'dmg': w['d'] * mv['m2'] * D,
                                     'team': 'p', 'elem': 'sagrado', 'owner': p.id})
            p.wgens.append([g(), 0.0])
        elif t == 'harvest':
            x, y = self.reachable_point(p, mv['dist'])
            T = 0.42
            p.pev.append(['dash', (x - p.x) / T, (y - p.y) / T, T, 'leap'])
            p.iframe = max(p.iframe, T + 0.05)
            sw('slam', 60, 0, 1, T)

            def g():
                yield T
                self.ev('slam', p.x, p.y, mv['aoe'], elem)
                self.ev('shake', p.x, p.y, 8)
                for i in range(2):
                    self.ev('sw', p.id, cat, round(p.aim, 2), 'spin', int(mv['aoe']), round(TAU, 2), 1, 0.25)
                    self.hit_arc(p, p.x, p.y, mv['aoe'], TAU, 0, base * (1 if i == 0 else 0.6), elem, kb, 0, stun=0.4 if i == 0 else 0)
                    yield 0.2
            p.wgens.append([g(), 0.0])

    # ================================================================ cada fotograma
    def mg_tick(self, dt):
        for p in self.plist():
            if p.sc is None:
                continue
            p.mfp = self.mg_maxfp(p)
            p.fp = min(p.fp, p.mfp)
        # dagas de luz de los jugadores: salen hacia donde apunta su dueño en ese momento
        keep = []
        for d in self.mg_dag:
            d['t'] -= dt
            if d['t'] > 0:
                keep.append(d)
                continue
            pr = d['pr']
            q = self.players.get(d['p'])
            tx, ty = (q.ax, q.ay) if q is not None else (pr['x'] + pr['vx'], pr['y'] + pr['vy'])
            a = math.atan2(ty - pr['y'], tx - pr['x'])
            pr['vx'], pr['vy'] = math.cos(a) * 960, math.sin(a) * 960
            self.ev('jdag', int(pr['x']), int(pr['y']))
        self.mg_dag = keep
        self.mg_t -= dt
        if self.mg_t > 0:
            return
        self.mg_t = 0.7
        pl = [p for p in self.plist() if p.alive]
        if self.mirla is None:
            self.mg_place_mirla()
        # objetos del mundo: aparecen cuando alguien se acerca
        for pk in M.PICKUPS:
            k = pk['k']
            if k in self.mg_picked or k in self.mg_live:
                continue
            pos = self.mg_pick_pos(pk)
            if pos is None:
                continue
            if not any(abs(p.x - pos[0]) < 1500 and abs(p.y - pos[1]) < 1500 for p in pl):
                continue
            kind, what = pk['it']
            it = M.item_spell(what) if kind == 's' else make_catalyst(what)
            it['who'] = pk['who']
            lid = self.add_loot(pos[0], pos[1], it)
            self.loot[lid]['pk'] = k
            self.mg_live[k] = lid

    def mg_pick_pos(self, pk):
        if pk['k'] in self.mg_pos:
            return self.mg_pos[pk['k']]
        pt = mundo.place_pt(pk['at'], pk['dx'], pk.get('dy'))
        if pt is None:
            return None
        x, y = pt
        mundo.prefetch(int(x // TILE), int(y // TILE), 1)
        pos = self.free_spot_near(x, y, 12, 90)
        self.mg_pos[pk['k']] = pos
        return pos

    def mg_place_mirla(self):
        x, y = mundo.place_pt(*MIRLA_AT)
        mundo.prefetch(int(x // TILE), int(y // TILE), 1)
        self.mirla = self.free_spot_near(x, y, 14, 90)

    def mg_pickup(self, p, l, it):
        """Recoger un hechizo o un catalizador del mundo (antes de la recogida normal). Devuelve True si lo ha tratado."""
        k = l.get('pk')
        if k:
            self.mg_picked.add(k)
            self.mg_live.pop(k, None)
        if it['t'] == 'h':
            if it['k'] not in p.spells:
                p.spells.append(it['k'])
                used = sum(M.SPELLS[s]['sl'] for s in p.att)
                if used + M.SPELLS[it['k']]['sl'] <= self.mg_slots(p):
                    p.att.append(it['k'])
            self.ev('pick', l['x'], l['y'], it['r'])
            p.pev.append(['got', it['n'], it['r'], it])
            self.story_save()
            return True
        if k:
            self.story_save()
        return False

    def mg_store_weapon(self, p, it):
        """Historia: se lleva un arma en la mano; las demás van a la bolsa (se cambian en el inventario)."""
        if p.weapons[0] is None:
            p.weapons[0] = it
            p.slot = 0
        else:
            p.w_bag.append(it)
        p.combo_i = 0

    def mg_one_hand(self, p):
        """Historia: una sola arma en la mano (partidas viejas o armas que llegan por otro camino)."""
        if p.slot != 0 and p.weapons[p.slot]:
            p.weapons[0], p.weapons[p.slot] = p.weapons[p.slot], p.weapons[0]
        p.slot = 0
        for i in (1, 2):
            if p.weapons[i]:
                p.w_bag.append(p.weapons[i])
                p.weapons[i] = None
        if p.weapons[0] is None and p.w_bag:
            p.weapons[0] = p.w_bag.pop(0)

    # ================================================================ almas y Mirla
    def mg_give_soul(self, p, boss):
        p.souls.append(boss)
        it = M.item_soul(boss)
        p.pev.append(['got', it['n'], it['r'], it])

    def mg_near_mirla(self, p):
        return self.mirla is not None and (p.x - self.mirla[0]) ** 2 + (p.y - self.mirla[1]) ** 2 < 85 ** 2

    def mg_interact(self, p):
        if self.mg_near_mirla(p):
            p.pev.append(['mirla'])
            return True
        return False

    def mg_transmute(self, p, si, opt):
        """Mirla transforma el alma p.souls[si]: opt 0/1 = lo que ofrece el alma, 'runas' = consumirla."""
        if not self.mg_near_mirla(p) or not isinstance(si, int) or not (0 <= si < len(p.souls)):
            return
        boss = p.souls[si]
        S = M.SOULS[boss]
        if opt == 'runas':
            p.souls.pop(si)
            self.give_runes(p, S['runes'], p.x, p.y)
            self.ev('mgfx', 'alma', int(p.x), int(p.y), 0, 0, p.id)
            self.story_save()
            return
        if not isinstance(opt, int) or not (0 <= opt < len(S['opts'])):
            return
        kind, what = S['opts'][opt]
        if kind == 's' and what in p.spells:
            p.pev.append(['msg', 'Ya conoces ese hechizo'])
            return
        p.souls.pop(si)
        if kind == 'w':
            import armas_historia as AH
            it = AH.make(what)
            it['who'] = WEAPON_CATS[what]['udesc']
            self.mg_store_weapon(p, it)
        else:
            it = M.item_spell(what)
            p.spells.append(what)
            used = sum(M.SPELLS[s]['sl'] for s in p.att)
            if used + M.SPELLS[what]['sl'] <= self.mg_slots(p):
                p.att.append(what)
        self.ev('mgfx', 'alma', int(p.x), int(p.y), 0, 0, p.id)
        p.pev.append(['got', it['n'], it['r'], it])
        self.story_save()

    # ================================================================ instantánea
    def mg_snap_me(self, p):
        out = {'fp': round(p.fp, 1), 'mfp': p.mfp, 'bfl': p.bflasks, 'fbl': p.fl_blue, 'sps': p.spells, 'att': p.att, 'spi': p.spi,
               'bsouls': p.souls, 'wbag': p.w_bag, 'msl': self.mg_slots(p)}
        if self.mirla and abs(self.mirla[0] - p.x) < 1600 and abs(self.mirla[1] - p.y) < 1200:
            out['npc'] = [['mirla', round(self.mirla[0]), round(self.mirla[1])]]
        return out
