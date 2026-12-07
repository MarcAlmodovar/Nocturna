# -*- coding: utf-8 -*-
"""Modo historia: armas fijas como en los Souls (mixin de World).

- Cada arma es fija (armas_historia.WEAPONS): la suelta a veces el enemigo que la lleva, está colocada en un sitio con su
  historia o la vende un mercader concreto. Las armas al azar de Expedición no salen en la historia: lo que las daría
  (cofres, eventos) da esquirlas.
- Anselmo, el herrero de Brezal, las refuerza de +1 a +10 con esquirlas y runas.
- Movimientos nuevos con sentido en la historia (AR_MOVES): encender el arma, penitencia, cobrar la deuda, bomba de humo,
  juramento roto (golpes críticos) y hierbas.
"""
import math

from data import *
import armas_historia as AH
import mundo

AR_MOVES = ('imbue', 'penance', 'debt', 'smoke', 'oath', 'herbs')

# armas al azar de partidas antiguas -> el arma de la historia de su familia
FAMILY_TO = {'espada': 'h_espada_gris', 'mandoble': 'h_mandoble_capitan', 'daga': 'h_daga_callejon', 'lanza': 'h_lanza_gris',
             'martillo': 'h_maza_comandante', 'katana': 'h_cuchillas_danzarin', 'hacha': 'h_hacha_sinbandera', 'guadana': 'h_hoz_herbolaria',
             'latigo': 'h_latigo_penitente', 'punos': 'h_vendas_cadena', 'arco': 'h_arco_limhaven', 'ballesta': 'h_ballesta_muralla',
             'chakram': 'h_anillo_primeros', 'cuchillos': 'h_cuchillos_alba', 'rodela': 'h_rodela_bastion', 'mangual': 'h_mangual_inquisidor',
             'baston': 'm_baston_aprendiz', 'sello': 'm_sello_llama', 'tomo': 'm_baston_aprendiz', 'vara': 'm_baston_aprendiz',
             'orbes': 'm_baston_aprendiz'}


def fix_weapon(w):
    """Convierte un arma de una partida antigua (al azar) en su arma fija de la historia, con su refuerzo."""
    if not isinstance(w, dict) or w.get('t') != 'w' or AH.is_fixed(w):
        return w
    c = w.get('c')
    up = max(0, min(5, int(w.get('up', 0) or 0)))
    cat = WEAPON_CATS.get(c, {})
    if c in WEAPON_CATS and (cat.get('hw') or cat.get('cat') or (cat.get('story') and c.startswith('u_'))):
        return AH.make(c, up)
    base = cat.get('look', c) if cat.get('form') else c
    return AH.make(FAMILY_TO.get(base, 'h_espada_gris'), up)


