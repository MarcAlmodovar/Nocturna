# -*- coding: utf-8 -*-
"""Servidor autoritativo: simulación del mundo, IA, combate y red."""
import math
import random
import time
from data import *
from worldgen import generate, generate_hub, blocked, move_circle, line_clear
from net import Listener, Broadcaster, LocalConn, local_ip
from finals import FinalsMixin
from server_ext import ExtMixin
from server_dungeon import DungeonMixin
from server_d import DMixin
from server_story import StoryMixin
from server_jefes import JefesMixin
from server_magia import MagiaMixin, MG_MOVES
from server_armas import ArmasMixin, AR_MOVES
from server_casas import CasasMixin
from server_molino import MolinoMixin
from server_castillo import CastilloMixin
from server_perrera import PerreraMixin
from server_dones import DonesMixin
from server_prologo import PrologoMixin
from server_plantas import PlantasMixin
from server_fauna import FaunaMixin
from server_puestos import PuestosMixin
from server_llama import LlamaMixin
from server_sanguijuela import SanguijuelaMixin
from server_osric import OsricMixin
from server_desierto import DesiertoMixin
from server_zahir import ZahirMixin
from server_bastian import BastianMixin
from server_ilse import IlseMixin
from server_reina import ReinaMixin
from server_catedral import CatedralMixin
from server_hundida import HundidaMixin
from server_caminos import CaminosMixin
from server_atajos import AtajosMixin
import jefes as _J
J_POSE_STAG = _J.POSE_ID['stagger']
import personaje
from contenido_d import PACTS, NOCHE_MAX, daily_today, daily_seed, daily_pacts

TAU = math.tau
R0, R1, R2 = int(6600 * MAP_W / 352), int(2700 * MAP_W / 352), 760


def boss_scale(n):
    """Multiplicador de vida y daño de los jefes según el número de jugadores."""
    hp = {1: 0.55, 2: 1.0, 3: 1.4, 4: 1.75}.get(n, 1.75 + 0.3 * (n - 4))
    dmg = {1: 0.85, 2: 1.0, 3: 1.05, 4: 1.1}.get(n, 1.1)
    return hp, dmg


def adiff(a, b):
    return (a - b + math.pi) % TAU - math.pi


def clamp(v, a, b):
    return a if v < a else b if v > b else v


# =================================================================== entidades
def srv_log_error():
    """Apunta el error en errores.log y deja seguir la partida."""
    import traceback
    import os
    tb = traceback.format_exc()
    if getattr(srv_log_error, 'last', None) == tb:
        return
    srv_log_error.last = tb
    print(tb)
    try:
        path = os.path.join(os.path.expanduser('~'), '.local', 'share', 'nocturna', 'errores.log')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'a') as f:
            f.write(time.strftime('--- %Y-%m-%d %H:%M:%S [servidor]\n') + tb + '\n')
    except OSError:
        pass


class Player:
    def __init__(self, pid, name, char):
        self.id, self.name, self.char = pid, name, char
        self.sc = None            # personaje de la historia: origen, atributos, aspecto (personaje.py)
        self.armor = {'cabeza': None, 'torso': None, 'brazos': None, 'piernas': None}   # armadura puesta (armaduras.py)
        self.arm_bag = []         # piezas de armadura guardadas
        self.st_roll = 'media'
        self.st_graces = set()    # gracias descubiertas (historia)
        self.st_deaths = 0        # muertes en la partida de la historia (muerte.py)
        self.last_hit = None      # (clase del último que te dio, ¿jefe?) para la pantalla de muerte
        # magia de la historia (server_magia.py): hechizos conocidos y memorizados, almas, frascos azules, bolsa de armas
        self.spells, self.att, self.souls, self.w_bag = [], [], [], []
        self.mats, self.ar_oath = {}, None
        self.spi = self.fl_blue = self.bflasks = 0
        self.fp = self.mfp = 50.0
        self.x = self.y = 0.0
        self.r = 14
        self.aim, self.ax, self.ay = 0.0, 0.0, 0.0
        self.lvl, self.runes = 1, 0
        self.weapons = [starting_weapon(char), None, None]
        self.slot = 0
        self.tals = [None, None]
        self.flasks = self.mflasks = 3
        self.mhp = self.hp = CHARACTERS[char]['hp']
        self.mst = self.st = CHARACTERS[char]['st']
        self.atk_cd = self.q_cd = self.flask_cd = 0.0
        self.q_max = 1.0
        self.ult = 0.0
        self.iframe = self.st_delay = 0.0
        self.downed = False
        self.down_t = 0.0
        self.dead = False
        self.resp_t = 0.0
        self.revive = 0.0
        self.inv = 0.0
        self.next_crit = False
        self.buffs = {}
        self.status = {}
        self.pev = []
        self.inp = {'lmb': 0, 'rmb': 0, 'e': 0}
        self.acts = []
        self.stats = {}
        self.hits = 0
        self.seq = None
        self.seq_wait = 0.0
        self.dash_hit = 0.0
        self.dash_set = set()
        self.dash_dmg = 0.0
        self.dash_kind = ''
        self.churches = set()
        self.score = self.kills = self.deaths = 0
        self.dmg_done = 0.0
        self.tp_seq = 0
        self.connected = True
        self.storm_t = 0.0
        self.regen_acc = 0.0
        self.pvp_lives = 0
        self.dropping = False
        self.drop_t = 0.0
        self.combo_i = 0
        self.combo_t = -9.0
        self.art_cd = 0.0
        self.art_max = 1.0
        self.parry = 0.0
        self.parry_base = 0.0
        self.parry_elem = ''
        self.dash_elem = ''
        self.wgens = []
        self.mounted = False
        self.horse_hp = 0.0
        self.horse_cd = 0.0
        self.prev = (0.0, 0.0)
        self.tf = 0.0
        self.tf_m = 0.0
        self.tf_cd = 0.0
        self.tf_tick = 0.0
        self.frenzy = 0.0
        self.in_arena = False
        self.meta = {}
        self.relics = []
        self.skin = ''
        self.skins = {}
        self.ext = {}
        self.form = None
        self.form_t = 0.0
        self.meta_applied = False
        self.second_used = False
        self.rs = {'kills': 0, 'bosses': 0, 'dbosses': 0, 'nights': 0, 'uniq': [], 'final': '', 'win': 0, 'tf': 0, 'chests': 0, 'horse': 0,
                   'day': 1, 'deaths': 0, 'pvpwin': 0, 'char': char}

    def up(self, k):
        try:
            return int(self.meta.get(k, 0))
        except (TypeError, ValueError):
            return 0

    @property
    def alive(self):
        return not self.dead and not self.downed and not self.dropping


class Ent:
    def __init__(self, eid, kind, x, y, lvl, data, team='e', boss=False):
        self.id, self.kind, self.d = eid, kind, data
        self.x = self.hx = x
        self.y = self.hy = y
        self.lvl = lvl
        self.team = team
        self.boss = boss
        self.mhp = self.hp = data['hp'] * (1 + 0.38 * (lvl - 1))
        self.dmg = data['dmg'] * (1 + 0.16 * (lvl - 1))
        self.spd = data['spd']
        self.r = data['r']
        self.state = 'idle'
        self.st_t = 0.0
        self.cd = random.uniform(0.6, 1.6)
        self.face = random.random() * TAU
        self.aim = 0.0
        self.tx = self.ty = 0.0
        self.target = None
        self.retarget = 0.0
        self.vx = self.vy = 0.0
        self.cvx = self.cvy = 0.0
        self.status = {}
        self.bleed = 0.0
        self.flash = 0.0
        self.active = False
        self.elite = bool(data.get('elite'))
        self.hidden = False
        self.invuln = False
        self.alive = True
        self.hitset = set()
        self.gen = None
        self.wait = 0.0
        self.idle_t = 1.5
        self.p2 = False
        self.awake = False
        self.last_atk = ''
        self.spdmul = 1.0
        self.owner = None
        self.life = None
        self.parent = None
        self.scd = 4.0
        self.tcd = 2.0
        self.wander_t = random.uniform(1, 4)
        self.wx, self.wy = x, y
        self.strafe = random.choice((-1, 1))
        self.night = False
        self.final = False
        self.arena = None
        self.dash_t = 0.0
        self.hits_by = set()
        self.last_hitter = None
        self.anim = 0.0
        self.dungeon = None
        self.guard = 0.0
        self.countered = False
        self.dash_dmg = 0.0
        self.banner_t = -99.0
        self.intro = 0.0
        self.p3 = False
        self.dormant = False
        self.dorm_t = 0.0
        self.igen = None
        self.iwait = 0.0
        self.fin_intro = False
        self.env_t = 0.0
        self.trampled = -9.0


