# -*- coding: utf-8 -*-
"""Modo historia en el servidor (H1): mundo grande sin tormenta ni días.

Los enemigos aparecen en grupos alrededor de los jugadores según la región en la que están y desaparecen
cuando nadie anda cerca. Al morir se vuelve al último Lugar de Gracia en el que se descansó.
"""
import math
TAU = math.tau
from data import *
from worldgen import blocked
import mundo
import personaje as pj
import armaduras as ar
import jefes

STORY_NEAR = 1500        # radio en el que se cuentan los enemigos de un jugador
STORY_FAR = 2700         # más lejos que esto de todos los jugadores, el enemigo se retira
STORY_PACKS = 3          # grupos sueltos que se intentan mantener cerca de cada jugador
SITE_WAKE = 1250         # a esta distancia de un sitio aparecen sus enemigos
# 2026-12-09, paso 5: los grupos sueltos del Acto I, cada uno con su razón (nada de mezclas al azar del bioma).
# bioma -> [(peso, nombre, [(especie, (mín, máx))], frases al verte)]. Los biomas sin entrada usan BIOMES[b]['enemies'].
PACKS = {
    B_PLAINS: [
        (4, 'manada de lobos', [('lobo', (2, 4))], None),
        (3, 'jabalíes', [('jabali', (1, 2))], None),
        (2, 'cuervos de la Castellana', [('cuervo', (3, 5))], None),      # Lady Corvina vigila las praderas con ellos
        (2, 'cazarrecompensas', [('cazarrecompensas', (1, 2)), ('cazarrecompensas_arco', (0, 1))],
         ['¡Esa cara es la del cartel!', 'Cien coronas, y no pone si entero.', 'Quieto. Ni el Rey ni yo tenemos prisa.']),
    ],
    B_FOREST: [
        (3, 'manada de lobos', [('lobo', (2, 3))], None),
        (2, 'oso', [('oso', (1, 1))], None),
        (3, 'arañas tejedoras', [('arana', (2, 3))], None),
        (2, 'duendes', [('duende', (3, 5))], None),
        (2, 'rincón podrido', [('hongo', (2, 4)), ('enredadera', (0, 1))], None),
        (1, 'ent joven', [('treant', (1, 1)), ('hongo', (0, 2))], None),
        # la Perrera Real está en el Umbrío: los monteros de Lisandro sacan a los sabuesos a cazar (a ti)
        (2, 'partida de caza del Rey', [('sabueso_rey', (2, 3)), ('gris_ballestero', (1, 1))],
         ['¡Los perros han olido algo!', '¡Suelta! ¡Suéltalos!', 'El montero quiere la pieza viva.']),
    ],
}