class ArmasMixin:
    def ar_init(self):
        self.ar_live = {}          # arma colocada -> id del botín puesto
        self.ar_pos = {}
        self.ar_t = 0.0
        self.anselmo = None

    # ================================================================ personaje
    def ar_player(self, p):
        """Asegura los campos del jugador y convierte las armas al azar de partidas antiguas."""
        if not isinstance(getattr(p, 'mats', None), dict):
            p.mats = {}
        p.mats = {k: int(v) for k, v in p.mats.items() if k in AH.MATS and isinstance(v, (int, float)) and v > 0}
        p.weapons = [fix_weapon(w) if w else None for w in p.weapons]
        p.w_bag = [fix_weapon(w) for w in getattr(p, 'w_bag', []) if w]
        p.ar_oath = getattr(p, 'ar_oath', None)

    def ar_new_char(self, p):
        """Arma inicial del origen (antes de la magia: el hechicero y el clérigo la cambian por su catalizador)."""
        k = AH.ORIGIN_WEAPON.get(p.sc['origin'])
        if k:
            up = 1 if p.sc.get('memento') == 'afilar' else 0
            p.weapons[0] = AH.make(k, up)

    # ================================================================ botín
    def ar_loot_item(self, it):
        """Historia: lo que cae al suelo. Un arma al azar (cofres, eventos...) se convierte en esquirlas."""
        if isinstance(it, dict) and it.get('t') == 'w' and not AH.is_fixed(it):
            hi = it.get('r', 0) >= 3
            return AH.item_mat('esquirla_j' if hi and self.rnd.random() < 0.4 else 'esquirla', 2 if hi else 1)
        return it

    def ar_enemy_drop(self, e, p):
        """Lo que suelta un enemigo de la historia: a veces su arma, a veces esquirlas y a veces otra cosa."""
        lst = AH.DROPS.get(e.kind, [])
        ch = AH.DROP_CHANCE_ELITE if e.elite else AH.DROP_CHANCE
        for k, only_elite in lst:
            if only_elite and not e.elite:
                continue
            if self.rnd.random() < ch:
                it = AH.make(k)
                it['who'] = f"Lo llevaba {ENEMIES[e.kind]['n'].lower()}." if e.kind in ENEMIES else ''
                self.add_loot(e.x, e.y, it)
                break
        for tab, mat in ((AH.SHARD_DROP, 'esquirla'), (AH.SHARD_J_DROP, 'esquirla_j')):
            c = tab.get(e.kind, 0.0) * (2 if e.elite else 1)
            if c and self.rnd.random() < c:
                self.add_loot(e.x + 14, e.y + 8, AH.item_mat(mat))
        # deuda cobrada (Estoque del cobrador): el doble de runas
        if getattr(e, 'ar_debt', 0) > self.time and p is not None:
            runes = e.d.get('runes', 10) * (1 + 0.3 * (e.lvl - 1)) * (2.5 if e.elite else 1)
            self.give_runes(p, runes, e.x, e.y)
            self.ev('arfx', 'cobro', int(e.x), int(e.y), int(runes), 0, p.id)
        # lo demás (talismanes, consumibles), nunca armas al azar
        chance = 0.45 if e.elite else 0.055
        if self.rnd.random() < chance:
            tier = max(1, min(3, (e.lvl + 1) // 2))
            it = make_loot(self.rnd, tier, 0.6 if e.elite else 0, 1)
            for _ in range(8):
                if it['t'] != 'w':
                    break
                it = make_loot(self.rnd, tier, 0.6 if e.elite else 0, 1)
            if it['t'] != 'w':
                self.add_loot(e.x, e.y, it)

    def ar_tick(self, dt):
        # juramento roto: los golpes siguientes son críticos
        for p in self.plist():
            o = getattr(p, 'ar_oath', None)
            if not o:
                continue
            if self.time > o[1] or p.dead:
                p.ar_oath = None
                continue
            if o[2] and not p.next_crit:
                o[0] -= 1          # el crítico preparado ya se ha gastado
                o[2] = False
            if o[0] <= 0:
                p.ar_oath = None
            elif not p.next_crit:
                p.next_crit = True
                o[2] = True
        self.ar_t -= dt
        if self.ar_t > 0:
            return
        self.ar_t = 0.7
        if self.anselmo is None:
            self.ar_place_anselmo()
        pl = [p for p in self.plist() if p.alive]
        for k, w in AH.WEAPONS.items():
            at = w.get('at')
            if not at:
                continue
            pk = 'arma:' + k
            if pk in self.mg_picked or pk in self.ar_live:
                continue
            pos = self.ar_pick_pos(pk, at)
            if pos is None or not any(abs(p.x - pos[0]) < 1500 and abs(p.y - pos[1]) < 1500 for p in pl):
                continue
            it = AH.make(k)
            it['who'] = at[3]
            lid = self.add_loot(pos[0], pos[1], it)
            self.loot[lid]['pk'] = pk
            self.ar_live[pk] = lid

    def ar_pick_pos(self, pk, at):
        if pk in self.ar_pos:
            return self.ar_pos[pk]
        pt = mundo.place_pt(at[0], at[1], at[2])
        if pt is None:
            return None
        x, y = pt
        mundo.prefetch(int(x // TILE), int(y // TILE), 1)
        pos = self.free_spot_near(x, y, 12, 90)
        self.ar_pos[pk] = pos
        return pos

    def ar_pickup(self, p, l, it):
        """Recoger esquirlas o un arma colocada. Devuelve True si lo ha tratado del todo."""
        k = l.get('pk')
        if k and k.startswith('arma:'):
            self.mg_picked.add(k)
            self.ar_live.pop(k, None)
        if it['t'] == 'm':
            p.mats[it['k']] = p.mats.get(it['k'], 0) + it.get('q', 1)
            self.ev('pick', l['x'], l['y'], it['r'])
            p.pev.append(['got', it['n'], it['r'], it])
            return True
        return False

    # ================================================================ mercaderes
    def ar_merchant_stock(self, place_key, armor):
        """Lo que vende un mercader de la historia: la ropa de su pueblo, sus armas, esquirlas y un talismán."""
        out = [{'it': it, 'price': __import__('armaduras').piece_price(it), 'sold': False} for it in armor]
        for k, w in AH.WEAPONS.items():
            sh = w.get('shop')
            if sh and sh[0] == place_key:
                it = AH.make(k)
                it['who'] = 'Se compra en ' + mundo.PLACE_BY_KEY[place_key].get('name', place_key) + '.'
                out.append({'it': it, 'price': sh[1], 'sold': False})
        for mat, price in AH.SHARD_SHOP.get(place_key, ()):
            for _ in range(3):
                out.append({'it': AH.item_mat(mat), 'price': price, 'sold': False})
        out.append({'it': make_talisman(self.rnd, 1), 'price': self.price(1), 'sold': False})
        return out

    # ================================================================ Anselmo, el herrero
    def ar_place_anselmo(self):
        x, y = mundo.place_pt(*AH.ANSELMO_AT)
        mundo.prefetch(int(x // TILE), int(y // TILE), 1)
        self.anselmo = self.free_spot_near(x, y, 14, 90)

    def ar_near_smith(self, p):
        if self.anselmo is not None and (p.x - self.anselmo[0]) ** 2 + (p.y - self.anselmo[1]) ** 2 < 85 ** 2:
            return True
        from data import D_ANVIL
        return self.ca_near(p, D_ANVIL, 90) is not None if hasattr(self, 'ca_near') else False

    def ar_interact(self, p):
        if self.ar_near_smith(p):
            p.pev.append(['anselmo'])
            return True
        return False

    def ar_action(self, p, a):
        if not isinstance(a, list) or not a or a[0] != 'reforge' or len(a) != 3:
            return False
        where, i = a[1], a[2]
        if not self.ar_near_smith(p) or not isinstance(i, int):
            return True
        lst = p.weapons if where == 'w' else p.w_bag if where == 'b' else None
        if lst is None or not (0 <= i < len(lst)) or not lst[i]:
            return True
        w = lst[i]
        up = w.get('up', 0)
        if not AH.is_fixed(w) or up >= AH.MAX_UP:
            return True
        mat, n, runes = AH.up_cost(up)
        if p.mats.get(mat, 0) < n or p.runes < runes:
            p.pev.append(['msg', 'Te faltan esquirlas' if p.mats.get(mat, 0) < n else 'No tienes suficientes runas'])
            return True
        p.mats[mat] -= n
        if p.mats[mat] <= 0:
            del p.mats[mat]
        p.runes -= runes
        nw = AH.make(w['c'], up + 1)
        if w.get('who'):
            nw['who'] = w['who']
        lst[i] = nw
        p.stats = self.calc_stats(p)
        fx = self.anselmo if self.anselmo and (p.x - self.anselmo[0]) ** 2 + (p.y - self.anselmo[1]) ** 2 < 85 ** 2 else (p.x, p.y - 20)
        self.ev('arfx', 'forja', int(fx[0]), int(fx[1]), up + 1, 0, p.id)
        self.story_save()
        return True

    # ================================================================ movimientos nuevos
    def ar_move(self, p, w, c, mv, cd):
        t = mv['t']
        a = p.aim
        ca, sa = math.cos(a), math.sin(a)
        base = w['d'] * mv.get('m', 1.0)
        elem = w['e'] or c.get('elem', '')
        cat = w['c']

        def sw(anim, rng=0, arc=0.0, d=1, du=0.3):
            self.ev('sw', p.id, cat, round(a, 2), anim, int(rng), round(arc, 2), d, round(du, 2))

        if t == 'imbue':
            # encender (o envenenar, o hacer sangrar) el arma durante un rato
            sw('cast', 40)
            p.oil = (mv['elem'], self.time + mv['dur'])
            self.ev('arfx', 'imbue', int(p.x), int(p.y), mv['elem'], 0, p.id)
        elif t == 'penance':
            sw('cast', 40)
            loss = min(p.hp - 1, p.mhp * mv['hp'])
            if loss > 0:
                p.hp -= loss
                self.ev('dmg', int(p.x), int(p.y) - 20, int(loss), 0)
            p.buffs['penitencia'] = mv['dur']
            self.ev('arfx', 'penitencia', int(p.x), int(p.y), 0, 0, p.id)
        elif t == 'debt':
            # estocada que marca: si el marcado muere, el Gremio cobra el doble
            sw('thrust', mv['rng'], 0.2)
            for e in self.line_targets(p, p.x, p.y, a, mv['rng'], mv['w']):
                self.player_hit(p, e, base, elem, a, 80)
                if hasattr(e, 'kind') and not getattr(e, 'boss', False):
                    e.ar_debt = self.time + mv['dur']
                    self.ev('arfx', 'deuda', int(e.x), int(e.y), e.id, 0, p.id)
        elif t == 'smoke':
            # bomba de humo: salto atrás y nadie te ve durante unos segundos
            T = 0.2
            x, y = self.reachable_point_dir(p, a + math.pi, mv['dist'])
            self.ev('arfx', 'humo', int(p.x), int(p.y), 0, 0, p.id)
            p.pev.append(['dash', (x - p.x) / T, (y - p.y) / T, T])
            p.iframe = max(p.iframe, T + 0.1)
            p.inv = max(p.inv, mv['dur'])
            for e in self.hostiles_of_player(p, p.x, p.y, 200):
                if hasattr(e, 'target') and not getattr(e, 'boss', False):
                    e.target = None
                    if hasattr(e, 'state'):
                        e.state = 'idle'
        elif t == 'oath':
            sw('cast', 40)
            p.ar_oath = [mv['hits'], self.time + mv['dur'], False]
            self.ev('arfx', 'juramento', int(p.x), int(p.y), mv['hits'], 0, p.id)
        elif t == 'herbs':
            sw('cast', 30)
            self.ev('arfx', 'hierbas', int(p.x), int(p.y), 0, 0, p.id)
            amt = p.mhp * mv['heal']

            def g():
                for _ in range(8):
                    if p.dead:
                        return
                    self.heal(p, amt / 8, src=p)
                    yield 0.4
            p.wgens.append([g(), 0.0])

    # ================================================================ instantánea
    def ar_snap_me(self, p):
        out = {'mats': p.mats}
        if self.anselmo and abs(self.anselmo[0] - p.x) < 1600 and abs(self.anselmo[1] - p.y) < 1200:
            out['npc2'] = [['anselmo', round(self.anselmo[0]), round(self.anselmo[1])]]
        return out