# =================================================================== mundo
class World(FinalsMixin, ExtMixin, DungeonMixin, DMixin, StoryMixin, JefesMixin, MagiaMixin, ArmasMixin, PrologoMixin, CasasMixin, MolinoMixin, CastilloMixin,
            PerreraMixin, DonesMixin, PlantasMixin, FaunaMixin, CaminosMixin, PuestosMixin, LlamaMixin,
            SanguijuelaMixin, OsricMixin, BastianMixin, IlseMixin, ReinaMixin, CatedralMixin, HundidaMixin, AtajosMixin, DesiertoMixin, ZahirMixin):
    def __init__(self, gm, mode, speed, players, hub=False):
        self.gm = gm
        self.mode = mode
        self.speed = speed
        self.players = players
        self.hub = hub
        self.story = False
        self.host_pid = None
        self.meta = {}
        self.ents = {}
        self.next_id = 1
        self.projs = []
        self.hazards = []
        self.loot = {}
        self.events = []
        self.opened = set()
        self.time = 0.0
        self.rnd = random.Random(gm.seed * 31 + 7)
        self.d_init()
        self.grid = {}
        self.act_t = 0.0
        self.day = 1
        self.phase_i = 0
        self.phase_t = 0.0
        self.phase_name = 'explora'
        self.storm = [0.0] * 9
        self.night_boss = None
        self.over = None
        self.final_started = False
        self.fb_state_t = 0
        self.tick_n = 0
        self.wave_t = 0.0
        self.scaled_for = None
        self.circles = []
        self.circle_i = 0
        self.merchants = []
        self.decor_hp = {}
        self.portal = None
        self._tk = 1.0
        self.arena_target = None
        self.monoliths = []
        self.timestops = []
        self.final_wait = None
        if hub:
            cx, cy = gm.w * TILE / 2, gm.h * TILE / 2
            self.storm = [cx, cy, 99999, cx, cy, 99999, cx, cy, 99999]
            self.phase_name = 'hub'
            for (x, y) in gm.hub_dummies:
                e = self.spawn_enemy('muneco', x, y, 1)
                e.face = math.pi
            for (x, y, cat) in gm.hub_racks:
                if cat.startswith('t:'):
                    it = make_talisman(self.rnd, 2, cat[2:])
                else:
                    it = make_weapon(self.rnd, 2, cat)
                lid = self.add_loot(x, y, it)
                self.loot[lid]['inf'] = True
        elif getattr(gm, 'big', False):
            self.story_init()
        else:
            self.start_day(1)
            for pk in gm.packs:
                self.spawn_pack(*pk)
            for (x, y, tier) in gm.loot_spots:
                item = make_loot(self.rnd, tier, 0, 1 + 0.1 * (tier - 1))
                self.add_loot(x, y, item)
            for i, (x, y, bk) in enumerate(gm.arenas):
                b = self.spawn_boss(bk, x, y)
                b.arena = i
            self.create_merchants()
            self.d_create_smiths()
            self.spawn_dbosses()
        for p in players.values():
            self.place_new_player(p)

    # ------------------------------------------------------------ utilidades
    def nid(self):
        self.next_id += 1
        return self.next_id

    def ev(self, *a):
        self.events.append(list(a))

    def note(self, text, col=(255, 230, 160)):
        self.ev('note', text, *col)

    def banner(self, title, sub=''):
        self.ev('banner', title, sub)

    def nplayers(self):
        return max(1, sum(1 for p in self.players.values() if p.connected))

    def plist(self):
        return [p for p in self.players.values() if p.connected]

    def coop(self):
        return self.mode == 'coop'

    def free_spot_near(self, x, y, r=16, spread=120, tries=60):
        for i in range(tries):
            a = self.rnd.random() * TAU
            d = self.rnd.random() * spread * (1 + i / 20)
            nx, ny = x + math.cos(a) * d, y + math.sin(a) * d
            if not blocked(self.gm, nx, ny, r) and self.gm.tile_at(nx, ny) not in (T_SHALLOW, T_LAVA):
                return nx, ny
        return x, y

    def place_new_player(self, p):
        x, y = self.gm.spawn
        p.x, p.y = self.free_spot_near(x, y, 16, 80)
        self.tp(p, p.x, p.y)
        p.stats = self.calc_stats(p)
        p.hp = p.mhp = p.stats['mhp']
        p.st = p.mst = p.stats['mst']
        if self.hub:
            p.ult = 100
        elif self.story:
            self.story_place(p)
        else:
            self.apply_meta_start(p)
            self.d_apply_start(p)
            p.dropping = True
            p.drop_t = self.phase_t if self.phase_name == 'caida' else 20.0

    def apply_meta_start(self, p):
        if p.meta_applied or self.hub or not p.meta:
            return
        p.meta_applied = True
        p.mflasks += p.up('frascos')
        p.flasks = p.mflasks
        p.runes += 400 * p.up('herencia')
        p.lvl += p.up('veterania')
        fr = p.up('forja')
        if fr:
            w = starting_weapon(p.char)
            r = min(4, fr + 1)
            w['r'] = r
            w['d'] = round(w['d'] * RARITY_MULT[r], 1)
            w['n'] = w['n'].replace(' gastada', ' templada' if r < 3 else ' del Bastión').replace(' gastado', ' templado' if r < 3 else ' del Bastión') \
                .replace(' gastadas', ' templadas').replace(' gastados', ' templados')
            p.weapons[0] = w
        p.stats = self.calc_stats(p)
        p.hp = p.mhp = p.stats['mhp']
        p.st = p.mst = p.stats['mst']

    def set_meta(self, p, up):
        if not isinstance(up, dict) or self.story:
            return
        clean = {}
        if isinstance(up.get('_chars'), list):
            clean['_chars'] = [c for c in up['_chars'] if c in CHARACTERS]
        if isinstance(up.get('_weapons'), list):
            clean['_weapons'] = [c for c in up['_weapons'] if c in NEW_WEAPONS]
        if isinstance(up.get('_skins'), dict):
            p.skins = {str(k): str(v) for k, v in up['_skins'].items() if v in SKINS and SKINS[v]['char'] == k}
        if isinstance(up.get('_relics'), list):
            rl = [r for r in up['_relics'] if r in RELICS][:MAX_RELICS]
            if rl != p.relics:
                p.relics = rl
                p.ext.pop('crowns', None) if 'corona' not in rl else None
        for k, v in up.items():
            if k.startswith('_'):
                continue
            try:
                clean[str(k)[:16]] = max(0, min(5, int(v)))
            except (TypeError, ValueError):
                pass
        p.meta = clean
        unl = clean.get('_chars')
        if self.hub and unl and p.char not in unl:
            self.set_char(p, unl[0])
        p.stats = self.calc_stats(p)
        if self.hub:
            p.hp = p.mhp = p.stats['mhp']
            p.st = p.mst = p.stats['mst']
        else:
            self.apply_meta_start(p)
            self.d_apply_obras(p)

    def tp(self, p, x, y):
        p.x, p.y = x, y
        p.tp_seq += 1
        p.pev.append(['tp', round(x, 1), round(y, 1), p.tp_seq])

    def add_loot(self, x, y, item, kind='i', owner=None, amount=0):
        lid = self.nid()
        if self.story and kind == 'i':
            item = self.ar_loot_item(item)
        self.loot[lid] = {'x': x, 'y': y, 'item': item, 'k': kind, 'owner': owner, 'amount': amount}
        return lid

    # ------------------------------------------------------------ fases / tormenta
    def phases(self):
        k = self.speed * self.dm['phase']
        return [('explora', 310 * k), ('cierre', 85 * k), ('explora', 230 * k), ('cierre', 70 * k), ('noche', None)]

    def land(self, p, x, y, auto=False):
        """Aterriza al jugador en el punto elegido del mapa."""
        if not p.dropping:
            return
        if x is None:
            x, y = (self.gm.spawn if (auto and self.day == 1) else (p.x, p.y))
        s = self.storm
        dx, dy = x - s[0], y - s[1]
        d = math.hypot(dx, dy) + 1e-6
        if d > s[2] * 0.92:
            x, y = s[0] + dx / d * s[2] * 0.88, s[1] + dy / d * s[2] * 0.88
        fx, fy = self.gm.final_arena
        if math.hypot(x - fx, y - fy) < 37 * TILE or self.gm.in_dungeon(x, y):
            x, y = self.gm.spawn
        ok = None
        for spread in (20, 100, 260, 600, 1200):
            nx, ny = self.free_spot_near(x, y, 16, spread, tries=50)
            if not blocked(self.gm, nx, ny, 16) and self.gm.tile_at(nx, ny) not in (T_DEEP, T_SHALLOW, T_LAVA) \
                    and self.gm.biome_at(nx, ny) != B_OCEAN and not self.gm.in_dungeon(nx, ny):
                ok = (nx, ny)
                break
        if not ok:
            ok = self.free_spot_near(self.gm.spawn[0], self.gm.spawn[1], 16, 80)
        p.dropping = False
        self.tp(p, ok[0], ok[1])
        p.iframe = 2.5
        p.pev.append(['landing'])
        self.ev('land', ok[0], ok[1])
        for e in self.near_ents(ok[0], ok[1], 150, 'e'):
            if not e.boss:
                a = math.atan2(e.y - ok[1], e.x - ok[0])
                e.vx += math.cos(a) * 500
                e.vy += math.sin(a) * 500
                e.status['stun'] = [1.0, 0]

    def land_point(self, cx, cy, maxd):
        for i in range(500):
            a = self.rnd.random() * TAU
            d = self.rnd.random() * maxd
            x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
            tx, ty = int(x // TILE), int(y // TILE)
            ok = True
            for oy in (-3, 0, 3):
                for ox in (-3, 0, 3):
                    t = self.gm.tile(tx + ox, ty + oy)
                    if t in (T_DEEP, T_SHALLOW, T_ROCK, T_WALL, T_LAVA):
                        ok = False
            if ok and not blocked(self.gm, x, y, 40):
                return x, y
        return self.gm.spawn

    # ------------------------------------------------------------ mercaderes
    def create_merchants(self):
        gs = list(self.gm.graces)
        pick = [gs[0]] + self.rnd.sample(gs[1:], min(len(gs) - 1, 8))
        for i, (gx, gy) in enumerate(pick):
            x, y = self.free_spot_near(gx + 100, gy + 30, 18, 50)
            tx, ty = int(x // TILE), int(y // TILE)
            dc = math.hypot(tx - self.gm.w / 2, ty - self.gm.ih / 2) / (self.gm.w / 2)
            b = self.gm.biome_at(x, y)
            tier = max(1, min(3, BIOMES[b]['tier'] + (1 if dc > 0.62 else 0) - (1 if dc < 0.2 else 0)))
            m = {'id': i, 'x': x, 'y': y, 'tier': tier, 'stock': [], 'flask': set()}
            m['stock'] = self.merchant_stock(m)
            self.merchants.append(m)

    def price(self, rarity):
        return int([120, 350, 800, 1800, 4000][rarity] * (1 + 0.35 * (self.day - 1)))

    def merchant_stock(self, m):
        out = []
        for i in range(6):
            r = max(1, roll_rarity(self.rnd, m['tier'], 0.8 + 0.5 * (self.day - 1)))
            it = make_weapon(self.rnd, r, power=1 + 0.1 * (self.day - 1)) if i < 4 else make_talisman(self.rnd, r)
            out.append({'it': it, 'price': self.price(r), 'sold': False})
        return out

    def sharpen_cost(self, w):
        return int(250 * (w.get('up', 0) + 1) * (1 + 0.3 * (self.day - 1)))

    def near_merchant(self, p, mid=None, d=170):
        for m in self.merchants:
            if (mid is None or m['id'] == mid) and (m['x'] - p.x) ** 2 + (m['y'] - p.y) ** 2 < d * d:
                return m
        return None

    def send_shop(self, p, m):
        w = p.weapons[p.slot]
        svc = {'refill': 150, 'flask': None if p.id in m['flask'] else 1000,
               'sharpen': (self.sharpen_cost(w) if w and w.get('up', 0) < 5 and not self.story else None),
               'sell': [(self.price(x['r']) // 4 if x else 0) for x in p.weapons]}
        p.pev.append(['shop', m['id'], [[s['it'], int(s['price'] * self.d_price_mult()), s['sold']] for s in m['stock']], svc])

    def shop_action(self, p, a):
        if len(a) < 2 or not isinstance(a[1], int):
            return
        m = self.near_merchant(p, a[1])
        if not m:
            return
        k = a[0]
        if k == 'buy' and len(a) > 2 and isinstance(a[2], int) and 0 <= a[2] < len(m['stock']):
            st = m['stock'][a[2]]
            cost = int(st['price'] * self.d_price_mult())
            if st['sold'] or p.runes < cost:
                p.pev.append(['msg', 'No tienes suficientes runas' if not st['sold'] else 'Ya vendido'])
            else:
                p.runes -= cost
                st['sold'] = True
                it = dict(st['it'])
                lid = self.add_loot(p.x, p.y, it)
                self.pickup(p, lid)
                self.ev('pick', p.x, p.y, it['r'])
        elif k == 'svc' and len(a) > 2:
            s = a[2]
            if s == 'refill' and p.runes >= 150 and p.flasks < p.mflasks:
                p.runes -= 150
                p.flasks = p.mflasks
                self.ev('heal', p.x, p.y)
            elif s == 'flask' and p.id not in m['flask'] and p.runes >= 1000:
                p.runes -= 1000
                m['flask'].add(p.id)
                p.mflasks += 1
                p.flasks += 1
                self.ev('txt', p.x, p.y - 34, '+1 Frasco de lágrimas', 255, 210, 120)
            elif s == 'sharpen':
                w = p.weapons[p.slot]
                if w and w.get('up', 0) < 5 and p.runes >= self.sharpen_cost(w):
                    p.runes -= self.sharpen_cost(w)
                    up = w.get('up', 0) + 1
                    w['d'] = round(w['d'] * 1.12, 1)
                    w['n'] = (w['n'].rsplit(' +', 1)[0] if w.get('up') else w['n']) + f' +{up}'
                    w['up'] = up
                    self.ev('pick', p.x, p.y, min(4, w['r'] + 1))
                    self.ev('txt', p.x, p.y - 34, f'¡Arma afilada +{up}!', 255, 220, 150)
            else:
                p.pev.append(['msg', 'No tienes suficientes runas'])
        elif k == 'sell' and len(a) > 2 and isinstance(a[2], int) and 0 <= a[2] < 3:
            w = p.weapons[a[2]]
            if w and sum(1 for x in p.weapons if x) > 1:
                p.runes += self.price(w['r']) // 4
                p.weapons[a[2]] = None
                if p.slot == a[2]:
                    p.slot = next(i for i in range(3) if p.weapons[i])
                self.ev('runes', p.x, p.y, self.price(w['r']) // 4)
            else:
                p.pev.append(['msg', 'No puedes vender tu única arma'])
        self.send_shop(p, m)

    def start_day(self, day):
        self.day = day
        for p in self.players.values():
            p.rs['day'] = max(p.rs['day'], day)
        self.phase_i = 0
        ph = self.phases()
        self.phase_name, self.phase_t = ph[0][0], ph[0][1]
        cx, cy = self.gm.w * TILE / 2, self.gm.ih * TILE / 2
        t1 = self.land_point(cx, cy, (R0 - R1) * 0.45)
        t2 = self.land_point(t1[0], t1[1], (R1 - R2) * 0.7)
        self.circles = [(cx, cy, R0), (t1[0], t1[1], R1), (t2[0], t2[1], R2)]
        self.storm = [cx, cy, R0, cx, cy, R0, t1[0], t1[1], R1]
        self.circle_i = 0
        if day > 1:
            self.banner(f'DÍA {day}', 'El sol vuelve a alzarse sobre Limhaven')
            for e in self.ents.values():
                if e.team == 'e' and not e.boss and e.alive:
                    ratio = e.hp / e.mhp
                    e.lvl += 1
                    e.mhp = e.d['hp'] * (1 + 0.38 * (e.lvl - 1))
                    e.dmg = e.d['dmg'] * (1 + 0.16 * (e.lvl - 1))
                    e.hp = e.mhp * ratio
            # algunos campamentos vuelven a poblarse
            for pk in self.gm.packs:
                if self.rnd.random() < 0.35:
                    self.spawn_pack(*pk)
        if day > 1:
            for m in self.merchants:
                m['stock'] = self.merchant_stock(m)
        self.phase_name, self.phase_t = 'caida', (30.0 if day == 1 else 25.0)
        for p in self.plist():
            p.dropping = True
            p.drop_t = self.phase_t

    def update_phase(self, dt):
        if self.over or self.hub or self.story:
            return
        if self.phase_name == 'caida':
            self.phase_t -= dt
            if self.phase_t <= 0 or not any(p.dropping for p in self.plist()):
                for p in self.plist():
                    if p.dropping:
                        self.land(p, None, None, auto=True)
                ph = self.phases()
                self.phase_i = 0
                self.phase_name, self.phase_t = ph[0]
                if self.day == 1:
                    self.banner('DÍA 1', 'Explora Limhaven antes de que caiga la noche')
            return
        s = self.storm
        name = self.phase_name
        if self.gm.dungeons:
            self.dboss_env(dt)
        if name == 'final':
            self.final_env(dt)
            if self.arena_target is not None and s[2] > self.arena_target:
                s[2] = max(self.arena_target, s[2] - 90 * dt)
                s[5] = s[8] = s[2]
                if self.tick_n % 6 == 0:
                    a = self.rnd.random() * TAU
                    self.ev('crumble', s[0] + math.cos(a) * s[2], s[1] + math.sin(a) * s[2])
            for m in list(self.monoliths):
                if self.time > m[1]:
                    self.monoliths.remove(m)
                    for i in m[0]:
                        if self.gm.decor[i] == D_OBSIDIAN:
                            self.gm.decor[i] = D_RUBBLE
                            self.gm.solid[i] = 1 if self.gm.tiles[i] in SOLID_TILES else 0
                            tx, ty = i % self.gm.w, i // self.gm.w
                            self.ev('brk', tx * TILE + 16, ty * TILE + 16, tx, ty, D_RUBBLE, D_OBSIDIAN)
            return
        if name == 'noche':
            return
        if name == 'alba':
            self.phase_t -= dt
            pl = self.plist()
            for p in pl:
                if not p.in_arena and not p.dead and self.portal and (p.x - self.portal[0]) ** 2 + (p.y - self.portal[1]) ** 2 < 75 ** 2:
                    self.enter_arena(p)
            if self.final_wait is None and (self.phase_t <= 0 or (pl and all(p.in_arena for p in pl))):
                for p in pl:
                    if not p.in_arena:
                        p.pev.append(['msg', 'El portal te absorbe...'])
                        self.enter_arena(p)
                self.final_wait = 2.5
            if self.final_wait is not None:
                self.final_wait -= dt
                if self.final_wait <= 0:
                    self.start_final()
            return
        self.phase_t -= dt
        ph = self.phases()
        if name == 'cierre':
            total = ph[self.phase_i][1]
            k = 1 - max(0, self.phase_t) / total
            k = k * k * (3 - 2 * k)
            a, b = self.circles[self.circle_i], self.circles[self.circle_i + 1]
            s[0] = a[0] + (b[0] - a[0]) * k
            s[1] = a[1] + (b[1] - a[1]) * k
            s[2] = a[2] + (b[2] - a[2]) * k
        if self.phase_t <= 0:
            self.phase_i += 1
            nm, tt = ph[self.phase_i]
            self.phase_name, self.phase_t = nm, tt
            if nm == 'cierre':
                self.note('¡La lluvia nocturna se cierra!', (255, 120, 120))
            elif nm == 'explora':
                self.circle_i += 1
                c = self.circles[self.circle_i]
                s[0], s[1], s[2] = c
                if self.circle_i + 1 < len(self.circles):
                    s[3:6] = self.circles[self.circle_i]
                    s[6:9] = self.circles[self.circle_i + 1]
            elif nm == 'noche':
                self.circle_i = 2
                c = self.circles[2]
                s[0], s[1], s[2] = c
                s[3:9] = [c[0], c[1], c[2], c[0], c[1], c[2]]
                self.start_night()

    def start_night(self):
        pool = NIGHT1 if self.day == 1 else NIGHT2
        bk = self.rnd.choice(pool)
        cx, cy = self.storm[0], self.storm[1]
        x, y = self.free_spot_near(cx, cy, 60, 100)
        b = self.spawn_boss(bk, x, y)
        b.night = True
        b.awake = True
        self.night_boss = b.id
        for p in self.plist():
            d = self.gm.in_dungeon(p.x, p.y)
            if d:
                self.tp(p, d['ex'], d['ey'] + 50)
                p.pev.append(['msg', 'La noche te expulsa de la mazmorra'])
            p.mounted = False
        self.boss_intro(b, 1)
        self.ev('shake', x, y, 14)

    def night_cleared(self):
        self.night_boss = None
        for p in self.players.values():
            if p.dead or p.downed:
                self.revive_player(p, 0.5, at_grace=False)
        if self.day == 1:
            self.start_day(2)
        else:
            self.phase_name = 'alba'
            self.phase_t = 60
            s_ = self.storm
            px_, py_ = self.free_spot_near(s_[0], s_[1], 60, 120)
            self.portal = (px_, py_)
            self.ev('portal_open', px_, py_)
            self.banner('DÍA 3', 'Se ha abierto el Portal del Eclipse. Entrad en él.')

    def arena_spot(self, i, n):
        fx, fy = self.gm.final_arena
        a = math.pi / 2 + (i - (n - 1) / 2) * 0.35
        return self.free_spot_near(fx + math.cos(a) * 640, fy + math.sin(a) * 640, 16, 60)

    def enter_arena(self, p):
        if p.in_arena:
            return
        if p.dead or p.downed:
            self.revive_player(p, 1.0, at_grace=False)
        p.mounted = False
        p.in_arena = True
        pl = self.plist()
        x, y = self.arena_spot(pl.index(p) if p in pl else 0, len(pl))
        self.ev('portal_tp', p.x, p.y)
        self.tp(p, x, y)
        self.ev('portal_tp', x, y)
        p.iframe = max(p.iframe, 2.0)

    def start_final(self):
        self.phase_name = 'final'
        self.final_wait = None
        self.portal = None
        fx, fy = self.gm.final_arena
        R = getattr(self.gm, 'final_r', 30) * TILE - 20
        self.storm[:] = [fx, fy, R, fx, fy, R, fx, fy, R]
        self.arena_target = None
        self.spawn_final()

    def in_storm(self, x, y):
        if self.gm.dungeons and self.gm.in_dungeon(x, y):
            return False
        if self.phase_name == 'alba':
            fx, fy = self.gm.final_arena
            if (x - fx) ** 2 + (y - fy) ** 2 < (getattr(self.gm, 'final_r', 30) * TILE + 60) ** 2:
                return False
        s = self.storm
        return (x - s[0]) ** 2 + (y - s[1]) ** 2 > s[2] ** 2

    # ------------------------------------------------------------ spawns
    def spawn_enemy(self, kind, x, y, lvl, team='e'):
        e = Ent(self.nid(), kind, x, y, lvl, ENEMIES[kind], team)
        if team == 'e':
            e.mhp *= 1 + 0.45 * (self.nplayers() - 1)
            e.hp = e.mhp
            self.d_enemy_spawned(e)
        self.ents[e.id] = e
        return e

    def spawn_pack(self, x, y, kinds, tier, elite):
        lvl = tier * 2 - 1 + (self.day - 1)
        for i, k in enumerate(kinds):
            ex, ey = self.free_spot_near(x, y, ENEMIES[k]['r'], 60 + 14 * len(kinds))
            e = self.spawn_enemy(k, ex, ey, lvl + (1 if self.rnd.random() < 0.3 else 0))
            self.d_after_spawn_pack(e, elite and i == 0)

    def spawn_boss(self, bk, x, y):
        d = BOSSES[bk]
        b = Ent(self.nid(), bk, x, y, 1, d, 'e', boss=True)
        tier = 1
        if 'biome' in d:
            tier = BIOMES[d['biome'][0]]['tier']
        b.base_hp = d['hp'] * (1 + 0.15 * (self.day - 1))
        b.base_dmg = d['dmg'] * (1 + 0.1 * (self.day - 1))
        self.d_boss_spawned(b)
        hs, ds = boss_scale(self.nplayers())
        b.mhp = b.hp = b.base_hp * hs
        b.dmg = b.base_dmg * ds
        b.tier = tier
        self.ents[b.id] = b
        return b

    def rescale_bosses(self, n):
        """Ajusta la vida de los jefes si cambia el número de jugadores (conserva el % de vida)."""
        self.scaled_for = n
        hs, ds = boss_scale(n)
        for b in self.ents.values():
            if b.boss and b.alive and hasattr(b, 'base_hp'):
                ratio = b.hp / b.mhp if b.mhp else 1
                b.mhp = b.base_hp * hs
                b.hp = b.mhp * ratio
                b.dmg = b.base_dmg * ds

    # ------------------------------------------------------------ estadísticas
    def calc_stats(self, p):
        c = CHARACTERS[p.char]
        lv = p.lvl - 1 if p.sc is None else 0
        s = {'mhp': c['hp'] * (1 + 0.09 * lv), 'mst': c['st'] * (1 + 0.03 * lv), 'spd': c['spd'], 'dmg': 1 + 0.08 * lv,
             'aspd': 1.0, 'crit': 0.05, 'ls': 0.0, 'dr': 0.0, 'flask': 0.45, 'cdr': 0.0, 'ult': 1.0, 'runes': 1.0, 'stregen': 42}
        mods = {}
        for t in p.tals:
            if t:
                mods[t['s']] = mods.get(t['s'], 0) + t['v']
        w = p.weapons[p.slot]
        if w:
            for k, v in w['a']:
                mods[k] = mods.get(k, 0) + v
        g = lambda k: mods.get(k, 0) / 100
        s['mhp'] *= 1 + g('hp')
        s['mst'] *= 1 + g('st')
        s['spd'] *= 1 + g('spd')
        s['dmg'] *= 1 + g('dmg')
        s['aspd'] *= 1 + g('aspd')
        s['crit'] += g('crit')
        s['ls'] += g('ls')
        s['dr'] += g('dr')
        s['flask'] *= 1 + g('flask')
        s['cdr'] = min(0.5, g('cdr'))
        s['ult'] *= 1 + g('ult')
        s['runes'] *= 1 + g('runes')
        s['stregen'] *= 1 + g('stregen')
        s['mhp'] *= 1 + 0.06 * p.up('vigor')
        s['dmg'] *= 1 + 0.05 * p.up('filo')
        s['mst'] *= 1 + 0.08 * p.up('aliento')
        s['stregen'] *= 1 + 0.08 * p.up('aliento')
        s['runes'] *= 1 + 0.12 * p.up('saqueo')
        s['ult'] *= 1 + 0.12 * p.up('llama')
        if p.sc is not None:
            personaje.apply_stats(p, s)
        if w and WEAPON_CATS[w['c']].get('innate'):
            s['dr'] += WEAPON_CATS[w['c']]['innate'].get('dr', 0) / 100
        if 'grito' in p.buffs:
            s['dmg'] *= 1.25
        if 'penitencia' in p.buffs:
            s['dmg'] *= 1.4
        if p.char == 'vanguardia':
            s['dr'] += 0.22
        if 'furia' in p.buffs:
            s['aspd'] *= 1.5
            s['dmg'] *= 1.3
            s['ls'] += 0.15
        if p.mounted:
            s['spd'] *= 1.8
        if p.frenzy > 0:
            s['aspd'] *= 1 + p.frenzy
        if p.tf > 0:
            c = p.char
            if c == 'vanguardia':
                s['dr'] += 0.4
                s['dmg'] *= 1.3
            elif c == 'cazadora':
                s['crit'] += 0.4
            elif c == 'piromante':
                s['dmg'] *= 1.25
            elif c == 'sombra':
                s['crit'] += 1.0
            elif c == 'berserker':
                s['ls'] += 0.3
                s['aspd'] *= 1.5
                s['dmg'] *= 1.2
            elif c == 'tempestad':
                s['spd'] *= 1.3
        self.ext_stats(p, s)
        self.d_player_stats(p, s)
        if 'slow' in p.status:
            s['spd'] *= p.status['slow'][1]
        s['dr'] = min(0.8, s['dr'])
        return s

    # ------------------------------------------------------------ red: entrada
    def handle_input(self, p, m):
        if m.get('tq', -1) == p.tp_seq and not p.dead and not p.dropping:
            x, y = m.get('x', p.x), m.get('y', p.y)
            if isinstance(x, (int, float)) and isinstance(y, (int, float)):
                if math.hypot(x - p.x, y - p.y) < 400 and not blocked(self.gm, x, y, 8):
                    p.x, p.y = float(x), float(y)
        p.aim = float(m.get('a', p.aim))
        p.ax, p.ay = float(m.get('ax', p.x)), float(m.get('ay', p.y))
        p.inp = {'lmb': m.get('lmb', 0), 'rmb': m.get('rmb', 0), 'e': m.get('e', 0)}
        p.acts.extend(m.get('ev', [])[:20])

    # ------------------------------------------------------------ paso principal
    def step(self, dt):
        self.time += dt
        self.tick_n += 1
        n = self.nplayers()
        if n != self.scaled_for:
            self.rescale_bosses(n)
        self.act_t -= dt
        if self.act_t <= 0:
            self.act_t = 0.5
            self.update_activation()
        self.grid = {}
        for e in self.ents.values():
            if e.active and e.alive:
                k = (int(e.x) >> 7, int(e.y) >> 7)
                self.grid.setdefault(k, []).append(e)
        for p in self.plist():
            self.update_player(p, dt)
        ts = bool(self.timestops)
        if ts and self.time > max(t[4] for t in self.timestops):
            self.timestops = []
            ts = False
        for e in list(self.ents.values()):
            if e.active and e.alive and not (ts and e.team == 'e' and self.in_timestop(e)):
                self.update_ent(e, dt)
        self.update_projs(dt)
        self.update_hazards(dt)
        self.update_loot(dt)
        self.update_phase(dt)
        if self.story:
            self.story_update(dt)
            self.j_tick(dt)
            if hasattr(self, 'cg'):
                self.cg_tick(dt)
            if hasattr(self, 'pe_open'):
                self.pe_tick(dt)
            if hasattr(self, 'ct_open'):
                self.ct_tick(dt)
            if hasattr(self, 'hu_open'):
                self.hu_tick(dt)
            if getattr(self, 'a2_wave', None):
                self.a2_tick(dt)
            self.dn_tick(dt)
            self.mg_tick(dt)
            self.ar_tick(dt)
            self.pr_tick(dt)
            self.fl_tick(dt)
        self.d_update(dt)
        self.check_wipe()
        for k in [k for k, e in self.ents.items() if not e.alive]:
            del self.ents[k]

    def update_activation(self):
        pl = [p for p in self.plist() if not p.dead]
        for e in self.ents.values():
            rng = 1900 if e.boss else 1350
            act = False
            for p in pl:
                if abs(p.x - e.x) < rng and abs(p.y - e.y) < rng:
                    act = True
                    break
            if e.team == 'p' or e.night or e.final:
                act = True
            e.active = act

    def near_ents(self, x, y, r, team=None):
        out = []
        x0, x1 = int(x - r) >> 7, int(x + r) >> 7
        y0, y1 = int(y - r) >> 7, int(y + r) >> 7
        for gy in range(y0, y1 + 1):
            for gx in range(x0, x1 + 1):
                for e in self.grid.get((gx, gy), ()):
                    if team and e.team != team:
                        continue
                    if not e.alive or e.hidden:
                        continue
                    rr = r + e.r
                    if (e.x - x) ** 2 + (e.y - y) ** 2 <= rr * rr:
                        out.append(e)
        return out

    def hostiles_of_player(self, p, x, y, r):
        """Objetivos que un jugador puede dañar."""
        out = self.near_ents(x, y, r, 'e')
        if self.mode == 'pvp':
            for q in self.plist():
                if q is not p and q.alive and (q.x - x) ** 2 + (q.y - y) ** 2 <= (r + q.r) ** 2:
                    out.append(q)
        return out

    def victims_of_enemy(self, x, y, r):
        out = []
        for p in self.plist():
            if p.alive and (p.x - x) ** 2 + (p.y - y) ** 2 <= (r + p.r) ** 2:
                out.append(p)
        out.extend(self.near_ents(x, y, r, 'p'))
        return out

    # ------------------------------------------------------------ jugadores
    def update_player(self, p, dt):
        p.stats = s = self.calc_stats(p)
        ratio = p.hp / p.mhp if p.mhp else 1
        if abs(p.mhp - s['mhp']) > 0.01:
            p.hp = min(s['mhp'], ratio * s['mhp']) if not p.downed else 0
        p.mhp, p.mst = s['mhp'], s['mst']
        p.st = min(p.st, p.mst)
        if p.dropping:
            for a in p.acts:
                if isinstance(a, list) and a and a[0] == 'land':
                    if len(a) >= 3 and isinstance(a[1], (int, float)) and isinstance(a[2], (int, float)):
                        self.land(p, float(a[1]), float(a[2]))
                    else:
                        self.land(p, None, None)
                    break
            p.acts = []
            p.drop_t -= dt
            if p.dropping and p.drop_t <= 0 and self.phase_name != 'caida':
                self.land(p, None, None, auto=True)
            return
        if p.dead:
            p.acts.clear()
            if p.resp_t < 900:
                p.resp_t -= dt
                if p.resp_t <= 0:
                    self.revive_player(p, 1.0, at_grace=True)
            return
        for k in ('atk_cd', 'q_cd', 'flask_cd', 'iframe', 'st_delay', 'inv', 'art_cd', 'parry', 'horse_cd', 'tf_cd'):
            v = getattr(p, k)
            if v > 0:
                setattr(p, k, max(0.0, v - dt))
        if 'carne' in p.buffs and not p.downed:            # carne de caza (server_fauna.py): 30 % en 10 s
            p.hp = min(p.mhp, p.hp + p.mhp * 0.03 * dt)
        for k in list(p.buffs):
            p.buffs[k] -= dt
            if p.buffs[k] <= 0:
                del p.buffs[k]
        for k in list(p.status):
            st = p.status[k]
            st[0] -= dt
            if k in ('burn', 'poison') and not p.downed:
                self.raw_hurt(p, st[1] * dt, None)
            if st[0] <= 0:
                del p.status[k]
        if p.downed:
            p.mounted = False
            p.down_t -= dt
            if p.down_t <= 0:
                self.kill_player(p)
            p.acts.clear()
            return
        # despertar
        if p.tf > 0:
            p.tf -= dt
            if p.tf <= 0:
                p.tf = 0
                p.tf_cd = 25.0
                self.ev('txt', p.x, p.y - 34, 'El despertar se desvanece', 200, 200, 220)
            if p.char == 'sombra':
                p.inv = max(p.inv, 0.3)
            p.tf_tick += dt
            if p.tf_tick >= 0.5:
                p.tf_tick = 0
                if p.char == 'piromante':
                    for e in self.hostiles_of_player(p, p.x, p.y, 140):
                        self.player_hit(p, e, 4 + p.lvl, 'fuego', 0, 0, no_chain=True)
                elif p.char == 'guardiana':
                    self.ev('slam', p.x, p.y, 200, 'sagrado')
                    for e in self.hostiles_of_player(p, p.x, p.y, 200):
                        self.player_hit(p, e, 6 + p.lvl * 1.5, 'sagrado', 0, 0, no_chain=True)
        elif p.tf_m > 0:
            p.tf_m = max(0.0, p.tf_m - dt * (0.05 if p.char == 'tempestad' else 0.012))
        if p.char == 'invocadora' and self.tick_n % 15 == 0 and p.tf <= 0:
            n = sum(1 for m in self.ents.values() if m.team == 'p' and m.owner == p.id and m.alive and m.kind == 'espiritu')
            p.tf_m = max(p.tf_m, n / 4 * 0.999)
            if n >= 4:
                self.add_tf(p, 4)
        self.ext_update(p, dt)
        if p.frenzy > 0:
            p.frenzy = max(0.0, p.frenzy - dt * 0.15)
        # caballo: pisoteo
        if p.mounted:
            v = math.hypot(p.x - p.prev[0], p.y - p.prev[1]) / dt
            if v > 220:
                self.break_area(p.x, p.y, 22, 6)
                for e in self.near_ents(p.x, p.y, 26, 'e'):
                    if not e.boss and self.time - e.trampled > 0.7:
                        e.trampled = self.time
                        a = math.atan2(e.y - p.y, e.x - p.x)
                        self.player_hit(p, e, 6 + 1.5 * p.lvl, '', a, 320, stun=0.5, no_chain=True)
        p.prev = (p.x, p.y)
        # aguante
        if p.st_delay <= 0:
            p.st = min(p.mst, p.st + s['stregen'] * dt)
        p.ult = min(100.0, p.ult + dt * 0.35 * s['ult'])
        if self.hub:
            p.ult = min(100.0, p.ult + dt * 30)
            p.flasks = p.mflasks
            if p.hp < p.mhp:
                self.heal(p, p.mhp * 0.25 * dt, show=False)
        # tormenta
        if self.in_storm(p.x, p.y):
            p.storm_t += dt
            k_ = 0.16 if self.phase_name == 'final' else (0.025 + 0.012 * self.day + min(0.04, p.storm_t * 0.002))
            self.raw_hurt(p, p.mhp * k_ * dt, None)
        else:
            p.storm_t = 0
        t = self.gm.tile_at(p.x, p.y)
        if t == T_LAVA and p.iframe <= 0:
            self.raw_hurt(p, p.mhp * 0.12 * dt, None)
            p.status['burn'] = [2.0, p.mhp * 0.01]
        # aura de la guardiana
        for g in self.plist():
            if g.char == 'guardiana' and g.alive and (g.x - p.x) ** 2 + (g.y - p.y) ** 2 < 300 ** 2:
                if g is p or self.coop():
                    self.heal(p, p.mhp * 0.012 * dt * (3 if g.tf > 0 else 1), show=False, src=g)
                    break
        # acciones
        acts, p.acts = p.acts, []
        for a in acts:
            if not p.alive:
                break
            self.do_action(p, a)
        if p.inp.get('lmb') and p.atk_cd <= 0 and p.alive:
            self.player_attack(p, 'l')
        elif p.inp.get('rmb') and p.atk_cd <= 0 and p.alive:
            self.player_attack(p, 'h')
        # reanimar
        if p.inp.get('e') and self.coop():
            tgt = None
            for q in self.plist():
                if q is not p and q.downed and (q.x - p.x) ** 2 + (q.y - p.y) ** 2 < 75 ** 2:
                    tgt = q
                    break
            if tgt:
                tgt.revive += dt * (2.0 if p.char == 'guardiana' else 1.0)
                if tgt.revive >= 2.5:
                    self.revive_player(tgt, 0.35, at_grace=False)
                    self.ev('txt', tgt.x, tgt.y - 30, '¡Reanimado!', 120, 255, 160)
        # secuencias de habilidades
        if p.seq:
            p.seq_wait -= dt
            while p.seq and p.seq_wait <= 0:
                try:
                    p.seq_wait += next(p.seq)
                except StopIteration:
                    p.seq = None
        if p.wgens:
            keep = []
            for g in p.wgens:
                g[1] -= dt
                ok = True
                while g[1] <= 0:
                    try:
                        g[1] += next(g[0])
                    except StopIteration:
                        ok = False
                        break
                if ok:
                    keep.append(g)
            p.wgens = keep + [g for g in p.wgens if g not in keep and g[1] > 0 and False]
        # embestidas
        if p.dash_hit > 0:
            p.dash_hit -= dt
            self.break_area(p.x, p.y, 34, 40)
            for e in self.hostiles_of_player(p, p.x, p.y, 34):
                if id(e) in p.dash_set:
                    continue
                p.dash_set.add(id(e))
                ang = math.atan2(e.y - p.y, e.x - p.x)
                kd = p.dash_kind
                self.player_hit(p, e, p.dash_dmg, p.dash_elem or ('rayo' if kd == 'shock' else ''), ang, 420 if kd == 'stun' else 160,
                                stun=1.4 if kd == 'stun' else 0.4, force_crit=(kd == 'crit'))
        # tormenta (ult de tempestad)
        if 'tormenta' in p.buffs:
            p.regen_acc += dt
            if p.regen_acc >= 0.28:
                p.regen_acc = 0
                c = self.hostiles_of_player(p, p.x, p.y, 420)
                if c:
                    e = self.rnd.choice(c)
                    self.ev('sky', e.x, e.y)
                    self.player_hit(p, e, self.skill_base(p) * 1.4 / p.stats['dmg'], 'rayo', 0, 0, stun=0.35, no_chain=True)
        # alijo de runas
        for lid, l in list(self.loot.items()):
            if l['k'] == 's' and l['owner'] == p.id and (l['x'] - p.x) ** 2 + (l['y'] - p.y) ** 2 < 40 ** 2:
                p.runes += l['amount']
                self.ev('txt', p.x, p.y - 30, f"+{l['amount']} runas recuperadas", 255, 220, 120)
                del self.loot[lid]

    def skill_base(self, p):
        return 22 * (1 + 0.09 * (p.lvl - 1)) * p.stats['dmg']

    def heal(self, p, amt, show=True, src=None):
        if p.dead or p.downed:
            return
        before = p.hp
        p.hp = min(p.mhp, p.hp + amt)
        if src is not None and getattr(src, 'char', '') == 'guardiana' and p.hp > before:
            self.add_tf(src, p.hp - before)
        if show and p.hp - before >= 1:
            self.ev('dmg', p.x, p.y - 20, int(p.hp - before), 'h')

    def do_action(self, p, a):
        if self.story and (self.pr_action(p, a) or self.mg_action(p, a) or self.ar_action(p, a) or self.ca_action(p, a) or
                           self.mol_action(p, a) or self.a2_action(p, a) or self.de_action(p, a) or self.j_action(p, a)):
            return
        if self.story and a in ('roll', 'f'):
            self.pr_note(p, a)
        if a == 'roll':
            if p.st > 0:
                rl = self.story_roll(p) if self.story else None
                p.st = max(0.0, p.st - (rl['st'] if rl else 16))
                p.st_delay = 0.5
                p.iframe = max(p.iframe, rl['ifr'] if rl else 0.32)
                if p.char == 'sombra':
                    p.next_crit = True
                if p.relics:
                    self.relic_on_roll(p)
        elif a == 'q':
            self.use_skill(p)
        elif a == 'mount':
            self.toggle_mount(p)
        elif a == 'art':
            if p.atk_cd <= 0.2:
                self.player_attack(p, 'a')
        elif a == 'r':
            self.use_ult(p)
        elif a == 'don' and self.story:
            self.dn_use(p, 0)
        elif a == 'don2' and self.story:
            self.dn_use(p, 1)                   # el segundo Don equipado [Y]
        elif a == 'cuse':
            self.d_cons_use(p)
        elif a == 'cnext':
            self.d_cons_cycle(p)
        elif a == 'f':
            if 'pacto' in p.relics:
                p.pev.append(['msg', 'El Pacto de sangre te impide beber'])
            elif p.flasks > 0 and p.flask_cd <= 0 and p.hp < p.mhp:
                p.flasks -= 1
                p.flask_cd = 1.0
                self.heal(p, p.mhp * p.stats['flask'])
                self.ev('heal', p.x, p.y)
                self.ext_on_flask(p)
        elif a in ('w1', 'w2', 'w3') and not self.story:
            i = int(a[1]) - 1
            if p.weapons[i]:
                p.slot = i
                p.atk_cd = max(p.atk_cd, 0.15)
        elif a == 'e':
            self.interact(p)
        elif isinstance(a, list) and len(a) == 2 and a[0] in ('equip', 'unequip') and self.story:
            self.story_equip(p, a[0], a[1])
        elif a == 'lvl':
            if not self.story:
                self.level_up(p)
        elif isinstance(a, list) and len(a) == 2 and a[0] == 'lvlup' and self.story:
            self.story_lvlup(p, a[1])
        elif isinstance(a, list) and len(a) == 2 and a[0] == 'travel' and self.story:
            self.story_travel(p, a[1])
        elif isinstance(a, list) and a and a[0] in ('buy', 'svc', 'sell'):
            self.shop_action(p, a)
        elif isinstance(a, list) and a and a[0] == 'smith':
            self.d_smith_action(p, a)
        elif isinstance(a, list) and a and a[0] == 'ping':
            self.d_ping(p, a)
        elif isinstance(a, list) and a and a[0] == 'npc':
            self.d_npc_action(p, a)
        elif isinstance(a, list) and a and a[0] == 'drop':
            i = a[1] if len(a) > 1 else p.slot
            if 0 <= i < 3 and p.weapons[i] and sum(1 for w in p.weapons if w) > 1:
                self.add_loot(p.x, p.y + 10, p.weapons[i])
                p.weapons[i] = None
                if p.slot == i:
                    p.slot = next(k for k in range(3) if p.weapons[k])

    def toggle_mount(self, p):
        if self.story and not p.mounted:
            # mundo lineal (2026-12-10, decisión del usuario): en la historia no hay caballo; Ceniza se queda con Aldren
            p.pev.append(['msg', 'No tienes caballo'])
            return
        if p.mounted:
            p.mounted = False
            self.ev('horse', p.x, p.y, 0)
            return
        if p.horse_cd > 0:
            p.pev.append(['msg', f'Tu caballo se recupera ({p.horse_cd:.0f}s)'])
            return
        if self.phase_name == 'final':
            p.pev.append(['msg', 'Tu caballo no se atreve a entrar aquí'])
            return
        p.mounted = True
        p.rs['horse'] += 1
        p.horse_hp = p.mhp * 0.6 * (1 + 0.5 * p.up('montura')) * (1.3 if p.up('o_establo') else 1.0)
        p.iframe = max(p.iframe, 0.3)
        self.ev('horse', p.x, p.y, 1)

    def add_tf(self, p, amt):
        if p.tf > 0 or p.tf_cd > 0 or not p.alive:
            return
        goal = CHAR_TF[p.char][2]
        p.tf_m = min(1.0, p.tf_m + amt / goal)
        if p.tf_m >= 1.0:
            self.start_tf(p)

    def start_tf(self, p):
        name, cond, goal, dur = CHAR_TF[p.char]
        p.rs['tf'] += 1
        p.tf = float(dur)
        p.tf_m = 0.0
        p.hp = min(p.mhp, p.hp + p.mhp * 0.3)
        self.ev('tf', p.id, p.char, p.x, p.y)
        self.ev('shake', p.x, p.y, 10)
        if p.char == 'guardiana':
            p.iframe = max(p.iframe, 2.0)
        if p.char == 'invocadora':
            for i in range(3):
                x, y = self.free_spot_near(p.x, p.y, 12, 60)
                m = self.spawn_enemy('espiritu', x, y, p.lvl + 2, team='p')
                m.owner, m.life, m.active = p.id, 20.0, True
                self.ev('spawn', x, y, 'alma')

    def break_area(self, x, y, r, dmg, a=None, arc=None):
        """Daña la decoración destructible dentro de un círculo (o sector)."""
        if self.hub:
            return
        gm = self.gm
        x0, x1 = int((x - r) // TILE), int((x + r) // TILE)
        y0, y1 = int((y - r) // TILE), int((y + r) // TILE)
        for ty in range(y0, y1 + 1):
            for tx in range(x0, x1 + 1):
                if not (0 <= tx < gm.w and 0 <= ty < gm.h):
                    continue
                i = ty * gm.w + tx
                d = gm.decor[i]
                if d not in DECOR_HP:
                    continue
                cx, cy = tx * TILE + 16, ty * TILE + 16
                if (cx - x) ** 2 + (cy - y) ** 2 > (r + 14) ** 2:
                    continue
                if arc is not None and arc < TAU - 0.01 and abs(adiff(math.atan2(cy - y, cx - x), a)) > arc / 2 + 0.35:
                    continue
                hp = self.decor_hp.get(i, DECOR_HP[d]) - dmg
                if hp > 0:
                    self.decor_hp[i] = hp
                    if d in SOLID_DECOR:
                        self.ev('chip', cx, cy, d)
                    continue
                self.decor_hp.pop(i, None)
                new = DECOR_BREAK.get(d, D_NONE)
                gm.decor[i] = new
                gm.solid[i] = 1 if (gm.tiles[i] in SOLID_TILES or new in SOLID_DECOR) else 0
                self.ev('brk', cx, cy, tx, ty, new, d)

    def near_grace(self, p, d=95):
        for g in self.gm.graces:
            if (g[0] - p.x) ** 2 + (g[1] - p.y) ** 2 < d * d:
                return g
        return None

    def set_char(self, p, ch):
        unl = p.meta.get('_chars') if isinstance(p.meta, dict) else None
        if isinstance(unl, list) and ch not in unl:
            p.pev.append(['msg', f"{CHARACTERS[ch]['name']} aún está bloqueado. Consulta la Biblioteca de las Gestas"])
            return
        if p.char == ch:
            p.pev.append(['msg', f"Ya eres {CHARACTERS[ch]['name']}"])
            return
        p.char = ch
        p.weapons = [starting_weapon(ch), None, None]
        p.slot = 0
        p.q_cd = 0
        p.ult = 100
        p.buffs.clear()
        p.status.clear()
        p.stats = self.calc_stats(p)
        p.hp = p.mhp = p.stats['mhp']
        p.st = p.mst = p.stats['mst']
        self.ev('spawn', p.x, p.y, 'sagrado')
        self.ev('txt', p.x, p.y - 34, CHARACTERS[ch]['name'], 255, 220, 150)
        p.pev.append(['char', ch])

    def hub_select(self, p, m):
        """Elección desde el menú del Arsenal del santuario."""
        if not self.hub:
            return
        if m.get('char') in CHARACTERS:
            self.set_char(p, m['char'])
            return
        try:
            r = int(clamp(int(m.get('rar', 2)), 0, 4))
        except (TypeError, ValueError):
            r = 2
        if isinstance(m.get('weapon'), str) and m['weapon'].startswith('u_') and m['weapon'] in WEAPON_CATS:
            w = make_unique(self.rnd, m['weapon'])
            slot = int(clamp(int(m.get('slot', 0)), 0, 2))
            p.weapons[slot] = w
            p.slot = slot
            p.combo_i = 0
            p.art_cd = 0
            p.pev.append(['got', w['n'], 4])
        elif m.get('weapon') in WEAPON_CATS:
            cat = m['weapon']
            w = make_weapon(self.rnd, r, cat)
            elem = m.get('elem', '')
            if elem not in ELEMENTS:
                elem = ''
            w['e'] = elem
            w['d'] = round(WEAPON_CATS[cat]['dmg'] * RARITY_MULT[r], 1)
            if r < 4:
                w['n'] = WEAPON_NAMES[cat][0] + (' ' + ELEM_SUFFIX[elem] if elem else '')
            slot = int(clamp(int(m.get('slot', 0)), 0, 2))
            p.weapons[slot] = w
            p.slot = slot
            p.combo_i = 0
            p.art_cd = 0
            p.pev.append(['got', w['n'], r])
        elif m.get('tal') in TALISMANS:
            slot = int(clamp(int(m.get('slot', 0)), 0, 1))
            t = make_talisman(self.rnd, r, m['tal'])
            p.tals[slot] = t
            p.pev.append(['got', t['n'], r])
        elif m.get('clear_tals'):
            p.tals = [None, None]
            p.pev.append(['msg', 'Talismanes retirados'])

    def interact(self, p):
        if self.story and (self.pr_interact(p) or self.j_interact(p) or self.mg_interact(p) or self.ar_interact(p) or
                           self.ca_interact(p) or self.mol_interact(p) or self.cg_interact(p) or
                           (hasattr(self, 'pe_open') and self.pe_interact(p)) or
                           (hasattr(self, 'ct_open') and self.ct_interact(p)) or
                           (hasattr(self, 'hu_open') and self.hu_interact(p)) or self.at_interact(p)):
            return
        if self.hub:
            for poi in self.gm.pois:
                d2 = (poi['x'] - p.x) ** 2 + (poi['y'] - p.y) ** 2
                if poi['k'] == 'arsenal' and d2 < 90 ** 2:
                    p.pev.append(['arsenal'])
                    return
                if poi['k'] == 'pedestal' and d2 < 70 ** 2:
                    self.set_char(p, poi['char'])
                    return
                if poi['k'] == 'custodio' and d2 < 95 ** 2:
                    p.pev.append(['metashop'])
                    return
                if poi['k'] in ('vestidor', 'caliz') and d2 < 90 ** 2:
                    p.pev.append([poi['k']])
                    return
                if poi['k'] == 'gestas' and d2 < 95 ** 2:
                    p.pev.append(['journal'])
                    return
                if poi['k'] == 'obras' and d2 < 95 ** 2:
                    p.pev.append(['obras'])
                    return
                if poi['k'] == 'altar' and d2 < 105 ** 2:
                    p.pev.append(['table', 1])
                    return
                if poi['k'] == 'table' and d2 < 115 ** 2:
                    if p.id == self.host_pid:
                        p.pev.append(['table'])
                    else:
                        p.pev.append(['msg', 'Solo el anfitrión puede iniciar la expedición'])
                    return
        best, bd = None, 75 ** 2
        for lid, l in self.loot.items():
            if l['k'] != 'i':
                continue
            d = (l['x'] - p.x) ** 2 + (l['y'] - p.y) ** 2
            if d < bd:
                best, bd = lid, d
        if best is not None:
            self.pickup(p, best)
            return
        for cid, (cx, cy, tier) in self.gm.chests_near(p.x, p.y):
            if cid not in self.opened and (cx - p.x) ** 2 + (cy - p.y) ** 2 < 70 ** 2:
                self.open_chest(cid, p)
                return
        for d in self.gm.dungeons:
            if (d['ex'] - p.x) ** 2 + (d['ey'] - p.y) ** 2 < 80 ** 2:
                if self.phase_name in ('noche', 'final'):
                    p.pev.append(['msg', 'La mazmorra está sellada durante la noche'])
                    return
                p.mounted = False
                self.ev('tp', int(p.x), int(p.y), int(d['ix']), int(d['iy']), 'sombra')
                self.tp(p, d['ix'], d['iy'])
                p.pev.append(['dungeon', d['name'], 1])
                return
            if (d['qx'] - p.x) ** 2 + (d['qy'] - p.y) ** 2 < 70 ** 2:
                self.ev('tp', int(p.x), int(p.y), int(d['ex']), int(d['ey']), 'sombra')
                self.tp(p, d['ex'], d['ey'] + 50)
                p.pev.append(['dungeon', d['name'], 0])
                return
        m = self.near_merchant(p, d=80)
        if m:
            self.send_shop(p, m)
            return
        if self.d_npc_interact(p):
            return
        if self.d_smith_interact(p):
            return
        if self.near_grace(p):
            p.flasks = p.mflasks
            p.hp = p.mhp
            p.status.clear()
            p.pev.append(['grace'])
            if self.story:
                self.story_rest(p, self.near_grace(p))
            self.ev('heal', p.x, p.y)
            return
        for i, (cx, cy) in enumerate(self.gm.churches):
            if (cx - p.x) ** 2 + (cy - p.y) ** 2 < 110 ** 2:
                if i in p.churches:
                    p.pev.append(['msg', 'Ya has recibido la bendición de esta iglesia'])
                else:
                    p.churches.add(i)
                    p.mflasks += 1
                    p.flasks = p.mflasks
                    self.ev('txt', p.x, p.y - 34, '+1 Frasco de lágrimas', 255, 210, 120)
                    self.ev('heal', p.x, p.y)
                return

    def pickup(self, p, lid):
        l = self.loot[lid]
        inf = l.get('inf')
        if not inf:
            del self.loot[lid]
        it = dict(l['item']) if inf else l['item']
        if self.story and (self.mg_pickup(p, l, it) or self.ar_pickup(p, l, it)):
            return
        if it['t'] == 'a':
            p.arm_bag.append(it)
            self.ev('pick', l['x'], l['y'], it['r'])
            p.pev.append(['got', it['n'], it['r'], it])
            return
        if it['t'] == 'c':
            if not self.d_pick_cons(p, l, it) and not inf:
                self.loot[lid] = l
            return
        drop_old = not self.hub
        if it['t'] == 'w' and it['c'].startswith('u_') and not self.hub and it['c'] not in p.rs['uniq']:
            p.rs['uniq'].append(it['c'])
        if it['t'] == 'w':
            if self.story:
                self.mg_store_weapon(p, it)
            elif None in p.weapons:
                i = p.weapons.index(None)
                p.weapons[i] = it
                p.slot = i
            else:
                old = p.weapons[p.slot]
                p.weapons[p.slot] = it
                if drop_old:
                    self.add_loot(p.x, p.y + 12, old)
            p.combo_i = 0
        else:
            if None in p.tals:
                p.tals[p.tals.index(None)] = it
            else:
                i = 0 if (p.tals[0]['r'] <= p.tals[1]['r']) else 1
                old = p.tals[i]
                p.tals[i] = it
                if drop_old:
                    self.add_loot(p.x, p.y + 12, old)
        self.ev('pick', l['x'], l['y'], it['r'])
        p.pev.append(['got', it['n'], it['r']] + ([it] if self.story else []))

    def open_chest(self, cid, p):
        self.opened.add(cid)
        p.rs['chests'] += 1
        x, y, tier = self.gm.chests[cid]
        self.ev('chest', x, y, cid)
        self.d_quest_progress('cofres')
        if tier < 5:
            self.d_chest_extra(x, y, tier)
        if tier >= 5:
            dg = next((d for d in self.gm.dungeons if d['chest'] == cid), None)
            u = make_unique(self.rnd, dg['uniq'] if dg else self.rnd.randrange(len(UNIQUE_ORDER)), 1 + 0.12 * (self.day - 1))
            self.add_loot(x, y + 40, u)
            self.add_loot(x + 50, y + 30, make_loot(self.rnd, 3, 1.5, 1 + 0.1 * (self.day - 1)))
            self.give_runes(p, 1500 * (1 + 0.5 * (self.day - 1)), x, y)
            self.note(f'¡{p.name} ha encontrado un arma única: {u["n"]}!', (255, 200, 80))
            return
        n = 1 + (1 if self.rnd.random() < 0.35 * tier else 0) + (1 if tier >= 3 and self.rnd.random() < 0.5 else 0)
        for i in range(n):
            a = -math.pi / 2 + (i - (n - 1) / 2) * 0.7
            it = make_loot(self.rnd, tier, 0.4 + 0.25 * (self.day - 1) + 0.35 * p.up('fortuna'), 1 + 0.1 * (self.day - 1))
            self.add_loot(x + math.cos(a) * 40, y + 30 + math.sin(a) * 10, it)
        self.give_runes(p, 40 * tier * (1 + 0.5 * (self.day - 1)), x, y)

    def give_runes(self, p, amt, x, y):
        targets = self.plist() if self.coop() else [p] if p else []
        for q in targets:
            v = int(amt * q.stats.get('runes', 1) * self.d_rune_mult())
            q.runes += v
            if q is p or not self.coop():
                pass
        if targets:
            self.ev('runes', x, y, int(amt))

    def level_up(self, p):
        if not self.near_grace(p, 120) or p.lvl >= MAX_LEVEL:
            return
        cost = lvl_cost(p.lvl)
        if p.runes < cost:
            return
        p.runes -= cost
        p.lvl += 1
        p.stats = self.calc_stats(p)
        p.mhp, p.mst = p.stats['mhp'], p.stats['mst']
        p.hp, p.st = p.mhp, p.mst
        self.ev('lvl', p.x, p.y, p.id)

    # ------------------------------------------------------------ ataques de jugador
    def player_attack(self, p, which):
        if self.story:
            self.pr_note(p, which)
        if self.story and self.mg_attack(p, which):
            return
        w = self.form_weapon(p) or p.weapons[p.slot] or starting_weapon(p.char)
        c = WEAPON_CATS[w['c']]
        if p.st <= 0:
            return
        if which == 'l':
            if self.time - p.combo_t > 0.9:
                p.combo_i = 0
            mv = c['combo'][p.combo_i % len(c['combo'])]
            p.combo_i += 1
            p.combo_t = self.time
            stc = mv.get('st', c['st'])
        elif which == 'h':
            mv = c['heavy']
            p.combo_i = 0
            stc = mv.get('st', c['st'] * 1.75)
        else:
            if p.art_cd > 0:
                return
            mv = c['art']
            stc = mv.get('st', 15)
            p.art_cd = p.art_max = mv['acd'] * (1 - p.stats['cdr']) * (0.35 if self.hub else 1)
        p.st = max(0.0, p.st - stc)
        p.st_delay = 0.55
        cd = mv.get('cd', c['cd']) / p.stats['aspd']
        if which == 'a':
            p.atk_cd = max(p.atk_cd, 0.3)
        else:
            p.atk_cd = cd
        if p.inv > 0:
            p.inv = 0
        self.do_move(p, w, c, mv, cd)
        if p.relics:
            self.relic_on_attack(p, which)

    def add_pproj(self, p, kind, a, spd, dmg, elem, life=1.4, r=8, pierce=0, boom=0, homing=0):
        pr = dict(id=self.nid(), x=p.x + math.cos(a) * 18, y=p.y + math.sin(a) * 18, vx=math.cos(a) * spd, vy=math.sin(a) * spd, r=r, dmg=dmg,
                  team='p', owner=p.id, kind=kind, life=life, pierce=pierce, hit=set(), elem=elem, boom=boom, homing=homing, ox=p.x, oy=p.y)
        self.projs.append(pr)
        return pr

    def hit_arc(self, p, cx, cy, rng, arc, a, base, elem, kb, crit=0.0, stun=0.0):
        self.break_area(cx, cy, rng, base, a, arc)
        for e in self.hostiles_of_player(p, cx, cy, rng):
            ang = math.atan2(e.y - cy, e.x - cx)
            if arc >= TAU - 0.01 or abs(adiff(ang, a)) <= arc / 2 + 0.25:
                self.player_hit(p, e, base, elem, ang, kb, stun=stun, crit_bonus=crit)

    def line_targets(self, p, x, y, a, L, w):
        ca, sa = math.cos(a), math.sin(a)
        out = []
        for e in self.hostiles_of_player(p, x + ca * L / 2, y + sa * L / 2, L / 2 + w):
            rx, ry = e.x - x, e.y - y
            along = rx * ca + ry * sa
            perp = abs(-rx * sa + ry * ca)
            if -12 < along < L + e.r and perp < w / 2 + e.r:
                out.append(e)
        return out

    def reachable_point_dir(self, p, a, dist):
        bx, by = p.x, p.y
        for i in range(1, 17):
            x, y = p.x + math.cos(a) * dist * i / 16, p.y + math.sin(a) * dist * i / 16
            if blocked(self.gm, x, y, 13):
                break
            bx, by = x, y
        return bx, by

    def riposte(self, p):
        p.parry = 0
        p.iframe = max(p.iframe, 0.6)
        self.ev('parry', p.x, p.y)
        w = p.weapons[p.slot] or starting_weapon(p.char)
        self.ev('sw', p.id, w['c'], round(p.aim, 2), 'spin', 140, round(TAU, 2), 1, 0.3)
        for e in self.hostiles_of_player(p, p.x, p.y, 140):
            self.player_hit(p, e, p.parry_base, p.parry_elem, math.atan2(e.y - p.y, e.x - p.x), 320, stun=1.0, force_crit=True)

    def do_move(self, p, w, c, mv, cd):
        t = mv['t']
        if t in MG_MOVES:
            return self.mg_move(p, w, c, mv, cd)
        if t in AR_MOVES:
            return self.ar_move(p, w, c, mv, cd)
        a = p.aim
        ca, sa = math.cos(a), math.sin(a)
        base = w['d'] * mv.get('m', 1.0)
        elem = w['e'] or c.get('elem', '')
        cat = w['c']
        kb = c.get('kb', 120)
        crit = c.get('crit', 0)
        dur = max(0.12, min(0.5, cd * 0.8))
        D = p.stats['dmg']

        def sw(anim, rng=0, arc=0.0, d=1, du=None):
            self.ev('sw', p.id, cat, round(a, 2), anim, int(rng), round(arc, 2), d, round(du if du is not None else dur, 2))

        if t == 'arc':
            rng, arc = mv['rng'], math.radians(mv['arc'])
            sw('arc', rng, arc, mv.get('dir', 1))
            cx, cy = p.x, p.y
            if mv.get('lunge'):
                p.pev.append(['dash', ca * mv['lunge'] / 0.14, sa * mv['lunge'] / 0.14, 0.14])
                cx, cy = p.x + ca * mv['lunge'] * 0.6, p.y + sa * mv['lunge'] * 0.6
            self.hit_arc(p, cx, cy, rng, arc, a, base, elem, kb, crit)
        elif t == 'thrust':
            sw('thrust', mv['rng'], 0.2)
            ox, oy = p.x, p.y
            if mv.get('lunge'):
                p.pev.append(['dash', ca * mv['lunge'] / 0.14, sa * mv['lunge'] / 0.14, 0.14])
                ox, oy = p.x + ca * mv['lunge'] * 0.5, p.y + sa * mv['lunge'] * 0.5
            for k_ in range(1, int(mv['rng'] // 26) + 1):
                self.break_area(ox + ca * k_ * 26, oy + sa * k_ * 26, 14, base)
            for e in self.line_targets(p, ox, oy, a, mv['rng'], mv['w']):
                self.player_hit(p, e, base, elem, a, kb, crit_bonus=crit)
        elif t == 'spin':
            sw('spin', mv['r'], TAU)
            self.hit_arc(p, p.x, p.y, mv['r'], TAU, a, base, elem, kb, crit)
        elif t == 'slam':
            cx, cy = p.x + ca * mv['off'], p.y + sa * mv['off']
            sw('slam', mv['off'], 0)
            self.ev('slam', cx, cy, mv['aoe'], elem)
            self.break_area(cx, cy, mv['aoe'], base * 1.5)
            for e in self.hostiles_of_player(p, cx, cy, mv['aoe']):
                self.player_hit(p, e, base, elem, math.atan2(e.y - cy, e.x - cx), kb, stun=0.25)
        elif t == 'multi':
            arcm = math.radians(mv['arc'])

            def g():
                for i in range(mv['hits']):
                    aa = p.aim
                    self.ev('sw', p.id, cat, round(aa, 2), 'arc', mv['rng'], round(arcm, 2), 1 if i % 2 == 0 else -1, 0.1)
                    self.hit_arc(p, p.x, p.y, mv['rng'], arcm, aa, base, elem, kb * 0.4, crit)
                    yield mv['iv']
            p.wgens.append([g(), 0.0])
        elif t == 'wave':
            sw('arc', 90, 2.4)
            n = mv.get('np', 1)
            for i in range(n):
                aa = a + (i - (n - 1) / 2) * (mv.get('spread', 0) / max(1, n - 1) if n > 1 else 0)
                self.add_pproj(p, 'onda', aa, mv['spd'], base, elem, life=mv['life'], r=mv['w'] / 2 + 6, pierce=99)
        elif t == 'dash':
            T = 0.2
            x, y = self.reachable_point_dir(p, a, mv['dist'])
            p.pev.append(['dash', (x - p.x) / T, (y - p.y) / T, T])
            p.iframe = max(p.iframe, T + 0.05)
            p.dash_hit, p.dash_set, p.dash_dmg = T + 0.04, set(), base
            p.dash_kind = 'crit' if mv.get('crit') else ''
            p.dash_elem = elem
            sw('thrust', 70, 0.2, 1, T)
        elif t == 'leap':
            x, y = self.reachable_point(p, mv['dist'])
            T = 0.42
            p.pev.append(['dash', (x - p.x) / T, (y - p.y) / T, T, 'leap'])
            p.iframe = max(p.iframe, T + 0.05)
            sw('slam', 60, 0, 1, T)

            def g():
                yield T
                self.ev('slam', p.x, p.y, mv['aoe'], elem)
                self.ev('shake', p.x, p.y, 9)
                self.break_area(p.x, p.y, mv['aoe'], base * 2)
                for e in self.hostiles_of_player(p, p.x, p.y, mv['aoe']):
                    self.player_hit(p, e, base, elem, math.atan2(e.y - p.y, e.x - p.x), kb * 1.3, stun=0.8)
            p.wgens.append([g(), 0.0])
        elif t == 'whirl':
            sw('whirl', mv['r'], TAU, 1, mv['dur'])
            p.atk_cd = max(p.atk_cd, mv['dur'])

            def g():
                tt = 0.0
                while tt < mv['dur']:
                    self.hit_arc(p, p.x, p.y, mv['r'], TAU, 0, base, elem, kb * 0.5, crit)
                    yield mv['tick']
                    tt += mv['tick']
            p.wgens.append([g(), 0.0])
        elif t == 'parry':
            sw('parry', 40, 0, 1, mv['win'])
            p.parry = mv['win']
            p.parry_base = base
            p.parry_elem = elem
        elif t == 'boomerang':
            n = mv.get('np', 1)
            for i in range(n):
                aa = a + (i - (n - 1) / 2) * (mv.get('spread', 0) / max(1, n - 1) if n > 1 else 0)
                pr = self.add_pproj(p, mv['proj'], aa, mv['spd'], base, elem, life=mv['dist'] / mv['spd'] * 2 + 1.5, r=14, pierce=99)
                pr['ret'] = mv['dist'] / mv['spd']
                pr['spd0'] = mv['spd']
            sw('throw', 40)
        elif t == 'proj':
            n = mv.get('np', 1)
            spread = mv.get('spread', 0)
            for i in range(n):
                if spread >= 6.2:
                    aa = a + i / n * TAU
                else:
                    aa = a + (i - (n - 1) / 2) * (spread / max(1, n - 1) if n > 1 else 0)
                for extra in ((0.0, -0.16, 0.16) if (p.tf > 0 and p.char == 'cazadora' and spread < 6.2) else (0.0,)):
                    self.add_pproj(p, mv['proj'], aa + extra, mv['spd'], base, elem, life=mv.get('life', 1.4),
                                   r=12 if mv['proj'] in ('bolafuego', 'virote_x') else 8, pierce=mv.get('pierce', 0),
                                   boom=mv.get('boom', 0), homing=mv.get('homing', 0))
            sw('cast' if c['kind'] == 'ranged' else 'throw', 40)
        elif t == 'cone':
            for i in range(mv['np']):
                aa = a + self.rnd.uniform(-mv['spread'], mv['spread'])
                self.add_pproj(p, 'llama', aa, mv['spd'] * self.rnd.uniform(0.8, 1.15), base, elem or 'fuego', life=mv['life'], r=11, pierce=1)
            sw('cast', 30, 0, 1, 0.12)
        elif t == 'chain':
            sw('cast', 40)
            tgt, bd = None, 1e18
            for e in self.hostiles_of_player(p, p.ax, p.ay, 170):
                d = (e.x - p.ax) ** 2 + (e.y - p.ay) ** 2
                if d < bd and (e.x - p.x) ** 2 + (e.y - p.y) ** 2 < 540 ** 2:
                    tgt, bd = e, d
            if tgt is None:
                for e in self.hostiles_of_player(p, p.x, p.y, 380):
                    d = (e.x - p.x) ** 2 + (e.y - p.y) ** 2
                    if d < bd:
                        tgt, bd = e, d
            if tgt:
                self.ev('bolt', int(p.x), int(p.y), int(tgt.x), int(tgt.y))
                self.player_hit(p, tgt, base, elem or 'rayo', a, 60, stun=0.2, no_chain=True)
                self.chain_lightning(p, tgt, base * 0.7 * D, mv['jumps'])
            else:
                tx, ty = self.aim_point(p, 300)
                self.ev('bolt', int(p.x), int(p.y), int(tx), int(ty))
        elif t == 'strikes':
            sw('cast', 40)
            tx, ty = self.aim_point(p, 520)
            for i in range(mv['np']):
                ox, oy = (0, 0) if i == 0 else (self.rnd.uniform(-75, 75), self.rnd.uniform(-75, 75))
                tt = 0.35 + i * 0.22
                self.hazards.append({'k': 'circle', 'x': tx + ox, 'y': ty + oy, 'r': mv['r'], 't': tt, 'tt': tt, 'dmg': base * D, 'team': 'p',
                                     'elem': elem or 'rayo', 'owner': p.id, 'sky': 1})
        elif t == 'rain':
            sw('cast', 40)
            x, y = self.aim_point(p, 520)
            self.hazards.append({'k': 'field', 'kind': 'flechas', 'x': x, 'y': y, 'r': mv['r'], 'dur': mv['dur'], 'dps': base * mv['dps'] * D,
                                 'team': 'p', 'elem': elem, 'owner': p.id, 'tick': 0})
        elif t == 'spikes':
            sw('slam', 40)
            for i in range(mv.get('cnt', 8)):
                d = 50 + i * mv['sp']
                tt = 0.25 + i * 0.06
                self.hazards.append({'k': 'circle', 'x': p.x + ca * d, 'y': p.y + sa * d, 'r': mv['r'], 't': tt, 'tt': tt, 'dmg': base * D,
                                     'team': 'p', 'elem': elem, 'owner': p.id, 'spike': 1, 'root': mv.get('root', 0),
                                     'grave': mv.get('grave', 0)})
        elif t == 'beam':
            sw('cast', 40, 0, 1, mv['dur'])
            p.atk_cd = max(p.atk_cd, mv['dur'])
            self.hazards.append({'k': 'beam', 'team': 'p', 'owner': p.id, 'x': p.x, 'y': p.y, 'a': a, 'len': mv['len'], 'w': mv['w'], 'warn': 0,
                                 'dur': mv['dur'], 'rot': 0, 'dmg': base, 'elem': elem, 'tick': 0, 'tk': mv['tick'], 'hit': {}})
        elif t == 'orbit':
            sw('cast', 40)
            self.hazards = [h for h in self.hazards if not (h['k'] == 'orbit' and h['owner'] == p.id)]
            self.hazards.append({'k': 'orbit', 'owner': p.id, 'x': p.x, 'y': p.y, 'n': mv['np'], 'r': mv['r'], 'dur': mv['dur'], 'ang': 0.0,
                                 'spd': 3.6, 'dmg': base, 'elem': elem, 'hit': {}, 'vis': mv['vis']})
        elif t == 'field':
            sw('cast', 40)
            x, y = self.aim_point(p, 480) if mv['at'] == 'aim' else (p.x, p.y)
            h = {'k': 'field', 'kind': mv['kind'], 'x': x, 'y': y, 'r': mv['r'], 'dur': mv['dur'], 'dps': base * mv.get('dps', 0) * D,
                 'team': 'p', 'elem': elem, 'owner': p.id, 'tick': 0, 'dmg': base * D}
            if mv.get('heal'):
                h['heal'] = mv['heal']
            if mv['at'] == 'follow':
                h['fp'] = 1
            self.hazards.append(h)
        elif t == 'mines':
            sw('throw', 40)
            tx, ty = self.aim_point(p, 360)
            for i in range(mv['np']):
                aa = i / mv['np'] * TAU
                self.hazards.append({'k': 'mine', 'owner': p.id, 'x': tx + math.cos(aa) * 50, 'y': ty + math.sin(aa) * 50, 'arm': 0.6, 'dur': 18.0,
                                     'dmg': base, 'r': 95, 'elem': elem})
        elif t == 'warcry':
            sw('cast', 40)
            self.ev('roar', p.x, p.y)
            self.ev('ult', p.id, p.char)
            for q in self.plist():
                if (q is p or self.coop()) and (q.x - p.x) ** 2 + (q.y - p.y) ** 2 < 420 ** 2:
                    q.buffs['grito'] = 8.0
                    self.ev('txt', q.x, q.y - 34, '¡+25% daño!', 255, 160, 90)
        elif t == 'pull':
            sw('spin', 120, TAU, 1, 0.8)
            self.hazards.append({'k': 'field', 'kind': 'vortice', 'x': p.x, 'y': p.y, 'r': mv['r'], 'dur': 0.8, 'dps': 0, 'team': 'p', 'elem': elem,
                                 'owner': p.id, 'tick': 0, 'fp': 1})

            def g():
                yield 0.8
                self.ev('sw', p.id, cat, round(p.aim, 2), 'spin', 135, round(TAU, 2), 1, 0.3)
                self.ev('slam', p.x, p.y, 135, elem)
                self.hit_arc(p, p.x, p.y, 140, TAU, 0, base, elem, kb, crit)
            p.wgens.append([g(), 0.0])
        elif t == 'yank':
            sw('arc', mv['len'], 0.3)
            ex, ey = self.reachable_point_dir(p, a, mv['len'])
            self.ev('whip', int(p.x), int(p.y), int(p.x + ca * mv['len']), int(p.y + sa * mv['len']))
            for e in self.line_targets(p, p.x, p.y, a, mv['len'], mv['w']):
                self.player_hit(p, e, base, elem, a, 0, stun=0.9)
                if isinstance(e, Ent) and not e.boss and e.d.get('ai') != 'dummy':
                    e.vx += (p.x - e.x) * 3.4
                    e.vy += (p.y - e.y) * 3.4
        elif t == 'quake':
            sw('slam', 40)

            def g():
                for i in range(mv.get('cnt', 3)):
                    self.ev('slam', p.x, p.y, 90, elem)
                    self.ev('shake', p.x, p.y, 7)
                    self.hazards.append({'k': 'ring', 'x': p.x, 'y': p.y, 'r': 20, 'spd': 520, 'w': 26, 'maxr': 300, 'dmg': base, 'team': 'p',
                                         'elem': elem, 'hit': set(), 'owner': p.id})
                    yield 0.35
            p.wgens.append([g(), 0.0])
        elif t == 'uppercut':
            sw('slam', 40)
            self.ev('slam', p.x, p.y, mv['r'], elem)
            self.ev('shake', p.x, p.y, 8)
            for e in self.hostiles_of_player(p, p.x, p.y, mv['r']):
                self.player_hit(p, e, base, elem, math.atan2(e.y - p.y, e.x - p.x), 380, stun=1.0)
            self.hazards.append({'k': 'ring', 'x': p.x, 'y': p.y, 'r': 20, 'spd': 450, 'w': 22, 'maxr': 220, 'dmg': base * 0.4, 'team': 'p',
                                 'elem': elem, 'hit': set(), 'owner': p.id})
        elif t == 'bash':
            T = 0.15
            x, y = self.reachable_point_dir(p, a, mv['dist'])
            p.pev.append(['dash', (x - p.x) / T, (y - p.y) / T, T])
            p.dash_hit, p.dash_set, p.dash_dmg, p.dash_kind, p.dash_elem = T + 0.05, set(), base, 'stun', elem
            sw('shield', 40, 0, 1, 0.25)
        elif t == 'crescent':
            sw('arc', 140, 2.8, 1, 0.3)
            n = mv.get('np', 1)
            for i in range(n):
                aa = a + (i - (n - 1) / 2) * (mv.get('spread', 0) / max(1, n - 1) if n > 1 else 0)
                pr = self.add_pproj(p, mv['proj'], aa, mv['spd'], base, elem, life=mv['life'], r=mv['w'] / 2, pierce=99)
                pr['big'] = mv['w']
            self.ev('shake', p.x, p.y, 6)
            if mv.get('fire'):
                def g():
                    for k_ in range(1, 7):
                        yield 0.11
                        fx_, fy_ = p.x + ca * mv['spd'] * 0.11 * k_ * 0.9, p.y + sa * mv['spd'] * 0.11 * k_ * 0.9
                        self.hazards.append({'k': 'field', 'kind': 'fuego', 'x': fx_, 'y': fy_, 'r': 60, 'dur': 3.5, 'dps': base * 0.5 * D,
                                             'team': 'p', 'elem': 'fuego', 'owner': p.id, 'tick': 0})
                p.wgens.append([g(), 0.0])
        elif t == 'blackfire':
            x, y = self.reachable_point(p, 200)
            T = 0.5
            p.pev.append(['dash', (x - p.x) / T, (y - p.y) / T, T, 'leap'])
            p.iframe = max(p.iframe, T + 0.4)
            sw('slam', 60, 0, 1, T)
            self.ev('ucast', p.id, 'blackfire', int(p.x), int(p.y))

            def g():
                yield T
                self.ev('blackfire', int(p.x), int(p.y), mv['r'])
                self.ev('shake', p.x, p.y, 16)
                self.break_area(p.x, p.y, mv['r'] * 0.6, base * 3)
                for e in self.hostiles_of_player(p, p.x, p.y, mv['r']):
                    self.player_hit(p, e, base, 'fuego', math.atan2(e.y - p.y, e.x - p.x), 420, stun=1.0)
                self.hazards.append({'k': 'ring', 'x': p.x, 'y': p.y, 'r': 30, 'spd': 700, 'w': 40, 'maxr': mv['r'] + 80, 'dmg': base * 0.8,
                                     'team': 'p', 'elem': 'fuego', 'hit': set(), 'owner': p.id})
                self.hazards.append({'k': 'field', 'kind': 'fuego_negro', 'x': p.x, 'y': p.y, 'r': mv['r'], 'dur': mv['dur'],
                                     'dps': base * mv['dps'] * D, 'team': 'p', 'elem': 'fuego', 'owner': p.id, 'tick': 0, 'pct': 0.012})
            p.wgens.append([g(), 0.0])
        elif t == 'storm':
            sw('cast', 40, 0, 1, 0.4)
            self.ev('ucast', p.id, 'storm', int(p.x), int(p.y))
            p.buffs['tormenta'] = max(p.buffs.get('tormenta', 0), mv['dur'])

            def g():
                n = mv['strikes']
                for i in range(n):
                    tg = self.hostiles_of_player(p, p.x, p.y, mv['r'])
                    if tg and self.rnd.random() < 0.75:
                        e = self.rnd.choice(tg)
                        x_, y_ = e.x, e.y
                    else:
                        aa = self.rnd.random() * TAU
                        d_ = self.rnd.uniform(60, mv['r'])
                        x_, y_ = p.x + math.cos(aa) * d_, p.y + math.sin(aa) * d_
                    self.hazards.append({'k': 'circle', 'x': x_, 'y': y_, 'r': 70, 't': 0.3, 'tt': 0.3, 'dmg': base * D, 'team': 'p',
                                         'elem': 'rayo', 'owner': p.id, 'sky': 1})
                    yield mv['dur'] / n
            p.wgens.append([g(), 0.0])
        elif t == 'omnislash':
            tg = sorted(self.hostiles_of_player(p, p.x, p.y, mv['r']), key=lambda e: (e.x - p.x) ** 2 + (e.y - p.y) ** 2)[:6]
            if not tg:
                p.art_cd = min(p.art_cd, 1.0)
                p.pev.append(['msg', 'No hay enemigos cerca'])
                return
            p.iframe = max(p.iframe, 0.2 * mv['hits'] + 0.4)
            p.atk_cd = max(p.atk_cd, 0.2 * mv['hits'])
            self.ev('ucast', p.id, 'omnislash', int(p.x), int(p.y))

            def g():
                ox_, oy_ = p.x, p.y
                for i in range(mv['hits']):
                    alive = [e for e in tg if (e.alive if isinstance(e, Ent) else e.alive)]
                    if not alive:
                        break
                    e = alive[i % len(alive)]
                    aa = self.rnd.random() * TAU
                    x_, y_ = e.x + math.cos(aa) * (e.r + 22), e.y + math.sin(aa) * (e.r + 22)
                    if blocked(self.gm, x_, y_, 12):
                        x_, y_ = e.x, e.y
                    self.ev('uslash', int(p.x), int(p.y), int(x_), int(y_))
                    self.tp(p, x_, y_)
                    ang = math.atan2(e.y - y_, e.x - x_)
                    self.ev('sw', p.id, cat, round(ang, 2), 'arc', 90, 2.4, 1 if i % 2 else -1, 0.12)
                    self.player_hit(p, e, base, elem, ang, 60, stun=0.3, force_crit=(i == mv['hits'] - 1))
                    yield 0.17
                self.ev('uslash', int(p.x), int(p.y), int(ox_), int(oy_))
                self.ev('boom', int(p.x), int(p.y), 140, 'hielo')
                for e in self.hostiles_of_player(p, p.x, p.y, 160):
                    self.player_hit(p, e, base * 1.5, elem, math.atan2(e.y - p.y, e.x - p.x), 300, stun=0.6)
            p.wgens.append([g(), 0.0])
        elif t == 'icefan':
            sw('slam', 40)
            self.ev('shake', p.x, p.y, 8)
            L = mv['lines']
            for li in range(L):
                aa = a + (li - (L - 1) / 2) * 0.32
                for i in range(mv['cnt']):
                    d_ = 46 + i * mv['sp']
                    tt = 0.18 + i * 0.05
                    self.hazards.append({'k': 'circle', 'x': p.x + math.cos(aa) * d_, 'y': p.y + math.sin(aa) * d_, 'r': mv['r'], 't': tt, 'tt': tt,
                                         'dmg': base * D, 'team': 'p', 'elem': 'hielo', 'owner': p.id, 'spike': 1})
        elif t == 'glacier':
            sw('slam', 50, 0, 1, 0.5)
            self.ev('ucast', p.id, 'glacier', int(p.x), int(p.y))
            self.ev('shake', p.x, p.y, 10)
            cx_, cy_ = p.x, p.y
            self.hazards.append({'k': 'field', 'kind': 'glaciar', 'x': cx_, 'y': cy_, 'r': mv['r'], 'dur': mv['delay'], 'dps': 0, 'team': 'p',
                                 'elem': 'hielo', 'owner': p.id, 'tick': 0})
            for e in self.hostiles_of_player(p, cx_, cy_, mv['r']):
                if isinstance(e, Ent):
                    e.status['frost'] = [mv['delay'] + 2.0, 0]
                    e.status['stun'] = [mv['delay'] if not e.boss else 0.6, 0]

            def g():
                yield mv['delay']
                self.ev('shatter', int(cx_), int(cy_), mv['r'])
                self.ev('shake', cx_, cy_, 16)
                self.break_area(cx_, cy_, mv['r'] * 0.7, base * 3)
                for e in self.hostiles_of_player(p, cx_, cy_, mv['r'] + 20):
                    self.player_hit(p, e, base, 'hielo', math.atan2(e.y - cy_, e.x - cx_), 380, stun=0.6)
            p.wgens.append([g(), 0.0])
        elif t == 'bloodmoon':
            sw('spin', 140, TAU, 1, mv['delay'])
            p.atk_cd = max(p.atk_cd, mv['delay'])
            p.iframe = max(p.iframe, 0.5)
            self.ev('ucast', p.id, 'bloodmoon', int(p.x), int(p.y))
            self.hazards.append({'k': 'field', 'kind': 'lunaroja', 'x': p.x, 'y': p.y, 'r': mv['r'], 'dur': mv['delay'], 'dps': 0, 'team': 'p',
                                 'elem': 'sangrado', 'owner': p.id, 'tick': 0, 'fp': 1, 'pull': 1})

            def g():
                yield mv['delay']
                self.ev('bloodmoon', int(p.x), int(p.y), 240)
                self.ev('shake', p.x, p.y, 14)
                n = 0
                for e in self.hostiles_of_player(p, p.x, p.y, 240):
                    self.player_hit(p, e, base, 'sangrado', math.atan2(e.y - p.y, e.x - p.x), 360, stun=0.5)
                    n += 1
                if n:
                    self.heal(p, p.mhp * mv['heal'] * min(n, 10), src=p)
            p.wgens.append([g(), 0.0])
        elif t == 'meteors':
            sw('cast', 40, 0, 1, 0.3)
            tx, ty = self.aim_point(p, 560)
            if mv['np'] > 1:
                self.ev('ucast', p.id, 'meteors', int(tx), int(ty))
            for i in range(mv['np']):
                if i == 0 or mv['spread'] <= 0:
                    x_, y_ = tx, ty
                else:
                    aa = self.rnd.random() * TAU
                    d_ = math.sqrt(self.rnd.random()) * mv['spread']
                    x_, y_ = tx + math.cos(aa) * d_, ty + math.sin(aa) * d_
                tt = mv['delay'] + i * mv.get('iv', 0)
                h = {'k': 'circle', 'x': x_, 'y': y_, 'r': mv['r'], 't': tt, 'tt': tt, 'dmg': base * D, 'team': 'p', 'elem': elem or 'fuego',
                     'owner': p.id}
                if mv.get('wax'):
                    h['wax'] = 1                # una gota de cera caliente (la Cera de la Santa): deja un charco que pega
                    h['after'] = {'k': 'field', 'kind': 'cera', 'x': x_, 'y': y_, 'r': mv['r'] * 0.9, 'dur': 5.0,
                                  'dps': base * 0.2 * D, 'team': 'p', 'elem': '', 'owner': p.id, 'tick': 0, 'frost': 0.3}
                else:
                    h['pillar' if mv.get('pillar') else 'meteor'] = 1      # columna de fuego (la Hoguera del Inquisidor) o meteoro
                if mv['np'] == 1 and not mv.get('wax'):
                    h['after'] = {'k': 'field', 'kind': 'fuego', 'x': x_, 'y': y_, 'r': mv['r'] * 0.8, 'dur': 3.0, 'dps': base * 0.4 * D,
                                  'team': 'p', 'elem': 'fuego', 'owner': p.id, 'tick': 0}
                self.hazards.append(h)
        elif t == 'blink':
            tx, ty = self.aim_point(p, mv['r'])
            cands = self.hostiles_of_player(p, tx, ty, 200) or self.hostiles_of_player(p, p.x, p.y, mv['r'])
            if not cands:
                x_, y_ = self.reachable_point(p, 260)
                self.ev('tp', int(p.x), int(p.y), int(x_), int(y_), 'sombra')
                self.tp(p, x_, y_)
                p.iframe = max(p.iframe, 0.3)
                return
            e = min(cands, key=lambda q: (q.x - tx) ** 2 + (q.y - ty) ** 2)
            back = (e.face if isinstance(e, Ent) else math.atan2(e.y - p.y, e.x - p.x)) + math.pi
            x_, y_ = e.x + math.cos(back) * (e.r + 20), e.y + math.sin(back) * (e.r + 20)
            if blocked(self.gm, x_, y_, 12):
                x_, y_ = e.x, e.y
            self.ev('tp', int(p.x), int(p.y), int(x_), int(y_), 'sombra')
            self.tp(p, x_, y_)
            p.iframe = max(p.iframe, 0.35)
            ang = math.atan2(e.y - y_, e.x - x_)
            self.ev('sw', p.id, cat, round(ang, 2), 'thrust', 70, 0.2, 1, 0.15)
            self.ev('boom', int(e.x), int(e.y), 60, 'sombra')
            self.player_hit(p, e, base, elem, ang, 100, stun=0.4, force_crit=True)
        elif t == 'blackhole':
            sw('cast', 40, 0, 1, 0.4)
            x_, y_ = self.aim_point(p, 460)
            self.ev('ucast', p.id, 'blackhole', int(x_), int(y_))
            self.hazards.append({'k': 'field', 'kind': 'agujero', 'x': x_, 'y': y_, 'r': mv['r'], 'dur': mv['dur'], 'dps': base * 0.8 * D,
                                 'team': 'p', 'elem': '', 'owner': p.id, 'tick': 0, 'pull': 1})

            def g():
                yield mv['dur']
                self.ev('implode', int(x_), int(y_), 200)
                self.ev('shake', x_, y_, 14)
                for e in self.hostiles_of_player(p, x_, y_, 210):
                    self.player_hit(p, e, base, elem, math.atan2(e.y - y_, e.x - x_), 500, stun=0.8)
            p.wgens.append([g(), 0.0])
        elif t == 'reflect':
            sw('shield', 40, 0, 1, mv['dur'])
            self.hazards.append({'k': 'field', 'kind': 'reflejo', 'x': p.x, 'y': p.y, 'r': 74, 'dur': mv['dur'], 'dps': 0, 'team': 'p', 'elem': '',
                                 'owner': p.id, 'tick': 0, 'fp': 1})
            p.iframe = max(p.iframe, 0.3)

        if mv.get('trail') and t in ('arc', 'slam'):
            d_ = mv.get('off', mv.get('rng', 80) * 0.6)
            self.hazards.append({'k': 'field', 'kind': 'fuego', 'x': p.x + ca * d_, 'y': p.y + sa * d_, 'r': 55, 'dur': 2.2,
                                 'dps': base * 0.35 * D, 'team': 'p', 'elem': mv['trail'], 'owner': p.id, 'tick': 0})

    def player_hit(self, p, tgt, base, elem, ang, kb, stun=0.0, crit_bonus=0.0, no_chain=False, force_crit=False):
        elem = self.d_oil(p, elem)
        s = p.stats
        d = base * s['dmg']
        if p.char == 'berserker':
            d *= 1 + 0.6 * (1 - p.hp / p.mhp)
        dist = math.hypot(tgt.x - p.x, tgt.y - p.y)
        if p.char == 'cazadora' and dist > 300:
            d *= 1.25
        crit = force_crit or p.next_crit or self.rnd.random() < s['crit'] + crit_bonus
        cm = 1.8
        if p.char == 'sombra' and isinstance(tgt, Ent):
            back = math.atan2(p.y - tgt.y, p.x - tgt.x)
            if abs(adiff(back, tgt.face)) > 1.9 or tgt.target != p.id:
                crit, cm = True, 2.2
        w_ = p.weapons[p.slot]
        uq = w_.get('u') if w_ else None
        if uq == 'ejecutor' and isinstance(tgt, Ent) and tgt.hp < tgt.mhp * 0.3:
            d *= 2
        if crit:
            d *= cm
            if cm >= 2.2 and p.char == 'sombra':
                self.add_tf(p, 1)
        p.next_crit = False
        d = self.ext_dmg(p, tgt, d, elem)
        kbx, kby = math.cos(ang) * kb, math.sin(ang) * kb
        if isinstance(tgt, Player):
            dealt = self.hurt_player(tgt, d * 0.45, elem, None, kbx * 0.5, kby * 0.5, attacker=p)
        else:
            dealt = self.hurt_ent(tgt, d, elem, p, kbx, kby, crit, stun)
            if p.char == 'piromante' and tgt.alive:
                tgt.status['burn'] = [3.0, max(tgt.status.get('burn', [0, 0])[1], d * 0.22)]
        if dealt:
            self.ext_on_hit(p, tgt, dealt, d, elem, no_chain, crit)
            p.dmg_done += dealt
            p.ult = min(100.0, p.ult + dealt * 0.045 * s['ult'] / (1 + 0.08 * (p.lvl - 1)))
            if s['ls'] > 0:
                self.heal(p, dealt * s['ls'], show=False)
            if p.char == 'tempestad':
                self.add_tf(p, 1)
            if p.char == 'berserker' and p.hp < p.mhp * 0.35:
                self.add_tf(p, dealt)
            if p.tf > 0 and p.char == 'tempestad' and not no_chain:
                self.chain_lightning(p, tgt, d * 0.35, 2)
            if uq and not no_chain:
                if uq == 'vampiro':
                    self.heal(p, dealt * 0.1, show=False)
                elif uq == 'trueno':
                    self.chain_lightning(p, tgt, d * 0.35, 2)
                elif uq == 'frenesi':
                    p.frenzy = min(0.6, p.frenzy + 0.06)
                elif uq == 'explosivo' and self.rnd.random() < 0.25:
                    self.ev('boom', int(tgt.x), int(tgt.y), 70, elem or 'fuego')
                    for e in self.hostiles_of_player(p, tgt.x, tgt.y, 70):
                        self.player_hit(p, e, base * 0.5, elem, math.atan2(e.y - tgt.y, e.x - tgt.x), 200, no_chain=True)
                elif uq == 'eco' and isinstance(tgt, Ent):
                    def echo(t_=tgt, b_=base):
                        yield 0.3
                        if t_.alive:
                            self.ev('spark', int(t_.x), int(t_.y))
                            self.player_hit(p, t_, b_ * 0.5, elem, 0, 40, no_chain=True)
                    p.wgens.append([echo(), 0.0])
            if p.char == 'tempestad' and not no_chain:
                p.hits += 1
                if p.hits >= 4:
                    p.hits = 0
                    self.chain_lightning(p, tgt, self.skill_base(p) * 1.1, 4)
            if elem == 'rayo' and not no_chain and self.rnd.random() < 0.5:
                self.chain_lightning(p, tgt, d * 0.5, 2)

    def chain_lightning(self, p, first, dmg, n):
        cur = first
        done = {id(first)}
        for _ in range(n):
            nxt = None
            bd = 230 ** 2
            for e in self.hostiles_of_player(p, cur.x, cur.y, 230):
                if id(e) in done:
                    continue
                d = (e.x - cur.x) ** 2 + (e.y - cur.y) ** 2
                if d < bd:
                    nxt, bd = e, d
            if not nxt:
                break
            done.add(id(nxt))
            self.ev('bolt', int(cur.x), int(cur.y), int(nxt.x), int(nxt.y))
            self.player_hit(p, nxt, dmg / p.stats['dmg'], 'rayo', 0, 0, stun=0.3, no_chain=True)
            cur = nxt

    def p_aoe(self, p, x, y, r, base, elem='', stun=0.0, kb=150, force_crit=False):
        self.break_area(x, y, r, base)
        for e in self.hostiles_of_player(p, x, y, r):
            self.player_hit(p, e, base / max(0.01, p.stats['dmg']) * p.stats['dmg'] / p.stats['dmg'], elem, math.atan2(e.y - y, e.x - x), kb,
                            stun=stun, force_crit=force_crit, no_chain=True)

    # ------------------------------------------------------------ habilidades
    def aim_point(self, p, maxd):
        dx, dy = p.ax - p.x, p.ay - p.y
        d = math.hypot(dx, dy)
        if d > maxd:
            dx, dy = dx / d * maxd, dy / d * maxd
        return p.x + dx, p.y + dy

    def reachable_point(self, p, maxd):
        tx, ty = self.aim_point(p, maxd)
        n = 20
        bx, by = p.x, p.y
        for i in range(1, n + 1):
            x = p.x + (tx - p.x) * i / n
            y = p.y + (ty - p.y) * i / n
            if not blocked(self.gm, x, y, 13):
                bx, by = x, y
        return bx, by

    def use_skill(self, p):
        if p.q_cd > 0 or not p.alive:
            return
        ch = CHARACTERS[p.char]
        p.q_cd = p.q_max = ch['skill'][2] * (1 - p.stats['cdr'])
        a = p.aim
        ca, sa = math.cos(a), math.sin(a)
        SB = self.skill_base(p) / p.stats['dmg']
        c = p.char
        self.ev('skill', p.id, c)
        if c in NEW_CHARS:
            return self.ext_skill(p, SB)
        if c == 'vanguardia':
            p.pev.append(['dash', ca * 820, sa * 820, 0.32])
            p.iframe = max(p.iframe, 0.34)
            p.dash_hit, p.dash_set, p.dash_dmg, p.dash_kind, p.dash_elem = 0.36, set(), SB * 1.3, 'stun', ''
        elif c == 'cazadora':
            self.projs.append(dict(id=self.nid(), x=p.x, y=p.y, vx=ca * 1150, vy=sa * 1150, r=8, dmg=SB * 1.6, team='p', owner=p.id,
                                   kind='marca', life=1.0, pierce=99, hit=set(), elem='', boom=0, homing=0, mark=True, ox=p.x, oy=p.y))
        elif c == 'piromante':
            self.projs.append(dict(id=self.nid(), x=p.x, y=p.y, vx=ca * 560, vy=sa * 560, r=14, dmg=SB * 2.4, team='p', owner=p.id,
                                   kind='bolafuego', life=1.5, pierce=0, hit=set(), elem='fuego', boom=115, homing=0, ox=p.x, oy=p.y))
        elif c == 'sombra':
            x, y = self.reachable_point(p, 330)
            self.ev('tp', int(p.x), int(p.y), int(x), int(y), 'sombra')
            self.tp(p, x, y)
            p.inv = 3.0
            p.next_crit = True
            for e in self.ents.values():
                if e.target == p.id:
                    e.target = None
        elif c == 'berserker':
            x, y = self.reachable_point(p, 360)
            T = 0.42
            p.pev.append(['dash', (x - p.x) / T, (y - p.y) / T, T, 'leap'])
            p.iframe = max(p.iframe, T + 0.05)

            def seq():
                yield T
                self.ev('slam', p.x, p.y, 130, 'fuego')
                self.ev('shake', p.x, p.y, 10)
                self.p_aoe(p, p.x, p.y, 130, SB * 2.3 * p.stats['dmg'], '', stun=1.2, kb=380)
            p.seq, p.seq_wait = seq(), 0
        elif c == 'invocadora':
            for i in range(4):
                aa = a + (i - 1.5) * 0.45
                self.projs.append(dict(id=self.nid(), x=p.x, y=p.y, vx=math.cos(aa) * 380, vy=math.sin(aa) * 380, r=9, dmg=SB * 1.1, team='p',
                                       owner=p.id, kind='alma', life=4.0, pierce=0, hit=set(), elem='', boom=0, homing=2.5, ox=p.x, oy=p.y))
        elif c == 'tempestad':
            p.pev.append(['dash', ca * 1150, sa * 1150, 0.22])
            p.iframe = max(p.iframe, 0.25)
            p.dash_hit, p.dash_set, p.dash_dmg, p.dash_kind, p.dash_elem = 0.26, set(), SB * 1.3, 'shock', ''
            ox, oy = p.x, p.y

            def seq():
                yield 0.24
                self.ev('bolt', int(ox), int(oy), int(p.x), int(p.y))
                c2 = self.hostiles_of_player(p, p.x, p.y, 200)
                if c2:
                    self.chain_lightning(p, p, SB * 1.2 * p.stats['dmg'], 5)
            p.seq, p.seq_wait = seq(), 0
        elif c == 'guardiana':
            x, y = self.aim_point(p, 420)
            self.hazards.append({'k': 'field', 'kind': 'sagrado', 'x': x, 'y': y, 'r': 135, 'dur': 5.0, 'dps': SB * 0.9 * p.stats['dmg'],
                                 'team': 'p', 'elem': 'sagrado', 'owner': p.id, 'tick': 0, 'heal': 0.05})

    def use_ult(self, p):
        if p.ult < 100 or not p.alive:
            return
        p.ult = 0
        c = p.char
        SB = self.skill_base(p)
        self.ev('ult', p.id, c)
        self.ev('shake', p.x, p.y, 8)
        self.relic_on_ult(p)
        if c in NEW_CHARS:
            return self.ext_ult(p, SB)
        if c == 'vanguardia':
            self.hazards.append({'k': 'field', 'kind': 'cupula', 'x': p.x, 'y': p.y, 'r': 175, 'dur': 8.0, 'dps': 0, 'team': 'p', 'elem': 'sagrado',
                                 'owner': p.id, 'tick': 0})
        elif c == 'cazadora':
            x, y = self.aim_point(p, 560)
            self.hazards.append({'k': 'field', 'kind': 'flechas', 'x': x, 'y': y, 'r': 185, 'dur': 4.0, 'dps': SB * 2.2, 'team': 'p', 'elem': '',
                                 'owner': p.id, 'tick': 0})
        elif c == 'piromante':
            x, y = self.aim_point(p, 560)
            self.hazards.append({'k': 'circle', 'x': x, 'y': y, 'r': 215, 't': 1.1, 'tt': 1.1, 'dmg': SB * 8, 'team': 'p', 'elem': 'fuego',
                                 'owner': p.id, 'meteor': 1,
                                 'after': {'k': 'field', 'kind': 'fuego', 'x': x, 'y': y, 'r': 165, 'dur': 5.0, 'dps': SB * 1.0, 'team': 'p',
                                           'elem': 'fuego', 'owner': p.id, 'tick': 0}})
        elif c == 'sombra':
            p.iframe = 2.6

            def seq():
                tg = sorted(self.hostiles_of_player(p, p.x, p.y, 480), key=lambda e: (e.x - p.x) ** 2 + (e.y - p.y) ** 2)[:8]
                for e in tg:
                    if (isinstance(e, Ent) and not e.alive):
                        continue
                    back = math.atan2(p.y - e.y, p.x - e.x) + math.pi
                    x, y = e.x + math.cos(back) * (e.r + 18), e.y + math.sin(back) * (e.r + 18)
                    if blocked(self.gm, x, y, 12):
                        x, y = e.x, e.y
                    self.ev('tp', int(p.x), int(p.y), int(x), int(y), 'sombra')
                    self.tp(p, x, y)
                    self.player_hit(p, e, SB * 2.6 / p.stats['dmg'], '', back, 120, force_crit=True)
                    self.ev('sw', p.id, 'daga', round(math.atan2(e.y - y, e.x - x), 2), 'arc', 70, 1.6, 1, 0.15)
                    yield 0.2
            p.seq, p.seq_wait = seq(), 0
        elif c == 'berserker':
            p.buffs['furia'] = 10.0
            self.ev('roar', p.x, p.y)
        elif c == 'invocadora':
            for i in range(2):
                x, y = self.free_spot_near(p.x, p.y, 18, 60)
                m = self.spawn_enemy('caballero_espectral', x, y, p.lvl, team='p')
                m.owner, m.life = p.id, 18.0
                m.dmg *= p.stats['dmg']
                m.active = True
                self.ev('spawn', x, y, 'alma')
            for q in self.plist():
                if (q is p or self.coop()) and (q.x - p.x) ** 2 + (q.y - p.y) ** 2 < 500 ** 2:
                    self.heal(q, q.mhp * 0.3)
        elif c == 'tempestad':
            p.buffs['tormenta'] = 7.0
        elif c == 'guardiana':
            for ring, n, delay in ((150, 8, 0.6), (300, 14, 1.0)):
                for i in range(n):
                    aa = i / n * TAU
                    self.hazards.append({'k': 'circle', 'x': p.x + math.cos(aa) * ring, 'y': p.y + math.sin(aa) * ring, 'r': 70, 't': delay, 'tt': delay,
                                         'dmg': SB * 3.2, 'team': 'p', 'elem': 'sagrado', 'owner': p.id, 'pillar': 1})
            for q in self.plist():
                if q is not p and self.coop() and (q.x - p.x) ** 2 + (q.y - p.y) ** 2 < 520 ** 2:
                    if q.downed or q.dead:
                        self.revive_player(q, 0.5, at_grace=False)
                    self.heal(q, q.mhp * 0.5)
            self.heal(p, p.mhp * 0.5)

    # ------------------------------------------------------------ daño a jugadores
    def raw_hurt(self, p, dmg, attacker):
        if p.dead or p.downed:
            return
        p.hp -= dmg
        if p.hp <= 0:
            self.player_down(p, attacker)

    def hurt_player(self, p, dmg, elem, src, kbx=0.0, kby=0.0, attacker=None):
        if p.parry > 0 and p.alive:
            self.riposte(p)
            return 0
        if not p.alive or p.iframe > 0:
            return 0
        s = p.stats
        mult = (1 - s['dr']) * self.d_enemy_dmg_mult(src) * self.d_wx_elem_mult(p.x, p.y, elem)
        for h in self.hazards:
            if h['k'] == 'field' and h['kind'] == 'cupula' and (h['x'] - p.x) ** 2 + (h['y'] - p.y) ** 2 < h['r'] ** 2:
                owner = self.players.get(h['owner'])
                if owner is p or self.coop():
                    mult *= 0.3
                    break
        if self.coop() and p.char != 'vanguardia':
            for q in self.plist():
                if q.char == 'vanguardia' and q.alive and (q.x - p.x) ** 2 + (q.y - p.y) ** 2 < 280 ** 2:
                    mult *= 0.9
                    break
        dmg *= mult
        dmg, kbx, kby = self.ext_hurt(p, dmg, src, elem, kbx, kby)
        if dmg <= 0:
            return 0
        if p.mounted:
            hd = dmg * 0.6
            dmg -= hd
            p.horse_hp -= hd
            if p.horse_hp <= 0:
                p.mounted = False
                p.horse_cd = 20.0 * (1 - 0.3 * p.up('montura'))
                self.ev('horse', p.x, p.y, 2)
                p.pev.append(['msg', f'Tu caballo ha caído. Vuelve en {p.horse_cd:.0f} s'])
        if p.char == 'vanguardia':
            self.add_tf(p, dmg)
        if src is not None and hasattr(src, 'kind'):
            p.last_hit = (src.kind, bool(getattr(src, 'sb', False)))
        elif elem:
            p.last_hit = ('elem:' + elem, False)
        p.hp -= dmg
        p.ult = min(100.0, p.ult + dmg * 0.12)
        self.ev('dmg', p.x, p.y - 20, int(dmg + 0.5), 'p')
        self.d_on_hurt_player(p, dmg, src)
        if elem == 'fuego':
            p.status['burn'] = [3.0, dmg * 0.1]
        elif elem == 'veneno':
            p.status['poison'] = [5.0, dmg * 0.07]
        elif elem in ('hielo',):
            p.status['slow'] = [2.0, 0.6]
        elif elem == 'sangrado':
            b = p.status.get('bleedb', [6.0, 0])
            b[1] += 30
            b[0] = 6.0
            p.status['bleedb'] = b
            if b[1] >= 100:
                del p.status['bleedb']
                p.hp -= p.mhp * 0.15
                self.ev('dmg', p.x, p.y - 36, int(p.mhp * 0.15), 'sangrado')
                self.ev('bleed', p.x, p.y)
        if (kbx or kby) and not (p.tf > 0 and p.char == 'vanguardia'):
            p.pev.append(['kb', round(kbx), round(kby)])
        if p.hp <= 0:
            self.player_down(p, attacker)
        return dmg

    def player_down(self, p, attacker):
        if p.dead or p.downed:
            return
        if p.up('segundo') and not p.second_used and not self.hub and self.mode == 'coop':
            p.second_used = True
            p.hp = p.mhp * 0.4
            p.iframe = max(p.iframe, 2.5)
            self.ev('heal', p.x, p.y)
            self.ev('txt', p.x, p.y - 34, '¡Segundo aliento!', 255, 230, 140)
            self.ev('boom', int(p.x), int(p.y), 160, 'sagrado')
            for e in self.hostiles_of_player(p, p.x, p.y, 170):
                if isinstance(e, Ent) and not e.boss:
                    e.status['stun'] = [1.5, 0]
            return
        if self.relic_revive(p):
            return
        p.ext['souls'] = 0
        p.form = None
        p.form_t = 0
        p.hp = 0
        p.deaths += 1
        p.rs['deaths'] += 1
        if self.mode == 'pvp':
            if isinstance(attacker, Player) and attacker is not p:
                attacker.kills += 1
                attacker.score += 3
                steal = int(p.runes * 0.3)
                attacker.runes += steal
                p.runes -= steal
                self.note(f'{attacker.name} ha derrotado a {p.name}', (255, 140, 140))
            p.score = max(0, p.score - 1)
            self.kill_player(p)
            return
        others = [q for q in self.plist() if q is not p and q.alive]
        if others:
            p.downed = True
            p.down_t = 30.0
            p.revive = 0.0
            p.status.clear()
            self.ev('txt', p.x, p.y - 30, '¡Caído!', 255, 90, 90)
            self.note(f'{p.name} ha caído. ¡Reanímalo con E!', (255, 150, 150))
        else:
            self.kill_player(p)

    def kill_player(self, p):
        if self.story:
            self.j_on_player_dead(p)
        p.downed = False
        p.dead = True
        p.hp = 0
        p.seq = None
        self.ev('pdie', p.x, p.y, p.id)
        night = self.phase_name in ('noche', 'final')
        if self.mode == 'pvp':
            p.resp_t = 6.0
        elif night:
            p.resp_t = 999
        else:
            p.resp_t = 7.0
            lost = p.runes if self.story else p.runes // 2
            if self.story:
                self.story_death_screen(p, lost)
            if lost > 0:
                for lid in [k for k, l in self.loot.items() if l['k'] == 's' and l['owner'] == p.id]:
                    del self.loot[lid]
                self.add_loot(p.x, p.y, None, kind='s', owner=p.id, amount=lost)
                p.runes -= lost

    def revive_player(self, p, frac, at_grace):
        p.dead = False
        p.downed = False
        p.revive = 0
        p.status.clear()
        p.hp = max(1.0, p.mhp * frac)
        p.st = p.mst
        p.iframe = 2.0
        if at_grace and self.story:
            self.story_reset(p, False)          # como en los Souls: al morir vuelven los muertos (server_puestos)
            g = self.story_respawn_point(p)
            x, y = self.free_spot_near(g[0], g[1], 16, 60)
            self.tp(p, x, y)
            p.flasks = p.mflasks
            self.mg_refill(p)
        elif at_grace:
            s = self.storm
            best, bd = None, 1e18
            for g in self.gm.graces:
                d = (g[0] - s[0]) ** 2 + (g[1] - s[1]) ** 2
                inside = d < (s[2] * 0.9) ** 2
                score = d if inside else d + 1e12
                if self.mode == 'pvp':
                    score += self.rnd.random() * 4e6
                if score < bd:
                    best, bd = g, score
            if best is None or (best[0] - s[0]) ** 2 + (best[1] - s[1]) ** 2 > s[2] ** 2:
                best = self.land_point(s[0], s[1], s[2] * 0.5)
            x, y = self.free_spot_near(best[0], best[1], 16, 60)
            self.tp(p, x, y)
            p.flasks = p.mflasks

    def check_wipe(self):
        if self.over or self.mode != 'coop' or self.hub or self.story:
            return
        pl = self.plist()
        if not pl or any(p.dropping for p in pl):
            return
        if all(not p.alive for p in pl):
            if self.phase_name in ('noche', 'final'):
                self.end_game('derrota')
            else:
                for p in pl:
                    if p.downed:
                        self.kill_player(p)

    def end_game(self, res):
        pl = self.plist()
        for p in self.players.values():
            p.rs['day'] = self.day
            p.rs['char'] = p.char
            if res == 'victoria':
                p.rs['win'] = 1
        if res == 'pvp' and pl:
            max(pl, key=lambda q: q.score).rs['pvpwin'] = 1
        stats = [[p.name, p.char, p.lvl, p.kills, int(p.dmg_done), p.deaths, p.score] for p in self.plist()]
        self.over = {'res': res, 'stats': stats, 'day': self.day, 'time': int(self.time)}

    # ------------------------------------------------------------ daño a entidades
    def hurt_ent(self, e, dmg, elem, p, kbx=0.0, kby=0.0, crit=False, stun=0.0):
        if not e.alive or e.hidden or e.invuln:
            return 0
        if e.team == 'p':
            return 0
        if 'mark' in e.status:
            dmg *= 1.3
        if elem == 'sagrado' and e.d.get('undead'):
            dmg *= 1.5
        if e.boss and not e.awake:
            e.awake = True
            self.boss_intro(e, 0)
        if p is not None and (e.d.get('shield') or e.guard > 0) and not e.boss:
            aa = math.atan2(p.y - e.y, p.x - e.x)
            if abs(adiff(aa, e.face)) < 1.15:
                bx, by = e.x + math.cos(aa) * e.r, e.y + math.sin(aa) * e.r
                if e.guard > 0:
                    e.countered = True
                    self.ev('block', int(bx), int(by), 1)
                    return 0
                dmg *= 0.3
                self.ev('block', int(bx), int(by), 0)
        dmg = self.d_pre_hurt(e, dmg, p, elem)
        e.hp -= dmg
        e.flash = 0.12
        if p:
            e.last_hitter = p.id
            if e.team == 'e' and (e.target is None or self.rnd.random() < 0.15):
                e.target = p.id
        self.ev('dmg', e.x, e.y - e.r - 6, int(dmg + 0.5), 'c' if crit else (elem or 'n'))
        if elem == 'fuego':
            e.status['burn'] = [3.0, max(e.status.get('burn', [0, 0])[1], dmg * 0.25)]
        elif elem == 'veneno':
            e.status['poison'] = [6.0, max(e.status.get('poison', [0, 0])[1], dmg * 0.16)]
        elif elem == 'hielo':
            e.status['frost'] = [2.2, 0.55]
        elif elem == 'sangrado':
            e.bleed += 34
            if e.bleed >= 100:
                e.bleed = 0
                extra = e.mhp * (0.035 if e.boss else 0.13) + dmg
                e.hp -= extra
                self.ev('dmg', e.x, e.y - e.r - 24, int(extra), 'sangrado')
                self.ev('bleed', e.x, e.y)
        if stun > 0 and not e.boss:
            e.status['stun'] = [stun, 0]
            if e.state == 'windup':
                e.state = 'recover'
                e.st_t = 0.2
        if e.d.get('ai') == 'dummy':
            e.last_hit = self.time
            if e.hp <= 0:
                e.hp = e.mhp
                self.ev('die', e.x, e.y, e.kind, 0)
            return dmg
        if not e.boss and (kbx or kby):
            mass = max(1.0, e.r / 14) ** 2 * (2.5 if e.elite else 1)
            e.vx += kbx / mass
            e.vy += kby / mass
        self.d_post_hurt(e, dmg, p, crit, stun)
        if e.hp <= 0:
            self.kill_ent(e, p)
        return dmg

    def kill_ent(self, e, p):
        if not e.alive:
            return
        if e.d.get('ai') == 'dummy':
            e.hp = e.mhp
            return
        e.alive = False
        e.hp = 0
        self.ev('die', e.x, e.y, e.kind, 1 if e.boss else 0, e.id)
        if self.story:
            self.story_enemy_died(e)
        if e.team == 'p':
            return
        if p is None and e.last_hitter in self.players:
            p = self.players[e.last_hitter]
        d = e.d
        self.ext_on_kill(p, e)
        self.d_on_kill(e, p)
        if e.boss:
            self.boss_death(e, p)
            return
        runes = d.get('runes', 10) * (1 + 0.3 * (e.lvl - 1)) * (2.5 if e.elite else 1)
        self.give_runes(p, runes, e.x, e.y)
        if p:
            p.kills += 1
            p.rs['kills'] += 1
            if self.mode == 'pvp':
                p.score += 0
            if p.char == 'berserker':
                self.heal(p, p.mhp * 0.05, show=False)
            if p.char == 'invocadora' and self.rnd.random() < 0.25:
                n_own = sum(1 for m in self.ents.values() if m.team == 'p' and m.owner == p.id and m.kind == 'espiritu')
                if n_own < 5:
                    m = self.spawn_enemy('espiritu', e.x, e.y, p.lvl + 1, team='p')
                    m.owner, m.life = p.id, 22.0
                    m.active = True
                    self.ev('spawn', e.x, e.y, 'alma')
            if p.char == 'cazadora' and math.hypot(e.x - p.x, e.y - p.y) > 300:
                self.add_tf(p, 1)
            if p.char == 'piromante' and 'burn' in e.status:
                self.add_tf(p, 1)
            if p.char == 'piromante' and 'burn' in e.status:
                self.ev('boom', e.x, e.y, 90, 'fuego')
                self.p_aoe(p, e.x, e.y, 90, self.skill_base(p) * 1.2, 'fuego', kb=200)
        tier = max(1, min(3, (e.lvl + 1) // 2))
        chance = 0.45 if e.elite else 0.055
        if self.story:
            if d.get('ai') != 'flee':       # los animales que huyen solo dejan su carne (server_fauna.py)
                self.ar_enemy_drop(e, p)    # su arma (a veces), esquirlas y otras cosas; nunca armas al azar
        elif self.rnd.random() < chance:
            it = make_loot(self.rnd, tier, 0.6 if e.elite else 0, 1 + 0.1 * (self.day - 1))
            self.add_loot(e.x, e.y, it)
        if d['ai'] == 'splitter':
            for i in range(d.get('nsplit', 2)):
                x, y = self.free_spot_near(e.x, e.y, 9, 30)
                m = self.spawn_enemy(d['split'], x, y, e.lvl)
                m.active = True
                m.target = e.target
                m.state = 'chase'
        if e.parent and e.parent in self.ents:
            self.ents[e.parent].scd = max(self.ents[e.parent].scd, 2.0)

    def boss_death(self, e, p):
        if getattr(e, 'sb', False):
            return self.j_death(e, p)
        d = e.d
        cred = self.plist() if self.coop() else ([p] if p else [])
        for q in cred:
            if e.final:
                q.rs['final'] = e.kind
            elif e.night:
                q.rs['nights'] += 1
            elif e.dungeon is not None:
                q.rs['dbosses'] += 1
                q.rs['bosses'] += 1
            else:
                q.rs['bosses'] += 1
        self.ev('shake', e.x, e.y, 20)
        self.ev('bossdie', e.x, e.y, e.kind)
        if getattr(e, 'dboss', False):
            self.dboss_reward(e, p)
        if p and self.mode == 'pvp':
            p.score += 10 if e.final else 5
        if e.final:
            self.hazards = [h for h in self.hazards if not h.get('fault') and h.get('team') != 'e']
            self.projs = [q for q in self.projs if q['team'] != 'e']
            self.arena_target = None
            self.banner('VICTORIA', 'La Noche Eterna ha terminado')
            if self.mode == 'pvp':
                self.end_game('pvp')
            else:
                self.end_game('victoria')
            return
        runes = d['runes'] * (1 + 0.2 * (self.day - 1))
        self.give_runes(p, runes, e.x, e.y)
        n = 2 + (1 if e.night else 0) + (1 if self.nplayers() > 2 else 0)
        for i in range(n):
            a = i / n * TAU
            r = 3 if (i == 0 or self.rnd.random() < 0.5) else 2
            if e.night and i == 0:
                r = 4
            it = make_weapon(self.rnd, r, power=1 + 0.12 * (self.day - 1)) if self.rnd.random() < 0.7 else make_talisman(self.rnd, r)
            self.add_loot(e.x + math.cos(a) * 60, e.y + math.sin(a) * 60, it)
        if e.night:
            self.banner('PESADILLA VENCIDA', d['n'])
            self.night_cleared()
        else:
            self.note(f"Jefe derrotado: {d['n']}", (255, 210, 110))
            for q in self.plist():
                q.mflasks = min(q.mflasks + 0, 8)

    def tick_status(self, e, dt):
        for k in list(e.status):
            st = e.status[k]
            st[0] -= dt
            if k in ('burn', 'poison') and e.team == 'e':
                e.hp -= st[1] * dt
                e.dot_acc = getattr(e, 'dot_acc', 0) + st[1] * dt
                if e.dot_acc >= 6:
                    self.ev('dmg', e.x + self.rnd.uniform(-8, 8), e.y - e.r, int(e.dot_acc), 'fuego' if k == 'burn' else 'veneno')
                    e.dot_acc = 0
                if e.hp <= 0:
                    self.kill_ent(e, None)
                    return
            if st[0] <= 0:
                del e.status[k]
        if e.team == 'p' and e.life is not None:
            e.life -= dt
            if e.life <= 0:
                e.alive = False
                self.ev('die', e.x, e.y, e.kind, 0)

    # ------------------------------------------------------------ IA
    def move_ent(self, e, dx, dy):
        nx, ny, hit = move_circle(self.gm, e.x, e.y, dx, dy, min(e.r, 15) if not e.boss else min(e.r * 0.6, 26))
        e.x, e.y = nx, ny
        return hit

    def same_zone(self, a, b):
        if not self.gm.dungeons:
            return True
        return self.gm.in_dungeon(a.x, a.y) is self.gm.in_dungeon(b.x, b.y)

    def get_target(self, e):
        t = e.target
        if t is None:
            return None
        if isinstance(t, int) and t in self.players:
            p = self.players[t]
            if p.connected and p.alive and (p.inv <= 0 or e.boss) and (self.tick_n % 10 or self.same_zone(e, p)):
                return p
            e.target = None
            return None
        if t in self.ents:
            m = self.ents[t]
            if m.alive:
                return m
        e.target = None
        return None

    def find_target(self, e, rng=None):
        rng = rng or (1100 if e.boss else 470)
        best, bd = None, rng * rng
        if e.team == 'e':
            for p in self.plist():
                if not p.alive or (p.inv > 0 and not e.boss) or not self.same_zone(e, p):
                    continue
                d = (p.x - e.x) ** 2 + (p.y - e.y) ** 2
                if d < bd:
                    best, bd = p.id, d
            for m in self.near_ents(e.x, e.y, min(rng, 400), 'p'):
                d = (m.x - e.x) ** 2 + (m.y - e.y) ** 2
                if d < bd:
                    best, bd = m.id, d
        else:
            for m in self.near_ents(e.x, e.y, rng, 'e'):
                d = (m.x - e.x) ** 2 + (m.y - e.y) ** 2
                if d < bd:
                    best, bd = m.id, d
        return best

    def update_ent(self, e, dt):
        self._tk = 1.0
        self.tick_status(e, dt)
        if not e.alive:
            return
        self.d_tick_ent(e, dt)
        if e.flash > 0:
            e.flash -= dt
        if e.anim > 0:
            e.anim -= dt
        if e.vx or e.vy:
            self.move_ent(e, e.vx * dt, e.vy * dt)
            k = max(0.0, 1 - 9 * dt)
            e.vx *= k
            e.vy *= k
            if abs(e.vx) + abs(e.vy) < 8:
                e.vx = e.vy = 0
        if e.d.get('ai') == 'dummy':
            e.vx = e.vy = 0
            if self.time - getattr(e, 'last_hit', -9) > 3:
                e.hp = e.mhp
            return
        if 'stun' in e.status:
            return
        if getattr(e, 'pt_id', None) is not None and self.pt_walk(e, dt):
            return                      # patrulla de la Guardia Gris en formación (server_caminos.py)
        if e.boss:
            self.update_boss(e, dt)
            return
        d = e.d
        ai = 'minion' if e.team == 'p' else d['ai']
        slow = e.status['frost'][1] if 'frost' in e.status else 1.0
        e.cd -= dt
        e.retarget -= dt
        if e.retarget <= 0:
            e.retarget = 0.45
            if ai == 'minion' or e.target is None or self.rnd.random() < 0.2:
                nt = self.find_target(e)
                if nt is not None:
                    e.target = nt
        tgt = self.get_target(e)
        if ai == 'minion':
            self.update_minion(e, tgt, dt, slow)
            return
        if ai == 'pattern':
            self.update_pattern(e, tgt, dt, slow * (1.25 if 'rally' in e.status else 1.0))
            return
        if ai == 'flee':
            self.fauna_update(e, dt * slow)
            e.face = e.aim
            return
        if tgt is not None and self.story and self.pu_leash(e):
            tgt = None                  # demasiado lejos de su sitio: vuelve (server_puestos.LEASH)
        st = e.state
        if st == 'windup':
            e.st_t -= dt
            if tgt and ai in ('melee', 'swarm', 'teleporter', 'splitter'):
                want = math.atan2(tgt.y - e.y, tgt.x - e.x)
                e.aim += clamp(adiff(want, e.aim), -3 * dt, 3 * dt)
                e.face = e.aim
            if e.st_t <= 0:
                self.enemy_attack(e, tgt)
            return
        if st == 'recover':
            e.st_t -= dt
            if e.st_t <= 0:
                e.state = 'chase'
            return
        if st == 'charging':
            e.st_t -= dt
            hit = self.move_ent(e, e.cvx * dt, e.cvy * dt)
            for v in self.victims_of_enemy(e.x, e.y, e.r + 6):
                if id(v) not in e.hitset:
                    e.hitset.add(id(v))
                    self.enemy_hits(e, v, e.dmg * 1.2, e.cvx * 0.6, e.cvy * 0.6)
            if hit or e.st_t <= 0:
                e.state, e.st_t = 'recover', 0.7
            return
        if st == 'burrowed':
            e.st_t -= dt
            if tgt:
                dx, dy = tgt.x - e.x, tgt.y - e.y
                dist = math.hypot(dx, dy) + 1e-6
                self.move_ent(e, dx / dist * e.spd * 1.7 * dt, dy / dist * e.spd * 1.7 * dt)
            if e.st_t <= 0 or (tgt and math.hypot(tgt.x - e.x, tgt.y - e.y) < 26):
                e.state, e.st_t = 'emerging', 0.85
                self.hazards.append({'k': 'circle', 'x': e.x, 'y': e.y, 'r': d.get('aoe', 70), 't': 0.85, 'tt': 0.85, 'dmg': e.dmg * 1.3,
                                     'team': 'e', 'elem': d.get('elem', ''), 'owner': e.id})
            return
        if st == 'emerging':
            e.st_t -= dt
            if e.st_t <= 0:
                e.hidden = False
                e.state, e.st_t = 'recover', 1.2
                e.cd = 3.5
                self.ev('slam', e.x, e.y, d.get('aoe', 70), 'roca')
            return
        if tgt is None:
            e.state = 'idle'
            hd = math.hypot(e.hx - e.x, e.hy - e.y)
            if hd > 380:
                self.move_ent(e, (e.hx - e.x) / hd * e.spd * dt, (e.hy - e.y) / hd * e.spd * dt)
                e.face = math.atan2(e.hy - e.y, e.hx - e.x)
                if e.hp < e.mhp:
                    e.hp = min(e.mhp, e.hp + e.mhp * 0.2 * dt)
            else:
                e.wander_t -= dt
                if e.wander_t <= 0:
                    e.wander_t = self.rnd.uniform(2, 5)
                    a = self.rnd.random() * TAU
                    e.wx, e.wy = e.hx + math.cos(a) * 120, e.hy + math.sin(a) * 120
                wd = math.hypot(e.wx - e.x, e.wy - e.y)
                if wd > 10 and e.spd > 0:
                    self.move_ent(e, (e.wx - e.x) / wd * e.spd * 0.35 * dt, (e.wy - e.y) / wd * e.spd * 0.35 * dt)
                    e.face = math.atan2(e.wy - e.y, e.wx - e.x)
            return
        e.state = 'chase'
        dx, dy = tgt.x - e.x, tgt.y - e.y
        dist = math.hypot(dx, dy) + 1e-6
        ux, uy = dx / dist, dy / dist
        e.face = math.atan2(dy, dx)
        spd = e.spd * slow
        if (dist > 1500) and not e.night:
            e.target = None
            return
        tr = getattr(tgt, 'r', 14)
        if ai in ('melee', 'splitter', 'tank', 'exploder', 'swarm', 'teleporter'):
            reach = d['rng'] + e.r + tr * 0.4
            if ai == 'teleporter':
                e.tcd -= dt
                if e.tcd <= 0 and 120 < dist < 520:
                    e.tcd = self.rnd.uniform(3.5, 5.5)
                    ang = math.atan2(-uy, -ux) + math.pi + self.rnd.uniform(-0.6, 0.6)
                    nx, ny = tgt.x + math.cos(ang) * 50, tgt.y + math.sin(ang) * 50
                    if not blocked(self.gm, nx, ny, e.r):
                        self.ev('tp', int(e.x), int(e.y), int(nx), int(ny), 'espectro')
                        e.x, e.y = nx, ny
                        self.start_windup(e, tgt, 0.45)
                        return
            if dist > reach:
                mx, my = ux, uy
                if ai == 'swarm':
                    j = math.sin(self.time * 6 + e.id) * 0.9
                    mx, my = ux - uy * j, uy + ux * j
                self.move_ent(e, mx * spd * dt, my * spd * dt)
            elif e.cd <= 0:
                self.start_windup(e, tgt)
        elif ai == 'charger':
            if e.cd <= 0 and 90 < dist < d['rng'] and line_clear(self.gm, e.x, e.y, tgt.x, tgt.y):
                self.start_windup(e, tgt)
            elif dist <= 60 and e.cd <= 0:
                self.start_windup(e, tgt)
            elif dist > 70:
                self.move_ent(e, ux * spd * dt, uy * spd * dt)
        elif ai in ('ranged', 'caster', 'summoner', 'healer', 'turret'):
            keep = d.get('keep', 260)
            if spd > 0:
                if dist < keep * 0.7:
                    self.move_ent(e, -ux * spd * dt, -uy * spd * dt)
                elif dist > keep * 1.2:
                    self.move_ent(e, ux * spd * dt, uy * spd * dt)
                else:
                    if self.rnd.random() < 0.01:
                        e.strafe *= -1
                    if self.move_ent(e, -uy * e.strafe * spd * 0.5 * dt, ux * e.strafe * spd * 0.5 * dt):
                        e.strafe *= -1
            if ai == 'summoner':
                e.scd -= dt
                if e.scd <= 0 and dist < 500:
                    e.scd = d.get('scd', 8)
                    n_own = sum(1 for m in self.ents.values() if m.parent == e.id and m.alive)
                    if n_own < 4:
                        for i in range(2):
                            x, y = self.free_spot_near(e.x, e.y, 12, 50)
                            m = self.spawn_enemy(d['summon'], x, y, e.lvl)
                            m.parent, m.active, m.target = e.id, True, e.target
                            self.ev('spawn', x, y, d.get('elem', 'sombra') or 'sombra')
            if ai == 'healer':
                e.scd -= dt
                if e.scd <= 0:
                    e.scd = 5
                    for m in self.near_ents(e.x, e.y, 260, 'e'):
                        if not m.boss and m.hp < m.mhp:
                            m.hp = min(m.mhp, m.hp + m.mhp * 0.3)
                            self.ev('eheal', m.x, m.y)
            if e.cd <= 0 and dist < d['rng'] and line_clear(self.gm, e.x, e.y, tgt.x, tgt.y):
                self.start_windup(e, tgt)
        elif ai == 'burrower':
            if e.cd <= 0 and dist < 520:
                e.state, e.st_t = 'burrowed', 2.6
                e.hidden = True
                self.ev('slam', e.x, e.y, 40, 'roca')
            elif dist > d['rng'] + e.r:
                self.move_ent(e, ux * spd * dt, uy * spd * dt)

    def start_windup(self, e, tgt, wu=None):
        d = e.d
        e.state = 'windup'
        e.st_t = wu if wu is not None else d['wu']
        e.aim = math.atan2(tgt.y - e.y, tgt.x - e.x)
        e.face = e.aim
        e.tx, e.ty = tgt.x, tgt.y
        e.anim = e.st_t
        ai = d['ai']
        if ai == 'tank':
            self.hazards.append({'k': 'circle', 'x': e.x + math.cos(e.aim) * 30, 'y': e.y + math.sin(e.aim) * 30, 'r': d['slam'], 't': e.st_t,
                                 'tt': e.st_t, 'dmg': e.dmg * 1.4, 'team': 'e', 'elem': d.get('elem', ''), 'owner': e.id})
        elif ai == 'charger' and math.hypot(tgt.x - e.x, tgt.y - e.y) > 70:
            self.hazards.append({'k': 'line', 'x': e.x, 'y': e.y, 'a': e.aim, 'len': d['cspd'] * 0.55, 'w': e.r * 2, 't': e.st_t, 'tt': e.st_t})
        elif ai == 'caster':
            self.hazards.append({'k': 'circle', 'x': tgt.x, 'y': tgt.y, 'r': d.get('aoe', 80), 't': e.st_t + 0.75, 'tt': e.st_t + 0.75,
                                 'dmg': e.dmg * 1.2, 'team': 'e', 'elem': d.get('elem', ''), 'owner': e.id})
        elif ai == 'exploder':
            pass

    def enemy_hits(self, e, v, dmg, kbx=0.0, kby=0.0):
        if 'rally' in e.status:
            dmg *= 1.3
        if isinstance(v, Player):
            self.hurt_player(v, dmg, e.d.get('elem', ''), e, kbx, kby)
        else:
            v.hp -= dmg
            v.flash = 0.12
            self.ev('dmg', v.x, v.y - v.r, int(dmg), 'p')
            if v.hp <= 0:
                v.alive = False
                self.ev('die', v.x, v.y, v.kind, 0)

    def enemy_attack(self, e, tgt):
        d = e.d
        ai = d['ai']
        e.state, e.st_t = 'recover', 0.4
        e.cd = d['cd'] * self.rnd.uniform(0.85, 1.25)
        a = e.aim
        ca, sa = math.cos(a), math.sin(a)
        if ai in ('melee', 'swarm', 'teleporter', 'splitter'):
            rng = d['rng'] + e.r
            self.ev('esw', int(e.x), int(e.y), round(a, 2), int(rng), e.kind)
            e.vx += ca * 160
            e.vy += sa * 160
            for v in self.victims_of_enemy(e.x, e.y, rng + 6):
                ang = math.atan2(v.y - e.y, v.x - e.x)
                if abs(adiff(ang, a)) < 1.0:
                    self.enemy_hits(e, v, e.dmg, ca * 180, sa * 180)
        elif ai == 'tank':
            self.ev('slam', e.x + ca * 30, e.y + sa * 30, d['slam'], d.get('elem', ''))
            self.ev('shake', e.x, e.y, 5)
            e.st_t = 0.8
        elif ai == 'exploder':
            self.ev('boom', e.x, e.y, d['boom'], d.get('elem', 'fuego'))
            for v in self.victims_of_enemy(e.x, e.y, d['boom']):
                ang = math.atan2(v.y - e.y, v.x - e.x)
                self.enemy_hits(e, v, e.dmg, math.cos(ang) * 300, math.sin(ang) * 300)
            if d.get('elem') == 'veneno':
                self.hazards.append({'k': 'field', 'kind': 'veneno', 'x': e.x, 'y': e.y, 'r': 70, 'dur': 4.0, 'dps': e.dmg * 0.25, 'team': 'e',
                                     'elem': 'veneno', 'owner': e.id, 'tick': 0})
            e.alive = False
            self.ev('die', e.x, e.y, e.kind, 0)
            self.give_runes(self.players.get(e.last_hitter), d['runes'], e.x, e.y) if e.last_hitter else None
        elif ai == 'charger':
            if tgt and math.hypot(tgt.x - e.x, tgt.y - e.y) <= 70:
                self.ev('esw', int(e.x), int(e.y), round(a, 2), int(e.r + 40), e.kind)
                for v in self.victims_of_enemy(e.x, e.y, e.r + 44):
                    self.enemy_hits(e, v, e.dmg, ca * 200, sa * 200)
            else:
                e.state, e.st_t = 'charging', 0.55
                e.cvx, e.cvy = ca * d['cspd'], sa * d['cspd']
                e.hitset = set()
        elif ai in ('ranged', 'summoner', 'healer'):
            n = d.get('np', 1)
            spread = d.get('spread', 0)
            for i in range(n):
                aa = a + (i - (n - 1) / 2) * (spread / max(1, n - 1) if n > 1 else 0)
                self.eproj(e, aa, d['pspd'], d.get('proj', 'flecha'), e.dmg)
        elif ai == 'turret':
            n = d.get('np', 8)
            if d.get('aim'):
                spread = d.get('spread', 0.5)
                for i in range(n):
                    self.eproj(e, a + (i - (n - 1) / 2) * spread / max(1, n - 1), d['pspd'], d['proj'], e.dmg)
            else:
                off = self.rnd.random()
                for i in range(n):
                    self.eproj(e, (i + off) / n * TAU, d['pspd'], d['proj'], e.dmg)
        elif ai == 'caster':
            pass

    def eproj(self, e, a, spd, kind, dmg, life=2.2, r=7, homing=0, x=None, y=None, boom=0):
        x = e.x + math.cos(a) * (e.r * 0.7) if x is None else x
        y = e.y + math.sin(a) * (e.r * 0.7) if y is None else y
        self.projs.append(dict(id=self.nid(), x=x, y=y, vx=math.cos(a) * spd, vy=math.sin(a) * spd, r=r, dmg=dmg, team='e', owner=e.id,
                               kind=kind, life=life, pierce=0, hit=set(), elem=e.d.get('elem', ''), boom=boom, homing=homing,
                               slow=(kind == 'telarana'), ox=x, oy=y))

    def update_minion(self, e, tgt, dt, slow):
        owner = self.players.get(e.owner)
        st = e.state
        if st == 'windup':
            e.st_t -= dt
            if e.st_t <= 0:
                e.state, e.st_t = 'recover', 0.3
                e.cd = e.d['cd']
                rng = e.d['rng'] + e.r
                a = e.aim
                self.ev('esw', int(e.x), int(e.y), round(a, 2), int(rng), e.kind)
                for v in self.near_ents(e.x, e.y, rng + 6, 'e'):
                    if abs(adiff(math.atan2(v.y - e.y, v.x - e.x), a)) < 1.1:
                        self.hurt_ent(v, e.dmg * (2 if owner and owner.tf > 0 else 1), 'alma', owner, math.cos(a) * 150, math.sin(a) * 150)
            return
        if st == 'recover':
            e.st_t -= dt
            if e.st_t <= 0:
                e.state = 'chase'
            return
        e.cd -= dt
        if tgt is not None and owner and math.hypot(tgt.x - owner.x, tgt.y - owner.y) > 700:
            tgt = None
        if tgt is None:
            if owner and not owner.dead:
                dx, dy = owner.x - e.x, owner.y - e.y
                dd = math.hypot(dx, dy)
                if dd > 900:
                    e.x, e.y = self.free_spot_near(owner.x, owner.y, e.r, 50)
                elif dd > 90:
                    self.move_ent(e, dx / dd * e.spd * dt, dy / dd * e.spd * dt)
                    e.face = math.atan2(dy, dx)
            return
        dx, dy = tgt.x - e.x, tgt.y - e.y
        dist = math.hypot(dx, dy) + 1e-6
        e.face = math.atan2(dy, dx)
        if dist > e.d['rng'] + e.r + tgt.r * 0.5:
            self.move_ent(e, dx / dist * e.spd * dt, dy / dist * e.spd * dt)
        elif e.cd <= 0:
            e.state, e.st_t = 'windup', e.d['wu']
            e.aim = e.face

    # ------------------------------------------------------------ jefes
    # ------------------------------------------------------------ enemigos con patrones (humanos)
    PAT_RANGE = {'combo3': 120, 'sidestep': 170, 'lunge': 300, 'guard': 140, 'snipe': 600, 'retreat_shot': 260, 'vanish_stab': 460,
                 'knives': 400, 'smoke': 140, 'shield_bash': 230, 'overhead': 120, 'orb_ring': 460, 'curse_lines': 460, 'blink': 170,
                 'banner': 520, 'spear_combo': 150, 'call_volley': 520, 'palm_flurry': 100, 'kick_wave': 150, 'holy_slam': 130,
                 'sweep': 150, 'judgement': 480, 'whirl_dance': 220, 'fire_trail': 300}

    def ekind(self, e):
        return {'fuego': 'fuego', 'veneno': 'veneno', 'hielo': 'hielo', 'sagrado': 'sagrado'}.get(e.d.get('elem', ''), 'sombra')

    def update_pattern(self, e, tgt, dt, slow):
        d = e.d
        if e.guard > 0:
            e.guard = max(0.0, e.guard - dt)
        if e.dash_t > 0:
            e.dash_t -= dt
            hit = self.move_ent(e, e.cvx * dt, e.cvy * dt)
            for v in self.victims_of_enemy(e.x, e.y, e.r + 8):
                if id(v) not in e.hitset:
                    e.hitset.add(id(v))
                    self.enemy_hits(e, v, e.dash_dmg, e.cvx * 0.4, e.cvy * 0.4)
            if hit:
                e.dash_t = 0
        if e.gen is not None:
            e.wait -= dt
            while e.gen is not None and e.wait <= 0:
                try:
                    e.wait += next(e.gen)
                except StopIteration:
                    e.gen = None
                    e.state = 'chase'
                    e.hidden = False
                    e.cd = d['cd'] * self.rnd.uniform(0.8, 1.3)
            return
        if tgt is None:
            e.state = 'idle'
            hd = math.hypot(e.hx - e.x, e.hy - e.y)
            if hd > 60:
                self.move_ent(e, (e.hx - e.x) / hd * e.spd * 0.5 * dt, (e.hy - e.y) / hd * e.spd * 0.5 * dt)
                e.face = math.atan2(e.hy - e.y, e.hx - e.x)
            return
        e.state = 'chase'
        dx, dy = tgt.x - e.x, tgt.y - e.y
        dist = math.hypot(dx, dy) + 1e-6
        ux, uy = dx / dist, dy / dist
        e.face = math.atan2(dy, dx)
        spd = e.spd * slow
        mode = d.get('move', 'advance')
        if self.rnd.random() < 0.012:
            e.strafe *= -1
        if mode in ('duel', 'kite'):
            want = 90 if mode == 'duel' else d.get('keep', 300)
            mx, my = 0.0, 0.0
            if dist > want + 30:
                mx, my = ux, uy
            elif dist < want - 30:
                mx, my = -ux * 0.8, -uy * 0.8
            mx += -uy * e.strafe * 0.6
            my += ux * e.strafe * 0.6
            if self.move_ent(e, mx * spd * dt, my * spd * dt):
                e.strafe *= -1
        elif mode == 'flank':
            ta = tgt.aim if isinstance(tgt, Player) else tgt.face
            bx, by = tgt.x - math.cos(ta) * 110, tgt.y - math.sin(ta) * 110
            bd = math.hypot(bx - e.x, by - e.y) + 1e-6
            if bd > 20:
                self.move_ent(e, (bx - e.x) / bd * spd * dt, (by - e.y) / bd * spd * dt)
        else:
            if dist > 70:
                self.move_ent(e, ux * spd * 0.85 * dt, uy * spd * 0.85 * dt)
        if e.cd <= 0:
            opts = [pn for pn in d['pats'] if dist <= self.PAT_RANGE.get(pn, 200)]
            if opts and line_clear(self.gm, e.x, e.y, tgt.x, tgt.y):
                pn = self.rnd.choice(opts)
                e.gen = getattr(self, 'ep_' + pn)(e)
                e.wait = 0.0

    def face_t(self, e):
        t = self.get_target(e)
        if t:
            e.face = e.aim = math.atan2(t.y - e.y, t.x - e.x)
        return t

    def e_arc_hit(self, e, a, rng, arcw, dmg, kb=200):
        self.ev('esw', int(e.x), int(e.y), round(a, 2), int(rng), e.kind)
        for v in self.victims_of_enemy(e.x, e.y, rng + 6):
            if abs(adiff(math.atan2(v.y - e.y, v.x - e.x), a)) < arcw / 2 + 0.2:
                self.enemy_hits(e, v, dmg, math.cos(a) * kb, math.sin(a) * kb)

    def e_line_hit(self, e, a, L, w, dmg, kb=220):
        ca, sa = math.cos(a), math.sin(a)
        for v in self.victims_of_enemy(e.x + ca * L / 2, e.y + sa * L / 2, L / 2 + w):
            rx, ry = v.x - e.x, v.y - e.y
            along = rx * ca + ry * sa
            if -10 < along < L + 14 and abs(-rx * sa + ry * ca) < w / 2 + 14:
                self.enemy_hits(e, v, dmg, ca * kb, sa * kb)

    def tele_arc(self, e, a, rng, arcw, t):
        self.hazards.append({'k': 'arc', 'x': e.x, 'y': e.y, 'a': a, 'rng': rng, 'arc': arcw, 't': t, 'tt': t, 'follow': e.id})

    def tele_line(self, e, a, L, w, t):
        h = {'k': 'line', 'x': e.x, 'y': e.y, 'a': a, 'len': L, 'w': w, 't': t, 'tt': t, 'follow': e.id}
        self.hazards.append(h)
        return h

    def e_dash(self, e, a, spd, dur, dmg):
        e.cvx, e.cvy = math.cos(a) * spd, math.sin(a) * spd
        e.dash_t = dur
        e.hitset = set()
        e.dash_dmg = dmg

    def ep_combo3(self, e):
        for i in range(3):
            if not self.face_t(e):
                return
            rng = e.d['rng'] + e.r + 30
            e.state, e.anim = 'windup', 0.3
            self.tele_arc(e, e.aim, rng, 1.9, 0.3)
            yield 0.3
            e.state = 'recover'
            e.vx += math.cos(e.aim) * 260
            e.vy += math.sin(e.aim) * 260
            self.e_arc_hit(e, e.aim, rng, 1.9, e.dmg)
            yield 0.16 if i < 2 else 0.5

    def ep_sidestep(self, e):
        if not self.face_t(e):
            return
        a = e.aim + self.rnd.choice((-1, 1)) * math.pi / 2
        e.vx += math.cos(a) * 540
        e.vy += math.sin(a) * 540
        self.ev('dust', int(e.x), int(e.y))
        yield 0.35

    def ep_lunge(self, e):
        t = self.face_t(e)
        if not t:
            return
        L = min(320, math.hypot(t.x - e.x, t.y - e.y) + 60)
        e.state, e.anim = 'windup', 0.45
        self.tele_line(e, e.aim, L, e.r * 2 + 10, 0.45)
        yield 0.45
        e.state = 'recover'
        self.e_dash(e, e.aim, L / 0.22, 0.22, e.dmg * 1.3)
        yield 0.6

    def ep_guard(self, e):
        self.face_t(e)
        e.guard, e.countered, e.anim = 1.4, False, 1.4
        tt = 0.0
        while tt < 1.4:
            if e.countered:
                e.guard = 0
                self.face_t(e)
                self.e_arc_hit(e, e.aim, e.d['rng'] + e.r + 45, 2.6, e.dmg * 1.6, 320)
                yield 0.5
                return
            self.face_t(e)
            yield 0.1
            tt += 0.1
        e.guard = 0
        yield 0.2

    def ep_snipe(self, e):
        if not self.face_t(e):
            return
        e.state, e.anim = 'windup', 1.0
        h = self.tele_line(e, e.aim, 900, 8, 1.0)
        tt = 0.0
        while tt < 0.75:
            self.face_t(e)
            h['a'] = e.aim
            yield 0.05
            tt += 0.05
        yield 0.25
        e.state = 'recover'
        self.eproj(e, e.aim, 1150, 'virote', e.dmg, life=1.0, r=7)
        yield 0.5

    def ep_retreat_shot(self, e):
        if not self.face_t(e):
            return
        a = e.aim + math.pi
        e.vx += math.cos(a) * 480
        e.vy += math.sin(a) * 480
        self.ev('dust', int(e.x), int(e.y))
        yield 0.3
        self.face_t(e)
        for i in range(2):
            self.eproj(e, e.aim + (i - 0.5) * 0.12, 900, 'virote', e.dmg * 0.7)
        yield 0.5

    def ep_vanish_stab(self, e):
        if not self.face_t(e):
            return
        self.ev('tp', int(e.x), int(e.y), int(e.x), int(e.y), 'sombra')
        e.hidden = True
        yield 0.9
        t = self.get_target(e)
        if not t:
            e.hidden = False
            return
        ta = t.aim if isinstance(t, Player) else t.face
        bx, by = t.x - math.cos(ta) * 55, t.y - math.sin(ta) * 55
        if not blocked(self.gm, bx, by, e.r):
            e.x, e.y = bx, by
        e.hidden = False
        self.ev('tp', int(e.x), int(e.y), int(e.x), int(e.y), 'sombra')
        self.face_t(e)
        e.state, e.anim = 'windup', 0.35
        self.tele_arc(e, e.aim, 72, 1.4, 0.35)
        yield 0.35
        e.state = 'recover'
        self.e_arc_hit(e, e.aim, 72, 1.4, e.dmg * 1.6)
        yield 0.5

    def ep_knives(self, e):
        for w in range(2):
            self.face_t(e)
            for i in range(3):
                self.eproj(e, e.aim + (i - 1) * 0.18, 640, 'cuchillo', e.dmg * 0.6, life=1.0, r=6)
            yield 0.3
        yield 0.3

    def ep_smoke(self, e):
        if not self.face_t(e):
            return
        self.hazards.append({'k': 'field', 'kind': 'humo', 'x': e.x, 'y': e.y, 'r': 85, 'dur': 2.5, 'dps': 0, 'team': 'e', 'elem': '',
                             'owner': e.id, 'tick': 0})
        a = e.aim + math.pi + self.rnd.uniform(-0.8, 0.8)
        nx, ny = self.free_spot_near(e.x + math.cos(a) * 220, e.y + math.sin(a) * 220, e.r, 40)
        self.ev('tp', int(e.x), int(e.y), int(nx), int(ny), 'sombra')
        e.x, e.y = nx, ny
        yield 0.4

    def ep_shield_bash(self, e):
        t = self.face_t(e)
        if not t:
            return
        L = min(240, math.hypot(t.x - e.x, t.y - e.y) + 30)
        e.state, e.anim = 'windup', 0.5
        self.tele_line(e, e.aim, L, e.r * 2 + 14, 0.5)
        yield 0.5
        e.state = 'recover'
        self.e_dash(e, e.aim, L / 0.2, 0.2, e.dmg * 1.2)
        yield 0.7

    def ep_overhead(self, e):
        if not self.face_t(e):
            return
        cx, cy = e.x + math.cos(e.aim) * 55, e.y + math.sin(e.aim) * 55
        e.state, e.anim = 'windup', 0.75
        self.circle(cx, cy, 72, 0.75, e.dmg * 1.8, e.d.get('elem', ''), owner=e.id)
        yield 0.8
        e.state = 'recover'
        self.ev('slam', cx, cy, 72, e.d.get('elem', ''))
        yield 0.6

    def ep_orb_ring(self, e):
        t = self.face_t(e)
        if not t:
            return
        e.anim = 1.2
        el = e.d.get('elem', '')
        for i in range(8):
            a = i / 8 * TAU
            self.circle(t.x + math.cos(a) * 130, t.y + math.sin(a) * 130, 48, 0.9, e.dmg, el, owner=e.id)
        self.circle(t.x, t.y, 62, 1.6, e.dmg * 1.2, el, owner=e.id)
        yield 1.6

    def ep_curse_lines(self, e):
        t = self.face_t(e)
        if not t:
            return
        e.anim = 1.0
        base = self.rnd.random() * math.pi
        for i in range(3):
            a = base + i * math.pi / 3
            tt = 0.9 + i * 0.25
            self.hazards.append({'k': 'line', 'x': t.x - math.cos(a) * 300, 'y': t.y - math.sin(a) * 300, 'a': a, 'len': 600, 'w': 42,
                                 't': tt, 'tt': tt, 'dmg': e.dmg * 1.1, 'elem': e.d.get('elem', ''), 'owner': e.id})
        yield 1.6

    def ep_blink(self, e):
        if not self.face_t(e):
            return
        a = e.aim + math.pi + self.rnd.uniform(-1, 1)
        nx, ny = self.free_spot_near(e.x + math.cos(a) * 260, e.y + math.sin(a) * 260, e.r, 60)
        self.ev('tp', int(e.x), int(e.y), int(nx), int(ny), 'espectro')
        e.x, e.y = nx, ny
        yield 0.3
        self.face_t(e)
        for i in range(5):
            self.eproj(e, e.aim + (i - 2) * 0.2, 380, self.ekind(e), e.dmg * 0.6)
        yield 0.5

    def ep_banner(self, e):
        if self.time - e.banner_t < 14:
            yield 0.1
            return
        e.banner_t = self.time
        e.state, e.anim = 'windup', 0.8
        yield 0.8
        e.state = 'recover'
        self.hazards.append({'k': 'field', 'kind': 'estandarte', 'x': e.x, 'y': e.y, 'r': 260, 'dur': 10.0, 'dps': 0, 'team': 'e', 'elem': '',
                             'owner': e.id, 'tick': 0})
        self.ev('roar', e.x, e.y)
        for a_ in self.near_ents(e.x, e.y, 260, 'e'):
            a_.status['rally'] = [10.0, 0]
            self.ev('eheal', a_.x, a_.y)
        yield 0.4

    def ep_spear_combo(self, e):
        for i in range(2):
            if not self.face_t(e):
                return
            e.state, e.anim = 'windup', 0.3
            self.tele_line(e, e.aim, 150, 34, 0.3)
            yield 0.3
            e.state = 'recover'
            e.vx += math.cos(e.aim) * 200
            e.vy += math.sin(e.aim) * 200
            self.ev('esw', int(e.x), int(e.y), round(e.aim, 2), 150, e.kind)
            self.e_line_hit(e, e.aim, 150, 34, e.dmg)
            yield 0.15
        if not self.face_t(e):
            return
        e.state = 'windup'
        self.tele_arc(e, e.aim, 140, 3.2, 0.45)
        yield 0.45
        e.state = 'recover'
        self.e_arc_hit(e, e.aim, 140, 3.2, e.dmg * 1.2, 300)
        yield 0.6

    def ep_call_volley(self, e):
        t = self.face_t(e)
        if not t:
            return
        self.ev('roar', e.x, e.y)
        e.anim = 0.6
        for i in range(8):
            x, y = (t.x, t.y) if i == 0 else (t.x + self.rnd.uniform(-160, 160), t.y + self.rnd.uniform(-160, 160))
            self.circle(x, y, 55, 1.0 + i * 0.08, e.dmg * 0.9, '', owner=e.id, meteor=1)
        yield 1.2

    def ep_palm_flurry(self, e):
        for i in range(5):
            if not self.face_t(e):
                return
            e.vx += math.cos(e.aim) * 140
            e.vy += math.sin(e.aim) * 140
            self.e_arc_hit(e, e.aim, e.r + 42, 1.4, e.dmg * 0.6, 90)
            yield 0.11
        yield 0.5

    def ep_kick_wave(self, e):
        e.state, e.anim = 'windup', 0.5
        self.circle(e.x, e.y, 70, 0.5, 0, '', vis=1, owner=e.id)
        yield 0.5
        e.state = 'recover'
        self.ev('slam', e.x, e.y, 70, '')
        self.hazards.append({'k': 'ring', 'x': e.x, 'y': e.y, 'r': e.r, 'spd': 330, 'w': 20, 'maxr': 300, 'dmg': e.dmg * 1.1, 'team': 'e',
                             'elem': e.d.get('elem', ''), 'hit': set(), 'owner': e.id})
        yield 0.5

    def ep_holy_slam(self, e):
        e.state, e.anim = 'windup', 0.8
        self.circle(e.x, e.y, 120, 0.8, e.dmg * 1.5, e.d.get('elem', ''), owner=e.id)
        yield 0.85
        e.state = 'recover'
        self.ev('slam', e.x, e.y, 120, e.d.get('elem', ''))
        self.ev('shake', e.x, e.y, 5)
        self.hazards.append({'k': 'ring', 'x': e.x, 'y': e.y, 'r': 40, 'spd': 320, 'w': 22, 'maxr': 320, 'dmg': e.dmg * 0.8, 'team': 'e',
                             'elem': e.d.get('elem', ''), 'hit': set(), 'owner': e.id})
        yield 0.6

    def ep_sweep(self, e):
        if not self.face_t(e):
            return
        e.state, e.anim = 'windup', 0.65
        self.tele_arc(e, e.aim, e.r + 110, 4.4, 0.65)
        yield 0.65
        e.state = 'recover'
        self.e_arc_hit(e, e.aim, e.r + 110, 4.4, e.dmg * 1.3, 300)
        yield 0.6

    def ep_judgement(self, e):
        for i in range(3):
            t = self.face_t(e)
            if not t:
                return
            self.circle(t.x, t.y, 60, 0.7, e.dmg * 1.1, e.d.get('elem', ''), owner=e.id, pillar=1)
            yield 0.4
        yield 0.5

    def ep_whirl_dance(self, e):
        if not self.face_t(e):
            return
        e.state, e.anim = 'windup', 0.35
        self.circle(e.x, e.y, e.r + 40, 0.35, 0, '', vis=1, owner=e.id)
        yield 0.35
        e.state = 'recover'
        for i in range(5):
            t = self.get_target(e)
            a = math.atan2(t.y - e.y, t.x - e.x) if t else e.face
            self.e_dash(e, a, e.spd * 1.4, 0.25, e.dmg * 0.55)
            self.ev('esw', int(e.x), int(e.y), round(i * 2.1, 2), int(e.r + 40), e.kind)
            yield 0.25
        yield 0.5

    def ep_fire_trail(self, e):
        t = self.face_t(e)
        if not t:
            return
        L = min(300, math.hypot(t.x - e.x, t.y - e.y) + 40)
        e.state, e.anim = 'windup', 0.5
        self.tele_line(e, e.aim, L, e.r * 2 + 10, 0.5)
        yield 0.5
        e.state = 'recover'
        sx, sy = e.x, e.y
        self.e_dash(e, e.aim, L / 0.3, 0.3, e.dmg * 1.2)
        yield 0.3
        for i in range(5):
            f = i / 4
            self.hazards.append({'k': 'field', 'kind': 'fuego', 'x': sx + (e.x - sx) * f, 'y': sy + (e.y - sy) * f, 'r': 50, 'dur': 4.0,
                                 'dps': e.dmg * 0.5, 'team': 'e', 'elem': 'fuego', 'owner': e.id, 'tick': 0})
        yield 0.5

    # ------------------------------------------------------------ patrones avanzados de jefe
    def ba_cover(self, b):
        """Sol Negro: monolitos surgen del suelo; solo quien se esconda tras ellos sobrevive a la nova."""
        fx, fy = self.gm.final_arena
        R = self.storm[2]
        gm = self.gm
        cells = []
        for k in range(7):
            for _ in range(20):
                a = self.rnd.random() * TAU
                d = self.rnd.uniform(220, R * 0.78)
                tx, ty = int((fx + math.cos(a) * d) // TILE), int((fy + math.sin(a) * d) // TILE)
                if math.hypot(tx * TILE - b.x, ty * TILE - b.y) < 220:
                    continue
                blk = [(tx + ox) + (ty + oy) * gm.w for ox in (0, 1) for oy in (0, 1)]
                if all(gm.tiles[i] == T_FLOOR and not gm.solid[i] for i in blk):
                    for i in blk:
                        gm.decor[i] = D_OBSIDIAN
                        gm.solid[i] = 1
                        self.ev('brk', (i % gm.w) * TILE + 16, (i // gm.w) * TILE + 16, i % gm.w, i // gm.w, D_OBSIDIAN, D_NONE)
                    cells.extend(blk)
                    break
        self.monoliths.append((cells, self.time + 9.0))
        self.note('¡SOL NEGRO! Ocúltate tras los monolitos', (255, 120, 220))
        self.ev('shake', b.x, b.y, 10)
        b.anim = 3.2
        self.circle(b.x, b.y, R, 3.0, 0, '', vis=1)
        yield 3.0 * self._tk
        self.ev('blacksun', int(b.x), int(b.y))
        self.ev('shake', b.x, b.y, 22)
        for p in self.plist():
            if p.alive and line_clear(gm, b.x, b.y, p.x, p.y, step=10):
                a = math.atan2(p.y - b.y, p.x - b.x)
                self.hurt_player(p, b.dmg * 3.4, 'sombra', b, math.cos(a) * 500, math.sin(a) * 500)
        yield 0.9

    def ba_meteorfield(self, b):
        fx, fy = self.gm.final_arena
        R = self.storm[2]
        safes = []
        for k in range(3):
            a = self.rnd.random() * TAU
            d = self.rnd.uniform(0, R * 0.7)
            safes.append((fx + math.cos(a) * d, fy + math.sin(a) * d))
        for (x, y) in safes:
            self.hazards.append({'k': 'field', 'kind': 'refugio', 'x': x, 'y': y, 'r': 100, 'dur': 2.6, 'dps': 0, 'team': 'e', 'elem': '',
                                 'owner': b.id, 'tick': 0})
        b.anim = 2.4
        n = 0
        step = 135
        for i in range(-int(R // step), int(R // step) + 1):
            for j in range(-int(R // step), int(R // step) + 1):
                x, y = fx + i * step + self.rnd.uniform(-20, 20), fy + j * step + self.rnd.uniform(-20, 20)
                if (x - fx) ** 2 + (y - fy) ** 2 > R * R:
                    continue
                if any((x - sx) ** 2 + (y - sy) ** 2 < 120 ** 2 for sx, sy in safes):
                    continue
                kw = {'meteor': 1}
                if self.rnd.random() < 0.06:
                    kw['after'] = {'k': 'field', 'kind': 'fuego', 'x': x, 'y': y, 'r': 70, 'dur': 6.0, 'dps': b.dmg * 0.6, 'team': 'e',
                                   'elem': 'fuego', 'owner': b.id, 'tick': 0}
                self.circle(x, y, 82, 2.2 + self.rnd.uniform(0, 0.25), b.dmg * 1.6, 'fuego', **kw)
                n += 1
        self.note('¡Lluvia de estrellas! Busca un refugio dorado', (255, 200, 120))
        yield 2.8 * self._tk
        yield 0.4

    def ba_eclipsebeam(self, b):
        a = self.face_target(b)
        rot = self.rnd.choice((-1, 1)) * (1.25 if b.p3 else 1.1)
        n = 2 if b.p3 else 1
        for k in range(n):
            self.hazards.append({'k': 'beam', 'x': b.x, 'y': b.y, 'a': a + k * math.pi + 0.5, 'len': 1200, 'w': 48, 'warn': 1.0 * self._tk, 'dur': 5.6,
                                 'rot': rot, 'dmg': b.dmg * 1.0, 'team': 'e', 'elem': 'sombra', 'follow': b.id, 'tick': 0, 'hit': {}})
        b.anim = 6.6
        yield 1.0
        t = 0
        while t < 5.5:
            if b.p2:
                for i in range(4):
                    self.eproj(b, t * 1.3 + i / 4 * TAU, 210, 'sagrado', b.dmg * 0.5, life=3.0, r=8)
            yield 0.35
            t += 0.35
        yield 0.3

    def ba_shadowdash(self, b):
        for i in range(6 if b.p3 else 5):
            a = self.face_target(b)
            tx, ty = self.tpos(b)
            L = min(620, math.hypot(tx - b.x, ty - b.y) + 120)
            tt = (0.32 if i else 0.5) * self._tk
            self.hazards.append({'k': 'line', 'x': b.x, 'y': b.y, 'a': a, 'len': L, 'w': b.r * 1.5, 't': tt, 'tt': tt})
            b.anim = tt
            yield tt
            b.cvx, b.cvy = math.cos(a) * L / 0.25, math.sin(a) * L / 0.25
            b.dash_t = 0.25
            b.hitset = set()
            yield 0.27
            for k in range(12):
                self.eproj(b, k / 12 * TAU + i * 0.13, 320, 'sombra', b.dmg * 0.6, life=1.6, r=9)
            yield 0.12
        yield 0.4

    def ba_ringtrap(self, b):
        for w in range(2 if b.p2 else 1):
            tx, ty = self.tpos(b)
            n = 14
            gap = self.rnd.randrange(n)
            b.anim = 1.0
            for i in range(n):
                if i in (gap, (gap + 1) % n):
                    continue
                a = i / n * TAU
                self.circle(tx + math.cos(a) * 190, ty + math.sin(a) * 190, 62, 1.0, b.dmg * 1.2, b.d['elem'])
            self.circle(tx, ty, 120, 1.5, b.dmg * 1.4, b.d['elem'])
            yield 0.9
        yield 0.8

    def ba_grid(self, b):
        tx, ty = self.tpos(b)
        b.anim = 1.8
        for wave in range(2):
            for i in range(-3, 4):
                for j in range(-3, 4):
                    if (i + j) % 2 == wave:
                        self.circle(tx + i * 120, ty + j * 120, 64, 0.9 + wave * 0.9, b.dmg, b.d['elem'])
        yield 2.2

    def ba_jump(self, b):
        for k in range(2 if b.p2 else 1):
            b.hidden = True
            b.anim = 1.3
            self.ev('bjump', b.x, b.y, b.id)
            yield 0.5
            tx, ty = self.tpos(b)
            self.circle(tx, ty, b.r + 90, 0.75, b.dmg * 1.6, b.d['elem'])
            yield 0.75
            x, y = self.free_spot_near(tx, ty, min(b.r, 30), 40)
            b.x, b.y = x, y
            b.hidden = False
            self.ev('shake', x, y, 14)
            self.ev('bland', x, y, b.id)
            for i in range(16):
                self.eproj(b, i / 16 * TAU, 300, b.d['proj'], b.dmg * 0.6, life=1.8, r=9)
            yield 0.6
        yield 0.4

    def ba_sweep(self, b):
        a = self.face_target(b)
        rng = b.r + 190
        b.anim = 0.8
        self.hazards.append({'k': 'arc', 'x': b.x, 'y': b.y, 'a': a, 'rng': rng, 'arc': 5.0, 't': 0.8, 'tt': 0.8, 'follow': b.id})
        yield 0.8
        self.ev('esw', int(b.x), int(b.y), round(a, 2), int(rng), b.kind)
        for v in self.victims_of_enemy(b.x, b.y, rng):
            if abs(adiff(math.atan2(v.y - b.y, v.x - b.x), a)) < 2.6:
                self.enemy_hits(b, v, b.dmg * 1.4, math.cos(a) * 300, math.sin(a) * 300)
        if b.p2:
            a2 = a + math.pi
            self.hazards.append({'k': 'arc', 'x': b.x, 'y': b.y, 'a': a2, 'rng': rng, 'arc': 3.0, 't': 0.45, 'tt': 0.45, 'follow': b.id})
            yield 0.45
            self.ev('esw', int(b.x), int(b.y), round(a2, 2), int(rng), b.kind)
            for v in self.victims_of_enemy(b.x, b.y, rng):
                if abs(adiff(math.atan2(v.y - b.y, v.x - b.x), a2)) < 1.6:
                    self.enemy_hits(b, v, b.dmg * 1.2, math.cos(a2) * 300, math.sin(a2) * 300)
        yield 0.7

    def ba_wall(self, b):
        for w in range(2 if b.p2 else 1):
            a = self.face_target(b)
            n = 18
            gap = self.rnd.randint(3, n - 5)
            nx, ny = -math.sin(a), math.cos(a)
            b.anim = 0.5
            for i in range(n):
                if gap <= i <= gap + 2:
                    continue
                off = (i - n / 2) * 36
                self.eproj(b, a, 260, b.d['proj'], b.dmg * 0.8, life=4.0, r=10, x=b.x + nx * off - math.cos(a) * 30, y=b.y + ny * off - math.sin(a) * 30)
            yield 0.9
        yield 0.5

    def ba_chase(self, b):
        for i in range(5 if b.p2 else 3):
            a = self.face_target(b)
            tx, ty = self.tpos(b)
            L = min(520, math.hypot(tx - b.x, ty - b.y) + 80)
            self.hazards.append({'k': 'line', 'x': b.x, 'y': b.y, 'a': a, 'len': L, 'w': b.r * 1.6, 't': 0.38, 'tt': 0.38})
            b.anim = 0.38
            yield 0.38
            b.cvx, b.cvy = math.cos(a) * L / 0.3, math.sin(a) * L / 0.3
            b.dash_t = 0.3
            b.hitset = set()
            yield 0.42
        yield 0.5

    def ba_cross(self, b):
        n = 8 if b.p2 else 4
        a0 = self.face_target(b) + math.pi / n
        rot = self.rnd.choice((-1, 1)) * 0.35
        for i in range(n):
            self.hazards.append({'k': 'beam', 'x': b.x, 'y': b.y, 'a': a0 + i / n * TAU, 'len': 950, 'w': 30, 'warn': 0.9, 'dur': 2.6, 'rot': rot,
                                 'dmg': b.dmg * 0.6, 'team': 'e', 'elem': b.d['elem'], 'follow': b.id, 'tick': 0, 'hit': {}})
        b.anim = 3.5
        yield 1.2
        for k in range(3):
            off = self.rnd.random()
            for i in range(12):
                self.eproj(b, (i + off) / 12 * TAU, 230, b.d['proj'], b.dmg * 0.55, life=3.0, r=8)
            yield 0.65
        yield 0.5

    def ba_feint(self, b):
        a = self.face_target(b)
        rng = b.r + 125
        self.hazards.append({'k': 'arc', 'x': b.x, 'y': b.y, 'a': a, 'rng': rng, 'arc': 2.4, 't': 0.6, 'tt': 0.6, 'follow': b.id})
        b.anim = 1.1
        yield 0.8
        a = self.face_target(b)
        self.hazards.append({'k': 'arc', 'x': b.x, 'y': b.y, 'a': a, 'rng': rng, 'arc': 2.4, 't': 0.24, 'tt': 0.24, 'follow': b.id})
        yield 0.24
        self.ev('esw', int(b.x), int(b.y), round(a, 2), int(rng), b.kind)
        for v in self.victims_of_enemy(b.x, b.y, rng):
            if abs(adiff(math.atan2(v.y - b.y, v.x - b.x), a)) < 1.3:
                self.enemy_hits(b, v, b.dmg * 1.5, math.cos(a) * 320, math.sin(a) * 320)
        b.cvx, b.cvy = math.cos(a) * 340, math.sin(a) * 340
        b.dash_t = 0.12
        b.hitset = set()
        yield 0.6

    def ba_clones(self, b):
        n_own = sum(1 for m in self.ents.values() if m.parent == b.id and m.alive and m.kind == 'sombra_clon')
        b.anim = 1.0
        if n_own < 2:
            for i in range(3 if b.p3 else 2):
                x, y = self.free_spot_near(b.x, b.y, 16, b.r + 120)
                m = self.spawn_enemy('sombra_clon', x, y, 2 * b.tier + self.day)
                m.parent, m.active, m.target = b.id, True, b.target
                self.ev('spawn', x, y, 'sombra')
        self.ev('roar', b.x, b.y)
        yield 1.0

    # ------------------------------------------------------------ jefes
    def boss_intro(self, b, lvl):
        b.intro = [2.4, 3.2, 4.4][lvl]
        self.ev('bintro', b.x, b.y, b.kind, lvl, b.id)
        self.ev('roar', b.x, b.y)
        for p in self.plist():
            if (p.x - b.x) ** 2 + (p.y - b.y) ** 2 < 1300 ** 2:
                p.iframe = max(p.iframe, b.intro + 0.3)

    def btarget(self, b):
        t = self.get_target(b)
        if t is None or self.rnd.random() < 0.08:
            nt = self.find_target(b, 1600 if (b.night or b.final) else 1100)
            if nt is not None:
                b.target = nt
            t = self.get_target(b)
        return t

    def update_boss(self, b, dt):
        if getattr(b, 'sb', False):
            self.j_update(b, dt)
            return
        if b.dormant:
            self.update_dormant(b, dt)
            return
        if b.fin_intro:
            self.step_intro(b, dt)
            b.intro -= dt
            return
        if not b.awake:
            for p in self.plist():
                if p.alive and (p.x - b.x) ** 2 + (p.y - b.y) ** 2 < 600 ** 2 and self.same_zone(b, p):
                    b.awake = True
                    self.boss_intro(b, 0)
                    break
            if not b.awake:
                return
        tgt = self.btarget(b)
        if tgt is None:
            if not b.night and not b.final:
                b.gen = None
                b.hidden = False
                d = math.hypot(b.hx - b.x, b.hy - b.y)
                if d > 30:
                    self.move_ent(b, (b.hx - b.x) / d * b.spd * dt, (b.hy - b.y) / d * b.spd * dt)
                b.hp = min(b.mhp, b.hp + b.mhp * 0.1 * dt)
                if b.hp >= b.mhp and d < 40:
                    b.awake = False
            return
        if b.intro > 0:
            b.intro -= dt
            return
        lvl = 2 if b.final else (1 if b.night else 0)
        if b.final:
            self._tk = 0.7 if b.p3 else (0.82 if b.p2 else 0.92)
        elif getattr(b, 'dboss', False):
            self._tk = 0.84 if b.p2 else 0.95
        if not b.p2 and b.hp < b.mhp * 0.5:
            if b.final:
                self.final_phase(b, 1)
            elif getattr(b, 'dboss', False):
                self.dboss_phase(b)
            b.p2 = True
            b.spdmul = 1.3
            b.dmg *= 1.12
            b.gen = None
            b.hidden = b.invuln = False
            b.intro = 1.8
            self.ev('p2', b.x, b.y, b.kind)
            self.ev('btrans', b.x, b.y, b.kind, 1, lvl, b.id)
            self.ev('shake', b.x, b.y, 14)
            self.note(f"¡{b.d['n']} se transforma!", (255, 100, 100))
            return
        if b.p2 and not b.p3 and (b.night or b.final) and b.hp < b.mhp * 0.25:
            if b.final:
                self.final_phase(b, 2)
            b.p3 = True
            b.spdmul = 1.55
            b.dmg *= 1.12
            b.gen = None
            b.hidden = b.invuln = False
            b.intro = 2.4
            self.ev('btrans', b.x, b.y, b.kind, 2, lvl, b.id)
            self.ev('shake', b.x, b.y, 20)
            self.note(f"¡{b.d['n']} revela su verdadera forma!", (255, 80, 200))
            return
        if b.dash_t > 0:
            b.dash_t -= dt
            self.move_ent(b, b.cvx * dt, b.cvy * dt)
            self.break_area(b.x, b.y, b.r * 0.9, 999)
            for v in self.victims_of_enemy(b.x, b.y, b.r * 0.8):
                if id(v) not in b.hitset:
                    b.hitset.add(id(v))
                    self.enemy_hits(b, v, b.dmg * 1.3, b.cvx * 0.6, b.cvy * 0.6)
        if b.gen is None:
            b.idle_t -= dt * b.spdmul
            dx, dy = tgt.x - b.x, tgt.y - b.y
            dist = math.hypot(dx, dy) + 1e-6
            b.face = math.atan2(dy, dx)
            if dist > b.r + 150 and b.dash_t <= 0:
                self.move_ent(b, dx / dist * b.spd * dt * 0.9, dy / dist * b.spd * dt * 0.9)
            elif b.dash_t <= 0:
                if self.rnd.random() < 0.01:
                    b.strafe *= -1
                self.move_ent(b, -dy / dist * b.strafe * b.spd * dt * 0.55, dx / dist * b.strafe * b.spd * dt * 0.55)
            if b.idle_t <= 0:
                opts = [a for a in b.d['atks'] if a != b.last_atk] or b.d['atks']
                if b.p3:
                    opts = opts + ['nova', 'spiral', 'rain']
                if b.final:
                    sp1, sp2 = FINAL_SPECIAL.get(b.kind, ([], []))
                    opts = opts + sp1 + sp1 + (sp2 if b.p2 else [])
                    if b.last_atk in ('cover', 'meteorfield', 'impale', 'sundevour'):
                        opts = [o for o in opts if o not in ('cover', 'meteorfield', 'impale', 'sundevour')] or opts
                    opts = [o for o in opts if o != b.last_atk] or opts
                elif getattr(b, 'dboss', False):
                    sp1, sp2 = DB_SPECIAL.get(b.kind, ([], []))
                    opts = opts + sp1 + sp1 + (sp2 + sp2 if b.p2 else [])
                    opts = [o for o in opts if o != b.last_atk] or opts
                atk = self.rnd.choice(opts)
                b.last_atk = atk
                b.gen = getattr(self, 'ba_' + atk)(b)
                b.wait = 0
        else:
            b.wait -= dt * b.spdmul
            while b.gen is not None and b.wait <= 0:
                try:
                    b.wait += next(b.gen)
                except StopIteration:
                    b.gen = None
                    b.idle_t = self.rnd.uniform(0.45, 0.95) / (1.4 if b.p2 else 1)
                    if b.p2 and self.rnd.random() < (0.55 if b.p3 else 0.38):
                        b.idle_t = 0.12
                    if b.final:
                        b.idle_t = min(b.idle_t, 0.08 if b.p3 else (0.2 if b.p2 else 0.35))
                    elif getattr(b, 'dboss', False):
                        b.idle_t = min(b.idle_t, 0.22 if b.p2 else 0.45)
                    b.hidden = False
                    b.invuln = False

    def tpos(self, b):
        t = self.btarget(b)
        if t is None:
            return b.x + math.cos(b.face) * 100, b.y + math.sin(b.face) * 100
        return t.x, t.y

    def circle(self, x, y, r, t, dmg, elem='', **kw):
        t = t * self._tk
        h = {'k': 'circle', 'x': x, 'y': y, 'r': r, 't': t, 'tt': t, 'dmg': dmg, 'team': 'e', 'elem': elem, 'owner': None}
        h.update(kw)
        self.hazards.append(h)

    def face_target(self, b):
        tx, ty = self.tpos(b)
        b.face = math.atan2(ty - b.y, tx - b.x)
        return b.face

    def ba_slam(self, b):
        for i in range(2 if b.p2 else 1):
            tx, ty = self.tpos(b)
            self.face_target(b)
            b.anim = 0.9
            self.circle(tx, ty, 120, 0.9, b.dmg * 1.4, b.d['elem'])
            self.circle(b.x, b.y, b.r + 60, 0.9, b.dmg * 1.2, b.d['elem'])
            yield 1.0
            self.ev('shake', tx, ty, 8)
        yield 0.5

    def ba_shockwave(self, b):
        for i in range(3 if b.p2 else 2):
            b.anim = 0.6
            self.circle(b.x, b.y, b.r + 40, 0.6, 0, b.d['elem'], vis=1)
            yield 0.6
            self.ev('slam', b.x, b.y, b.r + 50, b.d['elem'])
            self.ev('shake', b.x, b.y, 9)
            self.hazards.append({'k': 'ring', 'x': b.x, 'y': b.y, 'r': b.r, 'spd': 360, 'w': 24, 'maxr': 650, 'dmg': b.dmg * 1.1, 'team': 'e',
                                 'elem': b.d['elem'], 'hit': set(), 'owner': b.id})
            yield 0.55
        yield 0.4

    def ba_charge(self, b):
        for i in range(3 if b.p2 else 2):
            a = self.face_target(b)
            L = b.spd * 4.2 * 0.6
            self.hazards.append({'k': 'line', 'x': b.x, 'y': b.y, 'a': a, 'len': L, 'w': b.r * 1.8, 't': 0.7, 'tt': 0.7})
            b.anim = 0.7
            yield 0.7
            b.cvx, b.cvy = math.cos(a) * b.spd * 4.2, math.sin(a) * b.spd * 4.2
            b.dash_t = 0.6
            b.hitset = set()
            yield 0.75
        yield 0.3

    def ba_volley(self, b):
        for w in range(4 if b.p2 else 3):
            a = self.face_target(b)
            n = 9 if b.p2 else 7
            for i in range(n):
                aa = a + (i - (n - 1) / 2) * 0.13
                self.eproj(b, aa, 430, b.d['proj'], b.dmg * 0.8, r=9)
            yield 0.42
        yield 0.5

    def ba_spiral(self, b):
        t = 0
        arms = 4 if b.p2 else 3
        rot = self.rnd.choice((-1, 1))
        while t < 3.2:
            for k in range(arms):
                a = t * 2.1 * rot + k / arms * TAU
                self.eproj(b, a, 250, b.d['proj'], b.dmg * 0.6, life=3.2, r=8)
            yield 0.11
            t += 0.11
        yield 0.6

    def ba_eclipse(self, b):
        t = 0
        while t < 3.5:
            for k in range(6):
                a1 = t * 1.7 + k / 6 * TAU
                a2 = -t * 1.7 + k / 6 * TAU + 0.3
                self.eproj(b, a1, 230, 'sombra', b.dmg * 0.6, life=3.5, r=8)
                self.eproj(b, a2, 200, 'sagrado', b.dmg * 0.6, life=3.5, r=8)
            yield 0.16
            t += 0.16
        yield 0.5

    def ba_nova(self, b):
        for w in range(3 if b.p2 else 2):
            b.anim = 0.4
            n = 28
            off = w * 0.5 / n * TAU
            for i in range(n):
                self.eproj(b, off + i / n * TAU, 300, b.d['proj'], b.dmg * 0.75, life=2.6, r=9)
            yield 0.55
        yield 0.5

    def ba_summon(self, b):
        b.anim = 1.0
        n_own = sum(1 for m in self.ents.values() if m.parent == b.id and m.alive)
        if n_own < 8:
            k = b.d['summon']
            for i in range(3 + (2 if b.p2 else 0)):
                x, y = self.free_spot_near(b.x, b.y, 14, b.r + 90)
                m = self.spawn_enemy(k, x, y, 2 * b.tier + self.day - 1)
                m.parent, m.active = b.id, True
                m.target = b.target
                self.ev('spawn', x, y, b.d['elem'] or 'sombra')
        self.ev('roar', b.x, b.y)
        yield 1.1

    def ba_breath(self, b):
        a = self.face_target(b)
        b.anim = 0.6
        self.hazards.append({'k': 'line', 'x': b.x, 'y': b.y, 'a': a, 'len': 380, 'w': 120, 't': 0.6, 'tt': 0.6})
        yield 0.6
        t = 0
        while t < 1.8:
            tx, ty = self.tpos(b)
            want = math.atan2(ty - b.y, tx - b.x)
            a += clamp(adiff(want, a), -0.05, 0.05)
            b.face = a
            for i in range(2):
                aa = a + self.rnd.uniform(-0.3, 0.3)
                self.eproj(b, aa, self.rnd.uniform(380, 520), b.d['proj'], b.dmg * 0.45, life=0.85, r=11,
                           x=b.x + math.cos(a) * b.r, y=b.y + math.sin(a) * b.r)
            yield 0.05
            t += 0.05
        yield 0.6

    def ba_rain(self, b):
        b.anim = 0.8
        n = 16 if b.p2 else 11
        pl = [p for p in self.plist() if p.alive and (p.x - b.x) ** 2 + (p.y - b.y) ** 2 < 1300 ** 2]
        for i in range(n):
            if pl:
                p = self.rnd.choice(pl)
                x, y = p.x + self.rnd.uniform(-220, 220), p.y + self.rnd.uniform(-220, 220)
                if i % 4 == 0:
                    x, y = p.x, p.y
            else:
                x, y = b.x + self.rnd.uniform(-300, 300), b.y + self.rnd.uniform(-300, 300)
            self.circle(x, y, 85, 1.1 + i * 0.06, b.dmg * 1.1, b.d['elem'], meteor=1)
            yield 0.06
        yield 1.0

    def ba_beam(self, b):
        n = 4 if b.p2 else 3
        a0 = self.face_target(b)
        rot = self.rnd.choice((-1, 1)) * (0.75 if b.p2 else 0.6)
        b.invuln = False
        for i in range(n):
            self.hazards.append({'k': 'beam', 'x': b.x, 'y': b.y, 'a': a0 + i / n * TAU, 'len': 900, 'w': 34, 'warn': 1.0, 'dur': 3.4, 'rot': rot,
                                 'dmg': b.dmg * 0.6, 'team': 'e', 'elem': b.d['elem'], 'follow': b.id, 'tick': 0, 'hit': {}})
        b.anim = 4.4
        yield 4.5

    def ba_teleport(self, b):
        tx, ty = self.tpos(b)
        b.hidden = True
        self.ev('tp', int(b.x), int(b.y), int(b.x), int(b.y), 'sombra')
        yield 0.5
        a = self.rnd.random() * TAU
        x, y = self.free_spot_near(tx + math.cos(a) * 170, ty + math.sin(a) * 170, min(b.r, 30), 50)
        b.x, b.y = x, y
        b.hidden = False
        self.ev('tp', int(x), int(y), int(x), int(y), 'sombra')
        yield 0.25
        g = self.ba_combo(b) if self.rnd.random() < 0.5 else self.ba_nova(b)
        for w in g:
            yield w

    def ba_burrow(self, b):
        b.hidden = True
        self.ev('slam', b.x, b.y, b.r + 20, 'roca')
        yield 0.3
        for k in range(3 if b.p2 else 2):
            t = 0
            while t < 1.0:
                tx, ty = self.tpos(b)
                d = math.hypot(tx - b.x, ty - b.y) + 1e-6
                self.move_ent(b, (tx - b.x) / d * min(d, 700 * 0.05), (ty - b.y) / d * min(d, 700 * 0.05))
                yield 0.05
                t += 0.05
            self.circle(b.x, b.y, b.r + 55, 0.85, b.dmg * 1.6, b.d['elem'])
            yield 0.85
            self.ev('slam', b.x, b.y, b.r + 55, 'roca')
            self.ev('shake', b.x, b.y, 10)
            n = 16
            for i in range(n):
                self.eproj(b, i / n * TAU, 320, b.d['proj'], b.dmg * 0.6, life=1.6, r=9)
            if k < (2 if b.p2 else 1):
                yield 0.4
        b.hidden = False
        yield 0.9

    def ba_combo(self, b):
        hits = 4 if b.p2 else 3
        for i in range(hits):
            a = self.face_target(b)
            rng = b.r + 110
            self.hazards.append({'k': 'arc', 'x': b.x, 'y': b.y, 'a': a, 'rng': rng, 'arc': 2.2, 't': 0.42, 'tt': 0.42, 'follow': b.id})
            b.anim = 0.42
            yield 0.42
            self.ev('esw', int(b.x), int(b.y), round(a, 2), int(rng), b.kind)
            for v in self.victims_of_enemy(b.x, b.y, rng):
                if abs(adiff(math.atan2(v.y - b.y, v.x - b.x), a)) < 1.15:
                    self.enemy_hits(b, v, b.dmg * 1.2, math.cos(a) * 280, math.sin(a) * 280)
            b.cvx, b.cvy = math.cos(a) * 320, math.sin(a) * 320
            b.dash_t = 0.12
            b.hitset = set()
            yield 0.2
        yield 0.6

    def ba_spikes(self, b):
        for w in range(2 if b.p2 else 1):
            a = self.face_target(b)
            lines = [a] if not b.p2 else [a - 0.35, a, a + 0.35]
            b.anim = 0.6
            for aa in lines:
                for i in range(10):
                    d = b.r + 30 + i * 62
                    self.circle(b.x + math.cos(aa) * d, b.y + math.sin(aa) * d, 46, 0.55 + i * 0.07, b.dmg * 1.1, b.d['elem'], spike=1)
            yield 1.0
        yield 0.5

    def ba_pull(self, b):
        self.hazards.append({'k': 'field', 'kind': 'vortice', 'x': b.x, 'y': b.y, 'r': 650, 'dur': 2.4, 'dps': 0, 'team': 'e', 'elem': '',
                             'owner': b.id, 'tick': 0})
        b.anim = 2.4
        yield 2.4
        self.circle(b.x, b.y, 220, 0.01, b.dmg * 1.8, 'sombra')
        self.ev('boom', b.x, b.y, 220, 'sombra')
        self.ev('shake', b.x, b.y, 14)
        yield 0.8

    # ------------------------------------------------------------ proyectiles
    def update_projs(self, dt):
        keep = []
        domes = [h for h in self.hazards if h['k'] == 'field' and h['kind'] == 'cupula']
        refl = [h for h in self.hazards if h['k'] == 'field' and h['kind'] == 'reflejo']
        for pr in self.projs:
            if pr.get('frz', 0) > 0:
                pr['frz'] -= dt
                keep.append(pr)
                continue
            pr['life'] -= dt
            if pr.get('ret') is not None:
                pr['ret'] -= dt
                owner = self.players.get(pr['owner'])
                if pr['ret'] <= 0 and owner:
                    if not pr.get('back'):
                        pr['back'] = True
                        pr['hit'] = set()
                    dx, dy = owner.x - pr['x'], owner.y - pr['y']
                    d = math.hypot(dx, dy) + 1e-6
                    pr['vx'], pr['vy'] = dx / d * pr['spd0'] * 1.1, dy / d * pr['spd0'] * 1.1
                    if d < 28:
                        pr['life'] = 0
                        pr['quiet'] = 1
            if pr['homing']:
                tgt = None
                bd = 380 ** 2
                if pr['team'] == 'p':
                    owner = self.players.get(pr['owner'])
                    cands = self.hostiles_of_player(owner, pr['x'], pr['y'], 380) if owner else []
                else:
                    cands = [p for p in self.plist() if p.alive]
                for c in cands:
                    if id(c) in pr['hit']:
                        continue
                    d = (c.x - pr['x']) ** 2 + (c.y - pr['y']) ** 2
                    if d < bd:
                        tgt, bd = c, d
                if tgt:
                    sp = math.hypot(pr['vx'], pr['vy'])
                    cur = math.atan2(pr['vy'], pr['vx'])
                    want = math.atan2(tgt.y - pr['y'], tgt.x - pr['x'])
                    cur += clamp(adiff(want, cur), -pr['homing'] * 3 * dt, pr['homing'] * 3 * dt)
                    pr['vx'], pr['vy'] = math.cos(cur) * sp, math.sin(cur) * sp
            pr['x'] += pr['vx'] * dt
            pr['y'] += pr['vy'] * dt
            dead = pr['life'] <= 0
            if pr.get('big') and self.tick_n % 3 == 0:
                self.break_area(pr['x'], pr['y'], pr['r'] * 0.6, pr['dmg'] * 2)
            if not dead and not pr.get('big') and self.gm.is_solid(int(pr['x'] // TILE), int(pr['y'] // TILE)) \
                    and self.gm.tile(int(pr['x'] // TILE), int(pr['y'] // TILE)) != T_CLIFF:     # por encima de los escalones, sí
                t = self.gm.tile(int(pr['x'] // TILE), int(pr['y'] // TILE))
                if pr['team'] == 'p':
                    self.break_area(pr['x'], pr['y'], 6, pr['dmg'])
                if pr.get('ret') is not None:
                    pr['ret'] = min(pr['ret'], 0)
                elif t != T_DEEP:
                    dead = True
            if not dead and pr['team'] == 'e' and refl:
                for h in refl:
                    if (h['x'] - pr['x']) ** 2 + (h['y'] - pr['y']) ** 2 < h['r'] ** 2 and h['owner'] in self.players:
                        pr['team'], pr['owner'] = 'p', h['owner']
                        pr['vx'], pr['vy'] = -pr['vx'] * 1.3, -pr['vy'] * 1.3
                        pr['dmg'] *= 0.12
                        pr['hit'] = set()
                        pr['pierce'] = 0
                        pr['homing'] = 0
                        pr['life'] = max(pr['life'], 1.2)
                        self.ev('spark', int(pr['x']), int(pr['y']))
                        break
            if not dead and pr['team'] == 'e' and domes:
                for h in domes:
                    if (h['x'] - pr['x']) ** 2 + (h['y'] - pr['y']) ** 2 < h['r'] ** 2:
                        dead = True
                        self.ev('spark', int(pr['x']), int(pr['y']))
                        pr['boom'] = 0
                        break
            if not dead:
                if pr['team'] == 'p':
                    owner = self.players.get(pr['owner'])
                    if owner is None:
                        dead = True
                    else:
                        for e in self.hostiles_of_player(owner, pr['x'], pr['y'], pr['r']):
                            if id(e) in pr['hit']:
                                continue
                            pr['hit'].add(id(e))
                            if pr['boom']:
                                dead = True
                                break
                            ang = math.atan2(pr['vy'], pr['vx'])
                            far = math.hypot(e.x - pr['ox'], e.y - pr['oy'])
                            hp0 = e.hp
                            self.player_hit(owner, e, pr['dmg'], pr['elem'], ang, 90)
                            if pr.get('drain') and e.hp < hp0:
                                self.heal(owner, (hp0 - max(0, e.hp)) * pr['drain'])      # el hechizo de las sanguijuelas
                                self.ev('jdrain', int(e.x), int(e.y), int(owner.x), int(owner.y))
                            if pr.get('mark') and isinstance(e, Ent):
                                e.status['mark'] = [8.0, 0]
                            if pr['pierce'] <= 0:
                                dead = True
                                break
                            pr['pierce'] -= 1
                else:
                    for v in self.victims_of_enemy(pr['x'], pr['y'], pr['r']):
                        if isinstance(v, Player) and v.iframe > 0:
                            continue
                        ang = math.atan2(pr['vy'], pr['vx'])
                        src = self.ents.get(pr['owner'])
                        if isinstance(v, Player) and 'espejo' in v.relics and self.rnd.random() < 0.25:
                            pr['team'], pr['owner'] = 'p', v.id
                            pr['vx'], pr['vy'] = -pr['vx'] * 1.2, -pr['vy'] * 1.2
                            pr['dmg'] = self.skill_base(v) * 1.2 / v.stats['dmg']
                            pr['hit'], pr['pierce'], pr['homing'] = set(), 0, 0
                            pr['life'] = max(pr['life'], 1.2)
                            self.ev('spark', int(pr['x']), int(pr['y']))
                            break
                        if isinstance(v, Player):
                            got = self.hurt_player(v, pr['dmg'], pr['elem'], src, math.cos(ang) * 120, math.sin(ang) * 120)
                            if pr.get('slow'):
                                v.status['slow'] = [2.0, 0.5]
                            if pr.get('drain') and got and src is not None and src.alive:
                                # una sanguijuela de Senén: lo que te chupa se lo da a él (server_sanguijuela.py)
                                src.hp = min(src.mhp, src.hp + got * pr['drain'])
                                self.ev('jdrain', int(v.x), int(v.y), int(src.x), int(src.y))
                        else:
                            v.hp -= pr['dmg']
                            if v.hp <= 0:
                                v.alive = False
                        dead = True
                        break
            if dead:
                if pr['boom']:
                    self.ev('boom', int(pr['x']), int(pr['y']), pr['boom'], pr['elem'] or 'fuego')
                    if pr['team'] == 'p':
                        owner = self.players.get(pr['owner'])
                        if owner:
                            for e in self.hostiles_of_player(owner, pr['x'], pr['y'], pr['boom']):
                                self.player_hit(owner, e, pr['dmg'], pr['elem'], math.atan2(e.y - pr['y'], e.x - pr['x']), 160, no_chain=True)
                elif not pr.get('quiet'):
                    self.ev('phit', int(pr['x']), int(pr['y']), pr['kind'])
            else:
                keep.append(pr)
        self.projs = keep

    # ------------------------------------------------------------ peligros
    def update_hazards(self, dt):
        keep = []
        for h in self.hazards:
            k = h['k']
            alive = True
            if k == 'circle':
                h['t'] -= dt
                if h['t'] <= 0:
                    alive = False
                    if h.get('root'):
                        self.ev('jroots', int(h['x']), int(h['y']), int(h['r']))
                    elif h.get('grave'):
                        self.ev('jfosa', int(h['x']), int(h['y']), int(h['r']))     # Osric: la fosa se abre (server_osric)
                    if h.get('vis'):
                        pass
                    elif h['team'] == 'e':
                        if h['dmg'] > 0:
                            self.break_area(h['x'], h['y'], h['r'], h['dmg'] * 3)
                            src = self.ents.get(h['owner']) if h['owner'] else None
                            for v in self.victims_of_enemy(h['x'], h['y'], h['r']):
                                ang = math.atan2(v.y - h['y'], v.x - h['x'])
                                if isinstance(v, Player):
                                    self.hurt_player(v, h['dmg'], h['elem'], src, math.cos(ang) * 260, math.sin(ang) * 260)
                                else:
                                    v.hp -= h['dmg']
                                    if v.hp <= 0:
                                        v.alive = False
                        self.ev('boom', int(h['x']), int(h['y']), h['r'], h['elem'] or 'roca')
                    else:
                        owner = self.players.get(h['owner'])
                        self.ev('boom', int(h['x']), int(h['y']), h['r'], h['elem'] or 'fuego')
                        if h.get('sky'):
                            self.ev('sky', h['x'], h['y'])
                        self.break_area(h['x'], h['y'], h['r'], h['dmg'])
                        if h.get('meteor'):
                            self.ev('shake', h['x'], h['y'], 16)
                        if owner:
                            for e in self.hostiles_of_player(owner, h['x'], h['y'], h['r']):
                                self.player_hit(owner, e, h['dmg'] / owner.stats['dmg'], h['elem'],
                                                math.atan2(e.y - h['y'], e.x - h['x']), 300, stun=0.6, no_chain=True)
                    if h.get('after'):
                        keep.append(h['after'])
            elif k == 'ring':
                h['r'] += h['spd'] * dt
                if h['r'] > h['maxr']:
                    alive = False
                else:
                    if h['team'] == 'e':
                        src = self.ents.get(h['owner'])
                        for v in self.victims_of_enemy(h['x'], h['y'], h['r'] + h['w'] / 2):
                            dd = math.hypot(v.x - h['x'], v.y - h['y'])
                            if abs(dd - h['r']) < h['w'] / 2 + 10 and id(v) not in h['hit']:
                                h['hit'].add(id(v))
                                ang = math.atan2(v.y - h['y'], v.x - h['x'])
                                if isinstance(v, Player):
                                    self.hurt_player(v, h['dmg'], h['elem'], src, math.cos(ang) * 300, math.sin(ang) * 300)
                    else:
                        owner = self.players.get(h['owner'])
                        if owner:
                            for e in self.hostiles_of_player(owner, h['x'], h['y'], h['r'] + h['w'] / 2):
                                dd = math.hypot(e.x - h['x'], e.y - h['y'])
                                if abs(dd - h['r']) < h['w'] / 2 + e.r and id(e) not in h['hit']:
                                    h['hit'].add(id(e))
                                    self.player_hit(owner, e, h['dmg'], h['elem'], math.atan2(e.y - h['y'], e.x - h['x']), 200, no_chain=True)
            elif k == 'beam' and h.get('team') == 'p':
                owner = self.players.get(h['owner'])
                h['dur'] -= dt
                if not owner or not owner.alive or h['dur'] <= 0:
                    alive = False
                else:
                    h['x'], h['y'] = owner.x, owner.y
                    h['a'] = owner.aim
                    h['tick'] -= dt
                    if h['tick'] <= 0:
                        h['tick'] = h['tk']
                        for e in self.line_targets(owner, h['x'], h['y'], h['a'], h['len'], h['w']):
                            self.player_hit(owner, e, h['dmg'], h['elem'], h['a'], 30, no_chain=True)
            elif k == 'orbit':
                owner = self.players.get(h['owner'])
                h['dur'] -= dt
                if not owner or owner.dead or h['dur'] <= 0:
                    alive = False
                else:
                    h['x'], h['y'] = owner.x, owner.y
                    h['ang'] += h['spd'] * dt
                    for i in range(h['n']):
                        oa = h['ang'] + i / h['n'] * TAU
                        ox, oy = h['x'] + math.cos(oa) * h['r'], h['y'] + math.sin(oa) * h['r']
                        for e in self.hostiles_of_player(owner, ox, oy, 16):
                            if self.time - h['hit'].get(id(e), -9) > 0.4:
                                h['hit'][id(e)] = self.time
                                self.player_hit(owner, e, h['dmg'], h['elem'], oa + math.pi / 2, 140, no_chain=True)
            elif k == 'mine':
                owner = self.players.get(h['owner'])
                h['dur'] -= dt
                h['arm'] -= dt
                if h['dur'] <= 0 or not owner:
                    alive = False
                elif h['arm'] <= 0 and self.hostiles_of_player(owner, h['x'], h['y'], 42):
                    alive = False
                    self.ev('boom', int(h['x']), int(h['y']), h['r'], h['elem'] or 'fuego')
                    for e in self.hostiles_of_player(owner, h['x'], h['y'], h['r']):
                        self.player_hit(owner, e, h['dmg'], h['elem'] or 'fuego', math.atan2(e.y - h['y'], e.x - h['x']), 320, stun=0.5, no_chain=True)
            elif k == 'beam':
                if h.get('follow') in self.ents:
                    f = self.ents[h['follow']]
                    h['x'], h['y'] = f.x, f.y
                elif h.get('follow'):
                    alive = False
                if h['warn'] > 0:
                    h['warn'] -= dt
                    h['a'] += h['rot'] * dt * 0.25
                else:
                    h['dur'] -= dt
                    h['a'] += h['rot'] * dt
                    if h['dur'] <= 0:
                        alive = False
                    ca, sa = math.cos(h['a']), math.sin(h['a'])
                    for p in self.plist():
                        if not p.alive:
                            continue
                        rx, ry = p.x - h['x'], p.y - h['y']
                        along = rx * ca + ry * sa
                        perp = abs(-rx * sa + ry * ca)
                        if 0 < along < h['len'] and perp < h['w'] / 2 + p.r:
                            last = h['hit'].get(p.id, -9)
                            if self.time - last > 0.35:
                                h['hit'][p.id] = self.time
                                src = self.ents.get(h.get('follow'))
                                self.hurt_player(p, h['dmg'], h['elem'], src, -sa * 120, ca * 120)
            elif k == 'field':
                h['dur'] -= dt
                if h['dur'] <= 0:
                    alive = False
                if h.get('fp'):
                    o = self.players.get(h['owner'])
                    if o:
                        h['x'], h['y'] = o.x, o.y
                h['tick'] -= dt
                if h['tick'] <= 0:
                    h['tick'] = 0.25
                    kd = h['kind']
                    if h['team'] == 'p':
                        owner = self.players.get(h['owner'])
                        if owner and kd == 'rayos':
                            c = self.hostiles_of_player(owner, h['x'], h['y'], h['r'])
                            if c:
                                e = self.rnd.choice(c)
                                self.ev('sky', e.x, e.y)
                                self.player_hit(owner, e, h['dmg'] / owner.stats['dmg'], 'rayo', 0, 60, stun=0.3, no_chain=True)
                        elif owner and kd == 'vortice':
                            for e in self.hostiles_of_player(owner, h['x'], h['y'], h['r']):
                                if isinstance(e, Ent) and not e.boss and e.d.get('ai') != 'dummy':
                                    dx, dy = h['x'] - e.x, h['y'] - e.y
                                    d = math.hypot(dx, dy) + 1e-6
                                    e.vx += dx / d * 300
                                    e.vy += dy / d * 300
                        elif owner:
                            if h.get('pull'):
                                for e in self.hostiles_of_player(owner, h['x'], h['y'], h['r']):
                                    if isinstance(e, Ent) and not e.boss and e.d.get('ai') != 'dummy':
                                        dx, dy = h['x'] - e.x, h['y'] - e.y
                                        d = math.hypot(dx, dy) + 1e-6
                                        e.vx += dx / d * min(380, d * 3)
                                        e.vy += dy / d * min(380, d * 3)
                            if h['dps'] > 0:
                                for e in self.hostiles_of_player(owner, h['x'], h['y'], h['r']):
                                    self.player_hit(owner, e, h['dps'] * 0.25 / owner.stats['dmg'], h['elem'], 0, 0, no_chain=True)
                                    if h.get('frost') and isinstance(e, Ent) and e.alive:
                                        e.status['frost'] = [0.5, h['frost']]       # la cera de la Santa: pegado al suelo
                                    if h.get('pct') and isinstance(e, Ent) and e.alive and e.d.get('ai') != 'dummy':
                                        e.hp -= e.mhp * h['pct'] * (0.15 if e.boss else 1)
                                        if e.hp <= 0:
                                            self.hurt_ent(e, 1, '', owner)
                            if h.get('heal'):
                                for q in self.plist():
                                    if (q is owner or self.coop()) and (q.x - h['x']) ** 2 + (q.y - h['y']) ** 2 < h['r'] ** 2:
                                        self.heal(q, q.mhp * h['heal'] * 0.25, show=False, src=owner)
                    else:
                        if kd == 'vortice':
                            for p in self.plist():
                                if p.alive:
                                    dx, dy = h['x'] - p.x, h['y'] - p.y
                                    d = math.hypot(dx, dy) + 1e-6
                                    if d < h['r']:
                                        p.pev.append(['kb', round(dx / d * 420), round(dy / d * 420)])
                        elif kd == 'estandarte':
                            for a_ in self.near_ents(h['x'], h['y'], h['r'], 'e'):
                                a_.status['rally'] = [1.0, 0]
                        elif h['dps'] > 0:
                            for v in self.victims_of_enemy(h['x'], h['y'], h['r']):
                                if isinstance(v, Player):
                                    self.hurt_player(v, h['dps'] * 0.25, h['elem'], None)
                                    if h.get('slow') and v.alive:
                                        v.status['slow'] = [0.5, h['slow']]
            elif k in ('line', 'arc'):
                h['t'] -= dt
                if h.get('follow') in self.ents:
                    f = self.ents[h['follow']]
                    h['x'], h['y'] = f.x, f.y
                if h['t'] <= 0:
                    alive = False
                    if k == 'line' and h.get('dmg'):
                        ca, sa = math.cos(h['a']), math.sin(h['a'])
                        src = self.ents.get(h.get('owner'))
                        self.ev('lblast', int(h['x']), int(h['y']), round(h['a'], 3), int(h['len']), int(h['w']), h.get('elem', ''),
                                1 if h.get('sword') else 2 if h.get('tent') else 3 if h.get('bolt') else 4 if h.get('iai') else 0)
                        for p in self.plist():
                            rx, ry = p.x - h['x'], p.y - h['y']
                            along = rx * ca + ry * sa
                            if 0 < along < h['len'] and abs(-rx * sa + ry * ca) < h['w'] / 2 + p.r:
                                self.hurt_player(p, h['dmg'], h.get('elem', ''), src, -sa * 200, ca * 200)
            if alive:
                keep.append(h)
        self.hazards = keep

    def update_loot(self, dt):
        pass

    # ------------------------------------------------------------ instantáneas
    def snapshot(self, p):
        R = 1150
        px_, py_ = p.x, p.y
        s = p.stats or self.calc_stats(p)
        me = {'id': p.id, 'hp': round(p.hp, 1), 'mhp': round(p.mhp), 'st': round(p.st, 1), 'mst': round(p.mst), 'lvl': p.lvl, 'ru': p.runes,
              'fl': p.flasks, 'mfl': p.mflasks, 'ws': p.weapons, 'sl': p.slot, 'ta': p.tals, 'qc': round(p.q_cd, 2), 'qm': round(p.q_max, 2),
              'ug': round(p.ult, 1), 'spd': round(s['spd'], 1), 'dn': p.downed, 'dt': round(p.down_t, 1), 'dead': p.dead,
              'rt': round(p.resp_t, 1) if p.resp_t < 900 else -1, 'bf': {k: round(v, 1) for k, v in p.buffs.items()},
              'stt': {k: round(v[0], 1) for k, v in p.status.items()}, 'cost': lvl_cost(p.lvl), 'ev': p.pev, 'rv': round(p.revive, 2),
              'inv': p.inv > 0, 'sc': p.score, 'k': p.kills, 'tq': p.tp_seq, 'ifr': p.iframe > 0, 'stats': {k: round(v, 3) for k, v in s.items()},
              'ch': sorted(p.churches), 'ac': round(p.art_cd, 2), 'am': round(p.art_max, 2), 'drop': p.dropping,
              'dropt': round(p.drop_t if self.phase_name != 'caida' else self.phase_t, 1), 'parry': p.parry > 0, 'hub': self.hub,
              'mnt': p.mounted, 'hhp': round(p.horse_hp / max(1, p.mhp * 0.6), 2), 'hcd': round(p.horse_cd, 1),
              'tf': round(p.tf, 1), 'tfm': round(p.tf_m, 3), 'tfcd': round(p.tf_cd, 1), 'fz': round(p.frenzy, 2), 'arena': p.in_arena,
              'souls': p.ext.get('souls', 0), 'song': p.ext.get('song', -1), 'rel': p.relics, 'form': p.form if p.form_t > 0 else '',
              'formt': round(p.form_t, 1), 'csh': bool(p.ext.get('cshield'))}
        me.update(self.d_snap_me(p))
        if self.story:
            me.update(self.story_snap_me(p))
        p.pev = []
        pl = []
        for q in self.plist():
            w = q.weapons[q.slot]
            fl = (1 if q.downed else 0) | (2 if q.dead else 0) | (4 if q.inv > 0 else 0) | (8 if q.iframe > 0 else 0) | \
                 (16 if 'furia' in q.buffs else 0) | (32 if 'tormenta' in q.buffs else 0) | (64 if 'burn' in q.status else 0) | \
                 (128 if 'poison' in q.status else 0) | (256 if 'slow' in q.status else 0) | (512 if q.dropping else 0) | \
                 (1024 if q.parry > 0 else 0) | (2048 if q.mounted else 0) | (4096 if q.tf > 0 else 0)
            w = self.form_weapon(q) or w
            pl.append([q.id, round(q.x, 1), round(q.y, 1), round(q.aim, 2), int(q.hp), int(q.mhp), q.char, fl, w['c'] if w else 'punos',
                       w['r'] if w else 0, q.name, q.lvl, round(q.revive, 2), q.score, q.kills, w['e'] if w else '', q.skins.get(q.char, '')])
        en = []
        for e in self.ents.values():
            if not e.alive or abs(e.x - px_) > R + e.r or abs(e.y - py_) > R + e.r:
                continue
            st = {'idle': 0, 'chase': 0, 'windup': 1, 'recover': 2, 'charging': 3, 'burrowed': 4, 'emerging': 5}.get(e.state, 0)
            fl = (1 if e.elite else 0) | (2 if e.hidden else 0) | (4 if e.boss else 0) | (8 if 'frost' in e.status else 0) | \
                 (16 if 'burn' in e.status else 0) | (32 if 'poison' in e.status else 0) | (64 if 'mark' in e.status else 0) | \
                 (128 if e.team == 'p' else 0) | (256 if e.flash > 0 else 0) | (512 if 'stun' in e.status else 0) | (1024 if e.p2 else 0) | \
                 (2048 if (e.boss and e.awake) else 0) | (4096 if e.p3 else 0) | (8192 if e.guard > 0 else 0) | (16384 if 'rally' in e.status else 0) | (32768 if e.dormant else 0)
            row = [e.id, e.kind, round(e.x, 1), round(e.y, 1), int(e.hp), int(e.mhp), round(e.face, 2), st, fl, round(max(0, e.anim), 2), e.lvl] + self.d_snap_ent(e)
            if getattr(e, 'sb', False):
                # jefe de la historia: pose, avance de la pose (0..1) y su duración
                pose = J_POSE_STAG if 'stun' in e.status else e.pose
                row += [pose, round(min(1.0, (self.time - e.pt) / e.pdur), 2), round(e.pdur, 2)]
            en.append(row)
        pr = []
        for q in self.projs:
            if abs(q['x'] - px_) < R and abs(q['y'] - py_) < R:
                pr.append([q['id'], q['kind'], int(q['x']), int(q['y']), int(q['vx']), int(q['vy']), q['team'] == 'p'])
        hz = []
        RR = R + 700
        for h in self.hazards:
            if abs(h['x'] - px_) > RR or abs(h['y'] - py_) > RR:
                continue
            k = h['k']
            if k == 'circle':
                hz.append(['c', int(h['x']), int(h['y']), int(h['r']), round(1 - h['t'] / h['tt'], 2), h['elem'], h['team'] == 'p',
                           8 if h.get('vela') else 9 if h.get('wax') else 10 if h.get('agua') else 11 if h.get('arena') else 7 if h.get('root') or h.get('grave') else 1 if h.get('meteor') else 2 if h.get('pillar') else 3 if h.get('spike') else 4 if h.get('sky') else 5 if h.get('sword') else 6 if h.get('bolt') else 0])
            elif k == 'ring':
                hz.append(['r', int(h['x']), int(h['y']), int(h['r']), int(h['w']), h['elem'], h['team'] == 'p'])
            elif k == 'beam':
                hz.append(['b', int(h['x']), int(h['y']), round(h['a'], 3), int(h['len']), int(h['w']), 0 if h['warn'] > 0 else 1, h['elem'],
                           h.get('team') == 'p'])
            elif k == 'orbit':
                hz.append(['o', int(h['x']), int(h['y']), int(h['r']), h['n'], round(h['ang'], 2), h['vis']])
            elif k == 'mine':
                hz.append(['m', int(h['x']), int(h['y']), 1 if h['arm'] <= 0 else 0])
            elif k == 'field':
                hz.append(['f', int(h['x']), int(h['y']), int(h['r']), h['kind'], round(h['dur'], 1)])
            elif k == 'line':
                hz.append(['l', int(h['x']), int(h['y']), round(h['a'], 3), int(h['len']), int(h['w']), round(1 - h['t'] / h['tt'], 2),
                           1 if h.get('sword') else 2 if h.get('tent') else 3 if h.get('bolt') else 4 if h.get('iai') else 5 if h.get('star') else 0])
            elif k == 'arc':
                hz.append(['a', int(h['x']), int(h['y']), round(h['a'], 3), int(h['rng']), round(h['arc'], 2), round(1 - h['t'] / h['tt'], 2)])
        lo = []
        for lid, l in self.loot.items():
            if abs(l['x'] - px_) < R and abs(l['y'] - py_) < R:
                if l['k'] == 's':
                    if l['owner'] == p.id:
                        lo.append([lid, int(l['x']), int(l['y']), 's', l['amount']])
                else:
                    lo.append([lid, int(l['x']), int(l['y']), 'i', l['item']])
        evs = []
        for ev in self.events:
            t = ev[0]
            if t in ('note', 'banner', 'sw', 'lvl', 'skill', 'ult', 'pdie', 'runes', 'bossdie', 'p2', 'brk', 'tf', 'portal_open', 'collapse', 'blacksun', 'fintro', 'fphase'):
                if t == 'runes' and not self.coop():
                    pass
                evs.append(ev)
            elif len(ev) >= 3 and isinstance(ev[1], (int, float)) and isinstance(ev[2], (int, float)) and t not in ('ucast', 'form', 'song'):
                if abs(ev[1] - px_) < 1500 and abs(ev[2] - py_) < 1100:
                    evs.append(ev)
            else:
                evs.append(ev)
        ph = self.phase_name
        snap = {'t': 's', 'tm': round(self.time, 2), 'me': me, 'pl': pl, 'en': en, 'pr': pr, 'hz': hz, 'lo': lo, 'ev': evs,
                'sm': [round(v) for v in self.storm] + [ph, round(max(0, self.phase_t) if self.phase_t else 0), self.day],
                'op': sorted(self.opened)}
        if self.tick_n % 30 == 0 and self.merchants:
            snap['mc'] = [[m['id'], int(m['x']), int(m['y'])] for m in self.merchants]
            snap['smi'] = [[m['id'], int(m['x']), int(m['y'])] for m in getattr(self, 'smiths', ())]
            snap['wx'] = self.wx
        if self.tick_n % 15 == 0:
            fb = []
            for e in self.ents.values():
                if e.boss and e.dungeon is None:
                    fb.append([int(e.x), int(e.y), e.kind, 1 if (e.night or e.final) else 0])
            snap['fb'] = fb
        if self.gm.dungeons:
            dgs = self.dg_stage(p)
            if dgs:
                me['dgs'] = dgs
        if self.over:
            snap['over'] = self.over
            me['rs'] = p.rs
        if self.hub:
            snap['cfg'] = self.meta
        if ph == 'final' and self.night_boss in self.ents:
            fb_ = self.ents[self.night_boss]
            snap['fk'] = [fb_.kind, 2 if fb_.p3 else (1 if fb_.p2 else 0)]
        if self.portal:
            snap['portal'] = [int(self.portal[0]), int(self.portal[1])]
        if self.tick_n % 10 == 0 and not self.hub:
            snap['wv'] = self.d_snap_events()
            snap['dm'] = [self.pacts, self.nl]
            snap['zs'] = self.d_snap_zones()
            snap['nq'] = self.d_snap_quests()
        if self.monoliths and self.tick_n % 3 == 0:
            snap['mono'] = [[(i % self.gm.w) * TILE + 32, (i // self.gm.w) * TILE + 32] for cells, t_ in self.monoliths
                            for i in cells[::4] if self.gm.decor[i] == D_OBSIDIAN]
        elif not self.monoliths and self.tick_n % 3 == 0:
            snap['mono'] = []
        return snap


# =================================================================== servidor
class Server:
    """Gestiona conexiones, el santuario (lobby jugable) y la partida."""

    def __init__(self, host_name='Anfitrión', port=PORT, lan=True, story=False):
        self.listener = Listener(port) if lan else None
        self.bc = Broadcaster(host_name) if lan else None
        self.lan = lan
        self.host_name = host_name
        self.players = {}
        self.conns = {}
        self.pending = []
        self.next_pid = 1
        self.mode = 'coop'
        self.speed = 1.0
        self.acc = 0.0
        self.metas = {}
        self.final_choice = 'nocturnus'
        self.final_pool = ['nocturnus']
        self.host_pid = None
        self.paused = False
        self.pause_t = 0.0
        self.ip = local_ip() if lan else ''
        if story:
            self.enter_story(story if isinstance(story, int) and not isinstance(story, bool) else None)
        else:
            self.enter_hub()

    def add_local(self):
        a, b = LocalConn.pair()
        self.pending.append(a)
        return b

    def close(self):
        if self.state == 'story':
            self.world.story_save()
        if self.listener:
            self.listener.close()
        if self.bc:
            self.bc.close()

    def fresh_players(self):
        out = {}
        for pid, p in self.players.items():
            if p.connected:
                q = Player(pid, p.name, p.char)
                q.meta = dict(self.metas.get(pid, {}))
                q.relics, q.skins = list(p.relics), dict(p.skins)
                out[pid] = q
        return out

    def sync_meta(self):
        self.world.host_pid = self.host_pid
        self.world.meta = {'mode': self.mode, 'speed': self.speed, 'host': self.host_pid, 'ip': self.ip, 'lan': self.lan, 'final': self.final_choice,
                           'pacts': list(getattr(self, 'pacts', [])), 'nl': getattr(self, 'nl', 0),
                           'daily': daily_today() if getattr(self, 'daily', False) else ''}

    def welcome(self, pid):
        p = self.players.get(pid)
        w = {'t': 'welcome', 'id': pid, 'map': self.gm_net, 'mode': self.world.mode, 'speed': self.speed, 'hub': self.state == 'hub',
             'story': self.state == 'story'}
        if p:
            w['tq'] = p.tp_seq
            w['pos'] = [round(p.x, 1), round(p.y, 1)]
        return w

    def enter_hub(self):
        self.state = 'hub'
        self.gm = generate_hub()
        self.gm_net = self.gm.to_net()
        self.players = self.fresh_players()
        self.world = World(self.gm, 'coop', 1.0, self.players, hub=True)
        self.sync_meta()
        for pid, c in self.conns.items():
            c.send(self.welcome(pid))

    def enter_story(self, slot=None):
        import mundo
        import historia_guardado as hg
        if slot:
            hg.use_slot(slot)
        sv = hg.load()
        self.state = 'story'
        self.gm = mundo.BigMap(sv.get('mods'))
        self.gm_net = self.gm.to_net()
        self.players = self.fresh_players()
        self.world = World(self.gm, 'coop', 1.0, self.players)
        self.world.st_save = sv
        self.world.opened = set(int(c) for c in sv.get('opened', []) if isinstance(c, int))
        self.world.j_init(sv.get('bosses', []), sv.get('jseen', []))
        self.world.mg_init(sv.get('picked', []))
        self.world.ar_init()
        self.world.ca_init(sv.get('casas'))
        self.world.mol_init(sv.get('molino'))
        self.world.a2_init(sv.get('acto2'), sv.get('tilo', 0), sv.get('origen', False))
        self.world.cg_init(sv.get('castillo'))
        self.world.pe_init(sv.get('perrera'))
        self.world.ct_init(sv.get('catedral'))  # las rejas de la Catedral (catedral.py)
        self.world.hu_init(sv.get('hundida'))   # la marea y los atajos de la Ciudad hundida (hundida.py)
        self.world.de_init(sv.get('desierto'))   # Acto III: lo que has contado en el Desierto (desierto.py)
        self.world.at_init(sv.get('atajos'))     # las cancelas de los pasos (atajos.py)
        self.world.pu_load(sv)                  # los muertos siguen muertos (server_puestos)
        import os
        new = 'hecho' if os.environ.get('NOCTURNA_SIN_PROLOGO') else 'intro'
        self.world.pr_init(sv.get('pro') or (new if not sv.get('players') else 'hecho'), sv.get('pro_ck'))
        self.sync_meta()
        for pid, c in self.conns.items():
            c.send(self.welcome(pid))

    def start_game(self, progress=None):
        if getattr(self, 'daily', False):
            day = daily_today()
            self.gm = generate(daily_seed(day), progress)
            self.gm.d_cfg = {'pacts': daily_pacts(day), 'nl': 0, 'daily': day}
        else:
            self.gm = generate(random.randrange(1 << 30), progress)
            self.gm.d_cfg = {'pacts': list(getattr(self, 'pacts', [])), 'nl': getattr(self, 'nl', 0)}
        self.gm_net = self.gm.to_net()
        self.state = 'game'
        self.players = self.fresh_players()
        EXTRA_DROP[:] = sorted({c for m in self.metas.values() for c in (m.get('_weapons') or []) if c in NEW_WEAPONS})
        self.world = World(self.gm, self.mode, self.speed, self.players)
        self.world.final_choice = self.final_choice
        self.world.final_pool = list(self.final_pool)
        self.sync_meta()
        for pid, c in self.conns.items():
            c.send(self.welcome(pid))

    def update(self, dt, progress=None):
        if self.listener:
            for c, addr in self.listener.accept():
                self.pending.append(c)
        for c in list(self.pending):
            for m in c.recv():
                if m.get('t') == 'hello':
                    pid = self.next_pid
                    self.next_pid += 1
                    name = str(m.get('name', 'Jugador'))[:16] or 'Jugador'
                    ch = m.get('char') if m.get('char') in CHARACTERS else 'vanguardia'
                    p = Player(pid, name, ch)
                    if self.state == 'story':
                        self.world.story_set_sc(p, m.get('sc'))
                    self.players[pid] = p
                    self.conns[pid] = c
                    if self.host_pid is None:
                        self.host_pid = pid
                    self.sync_meta()
                    self.pending.remove(c)
                    c.send({'t': 'id', 'id': pid})
                    self.world.place_new_player(p)
                    if self.state in ('game', 'story'):
                        self.gm_net = self.gm.to_net()
                    c.send(self.welcome(pid))
                    self.world.note(f'{name} se ha unido', (160, 220, 255))
                    break
            if not c.alive and c in self.pending:
                self.pending.remove(c)
        for pid, c in list(self.conns.items()):
            p = self.players.get(pid)
            if p is None:
                continue
            for m in c.recv():
                t = m.get('t')
                if t == 'in':
                    self.world.handle_input(p, m)
                elif t == 'cfg' and pid == self.host_pid and self.state == 'hub':
                    if m.get('mode') in ('coop', 'pvp') and self.lan:
                        self.mode = m['mode']
                    if m.get('speed') in (0.6, 1.0, 1.5):
                        self.speed = m['speed']
                    if m.get('final') in FINALS or m.get('final') == 'azar':
                        self.final_choice = m['final']
                        pool = [k for k in (m.get('pool') or []) if k in FINALS]
                        self.final_pool = pool or ['nocturnus']
                    if isinstance(m.get('pacts'), list):
                        self.pacts = [k for k in m['pacts'] if k in PACTS][:len(PACTS)]
                    if isinstance(m.get('nl'), int):
                        self.nl = max(0, min(NOCHE_MAX, m['nl']))
                    if 'daily' in m:
                        self.daily = bool(m['daily'])
                    self.sync_meta()
                elif t == 'start' and pid == self.host_pid and self.state == 'hub':
                    self.start_game(progress)
                    return True
                elif t == 'tohub' and self.state == 'game' and self.world.over:
                    self.enter_hub()
                    return True
                elif t == 'meta':
                    self.metas[pid] = m.get('up', {}) if isinstance(m.get('up'), dict) else {}
                    self.world.set_meta(p, self.metas[pid])
                elif t == 'hubsel' and self.state == 'hub':
                    self.world.hub_select(p, m)
                elif t == 'pause':
                    if pid == self.host_pid or len(self.conns) == 1:
                        on = bool(m.get('on'))
                        if self.paused and not on:
                            self.acc = 0.0
                        self.paused = on
                elif t == 'chat':
                    self.world.note(f'{p.name}: {str(m.get("txt", ""))[:80]}', (220, 220, 255))
            c.flush()
            if not c.alive:
                p.connected = False
                del self.conns[pid]
                self.world.note(f'{p.name} se ha desconectado', (200, 200, 200))
                if self.state == 'hub':
                    self.players.pop(pid, None)
                if pid == self.host_pid:
                    self.host_pid = next(iter(self.conns), None)
                    self.paused = False
                self.sync_meta()
        if self.bc:
            self.bc.tick({'players': len(self.conns), 'state': self.state, 'mode': self.mode})
        if self.paused and self.world and not self.world.over:
            self.pause_t -= dt
            if self.pause_t <= 0:
                self.pause_t = 0.25
                for pid, c in self.conns.items():
                    p = self.players.get(pid)
                    if p is not None and not c.congested():
                        snap = self.world.snapshot(p)
                        snap['paused'] = True
                        c.send(snap)
                self.world.events = []
            return False
        self.acc += min(dt, 0.25)
        stepped = False
        while self.acc >= TICK:
            self.acc -= TICK
            try:
                if not self.world.over:
                    self.world.step(TICK)
                stepped = True
                for pid, c in self.conns.items():
                    p = self.players.get(pid)
                    if p is None or c.congested():
                        continue
                    snap = self.world.snapshot(p)
                    snap['paused'] = False
                    c.send(snap)
            except Exception:
                srv_log_error()
            self.world.events = []
        return stepped


def run_dedicated(name='Servidor', mode='coop'):
    """Servidor sin ventana: python main.py --servidor"""
    import os
    os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
    import pygame
    pygame.init()
    srv = Server(name)
    srv.mode = mode
    print(f'Servidor Nocturna escuchando en el puerto {PORT}. El primer jugador en entrar es el anfitrión.')
    last = time.time()
    while True:
        now = time.time()
        dt = now - last
        last = now
        srv.update(dt, progress=print)
        time.sleep(0.004)