class StoryMixin:
    def story_init(self):
        self.story = True
        self.storm = [0, 0, 1e9, 0, 0, 0, 0, 0, 1e9]
        self.phase_name = 'historia'
        self.phase_t = 0.0
        self.st_t = 0.0
        self.st_region = {}
        self.st_cleared = {}      # (cx, cy) celda de 512 px -> tiempo en que se limpió (no reaparecen enseguida)
        self.st_site_live = {}    # id de sitio -> ids de sus enemigos vivos
        self.st_site_clear = set()  # sitios despejados (vuelven a poblarse al descansar en una gracia)
        self.j_init()
        self.mg_init()
        self.ar_init()
        self.pr_init('hecho')
        P = mundo.plan()
        self.merchants = []
        for i, (x, y, tier) in enumerate(P.merchants):
            m = {'id': i, 'x': x, 'y': y, 'tier': max(1, min(3, tier)), 'stock': [], 'flask': set()}
            m['stock'] = self.merchant_stock(m)
            # cada mercader vende la ropa de su pueblo
            pl = min(mundo.PLACES, key=lambda q: (q['x'] * TILE - x) ** 2 + (q['y'] * TILE - y) ** 2)
            sk = ar.VILLAGE_SET.get(pl['k'])
            arm = [ar.make_piece(sk, sl) for sl in ar.SLOTS] if sk else []
            m['stock'] = self.ar_merchant_stock(pl['k'], arm)
            self.merchants.append(m)

    # ------------------------------------------------------------ zonas seguras
    def story_safe(self, x, y):
        """Pueblos, ciudades y alrededores de las gracias: no aparecen enemigos."""
        tx, ty = x / TILE, y / TILE
        for p in mundo.PLACES:
            if abs(tx - p['x']) < 60 and abs(ty - p['y']) < 50:
                return True
        for g in self.gm.graces:
            if (g[0] - x) ** 2 + (g[1] - y) ** 2 < 420 ** 2:
                return True
        for st in self.gm.sites_near(x, y):
            if abs(st['x'] - tx) < 30 and abs(st['y'] - ty) < 30:
                return True
        return False

    # ------------------------------------------------------------ sitios pequeños
    def story_sites(self, pl):
        seen = set()
        for p in pl:
            for st in self.gm.sites_near(p.x, p.y):
                sid = st['id']
                if sid in seen:
                    continue
                seen.add(sid)
                cfg = mundo.SITES[st['k']]
                if cfg['pack'][1] <= 0 or sid in self.st_site_live or sid in self.st_site_clear:
                    continue
                cx, cy = st['x'] * TILE + 16, st['y'] * TILE + 16
                if (cx - p.x) ** 2 + (cy - p.y) ** 2 > SITE_WAKE ** 2:
                    continue
                self.story_site_spawn(st, cfg, cx, cy)

    def story_site_kinds(self, st, cfg, n):
        if cfg.get('kinds'):
            return list(cfg['kinds'])[:n]
        b = st['biome']
        grp = cfg.get('group', 'region')
        if grp != 'region':
            g = mundo.SITE_GROUPS[grp]
            ks = [k for k in (g.get(b) or g.get(None) or []) if k in ENEMIES]
            if ks:
                return [self.rnd.choice(ks) for _ in range(n)]
        pool = {k: w for k, w in (BIOMES.get(b, {}).get('enemies') or {}).items() if k in ENEMIES}
        if not pool:
            return []
        return self.rnd.choices(list(pool), list(pool.values()), k=n)

    def story_site_spawn(self, st, cfg, cx, cy):
        n = self.rnd.randint(*cfg['pack'])
        lvl = st['tier'] * 2 - 1
        live = set()
        for i, k in enumerate(self.story_site_kinds(st, cfg, n)):
            ex, ey = self.free_spot_near(cx, cy, ENEMIES[k]['r'], 70 + 16 * n)
            e = self.spawn_enemy(k, ex, ey, lvl + (1 if self.rnd.random() < 0.3 else 0))
            e.st = True
            e.st_site = st['id']
            self.d_after_spawn_pack(e, i == 0 and self.rnd.random() < cfg.get('elite', 0))
            live.add(e.id)
        if live:
            self.st_site_live[st['id']] = live

    # ------------------------------------------------------------ personaje
    def story_set_sc(self, p, d):
        """Personaje que trae el cliente al entrar (creador de personajes)."""
        sc = pj.clean_sc(d)
        if sc is None:
            sc = pj.clean_sc({'origin': 'caballero', 'name': p.name})
        p.sc = sc
        self.st_lkv = getattr(self, 'st_lkv', 0) + 1
        if sc.get('name'):
            p.name = sc['name']
        p.char = pj.ORIGINS[sc['origin']]['base']
        p.lvl = pj.level_of(sc['attrs'])

    def story_new_char(self, p):
        """Equipo inicial de un personaje recién creado."""
        o = pj.ORIGINS[p.sc['origin']]
        w = make_weapon(self.rnd, 0, o['weapon'])
        p.weapons = [w, None, None]
        p.slot = 0
        mem = p.sc.get('memento', 'nada')
        if mem == 'frasco':
            p.mflasks += 1
        elif mem == 'runas':
            p.runes += 600
        elif mem == 'amuleto':
            p.tals[0] = make_talisman(self.rnd, 0)
        p.flasks = p.mflasks
        sk = ar.ORIGIN_SET[p.sc['origin']]
        p.armor = {sl: (ar.make_piece(sk, sl) if sl in ar.ORIGIN_SLOTS.get(p.sc['origin'], ar.SLOTS) else None) for sl in ar.SLOTS}
        p.arm_bag = []
        self.st_lkv = getattr(self, 'st_lkv', 0) + 1
        self.ar_new_char(p)
        self.mg_new_char(p)

    def story_roll(self, p):
        return ar.ROLLS.get(p.st_roll, ar.ROLLS['media'])

    def story_equip(self, p, kind, arg):
        """Ponerse una pieza de la bolsa (equip, índice) o quitarse la de un hueco (unequip, hueco)."""
        if p.dead or p.downed:
            return
        if kind == 'equip':
            if not isinstance(arg, int) or not (0 <= arg < len(p.arm_bag)):
                return
            it = p.arm_bag.pop(arg)
            old = p.armor.get(it['sl'])
            p.armor[it['sl']] = it
            if old:
                p.arm_bag.insert(arg, old)
        else:
            if arg not in ar.SLOTS or not p.armor.get(arg):
                return
            p.arm_bag.append(p.armor[arg])
            p.armor[arg] = None
        hp_f = p.hp / max(1, p.mhp)
        p.stats = self.calc_stats(p)
        p.mhp, p.mst = p.stats['mhp'], p.stats['mst']
        p.hp = max(1, p.mhp * hp_f)
        self.st_lkv = getattr(self, 'st_lkv', 0) + 1
        self.ev('pick', p.x, p.y, 0)

    def story_lvlup(self, p, alloc):
        """Reparte puntos de atributo en una gracia: alloc = {atributo: puntos}."""
        if p.sc is None or not isinstance(alloc, dict) or not self.near_grace(p, 140):
            return
        at = p.sc['attrs']
        add = {}
        for a, n in alloc.items():
            if a in pj.ATTRS and isinstance(n, int) and n > 0:
                add[a] = min(n, pj.ATTR_MAX - at[a])
        tot = sum(add.values())
        if tot <= 0:
            return
        lvl = pj.level_of(at)
        cost = sum(pj.level_cost(lvl + i) for i in range(tot))
        if p.runes < cost:
            p.pev.append(['msg', 'No tienes suficientes runas'])
            return
        p.runes -= cost
        for a, n in add.items():
            at[a] += n
        p.lvl = pj.level_of(at)
        p.stats = self.calc_stats(p)
        p.mhp, p.mst = p.stats['mhp'], p.stats['mst']
        p.hp, p.st = p.mhp, p.mst
        self.ev('lvl', p.x, p.y, p.id)

    def story_travel(self, p, gi):
        """Viaje rápido a una gracia descubierta (desde otra gracia)."""
        if not isinstance(gi, int) or gi not in p.st_graces or not (0 <= gi < len(self.gm.graces)):
            return
        if not self.near_grace(p, 140) or p.dead or p.downed:
            return
        g = self.gm.graces[gi]
        mundo.prefetch(g[0] // TILE, g[1] // TILE, 1)
        x, y = self.free_spot_near(g[0], g[1] + 40, 16, 60)
        p.mounted = False
        self.ev('tp', int(p.x), int(p.y), int(x), int(y), 'gracia')
        self.tp(p, x, y)
        p.st_grace = (g[0], g[1])
        p.iframe = max(p.iframe, 2.0)

    def story_snap_me(self, p):
        out = {'sgr': sorted(p.st_graces)}
        if p.sc is not None:
            out['pc'] = {'o': p.sc['origin'], 'a': p.sc['attrs'], 'n': p.sc.get('name', p.name)}
            out['cost'] = pj.level_cost(p.lvl)
        v = getattr(self, 'st_lkv', 0)
        if getattr(p, 'st_lkv', -1) != v:
            # aspecto de todos los jugadores: solo cuando cambia
            p.st_lkv = v
            out['lk'] = {q.id: [q.sc['origin'], q.sc['look'], ar.vis(q.armor)] for q in self.players.values() if q.sc is not None}
        out['arm'] = p.armor
        out['bag'] = p.arm_bag
        out['roll'] = p.st_roll
        if p.sc is not None:
            out['eq'] = [round(ar.load(p.armor), 1), round(ar.capacity(p.sc['attrs']['agu']), 1)]
        out.update(self.mg_snap_me(p))
        out.update(self.ar_snap_me(p))
        out.update(self.pr_snap_me(p))
        out.update(self.ca_snap_me(p))
        out.update(self.mol_snap_me(p))
        if hasattr(self, 'cg'):
            out.update(self.cg_snap_me(p))
        if hasattr(self, 'pe_open'):
            out.update(self.pe_snap_me(p))
        out.update(self.dn_snap_me(p))
        # arenas de jefe cercanas: [clave, estado (0 niebla, 1 pelea, 2 vencido), ¿estoy dentro?]
        out['ja'] = [[k, self.j_arena_state(k), 1 if p.id in self.j_fight.get(k, {}).get('ps', ()) else 0]
                     for k, a in jefes.ARENAS.items() if abs(a['x'] - p.x) < 3000 and abs(a['y'] - p.y) < 3000 and self.j_open(a)]
        return out

    # ------------------------------------------------------------ guardado
    def story_place(self, p):
        import historia_guardado as hg
        pos = hg.restore_player(self, p)
        if pos:
            self.ar_player(p)
            if p.sc is not None:
                p.char = pj.ORIGINS[p.sc['origin']]['base']
                p.lvl = pj.level_of(p.sc['attrs'])
            p.stats = self.calc_stats(p)
            p.hp, p.st = p.mhp, p.mst = p.stats['mhp'], p.stats['mst']
            x, y = self.free_spot_near(pos[0], pos[1], 16, 60)
            self.tp(p, x, y)
            self.mg_player(p)
            self.dn_player(p)
            if self.pr_night() and self.pr['st'] == 'intro':
                self.pr_place(p)
        elif p.sc is not None:
            self.story_new_char(p)
            p.stats = self.calc_stats(p)
            p.hp, p.st = p.mhp, p.mst = p.stats['mhp'], p.stats['mst']
            self.pr_place(p)

    def story_save(self):
        import historia_guardado as hg
        hg.save(self)

    # ------------------------------------------------------------ bucle
    def story_update(self, dt):
        for p in self.plist():
            if p.slot or p.weapons[1] or p.weapons[2]:
                self.mg_one_hand(p)
        for p in self.plist():
            if mundo.prefetch(p.x // TILE, p.y // TILE):
                break
        self.st_save_t = getattr(self, 'st_save_t', 30.0) - dt
        if self.st_save_t <= 0:
            self.st_save_t = 30.0
            self.story_save()
        self.st_t -= dt
        if self.st_t > 0:
            return
        self.st_t = 1.0
        pl = [p for p in self.plist() if not p.dead]
        # gracias que se encienden al acercarse
        for p in pl:
            for gi, g in enumerate(self.gm.graces):
                if gi not in p.st_graces and abs(g[0] - p.x) < 330 and abs(g[1] - p.y) < 260:
                    p.st_graces.add(gi)
                    p.pev.append(['gracefound', gi])
        # región en la que está cada jugador
        for p in pl:
            name = self.gm.region_name(p.x, p.y)
            if self.st_region.get(p.id) != name:
                if p.id in self.st_region:
                    p.pev.append(['region', name])
                self.st_region[p.id] = name
        # retirar enemigos lejanos (los de un sitio volverán cuando alguien se acerque)
        for k in [k for k, e in self.ents.items() if getattr(e, 'st', False) and not e.boss and
                  all(abs(e.x - p.x) > STORY_FAR or abs(e.y - p.y) > STORY_FAR for p in pl)]:
            sid = getattr(self.ents[k], 'st_site', None)
            if sid is not None:
                self.st_site_live.pop(sid, None)
            del self.ents[k]
        if self.pr_night():
            return               # en el prólogo solo hay las patrullas del guion
        self.story_sites(pl)
        self.story_shouts(pl)
        self.fauna_tick(1.0, pl)
        self.pt_tick(pl)
        # poblar alrededor de cada jugador (los animales que huyen no cuentan)
        for p in pl:
            n = sum(1 for e in self.ents.values() if e.team == 'e' and e.alive and e.d.get('ai') != 'flee' and
                    abs(e.x - p.x) < STORY_NEAR and abs(e.y - p.y) < STORY_NEAR)
            if n >= STORY_PACKS * 3:
                continue
            for _ in range(3):
                a = self.rnd.random() * TAU
                d = self.rnd.uniform(800, 1250)
                x, y = p.x + math.cos(a) * d, p.y + math.sin(a) * d
                if self.story_try_pack(x, y, pl):
                    break

    def story_try_pack(self, x, y, pl):
        if any((q.x - x) ** 2 + (q.y - y) ** 2 < 700 ** 2 for q in pl):
            return False
        cell = (int(x) // 512, int(y) // 512)
        if self.time - self.st_cleared.get(cell, -999) < 240:
            return False
        if self.story_safe(x, y) or blocked(self.gm, x, y, 18):
            return False
        t = self.gm.tile_at(x, y)
        if t in (T_SHALLOW, T_DEEP, T_LAVA, T_ROAD, T_BRIDGE, T_FLOOR):
            return False
        b = self.gm.biome_at(x, y)
        if b not in BIOMES:
            return False
        tier = BIOMES[b]['tier']
        lvl = tier * 2 - 1
        says = None
        if b in PACKS:
            opts = PACKS[b]
            _, _, parts, says = self.rnd.choices(opts, [o[0] for o in opts])[0]
            kinds = [k for k, (n0, n1) in parts for _ in range(self.rnd.randint(n0, n1))]
        else:
            pool = {k: w for k, w in (BIOMES[b].get('enemies') or {}).items() if k in ENEMIES}
            if not pool:
                return False
            kinds = self.rnd.choices(list(pool), list(pool.values()), k=self.rnd.choice((1, 2, 2, 3, 3, 4)))
        n = len(kinds)
        for i, k in enumerate(kinds):
            ex, ey = self.free_spot_near(x, y, ENEMIES[k]['r'], 50 + 14 * n)
            e = self.spawn_enemy(k, ex, ey, lvl + (1 if self.rnd.random() < 0.3 else 0))
            e.st = True
            e.st_cell = cell
            if i == 0 and says:
                e.st_says = says           # lo grita el primero del grupo cuando te ve (story_shouts)
        return True

    def story_shouts(self, pl):
        """Los grupos que tienen algo que decir lo dicen una vez, al verte (cazarrecompensas, monteros...)."""
        for e in self.ents.values():
            says = getattr(e, 'st_says', None)
            if not says or not e.alive:
                continue
            if any((p.x - e.x) ** 2 + (p.y - e.y) ** 2 < 480 ** 2 for p in pl):
                self.ev('say', e.id, self.rnd.choice(says))
                e.st_says = None

    def story_enemy_died(self, e):
        self.fauna_died(e)
        if hasattr(self, 'cg'):
            self.cg_enemy_died(e)
        if hasattr(self, 'pe_open'):
            self.pe_enemy_died(e)
        sid = getattr(e, 'st_site', None)
        if sid is not None and sid in self.st_site_live:
            live = self.st_site_live[sid]
            live.discard(e.id)
            if not live:
                del self.st_site_live[sid]
                self.st_site_clear.add(sid)
                st = mundo.plan().sites[sid]
                cx, cy = st['x'] * TILE + 16, st['y'] * TILE + 16
                self.banner('LUGAR DESPEJADO', st['name'])
                near = [p for p in self.plist() if (p.x - cx) ** 2 + (p.y - cy) ** 2 < 1500 ** 2]
                if near:
                    self.give_runes(near[0], 70 * st['tier'], e.x, e.y)
        cell = getattr(e, 'st_cell', None)
        if cell is not None and not any(getattr(o, 'st_cell', None) == cell and o.alive and o is not e for o in self.ents.values()):
            self.st_cleared[cell] = self.time

    # ------------------------------------------------------------ gracias y muerte
    def story_rest(self, p, g):
        p.st_grace = (g[0], g[1])
        self.mg_refill(p)
        gi = self.gm.graces.index(g) if g in self.gm.graces else -1
        if gi >= 0 and gi not in p.st_graces:
            p.st_graces.add(gi)
            p.pev.append(['gracefound', gi])
        # como en los Souls: al descansar vuelven los enemigos de los sitios despejados
        self.st_site_clear.clear()
        self.st_cleared.clear()
        if hasattr(self, 'cg'):
            self.cg_rest(p)
        if hasattr(self, 'pe_open'):
            self.pe_rest(p)

    def story_death_screen(self, p, lost):
        """Los datos de la pantalla de muerte (muerte.py): quién, dónde, cuántas runas y dónde despiertas."""
        import muerte
        p.st_deaths = int(getattr(p, 'st_deaths', 0) or 0) + 1
        kind, boss = getattr(p, 'last_hit', None) or (None, False)
        name, line = '', ''
        if kind and kind.startswith('elem:'):
            name = {'fuego': 'el fuego', 'veneno': 'el veneno', 'sangrado': 'la sangre perdida', 'hielo': 'el frío'}.get(kind[5:], '')
            kind = None
        elif boss and kind in jefes.DEFS:
            name = jefes.DEFS[kind]['n']
            kl = jefes.DEFS[kind].get('say', {}).get('kill') or []
            line = kl[p.st_deaths % len(kl)] if kl else ''
        elif kind in ENEMIES:
            name = ENEMIES[kind]['n']
        reg = mundo.REGIONS[self.gm.region_at(p.x, p.y)][0]
        g = self.story_respawn_point(p)
        wake = ''
        P = mundo.plan()
        g = tuple(g)
        if g in P.graces:
            wake = P.grace_names[P.graces.index(g)]
        else:
            for (fx, fy, d) in getattr(self, 'ca_furn', ()):
                if (fx - g[0]) ** 2 + (fy - g[1]) ** 2 < 120 ** 2:
                    wake = 'tu casa'
                    break
        ep = muerte.epitaph(kind, line, reg, p.st_deaths, int(p.x // 97 + p.y // 89))
        p.pev.append(['sdeath', name, int(lost), self.gm.region_name(p.x, p.y), wake, p.st_deaths, ep])
        p.last_hit = None

    def story_respawn_point(self, p):
        g = self.pr_respawn_point(p)
        if g is not None:
            return g
        g = getattr(p, 'st_grace', None)
        if g is None:
            best, bd = None, 1e18
            import plantas
            sx, sy = plantas.surface_pt(p.x, p.y)       # en una planta, desde su lugar de arriba
            for gg in self.gm.graces:
                d = (gg[0] - sx) ** 2 + (gg[1] - sy) ** 2
                if d < bd:
                    best, bd = gg, d
            g = best or self.gm.spawn
        return g
