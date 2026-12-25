# -*- coding: utf-8 -*-
"""Cliente: predicción de movimiento, renderizado del mundo, efectos e interfaz."""
import math
import random
import time
import pygame
import corrupcion as CO
from data import *
from worldgen import GameMap, move_circle
import gfx
import gfx_ext
import gfx34
import ajustes
import ui
from client_meta import MetaUI
from client_finals import FinalsFX
from client_ext import ExtUI, EXT_EVENTS
from client_dungeon import DungeonFX
from client_ambient import AmbientFX
import client_anim
from client_anim import AnimFX
from client_menus import MenusUI
from client_d import DClient, D_EVENTS, cons_icon
from client_story import StoryUI
from client_jefes import JefesUI
from client_magia import MagiaUI
from client_armas import ArmasUI
from client_prologo import PrologoUI
from client_hud import HudUI
from client_casas import CasasUI
from client_vecinos import VecinosUI  # noqa: E402
from client_hogar import HogarUI  # noqa: E402
from client_muerte import MuerteUI  # noqa: E402
from client_molino import MolinoUI  # noqa: E402
from client_castillo import CastilloUI  # noqa: E402
from client_atajos import AtajosUI  # noqa: E402
from client_ebano import EbanoUI  # noqa: E402
from client_sitios import SitiosUI  # noqa: E402
from client_ecos import EcosUI  # noqa: E402
from client_escritos import EscritosUI  # noqa: E402
from client_caras import CarasUI  # noqa: E402
from client_llama import LlamaUI  # noqa: E402
from client_sanguijuela import SanguijuelaUI  # noqa: E402
from client_osric import OsricUI  # noqa: E402
from client_desierto import DesiertoUI  # noqa: E402
from client_zahir import ZahirUI  # noqa: E402
from client_bastian import BastianUI  # noqa: E402
from client_reina import ReinaUI  # noqa: E402
from client_ilse import IlseUI  # noqa: E402
from client_catedral import CatedralUI  # noqa: E402
from client_hundida import HundidaUI  # noqa: E402
from client_misiones import MisionesUI  # noqa: E402
from client_perrera import PerreraUI  # noqa: E402
from client_dones import DonesUI  # noqa: E402
from mando import PAD  # noqa: E402
import heroe
from sfx import ELEM_SFX
from contenido_d import tal_pair, TAL_FAMILIES
from gfx import shade, mix, add_glow, glow, shadow, pt, epoly, max_glow, puff

TAU = math.tau
W, H = 1280, 720
GOLD = (214, 182, 110)
PANEL = (12, 11, 18, 200)


def ease(p):
    return 1 - (1 - p) ** 3


def adiff(a, b):
    return (a - b + math.pi) % TAU - math.pi


# =================================================================== texto
class Fonts:
    def __init__(self):
        import pygame.sysfont as sf
        serif = sf.match_font('dejavuserif,notoserif,liberationserif,freeserif,georgia,timesnewroman')
        sans = sf.match_font('dejavusans,notosans,liberationsans,freesans,arial,segoeui')
        bold = sf.match_font('dejavusans,notosans,liberationsans,arial,segoeui', bold=True) or sans
        mk = lambda path, size: pygame.font.Font(path, size)
        self.f = {
            'title': mk(serif, 64), 'banner': mk(serif, 54), 'big': mk(serif, 34), 'med': mk(serif, 24), 'ui': mk(sans, 17),
            'small': mk(sans, 14), 'tiny': mk(sans, 12), 'dmg': mk(bold, 17), 'dmgc': mk(bold, 24), 'uib': mk(bold, 17), 'sub': mk(serif, 22),
            'reg': mk(serif, 19),
        }
        self.cache = {}
        # fuente de respaldo para símbolos (✓ ★ ◆ ✚...) si la principal no los tiene
        self.fb_path = self._find_symbol_font(sf)
        self.fb = {}
        self.missing = {}

    @staticmethod
    def _find_symbol_font(sf):
        import glob
        cands = []
        for name in ('dejavusans', 'notosanssymbols2', 'notosanssymbols', 'symbola', 'adwaitamono', 'adwaitasans', 'notosanscjkjp'):
            p_ = sf.match_font(name)
            if p_:
                cands.append(p_)
        for pat in ('DejaVuSans.ttf', 'NotoSansSymbols2-Regular.ttf', 'Symbola*.ttf', 'AdwaitaMono-Regular.ttf', 'AdwaitaSans-Regular.ttf',
                    'NotoSansCJK-Regular.ttc'):
            cands += glob.glob('/usr/share/fonts/**/' + pat, recursive=True)
        for p_ in cands:
            try:
                f = pygame.font.Font(p_, 14)
                nd = f.metrics('\U0010fffd')[0]
                if all(f.metrics(c)[0] != nd for c in '✓★◆✚'):
                    return p_
            except (pygame.error, OSError, TypeError, IndexError):
                continue
        return None

    def _lacks(self, key, ch):
        if ord(ch) < 0x2000:
            return False
        mk = (key, ch)
        m = self.missing.get(mk)
        if m is None:
            f = self.f[key]
            try:
                m = f.metrics(ch)[0] == f.metrics('\U0010fffd')[0]
            except (pygame.error, TypeError, IndexError):
                m = False
            self.missing[mk] = m
        return m

    def _render(self, key, text, col):
        f = self.f[key]
        if not self.fb_path or not any(self._lacks(key, c) for c in text):
            return f.render(text, True, col)
        fb = self.fb.get(key)
        if fb is None:
            fb = self.fb[key] = pygame.font.Font(self.fb_path, f.get_height() - 3)
        parts, cur, cur_fb = [], '', False
        for c in text:
            lack = self._lacks(key, c)
            if cur and lack != cur_fb:
                parts.append((cur, cur_fb))
                cur = ''
            cur += c
            cur_fb = lack
        if cur:
            parts.append((cur, cur_fb))
        imgs = [(fb if use_fb else f).render(t_, True, col) for t_, use_fb in parts]
        w = sum(i.get_width() for i in imgs)
        h = max(i.get_height() for i in imgs)
        out = pygame.Surface((w, h), pygame.SRCALPHA)
        x = 0
        for i in imgs:
            out.blit(i, (x, (h - i.get_height()) // 2))
            x += i.get_width()
        return out

    def r(self, key, text, col=(235, 230, 220), sh=True):
        k = (key, text, col, sh)
        s = self.cache.get(k)
        if s is None:
            f = self.f[key]
            fg = self._render(key, text, col)
            if sh:
                s = pygame.Surface((fg.get_width() + 2, fg.get_height() + 2), pygame.SRCALPHA)
                s.blit(self._render(key, text, (0, 0, 0)), (2, 2))
                s.blit(fg, (0, 0))
            else:
                s = fg
            if len(self.cache) > 1500:
                self.cache.clear()
            self.cache[k] = s
        return s

    def blit(self, surf, key, text, x, y, col=(235, 230, 220), anchor='tl', sh=True, alpha=None):
        s = self.r(key, text, col, sh)
        w, h = s.get_size()
        if anchor == 'c':
            x, y = x - w / 2, y - h / 2
        elif anchor == 'tc':
            x = x - w / 2
        elif anchor == 'tr':
            x = x - w
        elif anchor == 'bc':
            x, y = x - w / 2, y - h
        elif anchor == 'ml':
            y = y - h / 2
        elif anchor == 'mr':
            x, y = x - w, y - h / 2
        if alpha is not None and alpha < 255:
            s = s.copy()
            s.set_alpha(int(max(0, alpha)))
        surf.blit(s, (x, y))
        return w, h


from ui import panel  # noqa: E402  (estilo común de todos los menús)


def wrap(text, font, maxw):
    words = text.split()
    lines, cur = [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if font.size(t)[0] > maxw and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


# =================================================================== partículas
class Particles:
    def __init__(self):
        self.p = []

    def add(self, x, y, vx, vy, life, size, col, kind=0, grav=0.0, drag=0.0):
        if len(self.p) < 2200:
            self.p.append([x, y, vx, vy, life, life, size, col, kind, grav, drag])

    def burst(self, x, y, n, col, spd=150, life=0.6, size=3, kind=0, grav=0.0, drag=2.0, rnd=random):
        for _ in range(n):
            a = rnd.random() * TAU
            v = rnd.uniform(0.2, 1) * spd
            self.add(x, y, math.cos(a) * v, math.sin(a) * v, rnd.uniform(0.5, 1) * life, rnd.uniform(0.6, 1.2) * size, col, kind, grav, drag)

    def update(self, dt):
        keep = []
        for q in self.p:
            q[4] -= dt
            if q[4] <= 0:
                continue
            if q[10]:
                k = max(0.0, 1 - q[10] * dt)
                q[2] *= k
                q[3] *= k
            q[3] += q[9] * dt
            q[0] += q[2] * dt
            q[1] += q[3] * dt
            keep.append(q)
        self.p = keep

    def draw(self, s, ox, oy, glow_pass=False):
        for x, y, vx, vy, life, ml, size, col, kind, g, d in self.p:
            sx, sy = x - ox, y - oy
            if sx < -60 or sy < -60 or sx > W + 60 or sy > H + 60:
                continue
            f = life / ml
            if kind == 1:
                if glow_pass:
                    add_glow(s, sx, sy, size * (0.5 + f), shade(col, f))
            elif not glow_pass:
                if kind == 0:
                    r = size * (0.3 + 0.7 * f)
                    if r >= 1:
                        pygame.draw.circle(s, col, (sx, sy), r)
                    else:
                        s.set_at((int(sx), int(sy)), col)
                elif kind == 2:
                    pygame.draw.line(s, col, (sx, sy), (sx - vx * 0.03, sy - vy * 0.03), max(1, int(size * f)))
                elif kind == 3:
                    puff(s, sx, sy, size * (1.7 - f), col, 150 * f)


# =================================================================== vistas
class View:
    __slots__ = ('x', 'y', 'tx', 'ty', 'd', 'face', 'seen', 'mv', 'lx', 'ly', 'mang', 'hit', 'hdir')

    def __init__(self, x, y, d):
        self.x = self.tx = x
        self.y = self.ty = y
        self.lx, self.ly = x, y
        self.d = d
        self.face = 0.0
        self.seen = 0
        self.mv = 0.0
        self.mang = 0.0
        self.hit = -9.0
        self.hdir = 0.0


# =================================================================== cliente
class GameClient(MetaUI, FinalsFX, ExtUI, DungeonFX, AmbientFX, AnimFX, MenusUI, DClient, StoryUI, JefesUI, MagiaUI, ArmasUI, PrologoUI, HudUI, CasasUI,
                 VecinosUI, HogarUI, MuerteUI, MolinoUI, CastilloUI, AtajosUI, EbanoUI, MisionesUI,
                 PerreraUI, DonesUI, SitiosUI, EcosUI, EscritosUI, CarasUI, LlamaUI,
                 SanguijuelaUI, OsricUI, BastianUI, IlseUI, ReinaUI, CatedralUI, HundidaUI, DesiertoUI, ZahirUI):
    def __init__(self, screen, conn, welcome, server, sfx, fonts, name, pre=None):
        self.screen = screen
        self.conn = conn
        self.server = server
        self.sfx = sfx
        self.F = fonts
        self.name = name
        self.myid = welcome['id']
        self.mode = welcome['mode']
        self.hub = welcome.get('hub', False)
        self.pre = list(pre or [])
        self.table_menu = False
        self.arsenal = None
        self.arsenal_rects = []
        self.shop = None
        self.merchants = []
        self.cine = None
        self.move_ang = 0.0
        self.corpses = []
        self.intro_anim = {}
        self.trans_anim = {}
        self.loot_seen = {}
        self.chest_t = {}
        self.decals = []
        self.portal = None
        self.srv_paused = False
        self.monos = []
        self.sflash = None
        self.prev_storm_r = 0
        self.land_t = 0.0
        self.drop_hover = None
        self.over_wait = False
        self.cfg = {}
        self.story = bool(welcome.get('story'))
        if welcome['map'].get('big'):
            import mundo
            self.gm = mundo.BigMap.from_net(welcome['map'])
        else:
            self.gm = GameMap.from_net(welcome['map'])
        self.terrain = gfx.Terrain(self.gm)
        self.me = {}
        self.px, self.py = welcome.get('pos') or self.gm.spawn
        self.tq = welcome.get('tq', 0)
        self.others = {}
        self.ents = {}
        self.projs = []
        self.proj_t = 0.0
        self.hz = []
        self.loot = []
        self.storm = [self.gm.spawn[0], self.gm.spawn[1], 99999, 0, 0, 0, 0, 0, 99999, 'explora', 0, 1]
        self.opened = set()
        self.fb = [[int(a[0]), int(a[1]), a[2], 0] for a in self.gm.arenas]
        self.parts = Particles()
        self.texts = []
        self.fx = []
        self.notes = []
        self.banners = []
        self.swings = {}
        self.t = 0.0
        self.camx, self.camy = self.px, self.py
        self.shake = 0.0
        self.kbx = self.kby = 0.0
        self.dash_t = 0.0
        self.dash_v = (0, 0)
        self.dash_tot = 0.0
        self.leap = False
        self.roll_t = 0.0
        self.roll_cd = 0.0
        self.roll_v = (0, 0)
        self.atk_slow = 0.0
        self.moving = False
        self.facing = 0.0
        self.pending_ev = []
        self.show_map = False
        self.show_inv = False
        self.show_help = True
        self.help_t = 0.0
        self.grace_menu = False
        self.st_looks = {}
        self.jf_init()
        self.sg_init()
        self.mg_ui_init()
        self.ar_ui_init()
        self.pr_ui_init()
        self.vc_ui_init()
        self.qs_init()
        self.ca_ui_init()
        self.md_init()
        PAD.ctx = self.pad_mode
        self.inv_reset()
        self._hero_lk = None
        self.pause = False
        self.over = None
        self.amb = [255.0, 255.0, 255.0]
        self.hp_trail = 1.0
        self.weather = []
        self.fog = []
        self.wtype = None
        self.ambient_init()
        self.anim_init()
        self.menus_init()
        self.dc_init()
        self.last_snap = time.time()
        self.alpha = pygame.Surface((W, H), pygame.SRCALPHA)
        self.light = pygame.Surface((W, H))
        self.storm_layer = pygame.Surface((W, H), pygame.SRCALPHA)
        self.vignette = self.make_vignette()
        self.red_vig = self.make_vignette((120, 0, 0), 200)
        self.portraits = {c: gfx.char_portrait(c, 64) for c in CHARACTERS}
        if self.story:
            self.story_client_init()
        else:
            self.build_minimap()
        self.lmb = self.rmb = False
        self.e_held = False
        self.exit = False
        self.mouse_world = (self.px, self.py)
        self.prefetch_q = []
        self.boss_seen = {}
        self.tomb = {}
        self.loot_items = {}
        self.rng = random.Random()
        self.sent_t = 0
        self.disconnected = False
        pygame.mouse.set_visible(False)
        self.ext_init()
        self.meta_init()
        self.finals_init()
        self.dungeon_init()
        if self.hub:
            self.show_help = False
            self.banner('BASTIÓN DEL CREPÚSCULO', 'Mesa Redonda: expedición · Héroes · Armería [B] · Custodio: mejoras · Gestas: logros')
        else:
            self.show_help = False
            if not self.story:      # la historia tiene su propia introducción (prólogo)
                self.cine = dict(kind='intro', x=0, y=0, title='NOCTURNA', sub='', lvl=2, t=0.0, dur=5.5)

    # ------------------------------------------------------------ recursos
    def make_vignette(self, col=(0, 0, 0), strength=150):
        s = pygame.Surface((W // 4, H // 4), pygame.SRCALPHA)
        cx, cy = W / 8, H / 8
        for y in range(H // 4):
            for x in range(W // 4):
                d = math.hypot((x - cx) / cx, (y - cy) / cy) / 1.41
                a = max(0.0, (d - 0.45) / 0.55) ** 1.6
                s.set_at((x, y), (*col, int(min(255, a * strength))))
        return pygame.transform.smoothscale(s, (W, H))

    def table_map(self):
        tm = getattr(self, '_tmap', None)
        if tm is None:
            tm = pygame.Surface((64, 64))
            tm.fill((210, 190, 140))
            r = random.Random(5)
            pts = [(32 + math.cos(i / 14 * TAU) * r.uniform(18, 27), 32 + math.sin(i / 14 * TAU) * r.uniform(18, 27)) for i in range(14)]
            pygame.draw.polygon(tm, (150, 170, 110), pts)
            pygame.draw.polygon(tm, (90, 70, 50), pts, 1)
            for i in range(6):
                pygame.draw.circle(tm, (170, 40, 40), (r.randint(16, 48), r.randint(16, 48)), 2)
            self._tmap = tm
        return tm

    def build_minimap(self):
        gm = self.gm
        buf = bytearray(gm.w * gm.h * 3)
        for i in range(gm.w * gm.h):
            c = TILE_COLORS[gm.tiles[i]]
            if gm.decor[i] in SOLID_DECOR:
                c = shade(c, 0.72)
            if gm.tiles[i] == T_DEEP:
                c = (16, 30, 58)
            buf[i * 3:i * 3 + 3] = bytes(c)
        s = pygame.image.frombytes(bytes(buf), (gm.w, gm.h), 'RGB')
        self.mm_full = s
        self.mm3 = pygame.transform.smoothscale(s, (gm.w * 3, gm.h * 3))
        sm_ = s.copy()
        for d in self.gm.dungeons:
            x0, y0, x1, y1 = d['box']
            pygame.draw.rect(sm_, (16, 30, 58), (x0 - 3, y0 - 3, x1 - x0 + 6, y1 - y0 + 6))
        self.big_map = pygame.transform.smoothscale(sm_.subsurface((0, 0, gm.w, gm.ih)), (640, 640))

    # ------------------------------------------------------------ eventos de UI
    def banner(self, title, sub='', dur=4.0):
        self.banners.append([title, sub, dur, dur])

    def notify(self, text, col=(240, 230, 210)):
        self.notes.append([text, col, 5.0])
        self.notes = self.notes[-6:]

    def float_text(self, x, y, text, col, key='dmg', vy=-50, life=1.0):
        if len(self.texts) < 120:
            self.texts.append([x, y, text, col, key, vy, life, life])

    # ------------------------------------------------------------ bucle
    def set_pause(self, on):
        if on and not self.pause:
            self.on_pause_open()
        self.pause = on
        self.conn.send({'t': 'pause', 'on': 1 if on else 0})
        self.conn.flush()
        self.lmb = self.rmb = False

    def frame(self, dt, events):
        frozen = self.srv_paused
        if not frozen:
            self.t += dt
        if self.server:
            self.server.update(dt, progress=self.loading_screen)
        for ev in events:
            self.handle_event(ev)
        if not frozen:
            self.update_local(dt)
        self.audio_update(dt)
        self.send_input()
        msgs = self.pre + self.conn.recv()
        self.pre = []
        for i, m in enumerate(msgs):
            if m.get('t') == 'welcome':
                return ('welcome', m, msgs[i + 1:])
            self.on_msg(m)
        if not self.conn.alive and not self.disconnected:
            self.disconnected = True
            self.banner('DESCONECTADO', 'Se ha perdido la conexión con el anfitrión', 6)
        if not self.srv_paused:
            self.update_views(dt)
            fdt = dt
            if self.fx_freeze > 0:
                self.fx_freeze -= dt
                fdt = dt * 0.12
            self.parts.update(fdt)
            self.update_fx(fdt)
            self.update_fintro()
            self.dungeon_update(dt)
        self.check_reward()
        self.draw(dt)
        if self.exit and self.pause:
            self.set_pause(False)
        if self.exit and self.story:
            self.story_save_map()
        return 'menu' if self.exit else None

    def loading_screen(self, text):
        self.screen.fill((8, 6, 14))
        self.F.blit(self.screen, 'big', text, W / 2, H / 2, (240, 220, 170), 'c')
        pygame.display.flip()
        pygame.event.pump()

    def handle_event(self, ev):
        if self.story and self.pr_intro:
            self.pr_intro_event(ev)
            return
        if self.story:
            self.pr_key(ev)
            if self.show_inv and self.inv_key(ev):
                return
        if self.pause and not self.over:
            self.pause_event(ev)
            return
        if self.story and ev.type == pygame.KEYDOWN and ev.key == pygame.K_j and self.qs_can_open():
            self.qs_toggle()                # el Diario (también desde el mapa)
            return
        if self.story and self.show_quest:
            if ev.type == pygame.KEYDOWN:
                self.qs_key(ev.key)
                if self.show_map:
                    self.show_quest = False
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self.qs_click(ev.pos)
            return
        if self.show_map and self.map_event(ev):
            return
        kb = self.kbnav_event(ev)
        if kb is True:
            return
        if kb is not None:
            ev = kb
        if self.me.get('drop'):
            self.drop_event(ev)
            return
        if self.table_menu:
            self.table_event(ev)
            return
        if self.metashop:
            self.metashop_event(ev)
            return
        if self.journal:
            self.journal_event(ev)
            return
        if self.vestidor or self.caliz:
            self.ext_event(ev)
            return
        if self.arsenal:
            self.arsenal_event(ev)
            return
        if self.shop:
            self.shop_event(ev)
            return
        if self.smith:
            self.smith_event(ev)
            return
        if self.obras_menu:
            self.obras_event(ev)
            return
        if self.npc_dlg:
            self.npc_event(ev)
            return
        if self.mg_mirla:
            self.mg_mirla_event(ev)
            return
        if self.ca_menu:
            self.ca_menu_event(ev)
            return
        if self.ar_smith:
            self.ar_smith_event(ev)
            return
        if self.hub and ev.type == pygame.KEYDOWN and ev.key == pygame.K_b and not self.over:
            self.open_arsenal('armas')
            return
        if ev.type == pygame.KEYDOWN:
            k = ev.key
            if self.over:
                if k in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                    self.conn.send({'t': 'tohub'})
                    self.conn.flush()
                    self.over_wait = True
                elif k == pygame.K_ESCAPE:
                    self.exit = True
                return
            if self.grace_menu and self.story:
                self.story_grace_key(k)
                return
            if self.grace_menu:
                if k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_l):
                    self.pending_ev.append('lvl')
                    self.sfx.play('ui')
                elif k in (pygame.K_ESCAPE, pygame.K_e):
                    self.grace_menu = False
                return
            if k == pygame.K_ESCAPE:
                if self.show_map or self.show_inv or self.show_help:
                    self.show_map = self.show_inv = self.show_help = False
                else:
                    self.set_pause(True)
            elif k == pygame.K_SPACE:
                self.try_roll()
            elif k == pygame.K_q:
                self.pending_ev.append('q')
            elif k == pygame.K_r:
                self.pending_ev.append('r')
            elif k == pygame.K_f:
                self.pending_ev.append('f')
            elif k == pygame.K_e:
                if self.story and self.jf_skip():                 # saltar la escena de presentación de un jefe
                    pass
                elif not (self.es_key_e() or self.ec_key_e() or self.ca_key_e() or self.vc_talk() or self.a2_key_e() or self.si_key_e()):   # libros, trofeos, vecinos y sitios: en el cliente
                    self.pending_ev.append('e')
            elif k in (pygame.K_1, pygame.K_c) and self.story and self.vc_dlg and self.vc_dlg.get('opt') and \
                    (k == pygame.K_1 or PAD.used):
                self.ca_choose(self.vc_dlg['opt'])
            elif k in (pygame.K_2, pygame.K_v) and self.story and self.vc_dlg and len(self.vc_dlg.get('opt') or ()) > 4 and \
                    (k == pygame.K_2 or PAD.used):
                self.a2_choose(self.vc_dlg['opt'], second=True)      # la segunda opción (II-f: Odo huye)
            elif k in (pygame.K_1, pygame.K_2, pygame.K_3) and not self.story:
                self.pending_ev.append('w' + str(k - pygame.K_0))
            elif k == pygame.K_c:
                self.pending_ev.append('art')
            elif k == pygame.K_v:
                self.pending_ev.append('mount')
            elif k == pygame.K_x:
                self.pending_ev.append('spell' if self.story else ['drop', self.me.get('sl', 0)])
            elif k == pygame.K_b and self.story:
                self.pending_ev.append('bf')
            elif k == pygame.K_4:
                self.pending_ev.append('cuse')
            elif k == pygame.K_5:
                self.pending_ev.append('cnext')
            elif k == pygame.K_g and self.story:
                self.pending_ev.append('don')            # el Don divino (dones.py)
            elif k == pygame.K_y and self.story:
                self.pending_ev.append('don2')           # el segundo Don
            elif k in (pygame.K_g, pygame.K_t, pygame.K_z):
                self.d_ping_key(k)
            elif k == pygame.K_m and not self.story:      # en la historia no hay mapa grande: solo el minimapa
                self.show_map = not self.show_map
                self.show_inv = False
            elif k == pygame.K_TAB:
                self.show_inv = not self.show_inv
                self.inv_cat = None
                self.show_map = False
            elif k == pygame.K_h:
                self.show_help = not self.show_help
                self.menu_t['help'] = self.t
        elif ev.type == pygame.MOUSEBUTTONDOWN:
            if ev.button == 1:
                self.lmb = True
                if self.show_inv and self.story:
                    self.inv_click(ev.pos)
                if self.grace_menu:
                    if self.story:
                        self.story_grace_click(ev.pos)
                    else:
                        self.grace_click(ev.pos)
            elif ev.button == 3:
                self.rmb = True
            elif ev.button == 2:
                self.pending_ev.append('art')
            elif ev.button in (4, 5) and self.show_inv and self.story:
                self.inv_wheel(1 if ev.button == 4 else -1)
            elif ev.button in (4, 5) and self.grace_menu and self.story:
                self.story_grace_wheel(1 if ev.button == 4 else -1)
            elif ev.button in (4, 5) and self.me:
                ws = self.me.get('ws', [])
                cur = self.me.get('sl', 0)
                for i in range(1, 4):
                    j = (cur + (i if ev.button == 5 else -i)) % 3
                    if j < len(ws) and ws[j]:
                        self.pending_ev.append('w' + str(j + 1))
                        break
        elif ev.type == pygame.MOUSEBUTTONUP:
            if ev.button == 1:
                self.lmb = False
            elif ev.button == 3:
                self.rmb = False

    def drop_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.drop_hover:
            self.pending_ev.append(['land', round(self.drop_hover[0]), round(self.drop_hover[1])])
            self.sfx.play('ui')
        elif (ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 3) or (ev.type == pygame.KEYDOWN and ev.key in (pygame.K_SPACE, pygame.K_RETURN)):
            if self.storm[11] > 1:
                self.pending_ev.append(['land'])
                self.sfx.play('ui')

    def open_arsenal(self, tab):
        if self.arsenal is None:
            self.arsenal = {'tab': tab, 'cat': CHARACTERS[self.me.get('char', 'vanguardia')]['weapon'], 'elem': '', 'rar': 2,
                            'slot': self.me.get('sl', 0), 'tal': list(TALISMANS)[0], 'tslot': 0, 'hover': None}
        else:
            self.arsenal['tab'] = tab
        self.lmb = self.rmb = False
        self.sfx.play('ui')

    def arsenal_event(self, ev):
        A = self.arsenal
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_ESCAPE, pygame.K_b, pygame.K_e):
                self.arsenal = None
            elif ev.key == pygame.K_TAB:
                tabs = ['personajes', 'armas', 'talismanes']
                A['tab'] = tabs[(tabs.index(A['tab']) + 1) % 3]
            elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.arsenal_action(('equip',))
            return
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for r, act in self.arsenal_rects:
                if pygame.Rect(r).collidepoint(ev.pos):
                    self.arsenal_action(act)
                    self.sfx.play('ui')
                    break

    def arsenal_action(self, act):
        A = self.arsenal
        k = act[0]
        if k == 'tab':
            A['tab'] = act[1]
        elif k == 'close':
            self.arsenal = None
        elif k == 'char':
            if act[1] not in self.save['chars']:
                import meta as _m
                self.notify(f"{CHARACTERS[act[1]]['name']} está bloqueado · {_m.char_unlock_hint(act[1])}", (255, 160, 160))
                return
            self.conn.send({'t': 'hubsel', 'char': act[1]})
        elif k in ('cat', 'elem', 'rar', 'slot', 'tal', 'tslot'):
            A[k] = act[1]
        elif k == 'equip':
            import meta as _m
            if A['tab'] == 'armas' and not _m.weapon_unlocked(self.save, A['cat']):
                if _m.buy_item(self.save, 'weapon', A['cat']):
                    self.notify(f"Arma desbloqueada: {WEAPON_CATS[A['cat']]['name']}", (255, 220, 130))
                    self.sfx.play('lvl', 0.7)
                    self.send_meta()
                else:
                    self.notify('Bloqueada · ' + _m.item_hint('weapon', A['cat']), (255, 160, 160))
                return
            if A['tab'] == 'armas':
                self.conn.send({'t': 'hubsel', 'weapon': A['cat'], 'elem': A['elem'], 'rar': A['rar'], 'slot': A['slot']})
            elif A['tab'] == 'talismanes':
                self.conn.send({'t': 'hubsel', 'tal': A['tal'], 'rar': A['rar'], 'slot': A['tslot']})
        elif k == 'cleartal':
            self.conn.send({'t': 'hubsel', 'clear_tals': 1})

    def draw_arsenal(self, s, me):
        A = self.arsenal
        F = self.F
        R = self.arsenal_rects = []
        mpos = pygame.mouse.get_pos()
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 170))
        s.blit(dim, (0, 0))
        x0, y0, w_, h_ = 70, 50, W - 140, H - 100
        panel(s, (x0, y0, w_, h_), 240)
        F.blit(s, 'big', 'Arsenal del Santuario', x0 + 20, y0 + 10, (255, 225, 160))
        F.blit(s, 'tiny', '[Tab] cambiar pestaña · [Enter] equipar · [Esc] cerrar', x0 + w_ - 16, y0 + 22, (160, 150, 140), 'tr')

        def button(rect, text, act, sel=False, col=(255, 240, 210), key='ui'):
            hov = pygame.Rect(rect).collidepoint(mpos)
            pygame.draw.rect(s, (55, 44, 30) if (sel or hov) else (20, 17, 24), rect)
            pygame.draw.rect(s, (255, 225, 150) if sel else (GOLD if hov else shade(GOLD, 0.55)), rect, 2 if sel else 1)
            if text:
                F.blit(s, key, text, rect[0] + rect[2] / 2, rect[1] + rect[3] / 2, col, 'c')
            R.append((rect, act))
            return hov

        for i, (tab, lab) in enumerate((('personajes', 'Personajes'), ('armas', 'Armas'), ('talismanes', 'Talismanes'))):
            button((x0 + 20 + i * 170, y0 + 60, 160, 36), lab, ('tab', tab), A['tab'] == tab, key='uib')
        cy0 = y0 + 112
        tab = A['tab']
        mych = me.get('char', 'vanguardia')
        if tab == 'personajes':
            hov_c = None
            for i, ch in enumerate(CHAR_ORDER):
                c = CHARACTERS[ch]
                r = (x0 + 20 + (i % 5) * 120, cy0 + (i // 5) * 150, 112, 142)
                if button(r, '', ('char', ch), ch == mych):
                    hov_c = ch
                if ch == mych:
                    add_glow(s, r[0] + 56, r[1] + 46, 45, shade(c['col'], 0.6))
                s.blit(pygame.transform.smoothscale(self.portraits[ch], (80, 80)), (r[0] + 16, r[1] + 4))
                F.blit(s, 'small', c['name'], r[0] + 56, r[1] + 92, (255, 235, 200) if ch == mych else (220, 210, 200), 'tc')
                F.blit(s, 'tiny', f"Vida {c['hp']} · Vel {c['spd']}", r[0] + 56, r[1] + 116, (180, 170, 160), 'tc')
                if ch not in self.save['chars']:
                    lk = pygame.Surface((112, 142), pygame.SRCALPHA)
                    lk.fill((0, 0, 0, 170))
                    s.blit(lk, (r[0], r[1]))
                    cx_, cy_ = r[0] + 56, r[1] + 48
                    pygame.draw.rect(s, (150, 140, 150), (cx_ - 12, cy_ - 6, 24, 20))
                    pygame.draw.arc(s, (150, 140, 150), (cx_ - 9, cy_ - 22, 18, 22), 0, math.pi, 3)
                    F.blit(s, 'tiny', 'BLOQUEADO', cx_, r[1] + 76, (230, 150, 150), 'tc')
            ch = hov_c or mych
            c = CHARACTERS[ch]
            dx = x0 + 640
            if ch not in self.save['chars']:
                import meta as _m
                F.blit(s, 'small', 'Bloqueado. ' + _m.char_unlock_hint(ch), dx, h_ + y0 - 62, (255, 160, 160))
            F.blit(s, 'med', c['name'], dx, cy0, (255, 225, 170))
            F.blit(s, 'small', c['title'], dx, cy0 + 32, (190, 180, 160))
            y = cy0 + 62
            for lab, (nm, desc, *rest) in (('Pasiva', c['passive']), ('Habilidad [Q]', c['skill']), ('Definitiva [R]', c['ult'])):
                F.blit(s, 'uib', f"{lab}: {nm}", dx, y, (240, 205, 140))
                y += 21
                for ln in wrap(desc, F.f['small'], w_ - 660):
                    F.blit(s, 'small', ln, dx + 8, y, (215, 210, 200))
                    y += 18
                y += 8
            wc = WEAPON_CATS[c['weapon']]
            F.blit(s, 'small', f"Arma inicial: {wc['name']}", dx, y + 4, (190, 200, 220))
            F.blit(s, 'small', 'Haz clic en un personaje para encarnarlo', dx, h_ + y0 - 40, (160, 210, 255))
        elif tab == 'armas':
            cats = list(RANDOM_CATS) + list(NEW_WEAPON_ORDER) + [u for u in UNIQUE_ORDER if u in self.save['uniq']]
            hov_cat = None
            import meta as _m
            for i, cat in enumerate(cats):
                r = (x0 + 20 + (i % 7) * 78, cy0 + (i // 7) * 76, 74, 72)
                uq = cat.startswith('u_')
                locked = not _m.weapon_unlocked(self.save, cat)
                if button(r, '', ('cat', cat), cat == A['cat']):
                    hov_cat = cat
                if uq:
                    add_glow(s, r[0] + 37, r[1] + 28, 26, shade(WEAPON_CATS[cat]['ucol'], 0.5))
                ic = gfx.weapon_icon(cat, 44, 4 if uq else A['rar'], '' if uq else (A['elem'] if cat == A['cat'] else ''))
                if locked:
                    ic = ic.copy()
                    ic.set_alpha(60)
                s.blit(ic, (r[0] + 15, r[1] + 3))
                if locked:
                    pygame.draw.rect(s, (160, 150, 160), (r[0] + 56, r[1] + 6, 10, 8))
                    pygame.draw.arc(s, (160, 150, 160), (r[0] + 57, r[1], 8, 10), 0, math.pi, 2)
                elif cat in NEW_WEAPONS:
                    pygame.draw.circle(s, (120, 255, 160), (r[0] + 64, r[1] + 8), 3)
                nm = WEAPON_CATS[cat]['name']
                F.blit(s, 'tiny', nm if len(nm) < 13 else nm[:11] + '.', r[0] + 37, r[1] + 53, (255, 200, 120) if uq else
                       ((150, 140, 140) if locked else (230, 220, 205)), 'tc')
            cat = A['cat']
            wc = WEAPON_CATS[cat]
            dx = x0 + 580
            preview = {'t': 'w', 'c': cat, 'n': '', 'r': A['rar'], 'd': wc['dmg'] * RARITY_MULT[A['rar']], 'e': A['elem'], 'a': []}
            if cat.startswith('u_'):
                import meta as _m
                preview = make_unique(None, cat)
            F.blit(s, 'med', wc['name'], dx, cy0 - 4, RARITY_COLORS[4] if cat.startswith('u_') else RARITY_COLORS[A['rar']])
            y = cy0 + 30
            for ln in item_lines(preview):
                F.blit(s, 'small', ln, dx, y, (215, 210, 200))
                y += 19
            y = max(y + 8, cy0 + 150)
            F.blit(s, 'uib', 'Rareza', dx, y, (240, 205, 140))
            for i in range(5):
                button((dx + i * 106, y + 22, 100, 30), RARITY_NAMES[i], ('rar', i), A['rar'] == i, RARITY_COLORS[i], 'small')
            y += 64
            F.blit(s, 'uib', 'Elemento', dx, y, (240, 205, 140))
            for i, el in enumerate([''] + ELEMENTS):
                lab = ELEM_NAMES.get(el, 'Ninguno')
                button((dx + (i % 4) * 132, y + 22 + (i // 4) * 36, 126, 30), lab, ('elem', el), A['elem'] == el, ELEM_COLORS.get(el, (255, 255, 255)), 'small')
            y += 100
            F.blit(s, 'uib', 'Ranura', dx, y, (240, 205, 140))
            for i in range(3):
                cur = me['ws'][i] if i < len(me['ws']) else None
                button((dx + i * 176, y + 22, 170, 30), f"{i + 1}: {cur['n'][:14] if cur else 'vacía'}", ('slot', i), A['slot'] == i, key='tiny')
            import meta as _m
            if _m.weapon_unlocked(self.save, A['cat']):
                button((dx, y + 70, 526, 44), f"Equipar en la ranura {A['slot'] + 1}  [Enter]", ('equip',), False, (255, 240, 200), 'uib')
            else:
                button((dx, y + 70, 526, 44), 'Desbloquear · ' + _m.item_hint('weapon', A['cat'])[:60], ('equip',), False, (255, 190, 190), 'small')
        else:
            keys = list(TALISMANS)
            for i, k in enumerate(keys):
                r = (x0 + 20 + (i % 5) * 108, cy0 + (i // 5) * 104, 100, 96)
                button(r, '', ('tal', k), k == A['tal'])
                s.blit(gfx.talisman_icon(k, 54, A['rar']), (r[0] + 23, r[1] + 8))
                F.blit(s, 'tiny', TALISMANS[k]['name'].split(' ')[-1], r[0] + 50, r[1] + 72, (230, 220, 205), 'tc')
            k = A['tal']
            t = TALISMANS[k]
            dx = x0 + 580
            val = round(t['val'] * (1 + 0.5 * A['rar']))
            F.blit(s, 'med', t['name'], dx, cy0 - 4, RARITY_COLORS[A['rar']])
            F.blit(s, 'ui', f"+{val}{STAT_NAMES[t['stat']]}", dx, cy0 + 34, (215, 210, 200))
            y = cy0 + 80
            F.blit(s, 'uib', 'Rareza', dx, y, (240, 205, 140))
            for i in range(5):
                button((dx + i * 106, y + 22, 100, 30), RARITY_NAMES[i], ('rar', i), A['rar'] == i, RARITY_COLORS[i], 'small')
            y += 70
            F.blit(s, 'uib', 'Ranura', dx, y, (240, 205, 140))
            for i in range(2):
                cur = me['ta'][i] if i < len(me['ta']) else None
                button((dx + i * 264, y + 22, 258, 30), f"{i + 1}: {cur['n'] if cur else 'vacía'}", ('tslot', i), A['tslot'] == i, key='tiny')
            button((dx, y + 70, 526, 44), f"Equipar en la ranura {A['tslot'] + 1}  [Enter]", ('equip',), False, (255, 240, 200), 'uib')
            button((dx, y + 124, 526, 36), 'Quitar los dos talismanes', ('cleartal',), False, (220, 200, 190), 'small')
        mx, my = mpos
        pygame.draw.circle(s, (240, 220, 170), (mx, my), 8, 1)
        pygame.draw.circle(s, (255, 255, 255), (mx, my), 2)

    def shop_event(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_e):
            self.shop = None
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for r, act in getattr(self, 'shop_rects', []):
                if pygame.Rect(r).collidepoint(ev.pos):
                    if act == 'close':
                        self.shop = None
                    else:
                        self.pending_ev.append([act[0], self.shop['mid']] + list(act[1:]))
                        self.sfx.play('pickup' if act[0] == 'buy' else 'ui')
                    break

    def draw_shop(self, s, me):
        F = self.F
        S = self.shop
        R = self.shop_rects = []
        mpos = pygame.mouse.get_pos()
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 170))
        s.blit(dim, (0, 0))
        x0, y0, w_, h_ = 90, 50, W - 180, H - 100
        panel(s, (x0, y0, w_, h_), 240)
        F.blit(s, 'big', 'Mercader errante', x0 + 20, y0 + 10, (255, 225, 160))
        F.blit(s, 'small', '«Runas por acero, peregrino. Nada es gratis bajo esta luna.»', x0 + 22, y0 + 54, (190, 180, 160))
        F.blit(s, 'uib', f"◈ {me['ru']} runas", x0 + w_ - 20, y0 + 18, (255, 214, 120), 'tr')
        F.blit(s, 'tiny', '[Esc] cerrar', x0 + w_ - 20, y0 + 44, (160, 150, 140), 'tr')
        ru = me['ru']
        hover_item = None

        def button(rect, text, act, enabled=True, col=(255, 240, 210), key='small'):
            hov = pygame.Rect(rect).collidepoint(mpos) and enabled
            pygame.draw.rect(s, (55, 44, 30) if hov else (20, 17, 24), rect)
            pygame.draw.rect(s, GOLD if hov else shade(GOLD, 0.55 if enabled else 0.3), rect, 1)
            F.blit(s, key, text, rect[0] + rect[2] / 2, rect[1] + rect[3] / 2, col if enabled else (110, 100, 95), 'c')
            if enabled:
                R.append((rect, act))
        F.blit(s, 'uib', 'A la venta', x0 + 20, y0 + 84, (240, 205, 140))
        for i, (it, price, sold) in enumerate(S['stock']):
            r = (x0 + 20, y0 + 110 + i * 62, 560, 56)
            hov = pygame.Rect(r).collidepoint(mpos)
            pygame.draw.rect(s, (30, 26, 34) if not hov else (44, 38, 46), r)
            pygame.draw.rect(s, RARITY_COLORS[it['r']] if not sold else (60, 56, 60), r, 1)
            if self.story:
                ic = self.story_item_icon(it, 46)
            else:
                ic = gfx.weapon_icon(it['c'], 46, it['r'], it['e']) if it['t'] == 'w' else heroe.armor_icon(it, 46) if it['t'] == 'a' else gfx.talisman_icon(it['k'], 46, it['r'])
            s.blit(ic, (r[0] + 5, r[1] + 5))
            F.blit(s, 'ui', it['n'], r[0] + 60, r[1] + 6, RARITY_COLORS[it['r']] if not sold else (110, 100, 95))
            F.blit(s, 'tiny', item_lines(it)[0] if it['t'] in ('w', 'a') else item_lines(it)[1], r[0] + 60, r[1] + 32, (190, 185, 175))
            if sold:
                F.blit(s, 'uib', 'VENDIDO', r[0] + r[2] - 70, r[1] + 28, (140, 120, 110), 'c')
            else:
                button((r[0] + r[2] - 130, r[1] + 12, 118, 32), f"◈ {price}", ('buy', i), ru >= price, (255, 214, 120) if ru >= price else (255, 120, 110), 'uib')
            if hov:
                hover_item = it
        # servicios
        sx0 = x0 + 610
        F.blit(s, 'uib', 'Servicios', sx0, y0 + 84, (240, 205, 140))
        svc = S['svc']
        y = y0 + 112
        rows = [('Rellenar frascos', 'refill', svc.get('refill'), me['fl'] < me['mfl']),
                ('Frasco adicional (+1 máximo)', 'flask', svc.get('flask'), svc.get('flask') is not None),
                ('Afilar arma equipada (+12% daño)', 'sharpen', svc.get('sharpen'), svc.get('sharpen') is not None)]
        if self.story:
            rows = rows[:2] + [('Reforzar armas: Anselmo, en Brezal', 'sharpen', None, False)]
        for name, key, price, ok in rows:
            F.blit(s, 'small', name, sx0, y + 8, (220, 215, 205))
            if price is None:
                F.blit(s, 'tiny', 'No disponible', sx0 + w_ - 650, y + 10, (130, 120, 110), 'tr')
            else:
                button((sx0 + w_ - 770, y, 130, 32), f"◈ {price}", ('svc', key), ok and ru >= price, (255, 214, 120), 'uib')
            y += 44
        y += 10
        F.blit(s, 'uib', 'Vender armas', sx0, y, (240, 205, 140))
        y += 28
        for i, wv in enumerate(me['ws']):
            if not wv:
                continue
            F.blit(s, 'small', f"{i + 1}. {wv['n']}", sx0, y + 8, RARITY_COLORS[wv['r']])
            val = svc.get('sell', [0, 0, 0])[i] if i < len(svc.get('sell', [])) else 0
            button((sx0 + w_ - 770, y, 130, 32), f"+{val}", ('sell', i), sum(1 for q in me['ws'] if q) > 1, (140, 255, 160), 'uib')
            y += 40
        if hover_item:
            lines = item_lines(hover_item)
            hy = y0 + h_ - 30 - len(lines) * 19
            for j, ln in enumerate(lines):
                F.blit(s, 'small', ln, sx0, hy + j * 19, (215, 210, 200))
            if hover_item['t'] == 'w':
                cur = me['ws'][me['sl']]
                if cur:
                    d = hover_item['d'] - cur['d']
                    F.blit(s, 'small', f"vs. equipada: {'+' if d >= 0 else ''}{d:.0f} daño", sx0, hy - 22, (120, 255, 140) if d >= 0 else (255, 110, 100))
        mx, my = mpos
        pygame.draw.circle(s, (240, 220, 170), (mx, my), 8, 1)
        pygame.draw.circle(s, (255, 255, 255), (mx, my), 2)

    def grace_click(self, pos):
        r = getattr(self, 'grace_btn', None)
        if r and pygame.Rect(r).collidepoint(pos):
            self.pending_ev.append('lvl')
            self.sfx.play('ui')
        self.lmb = False

    def cine_lock(self):
        return bool(self.cine) and self.cine['kind'] in ('boss', 'trans', 'fintro') and self.cine['t'] < self.cine['dur'] - 0.4

    def ui_blocking(self):
        return self.show_map or self.show_quest or self.grace_menu or self.pause or self.show_inv or bool(self.over) or self.table_menu or self.meta_blocking() or \
            bool(self.me.get('drop')) or bool(self.arsenal) or bool(self.shop) or bool(self.smith) or bool(self.obras_menu) or bool(self.npc_dlg) or bool(self.mg_mirla) or bool(self.ar_smith) or \
            bool(self.ca_menu) or (self.story and self.pr_blocking())

    def pad_mode(self):
        """Para el mando: 'menu' si hay un menú abierto (los botones hacen de flechas, Intro y Esc), si no 'game'."""
        if self.pause or self.show_map or self.show_quest or self.show_inv or self.grace_menu or self.ui_blocking() or \
                (self.story and (self.pr_intro or self.ca_menu)):
            return 'menu'
        return 'game'

    def try_roll(self):
        me = self.me
        if not me or me.get('dead') or me.get('dn') or self.roll_t > 0 or self.dash_t > 0 or self.roll_cd > 0 or self.sg_locked():
            return
        if me.get('st', 0) <= 0:
            return
        keys = pygame.key.get_pressed()
        mx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
        my = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
        if mx == 0 and my == 0 and PAD.move != (0.0, 0.0):
            mx, my = PAD.move
        if mx == 0 and my == 0:
            a = self.facing
            mx, my = math.cos(a), math.sin(a)
        l = math.hypot(mx, my)
        if self.story:
            import armaduras
            rl = armaduras.ROLLS.get(me.get('roll', 'media'), armaduras.ROLLS['media'])
            self.roll_v = (mx / l * rl['v'], my / l * rl['v'])
            self.roll_t = rl['t']
        else:
            self.roll_v = (mx / l * 560, my / l * 560)
            self.roll_t = 0.3
        self.roll_tot = self.roll_t
        self.roll_cd = 0.5
        self.pending_ev.append('roll')
        self.sfx.play('roll')

    # ------------------------------------------------------------ movimiento local
    def update_local(self, dt):
        me = self.me
        self.jf_update(dt)
        self.sg_update(dt)
        self.pr_update(dt)
        self.vc_update(dt)
        self.ec_update(dt)
        if self.story:
            self.es_update(dt)
        self.cg_sync()
        self.pe_sync()
        self.ct_sync()
        self.hu_sync()
        self.at_sync()
        self.qs_update(dt)
        self.md_update(dt)
        self.mg_update(dt)
        self.roll_cd = max(0.0, self.roll_cd - dt)
        self.atk_slow = max(0.0, self.atk_slow - dt)
        if PAD.used:
            # con mando: se apunta con el stick derecho o, si no, hacia donde andas
            if PAD.aim is not None:
                self.facing = PAD.aim
            elif PAD.move != (0.0, 0.0):
                self.facing = math.atan2(PAD.move[1], PAD.move[0])
            self.mouse_world = (self.px + math.cos(self.facing) * 240, self.py + math.sin(self.facing) * 240)
        else:
            mx, my = pygame.mouse.get_pos()
            sx, sy = self.world_to_screen(self.px, self.py)
            self.facing = math.atan2(my - sy, mx - sx)
            self.mouse_world = (mx - W / 2 + self.camx, my - H / 2 + self.camy)
        if self.land_t > 0:
            self.land_t -= dt
            if self.land_t <= 0:
                self.shake = max(self.shake, 9)
            self.moving = False
            return
        if not me or me.get('dead') or me.get('drop') or self.sg_locked():
            self.moving = False
            return
        keys = pygame.key.get_pressed()
        ix = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
        iy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
        if PAD.move != (0.0, 0.0) and not ix and not iy:
            ix, iy = PAD.move
        if (self.ui_blocking() and not self.show_inv) or self.table_menu or self.arsenal or self.shop or self.smith or self.obras_menu or self.npc_dlg or self.meta_blocking() or self.cine_lock():
            ix = iy = 0
        l = math.hypot(ix, iy)
        if l > 1:
            ix, iy = ix / l, iy / l
        spd = me.get('spd', 200) * self.gm.speed_at(self.px, self.py)
        if me.get('dn'):
            spd = 42
        if self.atk_slow > 0:
            spd *= 0.55
        vx, vy = ix * spd, iy * spd
        if self.dash_t > 0:
            vx, vy = self.dash_v
            self.dash_t -= dt
            if self.dash_t <= 0:
                self.leap = False
            if self.rng.random() < 0.7:
                c = CHARACTERS[me.get('char', 'vanguardia')]['col'] if 'char' in me else (200, 200, 200)
                self.parts.add(self.px, self.py, 0, 0, 0.25, 9, shade(self.my_col(), 0.9), 0)
        elif self.roll_t > 0:
            vx, vy = self.roll_v
            self.roll_t -= dt
            self.parts.add(self.px + self.rng.uniform(-5, 5), self.py + 8, 0, -10, 0.35, 4, (150, 140, 120), 3)
        vx += self.kbx
        vy += self.kby
        k = max(0.0, 1 - 10 * dt)
        self.kbx *= k
        self.kby *= k
        self.moving = l > 0 or self.roll_t > 0 or self.dash_t > 0
        if abs(vx) + abs(vy) > 20:
            want = math.atan2(vy, vx)
            self.move_ang += adiff(want, self.move_ang) * min(1.0, dt * 10)
        self.px, self.py, _ = move_circle(self.gm, self.px, self.py, vx * dt, vy * dt, 12)
        if self.story:
            self.px, self.py = self.jf_clamp(self.px, self.py)
        if self.moving and l and self.rng.random() < 0.12:
            t = self.gm.tile_at(self.px, self.py)
            col = {T_SNOW: (240, 245, 255), T_SAND: (210, 190, 140), T_DESERT: (220, 180, 120), T_SHALLOW: (150, 200, 240),
                   T_ASH: (90, 80, 76), T_SWAMP: (80, 100, 60)}.get(t, (130, 120, 100))
            self.parts.add(self.px + self.rng.uniform(-6, 6), self.py + 10, self.rng.uniform(-10, 10), -12, 0.5, 3, col, 0)

    def my_col(self):
        for d in [self.others.get(self.myid)]:
            if d:
                return CHARACTERS[d.d[6]]['col']
        return (200, 200, 200)

    def send_input(self):
        now = time.time()
        if now - self.sent_t < 1 / 45 and not self.pending_ev:
            return
        self.sent_t = now
        blk = self.ui_blocking() or self.srv_paused or self.sg_locked()
        msg = {'t': 'in', 'x': round(self.px, 1), 'y': round(self.py, 1), 'a': round(self.facing, 3),
               'ax': round(self.mouse_world[0]), 'ay': round(self.mouse_world[1]),
               'lmb': 1 if ((self.lmb or PAD.lmb) and not blk and not self.cine_lock()) else 0,
               'rmb': 1 if ((self.rmb or PAD.rmb) and not blk and not self.cine_lock()) else 0,
               'e': 1 if (pygame.key.get_pressed()[pygame.K_e] or 'a' in PAD.held) and not blk else 0, 'ev': self.pending_ev, 'tq': self.tq}
        self.pending_ev = []
        self.conn.send(msg)
        self.conn.flush()

    # ------------------------------------------------------------ red
    def on_msg(self, m):
        t = m.get('t')
        if t != 's':
            return
        self.last_snap = time.time()
        me = m['me']
        for pe in me.get('ev', []):
            try:
                self.on_pev(pe)
            except Exception as ex:
                import traceback
                traceback.print_exc()
        self.me = me
        if 'lk' in me:
            self.st_looks = {int(k_): v_ for k_, v_ in me['lk'].items()}
        if 'casas' in me and self.story:
            self.ca_set(me['casas'])
        seen = set()
        for d in m['pl']:
            pid = d[0]
            seen.add(pid)
            v = self.others.get(pid)
            if v is None:
                v = View(d[1], d[2], d)
                self.others[pid] = v
            v.tx, v.ty, v.d = d[1], d[2], d
            if (v.tx - v.x) ** 2 + (v.ty - v.y) ** 2 > 300 ** 2:
                v.x, v.y = v.tx, v.ty
            if pid == self.myid:
                me['char'] = d[6]
                if (d[1] - self.px) ** 2 + (d[2] - self.py) ** 2 > 260 ** 2 and self.tq == me.get('tq'):
                    self.px, self.py = d[1], d[2]
        for pid in [p for p in self.others if p not in seen]:
            del self.others[pid]
        seen = set()
        for d in m['en']:
            eid = d[0]
            seen.add(eid)
            v = self.ents.get(eid)
            if v is None:
                v = View(d[2], d[3], d)
                v.face = d[6]
                self.ents[eid] = v
            v.tx, v.ty, v.d = d[2], d[3], d
            if (v.tx - v.x) ** 2 + (v.ty - v.y) ** 2 > 260 ** 2:
                v.x, v.y = v.tx, v.ty
            if d[8] & 4 and d[8] & 2048 and d[1] not in self.boss_seen:
                self.boss_seen[d[1]] = True
        for eid in [e for e in self.ents if e not in seen]:
            del self.ents[eid]
        self.projs = m['pr']
        self.proj_t = 0.0
        self.hz = m['hz']
        self.loot = m['lo']
        if len(self.loot_seen) > 3000:
            self.loot_seen = {l[0]: self.loot_seen.get(l[0], self.t) for l in self.loot}
        sm = m['sm']
        if self.storm[9] != sm[9] and sm[9] == 'cierre':
            self.sfx.play('bell')
        self.storm = sm
        self.opened = set(m.get('op', []))
        self.srv_paused = bool(m.get('paused', False))
        self.fk = m.get('fk')
        if 'cfg' in m:
            self.cfg = m['cfg']
            self.mode = self.cfg.get('mode', self.mode) if self.hub else self.mode
        if 'fb' in m:
            self.fb = m['fb']
        if 'mc' in m:
            self.merchants = m['mc']
        self.portal = m.get('portal')
        self.d_on_snap(m)
        if 'mono' in m:
            self.monos = m['mono']
        for ev in m['ev']:
            try:
                self.on_ev(ev)
            except Exception:
                import traceback
                traceback.print_exc()
        if m.get('over') and not self.over:
            self.over = m['over']
            pygame.mouse.set_visible(True)

    def on_pev(self, pe):
        k = pe[0]
        if self.d_on_pev(pe):
            return
        if k == 'region':
            self.banner(pe[1].upper(), '', 3.5)
            self.sfx.play('ui', 0.5)
            return
        if k == 'tp':
            if self.story and math.hypot(pe[1] - self.px, pe[2] - self.py) > 1500:
                self.tr_arrive()
            self.px, self.py = pe[1], pe[2]
            self.tq = pe[3]
            self.kbx = self.kby = 0
            self.dash_t = 0
            self.camx, self.camy = (self.camx, self.camy) if math.hypot(pe[1] - self.camx, pe[2] - self.camy) < 500 else (pe[1], pe[2])
        elif k == 'kb':
            self.kbx += pe[1]
            self.kby += pe[2]
        elif k == 'dash':
            self.dash_v = (pe[1], pe[2])
            self.dash_t = self.dash_tot = pe[3]
            self.leap = len(pe) > 4 and pe[4] == 'leap'
            self.roll_t = 0
        elif k == 'mirla':
            if not self.es_mirla():              # si llevas inscripciones calcadas, primero te las traduce
                self.mg_open_mirla()
        elif k == 'anselmo':
            self.ar_open_smith()
        elif k == 'casa_use':
            self.ca_pev(pe)
        elif k == 'sdeath':
            self.md_pev(pe)
        elif k == 'mol':
            self.mol_pev(pe)
        elif k == 'held':
            self.sg_pev(pe)                       # el garfio de Abdón Sanguijuela (client_sanguijuela.py)
        elif k == 'a2':
            self.a2_pev(pe)
        elif k == 'cg':
            self.cg_pev(pe)
        elif k == 'at':
            self.at_pev(pe)
        elif k == 'pe':
            self.pe_pev(pe)
        elif k == 'ct':
            self.ct_pev(pe)
        elif k == 'hu':
            self.hu_pev(pe)
        elif k == 'zhciego':
            self.zh_pev(pe)                       # arena en los ojos (client_zahir.py)
        elif k == 'de':
            self.de_pev(pe)                       # Acto III: Alondra, Hamid (client_desierto.py)
        elif k == 'don':
            self.dn_pev(pe)
        elif k == 'grace':
            self.sfx.play('grace', 0.7)
            self.grace_menu = True
            if self.story:
                self.story_grace_open()
        elif k == 'gracefound':
            self.banner('LUGAR DE GRACIA', mundo_grace_name(pe[1]), 3.5)
            self.sfx.play('grace', 0.5)
        elif k == 'got':
            if self.story and len(pe) > 3:
                self.story_card(pe[3])
            else:
                self.notify(f'Obtenido: {pe[1]}', RARITY_COLORS[pe[2]])
            self.sfx.play('pickup')
        elif k == 'msg':
            self.notify(pe[1])
        elif k == 'landing':
            self.land_t = 1.0
            self.camx, self.camy = self.px, self.py
            self.sfx.play('roll', 1.0)
        elif k == 'table':
            self.table_menu = True
            self.table_ro = (len(pe) > 1 and self.cfg.get('host') != self.myid)
            self.sfx.play('ui')
        elif k == 'fl':
            self.banners = []                    # el aviso de la planta sale ya, no espera a la cola
            self.banner(pe[1], '', 2.6)          # has cambiado de planta (plantas.py)
            self.sfx.play('ui', 0.5)
        elif k == 'dungeon':
            self.dg_fade = 1.0
            self.banner(pe[1], 'Has cruzado a otro mundo' if pe[2] else 'Vuelves a Limhaven', 3.0)
            self.sfx.play('bell', 0.6)
            self.sfx.play('magic', 0.8)
        elif k == 'obras':
            self.obras_menu = True
            self.lmb = self.rmb = False
            self.sfx.play('chest', 0.6)
        elif k == 'metashop':
            self.metashop = {'open': True}
            self.lmb = self.rmb = False
            self.sfx.play('magic', 0.6)
        elif k == 'vestidor':
            self.vestidor = {'char': self.me.get('char', 'vanguardia')}
            self.lmb = self.rmb = False
            self.sfx.play('ui')
        elif k == 'caliz':
            self.caliz = {'sel': (self.save['relic_eq'] or [RELIC_ORDER[0]])[0]}
            self.lmb = self.rmb = False
            self.sfx.play('magic', 0.6)
        elif k == 'journal':
            self.journal = {'scroll': 0}
            self.lmb = self.rmb = False
            self.sfx.play('ui')
        elif k == 'arsenal':
            self.open_arsenal('armas')
        elif k == 'shop':
            if self.shop is None:
                self.sfx.play('chest', 0.6)
            self.shop = {'mid': pe[1], 'stock': pe[2], 'svc': pe[3]}
            self.lmb = self.rmb = False
        elif k == 'char':
            c = CHARACTERS[pe[1]]
            self.banner(c['name'], c['title'], 2.5)
            self.sfx.play('lvl', 0.6)

    HEAVY_CATS = ('mandoble', 'martillo', 'hacha', 'guadana', 'alabarda', 'mangual', 'campana', 'paves', 'tridente', 'f_bestia',
                  'f_dragon', 'u_solnegro', 'u_dragon', 'rodela')
    LIGHT_CATS = ('daga', 'katana', 'punos', 'nunchaku', 'abanicos', 'hoces', 'latigo', 'guanteletes', 'f_espectro', 'u_luna')
    SHOT_CATS = ('arco', 'ballesta', 'cuchillos', 'chakram', 'bumeran', 'arpon', 'baraja', 'arcabuz')
    CAST_CATS = ('baston', 'sello', 'tomo', 'vara', 'orbes', 'serpentina')

    def swing_sound(self, cat):
        if cat in self.HEAVY_CATS:
            return 'swing_heavy'
        if cat in self.LIGHT_CATS:
            return 'swing_light'
        if cat in self.SHOT_CATS:
            return 'boom' if cat == 'arcabuz' else 'arrow'
        if cat in self.CAST_CATS:
            return 'cast'
        return 'swing'

    def hit_sound(self, x, y):
        """Golpe según lo que hay donde cae: armadura suena a metal, esqueletos a hueso."""
        best, bd = None, 50 ** 2
        for v in self.ents.values():
            dd = (v.x - x) ** 2 + (v.y - y) ** 2
            if dd < bd:
                best, bd = v, dd
        if best is not None:
            d = ENEMIES.get(best.d[1]) or BOSSES.get(best.d[1]) or {}
            st = d.get('style') or ''
            if st in ('armadura', 'caballero', 'templario', 'cristal', 'magma', 'comandante', 'inquisidor') or d.get('shape') == 'turret' \
                    or 'golem' in best.d[1] or d.get('trait') == 'caparazon':
                return 'hit_metal'
            if st in ('esqueleto',) or best.d[1] in ('esqueleto', 'esq_arquero'):
                return 'hit_bone'
        return 'hit'

    def death_sound(self, d, boss):
        if boss or d.get('shape') == 'big':
            return 'death_big'
        if d.get('shape') == 'ghost':
            return 'death_ghost'
        if d.get('style') == 'esqueleto':
            return 'death_bone'
        return 'death'

    PID_EVENTS = ('sw', 'ucast', 'song', 'form', 'tf', 'ult', 'skill', 'ping')

    def on_ev(self, ev):
        """Reparte un evento del servidor. Los sonidos que dispare salen de su posición (estéreo y distancia)."""
        sf = self.sfx
        sf.ctx = None
        if len(ev) > 2:
            if ev[0] in self.PID_EVENTS:
                if ev[1] != self.myid:
                    v = self.others.get(ev[1])
                    if v is not None:
                        sf.ctx = (v.x, v.y)
            elif isinstance(ev[1], (int, float)) and isinstance(ev[2], (int, float)) and not isinstance(ev[1], bool):
                sf.ctx = (ev[1], ev[2])
        try:
            self._on_ev(ev)
        finally:
            sf.ctx = None

    def _on_ev(self, ev):
        k = ev[0]
        P = self.parts
        if k in ('fintro', 'fphase', 'dive', 'howl', 'devour'):
            self.on_final_ev(ev)
            return
        if k in ('dphase', 'dclear', 'iai', 'islash', 'bats', 'gust'):
            self.on_dungeon_ev(ev)
            return
        if k in EXT_EVENTS:
            self.on_ext_ev(ev)
            return
        if k in D_EVENTS:
            self.on_d_ev(ev)
            return
        if (k[:1] == 'j' or k in ('ilseal', 'ilnana', 'rnond', 'rnahoga', 'rnmarea') or k[:2] == 'zh') and self.jf_event(ev):
            return                  # (los de la Madre Ilse y la Reina Ahogada no empiezan por 'j': antes no llegaban)
        if k == 'casa':
            self.ca_ev(ev)
            return
        if k == 'mol':
            self.mol_ev(ev)
            return
        if k == 'cg':
            self.cg_ev(ev)
            return
        if k == 'at':
            self.at_ev(ev)
            return
        if k == 'pe':
            self.pe_ev(ev)
            return
        if k == 'ct':
            self.ct_ev(ev)
            return
        if k == 'hu':
            self.hu_ev(ev)
            return
        if k == 'mgfx':
            self.mg_event(ev)
            return
        if k == 'arfx':
            self.ar_event(ev)
            return
        if k == 'pro':
            self.pr_event(ev)
            return
        R = self.rng
        if k == 'dmg':
            x, y, amt, kind = ev[1], ev[2], ev[3], ev[4]
            if kind == 'p':
                col, key = (255, 80, 70), 'dmg'
                if abs(x - self.px) < 30 and abs(y + 20 - self.py) < 30:
                    self.shake = max(self.shake, 4)
                    self.sfx.play('hurt', 0.7)
            elif kind == 'h':
                col, key = (110, 255, 140), 'dmg'
            elif kind == 'c':
                col, key = (255, 220, 70), 'dmgc'
                self.sfx.play('crit', 0.6)
            elif kind == 'n':
                col, key = (245, 240, 230), 'dmg'
                self.sfx.play(self.hit_sound(x, y), 0.5)
            else:
                col, key = ELEM_COLORS.get(kind, (255, 255, 255)), 'dmg'
                if kind in ('fuego', 'veneno'):
                    key = 'small'
                else:
                    self.sfx.play_elem(kind, 0.45)
            if ajustes.get('dmgnum'):
                self.float_text(x + R.uniform(-10, 10), y, str(amt), col, key, -60 if kind != 'c' else -80, 0.9 if kind != 'c' else 1.2)
            self.anim_on_dmg(x, y, amt, kind)
            if kind in ('n', 'c') or kind in ELEMENTS:
                P.burst(x, y + 12, 6, (230, 40, 40) if kind != 'c' else (255, 230, 120), 160, 0.35, 2.5, 0, 200, 3)
        elif k == 'die':
            x, y, kind, boss = ev[1], ev[2], ev[3], ev[4]
            eid = ev[5] if len(ev) > 5 else None
            if boss and BOSSES.get(kind, {}).get('story'):
                # los jefes de la historia tienen su propia caída (client_jefes.jf_dead): ni cadáver ni charco
                self.add_crack(x, y, 120)
                return
            v_ = self.ents.get(eid)
            if v_ is not None and len(self.corpses) < 40:
                d_ = list(v_.d)
                d_[4] = d_[5]
                d_[7] = 0
                d_[8] = d_[8] & (4 | 1024 | 4096 | 1)
                self.corpses.append([d_, v_.x, v_.y, v_.face, self.t, 1.4 if boss else 0.9, math.atan2(v_.y - self.py, v_.x - self.px)])
            self.anim_on_die(x, y, kind, boss, eid)
            if boss:
                self.add_crack(x, y, 160)
            d = ENEMIES.get(kind) or BOSSES.get(kind) or {}
            col = d.get('col', (200, 200, 200))
            n = 40 if boss else 16
            P.burst(x, y, n, col, 220 if not boss else 420, 0.8, 4, 0, 0, 2.5)
            P.burst(x, y, n // 2, (40, 30, 40), 90, 1.2, 8, 3, -30, 1)
            P.burst(x, y, 6, (255, 240, 200), 140, 0.6, 18, 1, 0, 2)
            self.sfx.play(self.death_sound(d, boss), 0.6 if boss else 0.5)
        elif k == 'sw':
            pid, cat, ang, anim, rng, arc, dirn, dur = ev[1:9]
            self.swings[pid] = dict(t0=self.t, dur=max(0.08, dur), cat=cat, ang=ang, anim=anim, dir=dirn, arc=arc)
            v = self.others.get(pid)
            if pid == self.myid:
                x, y = self.px, self.py
                if anim in ('arc', 'thrust', 'spin', 'slam', 'whirl'):
                    self.atk_slow = min(dur, 0.35)
            elif v:
                x, y = v.x, v.y
            else:
                return
            elem = v.d[15] if v else ''
            col = ELEM_COLORS.get(elem or '', (255, 255, 255))
            sw_snd = self.swing_sound(cat)
            if anim == 'arc':
                self.fx.append(['slash', pid, ang, rng, arc, dirn, 0.0, max(0.12, min(0.28, dur)), col, False])
                self.sfx.play(sw_snd, 0.6)
            elif anim == 'spin':
                self.fx.append(['slash', pid, ang, rng, TAU, dirn, 0.0, max(0.16, min(0.3, dur)), col, True])
                self.sfx.play(sw_snd, 0.7)
            elif anim == 'thrust':
                self.fx.append(['thrust', pid, ang, rng, 0.0, 0.16, col])
                self.sfx.play(sw_snd, 0.5)
            elif anim == 'whirl':
                self.fx.append(['whirl', pid, rng, 0.0, dur, col])
                self.sfx.play(sw_snd, 0.8)
            elif anim == 'slam':
                self.sfx.play('swing_heavy', 0.75)
            elif anim == 'parry':
                self.fx.append(['ring', x, y, 40, 0.0, 0.25, (160, 210, 255)])
                self.sfx.play('swing_light', 0.6)
            elif anim == 'shield':
                self.fx.append(['ring', x + math.cos(ang) * 20, y + math.sin(ang) * 20, 46, 0.0, 0.25, (200, 220, 255)])
                self.sfx.play('block', 0.6)
            else:
                self.sfx.play(sw_snd, 0.5)
                if elem:
                    self.sfx.play_elem(elem, 0.25)
                P.burst(x + math.cos(ang) * 20, y + math.sin(ang) * 20, 5, col, 90, 0.25, 3, 1)
        elif k == 'brk':
            _, cx, cy, tx, ty, new, old = ev[:7]
            gm = self.gm
            i = ty * gm.w + tx
            gm.decor[i] = new
            gm.solid[i] = 1 if (gm.tiles[i] in SOLID_TILES or new in SOLID_DECOR) else 0
            self.terrain.invalidate(tx, ty)
            if self.story:
                self.story_decor_changed(tx, ty)
            mat = DECOR_MAT.get(old, 'piedra')
            if abs(cx - self.px) < 1400 and abs(cy - self.py) < 900:
                if mat == 'madera':
                    P.burst(cx, cy, 18, (120, 86, 52), 220, 0.7, 4, 0, 300, 2)
                    P.burst(cx, cy - 6, 22, (70, 140, 60) if old != D_DEADTREE else (90, 80, 70), 160, 1.0, 4, 0, 60, 2)
                    self.sfx.play('hit', 0.8)
                elif mat in ('planta', 'tela'):
                    P.burst(cx, cy, 14, (90, 160, 70) if mat == 'planta' else (180, 150, 110), 120, 0.6, 3, 0, 60, 2)
                    self.sfx.play('swing', 0.4)
                else:
                    col = {'cristal': (200, 140, 255), 'hielo': (190, 230, 255)}.get(mat, (140, 132, 122))
                    P.burst(cx, cy, 20, col, 240, 0.7, 4, 0, 400, 2)
                    P.burst(cx, cy, 8, (110, 100, 90), 60, 1.0, 10, 3, -20, 1)
                    self.sfx.play('boom', 0.35)
        elif k == 'chip':
            mat = DECOR_MAT.get(ev[3], 'piedra')
            col = (130, 95, 60) if mat == 'madera' else (150, 145, 138)
            P.burst(ev[1], ev[2], 5, col, 140, 0.4, 3, 0, 300, 2)
        elif k == 'horse':
            x, y, mode = ev[1], ev[2], ev[3]
            P.burst(x, y, 24, (90, 230, 220), 160, 0.8, 5, 1, -30, 2)
            P.burst(x, y, 12, (60, 50, 70), 80, 1.0, 9, 3, -20, 1)
            if mode == 1:
                self.sfx.play('whistle', 0.7)
                self.sfx.play('magic', 0.4)
            elif mode == 2:
                self.sfx.play('death', 0.6)
        elif k == 'ucast':
            pid, kind, x, y = ev[1:5]
            col = {'blackfire': (255, 90, 30), 'storm': (250, 240, 120), 'omnislash': (180, 210, 255), 'glacier': (150, 220, 255),
                   'bloodmoon': (230, 30, 60), 'meteors': (150, 180, 255), 'blackhole': (170, 80, 255)}.get(kind, (255, 255, 255))
            self.fx.append(['ring', x, y, 120, 0.0, 0.4, col])
            P.burst(x, y, 30, col, 260, 0.6, 4, 1)
            self.sfx.play('magic', 0.8)
            if kind == 'storm':
                self.sflash = [0.25, 0.25, (60, 60, 30)]
        elif k == 'blackfire':
            x, y, r = ev[1:4]
            self.add_crack(x, y, r * 0.8)
            self.fx.append(['ring', x, y, r + 60, 0.0, 0.6, (255, 100, 30)])
            self.fx.append(['ring', x, y, r * 0.7, 0.0, 0.45, (40, 10, 30)])
            self.fx.append(['flash', x, y, r * 1.4, 0.0, 0.4, (255, 120, 40)])
            for i in range(60):
                a_ = i / 60 * TAU
                sp = self.rng.uniform(250, 600)
                P.add(x, y, math.cos(a_) * sp, math.sin(a_) * sp, 0.8, 10, (30, 10, 20), 3, 0, 3)
                P.add(x, y, math.cos(a_) * sp * 0.8, math.sin(a_) * sp * 0.8, 0.6, 6, (255, 110, 30), 1, 0, 3)
            self.sfx.play('boom', 1.0)
            self.shake = max(self.shake, 14)
        elif k == 'uslash':
            x1, y1, x2, y2 = ev[1:5]
            a_ = math.atan2(y2 - y1, x2 - x1)
            L = math.hypot(x2 - x1, y2 - y1)
            self.fx.append(['lblast', x1, y1, a_, L, 10, 0.0, 0.25, (200, 225, 255)])
            for i in range(8):
                d_ = self.rng.uniform(0, L)
                P.add(x1 + math.cos(a_) * d_, y1 + math.sin(a_) * d_, self.rng.uniform(-40, 40), self.rng.uniform(-40, 40), 0.4, 4, (220, 235, 255), 1)
            self.sfx.play('swing', 0.6)
        elif k == 'shatter':
            x, y, r = ev[1:4]
            self.fx.append(['ring', x, y, r + 40, 0.0, 0.5, (200, 240, 255)])
            self.fx.append(['flash', x, y, r * 1.3, 0.0, 0.35, (150, 220, 255)])
            for i in range(70):
                a_ = self.rng.random() * TAU
                sp = self.rng.uniform(150, 650)
                P.add(x + math.cos(a_) * r * 0.3, y + math.sin(a_) * r * 0.3, math.cos(a_) * sp, math.sin(a_) * sp - 100, 0.9, 6,
                      (210, 245, 255), 2, 500, 1)
            self.add_crack(x, y, r * 0.6)
            self.sfx.play('boom', 0.9)
        elif k == 'bloodmoon':
            x, y, r = ev[1:4]
            self.fx.append(['ring', x, y, r + 40, 0.0, 0.45, (230, 30, 60)])
            self.fx.append(['flash', x, y, r * 1.5, 0.0, 0.4, (200, 20, 40)])
            for i in range(50):
                a_ = i / 50 * TAU
                P.add(x, y, math.cos(a_) * 520, math.sin(a_) * 520, 0.6, 7, (200, 20, 40), 1, 0, 2)
            self.sfx.play('boom', 0.9)
        elif k == 'implode':
            x, y, r = ev[1:4]
            self.fx.append(['ring', x, y, r + 80, 0.0, 0.5, (170, 80, 255)])
            self.fx.append(['flash', x, y, r * 1.6, 0.0, 0.5, (120, 40, 220)])
            for i in range(60):
                a_ = self.rng.random() * TAU
                sp = self.rng.uniform(300, 800)
                P.add(x, y, math.cos(a_) * sp, math.sin(a_) * sp, 0.6, 5, (190, 120, 255), 1, 0, 2)
            self.sfx.play('boom', 1.0)
        elif k == 'bintro':
            x, y, kind, lvl = ev[1:5]
            if len(ev) > 5:
                self.intro_anim[ev[5]] = self.t
                P.burst(x, y, 40, (150, 135, 110), 300, 1.0, 10, 3, -30, 2)
            b = BOSSES.get(kind, {})
            if math.hypot(x - self.px, y - self.py) < 1500 or lvl >= 1:
                self.cine = dict(kind='boss', x=x, y=y, title=b.get('n', ''), sub=b.get('t', ''), lvl=lvl, t=0.0, dur=[2.4, 3.2, 4.4][lvl])
                self.sfx.play('bell', 0.8 if lvl else 0.5)
        elif k == 'btrans':
            x, y, kind, stage, lvl = ev[1:6]
            if len(ev) > 6:
                self.trans_anim[ev[6]] = (self.t, stage)
            self.add_crack(x, y, 220)
            b = BOSSES.get(kind, {})
            title = b.get('n', '')
            sub = 'Forma desatada' if stage == 1 else 'Forma verdadera'
            if kind == 'nocturnus' and stage == 2:
                title, sub = 'NOCTURNUS, SOL NEGRO', 'La verdadera Noche Eterna'
            if math.hypot(x - self.px, y - self.py) < 1600:
                self.cine = dict(kind='trans', x=x, y=y, title=title, sub=sub, lvl=lvl, t=0.0, dur=1.8 if stage == 1 else 2.4)
                P.burst(x, y, 70, b.get('col2', (255, 80, 80)), 500, 1.2, 6, 1)
                self.fx.append(['ring', x, y, 320, 0.0, 0.7, b.get('col2', (255, 80, 80))])
                self.fx.append(['flash', x, y, 300, 0.0, 0.5, b.get('col2', (255, 80, 80))])
                self.sfx.play('roar')
        elif k == 'tf':
            pid, ch, x, y = ev[1:5]
            name = CHAR_TF[ch][0]
            col = CHARACTERS[ch]['col2']
            P.burst(x, y, 60, col, 380, 1.0, 5, 1)
            self.fx.append(['ring', x, y, 220, 0.0, 0.6, col])
            self.fx.append(['flash', x, y, 220, 0.0, 0.4, col])
            if pid == self.myid:
                self.cine = dict(kind='tf', x=x, y=y, title=name.upper(), sub=TF_DESC[ch], lvl=0, t=0.0, dur=2.2)
                self.sfx.play('roar', 0.9)
                self.shake = max(self.shake, 8)
            else:
                v = self.others.get(pid)
                self.notify(f"¡{v.d[10] if v else 'Un aliado'} despierta: {name}!", col)
        elif k == 'block':
            x, y, counter = ev[1], ev[2], ev[3]
            P.burst(x, y, 12, (255, 240, 190) if not counter else (255, 90, 80), 220, 0.3, 2, 2)
            self.fx.append(['ring', x, y, 26, 0.0, 0.2, (220, 230, 255)])
            self.float_text(x, y - 20, '¡Contraataque!' if counter else 'Bloqueado', (255, 110, 90) if counter else (200, 210, 230), 'small', -30, 0.8)
            self.sfx.play('block', 0.9)
        elif k == 'dust':
            P.burst(ev[1], ev[2] + 8, 10, (150, 135, 110), 90, 0.5, 7, 3, -10, 3)
        elif k == 'lblast':
            x, y, a, L, w, el = ev[1:7]
            col = ELEM_COLORS.get(el, (200, 120, 255)) if el else (200, 120, 255)
            sty = ev[7] if len(ev) > 7 else 0
            if sty == 2:
                col = (30, 70, 70)
                for i in range(14):
                    d_ = self.rng.uniform(0, L)
                    P.add(x + math.cos(a) * d_, y + math.sin(a) * d_, self.rng.uniform(-60, 60), -120, 0.7, 6, (20, 40, 50), 3, 300, 1)
            elif sty == 1:
                col = (230, 225, 240)
            elif sty == 3:
                col = (255, 250, 170)
            elif sty == 4:
                col = (220, 235, 255)
            self.fx.append(['lblast', x, y, a, L, w, 0.0, 0.3, col])
            for i in range(10):
                d_ = self.rng.uniform(0, L)
                P.add(x + math.cos(a) * d_, y + math.sin(a) * d_, self.rng.uniform(-30, 30), self.rng.uniform(-60, -20), 0.6, 5, col, 1)
            self.sfx.play('bolt' if sty in (3, 0) and not el else ELEM_SFX.get(el, 'swing_heavy'), 0.5)
        elif k == 'bjump':
            x, y = ev[1], ev[2]
            P.burst(x, y, 30, (150, 135, 110), 260, 0.7, 9, 3, -40, 2)
            for i in range(14):
                P.add(x + self.rng.uniform(-30, 30), y, 0, -900, 0.35, 4, (230, 220, 255), 2)
            self.sfx.play('roll', 1.0)
        elif k == 'bland':
            x, y = ev[1], ev[2]
            self.fx.append(['ring', x, y, 260, 0.0, 0.5, (240, 220, 200)])
            self.add_crack(x, y, 180)
            for i in range(30):
                a_ = i / 30 * TAU
                P.add(x + math.cos(a_) * 40, y + math.sin(a_) * 40, math.cos(a_) * 380, math.sin(a_) * 380, 0.7, 11, (140, 125, 100), 3, 0, 4)
            self.sfx.play('boom', 0.9)
        elif k == 'portal_open':
            x, y = ev[1], ev[2]
            self.fx.append(['ring', x, y, 300, 0.0, 0.9, (190, 110, 255)])
            P.burst(x, y, 80, (200, 140, 255), 500, 1.4, 6, 1)
            self.shake = max(self.shake, 8)
            self.sfx.play('portal')
            self.notify('Un portal se ha abierto: búscalo en el mapa', (210, 160, 255))
        elif k == 'portal_tp':
            x, y = ev[1], ev[2]
            P.burst(x, y, 40, (200, 140, 255), 260, 0.8, 5, 1)
            for i in range(20):
                a_ = i / 20 * TAU
                P.add(x + math.cos(a_) * 80, y + math.sin(a_) * 80, -math.cos(a_) * 200, -math.sin(a_) * 200, 0.4, 5, (230, 200, 255), 1)
            if math.hypot(x - self.px, y - self.py) < 120:
                self.sflash = [0.6, 0.6, (200, 150, 255)]
                self.sfx.play('portal', 1.0)
        elif k == 'collapse':
            self.shake = max(self.shake, 16)
            self.sflash = [0.4, 0.4, (120, 40, 160)]
            self.sfx.play('boom', 1.0)
            self.sfx.play('roar', 0.7)
        elif k == 'crumble':
            x, y = ev[1], ev[2]
            if abs(x - self.px) < 1400 and abs(y - self.py) < 1000:
                P.burst(x, y, 10, (90, 80, 100), 160, 0.9, 8, 3, 200, 1)
                P.burst(x, y, 6, (180, 110, 255), 120, 0.6, 4, 1)
        elif k == 'blacksun':
            x, y = ev[1], ev[2]
            self.sflash = [0.7, 0.7, (255, 255, 255)]
            self.fx.append(['ring', x, y, 1100, 0.0, 0.9, (40, 0, 60)])
            self.fx.append(['ring', x, y, 900, 0.0, 0.7, (255, 200, 120)])
            P.burst(x, y, 120, (30, 10, 40), 900, 1.2, 10, 3, 0, 1)
            self.sfx.play('boom', 1.0)
        elif k == 'whip':
            self.fx.append(['whip', ev[1], ev[2], ev[3], ev[4], 0.0, 0.25])
            self.sfx.play('swing', 0.7)
        elif k == 'parry':
            self.fx.append(['ring', ev[1], ev[2], 150, 0.0, 0.35, (170, 220, 255)])
            self.fx.append(['flash', ev[1], ev[2], 120, 0.0, 0.25, (170, 220, 255)])
            P.burst(ev[1], ev[2], 24, (200, 230, 255), 300, 0.4, 3, 2)
            self.float_text(ev[1], ev[2] - 40, '¡PARADA!', (180, 220, 255), 'uib', -40, 1.0)
            self.sfx.play('parry')
            self.shake = max(self.shake, 5)
        elif k == 'land':
            x, y = ev[1], ev[2]
            self.fx.append(['ring', x, y, 160, 0.0, 0.45, (230, 220, 200)])
            for i in range(24):
                aa = i / 24 * TAU
                P.add(x + math.cos(aa) * 20, y + math.sin(aa) * 20, math.cos(aa) * 260, math.sin(aa) * 260, 0.7, 10, (150, 135, 110), 3, 0, 4)
            P.burst(x, y, 14, (255, 240, 200), 200, 0.5, 4, 1)
            self.sfx.play('boom', 0.6)
        elif k == 'esw':
            x, y, ang, rng, kind = ev[1:6]
            d = ENEMIES.get(kind) or BOSSES.get(kind) or {}
            col = d.get('col2') or (255, 200, 200)
            self.fx.append(['eslash', x, y, ang, rng, 1.6, 0.0, 0.2, mix(col, (255, 255, 255), 0.5)])
            self.sfx.play('swing', 0.4)
        elif k == 'boom':
            x, y, r, elem = ev[1:5]
            col = ELEM_COLORS.get(elem, (255, 160, 60)) if elem != 'roca' else (170, 140, 100)
            P.burst(x, y, int(10 + r / 6), col, r * 3.5, 0.6, 5, 1, 0, 3)
            P.burst(x, y, int(8 + r / 10), mix(col, (60, 50, 50), 0.6), r * 2, 1.0, 9, 3, -20, 2)
            P.burst(x, y, 10, (255, 250, 220), r * 4, 0.35, 2, 2, 0, 2)
            self.fx.append(['ring', x, y, r, 0.0, 0.35, col])
            self.fx.append(['flash', x, y, r * 1.6, 0.0, 0.25, col])
            d = math.hypot(x - self.px, y - self.py)
            if d < 700:
                self.shake = max(self.shake, min(10, r / 18) * (1 - d / 700))
                self.sfx.play('boom', 0.6 * (1 - d / 800) + 0.15)
                if elem and elem != 'roca':
                    self.sfx.play_elem(elem, 0.5)
        elif k == 'bolt':
            self.fx.append(['bolt', ev[1], ev[2], ev[3], ev[4], 0.0, 0.18, self.jag(ev[1], ev[2], ev[3], ev[4])])
            self.sfx.play('bolt', 0.5)
        elif k == 'sky':
            x, y = ev[1], ev[2]
            self.fx.append(['bolt', x + R.uniform(-60, 60), y - 600, x, y, 0.0, 0.2, self.jag(x + R.uniform(-60, 60), y - 600, x, y, 14)])
            self.fx.append(['flash', x, y, 90, 0.0, 0.2, (250, 240, 140)])
            P.burst(x, y, 10, (250, 240, 140), 200, 0.4, 3, 2)
            self.sfx.play('thunder', 0.8)
        elif k in ('heal', 'eheal'):
            x, y = ev[1], ev[2]
            for _ in range(14):
                P.add(x + R.uniform(-16, 16), y + R.uniform(-4, 14), R.uniform(-10, 10), R.uniform(-90, -40), R.uniform(0.6, 1.1), 5,
                      (120, 255, 150) if k == 'heal' else (80, 200, 80), 1)
            if k == 'heal':
                self.sfx.play('heal', 0.5)
        elif k == 'lvl':
            x, y = ev[1], ev[2]
            for _ in range(40):
                P.add(x + R.uniform(-20, 20), y + R.uniform(-6, 18), R.uniform(-20, 20), R.uniform(-160, -60), R.uniform(0.8, 1.5), 6, (255, 210, 100), 1)
            self.float_text(x, y - 40, '¡NIVEL!', (255, 215, 110), 'med', -40, 1.6)
            self.sfx.play('lvl')
        elif k == 'tp':
            x1, y1, x2, y2, kind = ev[1:6]
            col = (140, 80, 220) if kind == 'sombra' else (180, 230, 255)
            for (x, y) in ((x1, y1), (x2, y2)):
                P.burst(x, y, 14, col, 120, 0.6, 7, 3, -40, 2)
                P.burst(x, y, 8, col, 90, 0.4, 10, 1)
            self.sfx.play('magic', 0.4)
        elif k == 'slam':
            x, y, r, elem = ev[1:5]
            if r >= 60:
                self.add_crack(x, y, r)
            col = ELEM_COLORS.get(elem, (180, 160, 130)) if elem not in ('', 'roca') else (160, 140, 110)
            self.fx.append(['ring', x, y, r, 0.0, 0.3, col])
            for i in range(18):
                a = i / 18 * TAU
                P.add(x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5, math.cos(a) * r * 1.5, math.sin(a) * r * 1.5, 0.5, 8, (130, 115, 95), 3, 0, 4)
            if elem in ELEMENTS:
                P.burst(x, y, 12, col, r * 3, 0.5, 4, 1)
            d = math.hypot(x - self.px, y - self.py)
            if d < 600:
                self.shake = max(self.shake, 5 * (1 - d / 600))
                self.sfx.play('hit', 0.6)
        elif k == 'txt':
            self.float_text(ev[1], ev[2], ev[3], (ev[4], ev[5], ev[6]), 'uib', -30, 1.8)
        elif k == 'say':                    # un enemigo grita algo al verte (server_story.story_shouts)
            self.__dict__.setdefault('e_says', {})[ev[1]] = (ev[2], self.t + 3.8)
        elif k == 'note':
            self.notify(ev[1], (ev[2], ev[3], ev[4]))
        elif k == 'banner':
            self.banner(ev[1], ev[2])
            if ev[1].startswith('NOCHE') or ev[1] == 'NOCTURNUS':
                self.sfx.play('bell')
        elif k == 'shake':
            d = math.hypot(ev[1] - self.px, ev[2] - self.py)
            if d < 900:
                self.shake = max(self.shake, ev[3] * (1 - d / 900))
        elif k == 'chest':
            self.chest_t[ev[3]] = self.t
            P.burst(ev[1], ev[2], 24, (255, 220, 120), 180, 0.8, 4, 1, 60)
            for i in range(5):
                self.parts.add(ev[1] + self.rng.uniform(-8, 8), ev[2] - 10, self.rng.uniform(-20, 20), -160, 0.9, 6, (255, 230, 150), 1)
            self.sfx.play('chest')
        elif k == 'p2':
            P.burst(ev[1], ev[2], 60, (255, 60, 60), 400, 1.0, 5, 1)
            self.sfx.play('roar_big')
        elif k == 'spawn':
            col = ELEM_COLORS.get(ev[3], (150, 100, 200))
            self.fx.append(['portal', ev[1], ev[2], 0.0, 0.8, col])
            P.burst(ev[1], ev[2], 12, col, 80, 0.8, 9, 3, -40, 1)
            P.burst(ev[1], ev[2], 6, col, 60, 0.5, 12, 1)
        elif k == 'pick':
            P.burst(ev[1], ev[2], 16, RARITY_COLORS[ev[3]], 120, 0.6, 4, 1, -40)
            self.sfx.play('pickup', 0.6)
        elif k == 'runes':
            if math.hypot(ev[1] - self.px, ev[2] - self.py) < 1400:
                self.float_text(ev[1], ev[2] - 20, f'+{ev[3]}', (255, 214, 120), 'small', -35, 1.3)
                self.sfx.play('coin', 0.5)
                for _ in range(5):
                    P.add(ev[1] + R.uniform(-10, 10), ev[2], R.uniform(-40, 40), R.uniform(-80, -30), 0.8, 4, (255, 210, 110), 1)
        elif k == 'bleed':
            P.burst(ev[1], ev[2], 26, (200, 10, 30), 260, 0.6, 4, 0, 300, 2)
            self.fx.append(['flash', ev[1], ev[2], 60, 0.0, 0.2, (255, 30, 40)])
        elif k == 'pdie':
            P.burst(ev[1], ev[2], 30, (60, 40, 60), 150, 1.2, 8, 3, -20, 1)
            if ev[3] == self.myid:
                self.sfx.play('death')
        elif k == 'phit':
            P.burst(ev[1], ev[2], 5, self.proj_col(ev[3], False), 100, 0.25, 2, 2)
        elif k == 'spark':
            P.burst(ev[1], ev[2], 8, (180, 220, 255), 150, 0.3, 2, 2)
        elif k == 'roar':
            d = math.hypot(ev[1] - self.px, ev[2] - self.py)
            if d < 1500:
                self.sfx.play('roar' if (abs(ev[1] - self.px) < 40 and abs(ev[2] - self.py) < 40) or any(
                    abs(v.x - ev[1]) < 40 and abs(v.y - ev[2]) < 40 for v in self.others.values()) else 'roar_big', 0.8)
                self.shake = max(self.shake, 6)
        elif k == 'skill':
            self.sfx.play('magic', 0.6)
        elif k == 'ult':
            self.sfx.play('magic', 0.9)
            v = self.others.get(ev[1])
            if v:
                col = CHARACTERS[ev[2]]['col2']
                self.fx.append(['ring', v.x, v.y, 160, 0.0, 0.5, col])
                P.burst(v.x, v.y, 30, col, 300, 0.7, 5, 1)
        elif k == 'bossdie':
            x, y = ev[1], ev[2]
            for i in range(4):
                P.burst(x + R.uniform(-40, 40), y + R.uniform(-40, 40), 30, (255, 220, 160), 500, 1.4, 6, 1)
            self.fx.append(['ring', x, y, 400, 0.0, 0.8, (255, 230, 180)])
            self.sfx.play('boom')
            self.sfx.play('death_big')

    def add_crack(self, x, y, r):
        if len(self.decals) > 60:
            self.decals.pop(0)
        lines = []
        for i in range(self.rng.randint(5, 8)):
            a = self.rng.random() * TAU
            pts = [(x, y)]
            d = 0
            px_, py_ = x, y
            while d < r:
                step = self.rng.uniform(8, 18)
                a += self.rng.uniform(-0.5, 0.5)
                px_ += math.cos(a) * step
                py_ += math.sin(a) * step
                d += step
                pts.append((px_, py_))
            lines.append(pts)
        self.decals.append([lines, self.t, 3.0])

    def jag(self, x1, y1, x2, y2, n=8):
        pts = [(x1, y1)]
        for i in range(1, n):
            t = i / n
            pts.append((x1 + (x2 - x1) * t + self.rng.uniform(-14, 14), y1 + (y2 - y1) * t + self.rng.uniform(-14, 14)))
        pts.append((x2, y2))
        return pts

    # ------------------------------------------------------------ actualización
    def update_views(self, dt):
        k = min(1.0, dt * 14)
        for v in list(self.ents.values()) + list(self.others.values()):
            v.lx, v.ly = v.x, v.y
            v.x += (v.tx - v.x) * k
            v.y += (v.ty - v.y) * k
            v.mv = v.mv * 0.8 + math.hypot(v.x - v.lx, v.y - v.ly) * 0.2
            face = v.d[6] if len(v.d) > 10 and isinstance(v.d[6], float) else v.d[3] if isinstance(v.d[3], float) else 0
            v.face += adiff(face, v.face) * min(1.0, dt * 12)
        self.proj_t += dt
        tx, ty = self.px, self.py
        if self.me.get('dead') and self.me.get('rt', 0) == -1:
            for v in self.others.values():
                if v.d[0] != self.myid and not v.d[7] & 3:
                    tx, ty = v.x, v.y
                    break
        if not self.ui_blocking():
            mx, my = pygame.mouse.get_pos()
            tx += (mx - W / 2) * 0.16
            ty += (my - H / 2) * 0.16
        cam_k = 8
        if self.cine:
            self.cine['t'] += dt
            if self.cine['t'] >= self.cine['dur']:
                self.cine = None
            elif self.cine['kind'] in ('boss', 'trans', 'fintro') and self.cine['t'] < self.cine['dur'] - 0.5:
                tx, ty = self.cine['x'], self.cine['y'] - 20
                cam_k = 4
        pc = self.pr_camera() if self.story else None
        if pc:
            tx, ty = pc
            cam_k = 2.5
        tz = self.pr_zoom() if self.story else 1.0
        self.cam_zoom = getattr(self, 'cam_zoom', 1.0)
        self.cam_zoom += (tz - self.cam_zoom) * min(1.0, dt * 1.6)
        self.camx += (tx - self.camx) * min(1.0, dt * cam_k)
        self.camy += (ty - self.camy) * min(1.0, dt * cam_k)
        self.shake = max(0.0, self.shake - dt * 18)
        # ambiente
        target = self.ambient_target()
        for i in range(3):
            self.amb[i] += (target[i] - self.amb[i]) * min(1.0, dt * 0.8)
        mhp = self.me.get('mhp', 1) or 1
        f = self.me.get('hp', mhp) / mhp
        if self.hp_trail > f:
            self.hp_trail = max(f, self.hp_trail - dt * 0.4)
        else:
            self.hp_trail = f

    def ambient_target(self):
        pa = self.pr_ambient()
        if pa:
            return pa
        ph = self.storm[9]
        r = self.storm[2]
        if ph == 'hub':
            return (150, 138, 190)
        if self.gm.dungeons and self.gm.in_dungeon(self.px, self.py):
            return self.dg_ambient(self.gm.in_dungeon(self.px, self.py)) or (92, 84, 118)
        fl = self.story and self.gm.floor_at(self.px, self.py)
        if fl:
            return fl['amb']                     # dentro de una planta: su luz, ni día ni noche
        fa = self.final_ambient() if ph in ('final', 'alba') else None
        if fa:
            return fa
        if ph == 'noche':
            c = (62, 66, 118)
        elif ph == 'final':
            r_ = self.storm[2]
            c = (82, 56, 104) if r_ > 800 else ((62, 42, 88) if r_ > 560 else (36, 26, 58))
        elif ph == 'alba':
            c = (240, 200, 190)
        elif r > 4000:
            c = (255, 255, 255)
        elif r > 1500:
            c = (255, 236, 212) if ph == 'explora' else (250, 214, 186)
        else:
            c = (236, 176, 150) if ph == 'cierre' else (240, 196, 168)
        b = self.gm.biome_at(self.px, self.py)
        tint = {B_CURSED: (0.72, 0.7, 0.84), B_VOLCANO: (1.0, 0.86, 0.8), B_CRYSTAL: (0.88, 0.82, 1.0), B_SWAMP: (0.86, 0.92, 0.82),
                B_FOREST: (0.9, 0.95, 0.9)}.get(b)
        if tint and not self.story:
            c = (c[0] * tint[0], c[1] * tint[1], c[2] * tint[2])
        if self.story and getattr(self.gm, 'big', False):
            c = CO.grade(c, self.px // TILE, self.py // TILE)      # el mundo podrido: la luz de cada zona (corrupcion.py)
        return c

    def update_fx(self, dt):
        keep = []
        for f in self.fx:
            if f[0] in ('thrust',):
                f[4] += dt
                if f[4] < f[5]:
                    keep.append(f)
                continue
            if f[0] in ('portal', 'lblast'):
                idx = 3 if f[0] == 'portal' else 6
                f[idx] += dt
                if f[idx] < f[idx + 1]:
                    keep.append(f)
                continue
            if f[0] in ('whirl', 'whip'):
                if f[0] == 'whirl':
                    f[3] += dt
                    if f[3] < f[4]:
                        keep.append(f)
                else:
                    f[5] += dt
                    if f[5] < f[6]:
                        keep.append(f)
                continue
            if f[0] in ('slash', 'eslash'):
                f[6] += dt
                if f[6] < f[7]:
                    keep.append(f)
            elif f[0] in ('ring', 'flash'):
                f[4] += dt
                if f[4] < f[5]:
                    keep.append(f)
            elif f[0] == 'bolt':
                f[5] += dt
                if f[5] < f[6]:
                    keep.append(f)
        self.fx = keep
        tk = []
        for tx in self.texts:
            tx[6] -= dt
            tx[1] += tx[5] * dt
            tx[5] *= max(0.0, 1 - 2.5 * dt)
            if tx[6] > 0:
                tk.append(tx)
        self.texts = tk
        for n in self.notes:
            n[2] -= dt
        self.notes = [n for n in self.notes if n[2] > 0]
        if self.banners and not (self.story and self.jf_beat()):     # durante la escena de un jefe, los avisos esperan
            self.banners[0][2] -= dt
            if self.banners[0][2] <= 0:
                self.banners.pop(0)
        self.update_weather(dt)
        self.ambient_update(dt)
        if self.story:
            self.story_update(dt)

    # ------------------------------------------------------------ clima
    def update_weather(self, dt):
        b = self.gm.biome_at(self.camx, self.camy)
        wt = BIOMES[b].get('weather')
        if self.story and self.gm.floor_at(self.camx, self.camy):
            wt = None                            # dentro de una planta no llueve ni nieva
        ph = self.storm[9]
        if wt == 'luciernagas' and ph not in ('noche', 'final') and self.storm[2] > 1500:
            wt = 'polen'
        if self.story and getattr(self.gm, 'big', False) and not self.gm.floor_at(self.camx, self.camy):
            # el mundo podrido (corrupcion.py): sin polen donde la tierra está enferma, y niebla baja donde está reventada
            rot = CO.at(self.camx // TILE, self.camy // TILE)
            if wt == 'polen' and rot > 0.35:
                wt = None
            if rot > 0.66 and wt in (None, 'polen', 'esporas', 'luciernagas'):
                wt = 'niebla'
        self.wtype = wt
        R = self.rng
        rate = {'nieve': 70, 'brasas': 30, 'arena': 40, 'esporas': 14, 'luciernagas': 8, 'polen': 10, 'destellos': 14, 'niebla': 0}.get(wt, 0)
        n = rate * dt
        while n > 0:
            if R.random() < n:
                if wt == 'nieve':
                    self.weather.append([R.uniform(-50, W), -10, R.uniform(10, 40), R.uniform(50, 110), 12, R.uniform(1, 3), 'n'])
                elif wt == 'brasas':
                    self.weather.append([R.uniform(0, W), H + 10, R.uniform(-15, 15), R.uniform(-80, -30), 10, R.uniform(1.5, 3), 'b'])
                elif wt == 'arena':
                    self.weather.append([-20, R.uniform(0, H), R.uniform(300, 500), R.uniform(-20, 20), 4, R.uniform(1, 2), 'a'])
                elif wt == 'esporas':
                    self.weather.append([R.uniform(0, W), R.uniform(0, H), R.uniform(-10, 10), R.uniform(-15, -5), 6, R.uniform(1.5, 3), 'e'])
                elif wt == 'luciernagas':
                    self.weather.append([R.uniform(0, W), R.uniform(0, H), R.uniform(-15, 15), R.uniform(-15, 15), 6, 2.5, 'l'])
                elif wt == 'polen':
                    self.weather.append([R.uniform(0, W), R.uniform(0, H), R.uniform(10, 25), R.uniform(-5, 5), 6, 1.2, 'p'])
                elif wt == 'destellos':
                    self.weather.append([R.uniform(0, W), R.uniform(0, H), 0, R.uniform(-10, -3), 2.5, 2, 'd'])
            n -= 1
        keep = []
        for w_ in self.weather:
            w_[4] -= dt
            w_[0] += w_[2] * dt
            w_[1] += w_[3] * dt
            if w_[6] == 'l':
                w_[2] += R.uniform(-30, 30) * dt
                w_[3] += R.uniform(-30, 30) * dt
            if w_[4] > 0 and -60 < w_[0] < W + 60 and -60 < w_[1] < H + 60:
                keep.append(w_)
        self.weather = keep[-500:]
        if not self.cur_dungeon():
            self.ambient_spawn(b, dt)
        if wt == 'niebla':
            while len(self.fog) < 9:
                self.fog.append([R.uniform(-200, W), R.uniform(-100, H), R.uniform(8, 25), R.uniform(-5, 5), R.uniform(160, 300)])
        for f in self.fog:
            f[0] += f[2] * dt
            f[1] += f[3] * dt
        self.fog = [f for f in self.fog if f[0] < W + 300] if wt == 'niebla' else [f for f in self.fog if self.rng.random() > dt * 0.5]

    # ------------------------------------------------------------ coordenadas
    def world_to_screen(self, x, y):
        return x - self.camx + W / 2, y - self.camy + H / 2

    # ================================================================ dibujo
    def draw(self, dt):
        s = self.screen
        sh = self.shake * ajustes.get('shake')
        ox = self.camx - W / 2 + (self.rng.uniform(-sh, sh) if sh > 0.3 else 0)
        oy = self.camy - H / 2 + (self.rng.uniform(-sh, sh) if sh > 0.3 else 0)
        self.ox, self.oy = ox, oy
        lights = []
        glows = []
        self.draw_terrain(s, ox, oy, lights, glows)
        dg = self.cur_dungeon()
        if dg:
            if not self.draw_dg_world(s, ox, oy, dg, lights, glows):
                self.draw_dungeon_void(s, ox, oy, dg, lights)
        elif self.gm.h > self.gm.ih and self.gm.ih * TILE - oy < H and not getattr(self.gm, 'big', False):
            pygame.draw.rect(s, (14, 28, 56), (0, self.gm.ih * TILE - oy, W, H))
        self.alpha.fill((0, 0, 0, 0))
        self.draw_pois(s, ox, oy, lights, glows)
        self.draw_decals(self.alpha, ox, oy)
        self.draw_stains(self.alpha, ox, oy)
        if not dg:
            self.draw_d_ground(self.alpha, ox, oy)
        if self.storm[9] in ('final', 'alba'):
            if not self.draw_final_floor(self.alpha, ox, oy):
                self.draw_arena(self.alpha, ox, oy)
        if self.story:
            self.os_draw_ground(self.alpha, ox, oy)      # las fosas de Osric, en el suelo (client_osric.py)
            self.hu_draw_tide(self.alpha, ox, oy)        # la marea de Aguaclara, subiendo o bajando (client_hundida.py)
            self.rn_draw_ground(self.alpha, ox, oy)      # las ondas y la marea del Salón del Trono (client_reina.py)
            self.zh_draw_ground(self.alpha, ox, oy)      # por dónde va a cruzar el Simún (client_zahir.py)
        self.draw_hazards(self.alpha, ox, oy, glows, lights)
        if self.timestops:
            self.draw_timestops(self.alpha, ox, oy)
        s.blit(self.alpha, (0, 0))
        self.draw_loot(s, ox, oy, lights, glows)
        if self.story:
            self.jf_draw_fog(s, ox, oy, False)
        self.draw_entities(s, ox, oy, lights, glows)
        if self.story:
            self.jf_draw_fog(s, ox, oy, True)
            self.jf_draw_fx(s, ox, oy)
            self.zh_draw_storm(s)                        # la tormenta de la Garganta (client_zahir.py)
            self.mg_draw_fx(s, ox, oy)
            self.ar_draw_marks(s, ox, oy)
        self.draw_projectiles(s, ox, oy, lights, glows)
        self.parts.draw(s, ox, oy)
        self.draw_fx(s, ox, oy, glows)
        if not dg:
            self.ambient_draw_low(s, ox, oy)
        # iluminación
        amb = tuple(int(c) for c in self.amb)
        if min(amb) < 250:
            L = self.light
            L.fill(amb)
            for (x, y, r, col) in lights:
                sx, sy = x - ox, y - oy
                if -r < sx < W + r and -r < sy < H + r:
                    max_glow(L, sx, sy, r, col)
            s.blit(L, (0, 0), special_flags=pygame.BLEND_MULT)
        for (x, y, r, col) in glows:
            sx, sy = x - ox, y - oy
            if -r < sx < W + r and -r < sy < H + r:
                add_glow(s, sx, sy, r, shade(col, 0.62))
        self.parts.draw(s, ox, oy, glow_pass=True)
        self.draw_fx_glow(s, ox, oy)
        self.draw_impacts(s, ox, oy)
        if self.sflash:
            self.sflash[0] -= 1 / 60
            if self.sflash[0] <= 0:
                self.sflash = None
            else:
                fl_ = pygame.Surface((W, H))
                fl_.fill(shade(self.sflash[2], self.sflash[0] / self.sflash[1]))
                s.blit(fl_, (0, 0), special_flags=pygame.BLEND_ADD)
        if dg:
            self.draw_dg_overlay(s, dg)
        if not dg:
            self.draw_d_luna(s)
            self.draw_d_wx(s)
            self.draw_d_world(s, ox, oy)
            self.draw_d_zones(s, ox, oy, True)
            self.draw_storm(s, ox, oy)
            self.draw_weather(s)
            self.ambient_draw_high(s, ox, oy)
        if self.dg_fade > 0:
            self.dg_fade = max(0.0, self.dg_fade - 1 / 50)
            fd = pygame.Surface((W, H), pygame.SRCALPHA)
            fd.fill((10, 4, 20, int(255 * min(1.0, self.dg_fade * 1.4))))
            s.blit(fd, (0, 0))
            for i in range(6):
                a_ = self.t * 3 + i
                pygame.draw.circle(s, (150, 90, 255), (W / 2, H / 2), int((1 - self.dg_fade) * 700 + i * 30), 3)
        self.draw_texts(s, ox, oy)
        self.draw_mark_world(s, ox, oy)
        self.draw_d_pings(s, ox, oy)
        self.draw_d_throws(s, ox, oy)
        z = getattr(self, 'cam_zoom', 1.0)
        if z > 1.01:
            # zoom de cámara (escenas medio cinemáticas): se amplía el centro de la pantalla, solo el mundo
            cw, ch = int(W / z), int(H / z)
            sub = s.subsurface(((W - cw) // 2, (H - ch) // 2, cw, ch)).copy()
            pygame.transform.scale(sub, (W, H), s)
        s.blit(self.vignette, (0, 0))
        self.draw_hud(s)
        self.draw_d_hud(s)
        self.draw_fps(s, dt)

    # ------------------------------------------------------------ terreno
    def draw_terrain(self, s, ox, oy, lights, glows):
        CS = CHUNK * TILE
        gm = self.gm
        x0, x1 = int(ox // CS), int((ox + W) // CS)
        y0, y1 = int(oy // CS), int((oy + H) // CS)
        nch = gm.w // CHUNK
        nchy = (gm.h + CHUNK - 1) // CHUNK
        built = 0
        if self.terrain.dirty:
            self.terrain.rebuild_dirty(2)
        for cy in range(y0, y1 + 1):
            for cx in range(x0, x1 + 1):
                if 0 <= cx < nch and 0 <= cy < nchy:
                    surf = self.terrain.get(cx, cy)
                    s.blit(surf, (cx * CS - ox, cy * CS - oy))
                else:
                    pygame.draw.rect(s, (14, 28, 56), (cx * CS - ox, cy * CS - oy, CS, CS))
        # precarga de bloques vecinos
        for cy in range(y0 - 1, y1 + 2):
            for cx in range(x0 - 1, x1 + 2):
                if 0 <= cx < nch and 0 <= cy < nchy and (cx, cy) not in self.terrain.cache:
                    if built < 1:
                        self.terrain.get(cx, cy)
                        built += 1
        # agua y lava animadas
        t = self.t
        for cy in range(y0, y1 + 1):
            for cx in range(x0, x1 + 1):
                meta = self.terrain.meta.get((cx, cy))
                if not meta:
                    continue
                water, lava, lts, fires = meta[:4]
                for (tx, ty, tt) in water:
                    hsh = (tx * 7 + ty * 13) % 9
                    if hsh < 2:
                        ph = t * 1.2 + tx * 0.7 + ty * 0.3
                        sx, sy = tx * TILE - ox + 6 + math.sin(ph) * 5, ty * TILE - oy + 14 + hsh * 6
                        a = (math.sin(ph * 1.3) + 1) / 2
                        col = mix(TILE_COLORS[tt], (200, 230, 255), 0.2 + 0.3 * a)
                        pygame.draw.line(s, col, (sx, sy), (sx + 10, sy), 1)
                for (tx, ty) in lava:
                    sx, sy = tx * TILE - ox + 16, ty * TILE - oy + 16
                    if (tx + ty) % 2 == 0:
                        p = math.sin(t * 2 + tx * 1.3 + ty * 0.7)
                        pygame.draw.circle(s, (255, 190 + int(40 * p), 60), (sx + math.sin(t + tx) * 6, sy + math.cos(t * 0.8 + ty) * 6), 3 + p * 1.5)
                    if (tx * 3 + ty) % 3 == 0:
                        lights.append((tx * TILE + 16, ty * TILE + 16, 90, (255, 120, 40)))
                    if (tx * 5 + ty * 3) % 7 == 0 and self.rng.random() < 0.02:
                        self.parts.add(tx * TILE + self.rng.uniform(0, 32), ty * TILE + self.rng.uniform(0, 32), 0, -40, 1.0, 3, (255, 140, 40), 1)
                for (x, y, r, col) in lts:
                    lights.append((x, y, r, col))
                    if self.rng.random() < 0.004:
                        self.parts.add(x + self.rng.uniform(-10, 10), y, 0, -20, 1.5, 3, col, 1)
                for (x, y) in fires:
                    lights.append((x, y, 220, (255, 160, 70)))
                    sx, sy = x - ox, y - oy
                    for i in range(3):
                        fl = math.sin(t * 9 + i * 2)
                        pygame.draw.circle(s, (255, 120 + i * 50, 30 + i * 30), (sx + fl * 2, sy - i * 4), 7 - i * 2 + fl)
                    glows.append((x, y - 4, 40, (255, 120, 40)))
                    if self.rng.random() < 0.15:
                        self.parts.add(x + self.rng.uniform(-4, 4), y - 6, self.rng.uniform(-8, 8), -60, 0.9, 2.5, (255, 170, 60), 1)
        vis = [m for m in (self.terrain.meta.get((cx, cy)) for cy in range(y0, y1 + 1) for cx in range(x0, x1 + 1)) if m and len(m) > 5]
        self.draw_vegetation(s, ox, oy, vis)

    # ------------------------------------------------------------ puntos de interés
    def draw_pois(self, s, ox, oy, lights, glows):
        t = self.t
        if self.hub:
            mych = self.me.get('char')
            self.draw_hub_floor(s, ox, oy)
            self.draw_d_obras(s, ox, oy, lights, glows)
            for poi in self.gm.pois:
                sx, sy = poi['x'] - ox, poi['y'] - oy
                if not (-80 < sx < W + 80 and -80 < sy < H + 80):
                    continue
                if self.draw_d_station(s, poi, sx, sy, lights, glows) or self.draw_hub_station(s, poi, sx, sy, lights, glows) or \
                        self.draw_ext_station(s, poi, sx, sy, lights, glows):
                    continue
                if poi['k'] == 'pedestal':
                    ch = poi['char']
                    near = (poi['x'] - self.px) ** 2 + (poi['y'] - self.py) ** 2 < 70 ** 2
                    locked = ch not in self.save['chars']
                    gfx.draw_statue(s, sx, sy, ch, t, ch == mych, near)
                    if locked:
                        for i in range(6):
                            a_ = i / 6 * TAU + 0.4
                            pygame.draw.line(s, (90, 84, 96), (sx + math.cos(a_) * 26, sy - 6 + math.sin(a_) * 16), (sx, sy - 14), 2)
                        pygame.draw.rect(s, (150, 140, 150), (sx - 7, sy - 18, 14, 11))
                        pygame.draw.arc(s, (150, 140, 150), (sx - 5, sy - 27, 10, 13), 0, math.pi, 2)
                    else:
                        glows.append((poi['x'], poi['y'] - 6, 26 if not near else 40, shade(CHARACTERS[ch]['col'], 0.8)))
                        lights.append((poi['x'], poi['y'], 160, CHARACTERS[ch]['col2']))
                    self.F.blit(s, 'small', CHARACTERS[ch]['name'] + (' (bloqueado)' if locked else ''), sx, sy + 26,
                                (255, 225, 160) if ch == mych else ((150, 130, 130) if locked else (220, 215, 205)), 'tc')
                elif poi['k'] == 'table':
                    shadow(s, sx + 8, sy + 12, 62, 40, 90)
                    pygame.draw.circle(s, (70, 46, 30), (sx, sy), 56)
                    pygame.draw.circle(s, (110, 76, 46), (sx, sy - 4), 54)
                    pygame.draw.circle(s, (140, 100, 60), (sx, sy - 4), 54, 3)
                    mm = pygame.transform.smoothscale(self.table_map(), (70, 70))
                    s.blit(mm, (sx - 35, sy - 39))
                    pygame.draw.rect(s, (200, 170, 110), (sx - 36, sy - 40, 72, 72), 2)
                    glows.append((poi['x'], poi['y'] - 4, 60, (120, 90, 40)))
                    lights.append((poi['x'], poi['y'], 260, (255, 210, 150)))
                    self.F.blit(s, 'small', 'La Mesa Redonda', sx, sy + 58, (255, 225, 160), 'tc')
                elif poi['k'] == 'arsenal':
                    shadow(s, sx + 8, sy + 14, 60, 18, 90)
                    pygame.draw.rect(s, (70, 48, 30), (sx - 60, sy - 34, 120, 50), border_radius=4)
                    pygame.draw.rect(s, (120, 84, 50), (sx - 60, sy - 34, 120, 50), 3, border_radius=4)
                    for i, cat in enumerate(('espada', 'lanza', 'hacha', 'mandoble', 'arco', 'martillo')):
                        gfx.draw_weapon(s, cat, sx - 48 + i * 19, sy + 10, -math.pi / 2, 0.75)
                    glows.append((poi['x'], poi['y'] - 10, 50, (110, 90, 50)))
                    lights.append((poi['x'], poi['y'], 220, (255, 210, 160)))
                    self.F.blit(s, 'small', 'Arsenal', sx, sy + 22, (255, 225, 160), 'tc')
                elif poi['k'] == 'label':
                    self.F.blit(s, 'small', poi['text'], sx, sy, (230, 210, 170), 'tc')
            return
        for (gx, gy) in self.gm.graces:
            sx, sy = gx - ox, gy - oy
            if -100 < sx < W + 100 and -100 < sy < H + 100:
                shadow(s, sx + 3, sy + 6, 10, 5, 80)
                pygame.draw.line(s, (120, 100, 60), (sx, sy + 6), (sx, sy - 14), 3)
                for i in range(6):
                    a = t * 1.5 + i / 6 * TAU
                    pygame.draw.circle(s, (255, 220, 120), (sx + math.cos(a) * 10, sy - 10 + math.sin(a) * 4), 2)
                glows.append((gx, gy - 12, 34, (255, 200, 90)))
                lights.append((gx, gy, 260, (255, 210, 140)))
                if self.rng.random() < 0.1:
                    self.parts.add(gx + self.rng.uniform(-14, 14), gy, 0, -35, 1.4, 3, (255, 210, 110), 1)
        for mx_, my_ in self.monos:
            sx, sy = mx_ - ox, my_ - oy
            if -80 < sx < W + 80 and -120 < sy < H + 80:
                shadow(s, sx + 10, sy + 16, 34, 14, 110)
                pts = [(sx - 26, sy + 20), (sx - 18, sy - 62), (sx, sy - 80), (sx + 18, sy - 62), (sx + 26, sy + 20)]
                pygame.draw.polygon(s, (14, 8, 22), pts)
                pygame.draw.polygon(s, (170, 90, 255), pts, 2)
                for j in range(4):
                    yy = sy - 50 + j * 16
                    pygame.draw.line(s, (210, 150, 255), (sx - 6, yy), (sx + 6, yy + 5), 2)
                glows.append((mx_, my_ - 30, 46, (110, 50, 190)))
                lights.append((mx_, my_, 200, (180, 120, 255)))
        if self.portal:
            px_, py_ = self.portal
            sx, sy = px_ - ox, py_ - oy
            if -200 < sx < W + 200 and -200 < sy < H + 200:
                pygame.draw.ellipse(s, (10, 4, 18), (sx - 62, sy - 40, 124, 80))
                for arm in range(5):
                    pts = []
                    for j in range(18):
                        a = -t * 2.4 + arm / 5 * TAU + j * 0.32
                        rr = 70 * (1 - j / 18)
                        pts.append((sx + math.cos(a) * rr, sy + math.sin(a) * rr * 0.62))
                    pygame.draw.lines(s, mix((190, 110, 255), (255, 210, 120), arm % 2 * 0.6), False, pts, 3)
                pygame.draw.ellipse(s, (230, 190, 255), (sx - 72, sy - 46, 144, 92), 3)
                pygame.draw.ellipse(s, (255, 210, 130), (sx - 78, sy - 50, 156, 100), 1)
                glows.append((px_, py_, 110, (120, 60, 200)))
                glows.append((px_, py_, 40, (255, 220, 255)))
                lights.append((px_, py_, 420, (200, 140, 255)))
                for i in range(3):
                    a = self.rng.random() * TAU
                    self.parts.add(px_ + math.cos(a) * 160, py_ + math.sin(a) * 110, -math.cos(a) * 200, -math.sin(a) * 140, 0.8, 4, (210, 170, 255), 1)
                self.F.blit(s, 'small', 'Portal del Eclipse', sx, sy + 56, (230, 200, 255), 'tc')
        for poi in self.gm.pois:
            if poi['k'] not in ('dungeon', 'dexit'):
                continue
            sx, sy = poi['x'] - ox, poi['y'] - oy
            if not (-90 < sx < W + 90 and -90 < sy < H + 90):
                continue
            if poi['k'] == 'dungeon':
                shadow(s, sx + 6, sy + 10, 40, 18, 90)
                pygame.draw.ellipse(s, (70, 64, 76), (sx - 38, sy - 26, 76, 50))
                pygame.draw.ellipse(s, (12, 8, 18), (sx - 28, sy - 18, 56, 36))
                for i in range(4):
                    pygame.draw.line(s, (60, 54, 64), (sx - 22 + i * 3, sy - 10 + i * 6), (sx + 22 - i * 3, sy - 10 + i * 6), 2)
                for sd in (-1, 1):
                    pygame.draw.circle(s, (100, 96, 106), (sx + sd * 34, sy - 16), 9)
                    pygame.draw.circle(s, (130, 126, 136), (sx + sd * 34 - 2, sy - 18), 6)
                glows.append((poi['x'], poi['y'], 40, (110, 50, 170)))
                lights.append((poi['x'], poi['y'], 200, (170, 110, 255)))
                if self.rng.random() < 0.2:
                    self.parts.add(poi['x'] + self.rng.uniform(-20, 20), poi['y'], 0, -40, 1.2, 3, (180, 120, 255), 1)
                self.F.blit(s, 'small', poi['name'], sx, sy + 28, (210, 170, 255), 'tc')
            else:
                for i in range(3):
                    a0 = -t * (2 + i) + i * 2
                    pts = [(sx + math.cos(a0 + j * 0.4) * (30 - j * 2), sy + math.sin(a0 + j * 0.4) * (18 - j)) for j in range(12)]
                    pygame.draw.lines(s, (180, 120, 255), False, pts, 2)
                glows.append((poi['x'], poi['y'], 50, (120, 60, 200)))
                lights.append((poi['x'], poi['y'], 240, (170, 110, 255)))
                self.F.blit(s, 'small', 'Salida', sx, sy + 24, (210, 170, 255), 'tc')
        for mid, mx, my in self.merchants:
            sx, sy = mx - ox, my - oy
            if -80 < sx < W + 80 and -80 < sy < H + 80:
                face = math.atan2(self.py - my, self.px - mx)
                pygame.draw.rect(s, (90, 64, 40), (sx - 26, sy - 6, 18, 16), border_radius=3)
                pygame.draw.rect(s, (130, 96, 60), (sx - 26, sy - 6, 18, 16), 2, border_radius=3)
                gfx.draw_humanoid(s, sx, sy, face, (110, 90, 70), (180, 150, 100), 'bandido', t, 1.05, None, None, False, False)
                pygame.draw.circle(s, (120, 80, 50), (sx + math.cos(face + math.pi) * 9, sy + math.sin(face + math.pi) * 9), 8)
                lx, ly = sx + 16, sy - 16
                pygame.draw.line(s, (70, 60, 50), (sx + 8, sy - 2), (lx, ly), 2)
                pygame.draw.circle(s, (255, 210, 120), (lx, ly), 4)
                glows.append((mx + 16, my - 16, 26, (255, 190, 90)))
                lights.append((mx, my, 220, (255, 200, 130)))
                self.F.blit(s, 'small', 'Mercader', sx, sy + 20, (255, 214, 120), 'tc')
        self.draw_d_smiths(s, ox, oy, lights, glows)
        self.draw_d_npcs(s, ox, oy, lights, glows)
        for i, (cx, cy) in enumerate(self.gm.churches):
            sx, sy = cx - ox, cy - oy
            if -120 < sx < W + 120 and -120 < sy < H + 120:
                used = i in self.me.get('ch', [])
                col = (255, 240, 200) if not used else (120, 110, 100)
                pygame.draw.rect(s, (90, 80, 70), (sx - 14, sy - 10, 28, 20))
                pygame.draw.rect(s, (150, 140, 120), (sx - 12, sy - 12, 24, 18))
                pygame.draw.line(s, col, (sx, sy - 24), (sx, sy - 2), 3)
                pygame.draw.line(s, col, (sx - 7, sy - 17), (sx + 7, sy - 17), 3)
                if not used:
                    glows.append((cx, cy - 14, 40, (255, 230, 170)))
                    lights.append((cx, cy, 200, (255, 230, 190)))
        for cid, (cx, cy, tier) in self.gm.chests_near(self.camx, self.camy):
            sx, sy = cx - ox, cy - oy
            if -40 < sx < W + 40 and -40 < sy < H + 40:
                opened = cid in self.opened
                shadow(s, sx + 3, sy + 9, 15, 6, 90)
                wood = (120, 76, 40) if tier < 3 else (90, 60, 90)
                trim = (220, 180, 80) if tier < 3 else (230, 200, 255)
                pygame.draw.rect(s, shade(wood, 0.7), (sx - 13, sy - 6, 26, 16), border_radius=2)
                if opened:
                    ot = self.chest_t.get(cid)
                    pr = min(1.0, (t - ot) / 0.4) if ot else 1.0
                    lid_y = sy - 10 - 6 * ease(pr)
                    lid_h = 10 - 2 * ease(pr)
                    pygame.draw.rect(s, (30, 20, 16), (sx - 11, sy - 6, 22, 7))
                    if pr < 1:
                        glows.append((cx, cy - 8, 30, (255, 220, 140)))
                    pygame.draw.rect(s, wood, (sx - 13, lid_y, 26, lid_h), border_radius=2)
                    pygame.draw.rect(s, trim, (sx - 13, lid_y, 26, lid_h), 1, border_radius=2)
                else:
                    pygame.draw.rect(s, wood, (sx - 13, sy - 10, 26, 10), border_radius=3)
                    pygame.draw.rect(s, trim, (sx - 13, sy - 10, 26, 20), 1, border_radius=2)
                    pygame.draw.rect(s, trim, (sx - 2, sy - 3, 4, 5))
                    glows.append((cx, cy - 2, 22, (180, 140, 60) if tier < 3 else (160, 120, 220)))

    # ------------------------------------------------------------ peligros (capa alfa)
    def draw_hazards(self, A, ox, oy, glows, lights):
        t = self.t
        for h in self.hz:
            k = h[0]
            if k == 'c':
                _, x, y, r, prog, elem, team, typ = h
                sx, sy = x - ox, y - oy
                if team:
                    col = ELEM_COLORS.get(elem, (255, 220, 120)) if elem else (120, 200, 255)
                else:
                    col = (255, 60, 40) if not elem or elem in ('', 'roca') else mix((255, 50, 40), ELEM_COLORS.get(elem, (255, 60, 40)), 0.35)
                if typ == 3:
                    col = (255, 80, 50) if not team else col
                elif typ == 7:
                    col = (200, 120, 50) if not team else (120, 180, 80)
                elif typ in (8, 9):
                    col = (255, 170, 70) if typ == 8 else (240, 214, 150)      # las velas y la cera de la Madre Ilse
                elif typ == 10:
                    col = (70, 170, 220)                                       # el agua de la Reina Ahogada
                elif typ == 11:
                    col = (230, 160, 70)                                       # la arena de Zahir
                pygame.draw.circle(A, (*col, 46), (sx, sy), r)
                pygame.draw.circle(A, (*col, 90), (sx, sy), max(1, r * prog))
                pygame.draw.circle(A, (*col, 190), (sx, sy), r, 2)
                if typ == 8:
                    self.il_draw_candle(A, x, y, sx, sy, r, prog, glows, lights)          # client_ilse.py
                elif typ == 9:
                    self.il_draw_drip(A, x, y, sx, sy, r, prog, glows)
                elif typ == 10:
                    self.rn_draw_water(A, x, y, sx, sy, r, prog, glows)              # client_reina.py
                elif typ == 11:
                    self.zh_draw_burst(A, x, y, sx, sy, r, prog)                     # client_zahir.py
                elif typ == 1:
                    fall = (1 - prog) * 520
                    glows.append((x + fall * 0.4, y - fall, 30 + r * 0.15, mix(col, (255, 200, 120), 0.5)))
                    lights.append((x, y, r * 1.5, col))
                    if self.rng.random() < 0.5:
                        self.parts.add(x + fall * 0.4, y - fall, self.rng.uniform(-30, 30), -60, 0.4, 5, mix(col, (255, 230, 150), 0.4), 1)
                elif typ == 2:
                    glows.append((x, y, r * (0.3 + prog * 0.5), (150, 130, 80)))
                elif typ == 4:
                    glows.append((x, y, r * (0.3 + prog * 0.6), (120, 130, 230)))
                elif typ == 6:
                    if prog > 0.75 or int(t * 10) % 3 == 0:
                        rr_ = random.Random(int(x * 7 + y))
                        pts_ = [(sx + rr_.uniform(-30, 30), sy - 500)]
                        for q in range(6):
                            pts_.append((pts_[-1][0] + rr_.uniform(-24, 24), sy - 500 + (q + 1) * 500 / 6))
                        pygame.draw.lines(A, (255, 255, 210, int(60 + 180 * prog)), False, pts_, 2)
                    glows.append((x, y, r * (0.3 + prog * 0.6), (200, 190, 90)))
                elif typ == 5:
                    fall = (1 - prog) * 360
                    bx_, by_ = sx, sy - fall
                    pygame.draw.line(A, (225, 225, 240, 235), (bx_, by_ - 40), (bx_, by_ + 6), 5)
                    pygame.draw.polygon(A, (240, 240, 250, 235), [(bx_ - 4, by_ + 4), (bx_ + 4, by_ + 4), (bx_, by_ + 14)])
                    pygame.draw.line(A, (200, 160, 80, 235), (bx_ - 9, by_ - 28), (bx_ + 9, by_ - 28), 4)
                    pygame.draw.line(A, (90, 30, 30, 235), (bx_, by_ - 28), (bx_, by_ - 44), 4)
            elif k == 'r':
                _, x, y, r, w, elem, team = h
                col = ELEM_COLORS.get(elem, (255, 120, 80)) if elem else ((255, 160, 120) if not team else (200, 220, 255))
                pygame.draw.circle(A, (*col, 150), (x - ox, y - oy), r + w / 2, int(w))
                pygame.draw.circle(A, (255, 255, 255, 200), (x - ox, y - oy), r, 2)
                if self.rng.random() < 0.5:
                    a = self.rng.random() * TAU
                    self.parts.add(x + math.cos(a) * r, y + math.sin(a) * r, math.cos(a) * 60, math.sin(a) * 60, 0.3, 5, col, 1)
            elif k == 'o':
                _, x, y, r, n, ang, vis = h
                sx, sy = x - ox, y - oy
                for i in range(n):
                    aa = ang + i / n * TAU
                    qx, qy = sx + math.cos(aa) * r, sy + math.sin(aa) * r
                    if vis == 'chakram':
                        pygame.draw.circle(A, (230, 235, 245, 230), (qx, qy), 9, 3)
                        glows.append((x + math.cos(aa) * r, y + math.sin(aa) * r, 16, (200, 210, 240)))
                    else:
                        pygame.draw.circle(A, (190, 160, 255, 240), (qx, qy), 7)
                        glows.append((x + math.cos(aa) * r, y + math.sin(aa) * r, 22, (150, 110, 255)))
                        lights.append((x + math.cos(aa) * r, y + math.sin(aa) * r, 80, (150, 110, 255)))
                pygame.draw.circle(A, (200, 180, 255, 40), (sx, sy), r, 1)
            elif k == 'm':
                _, x, y, armed = h
                sx, sy = x - ox, y - oy
                pygame.draw.circle(A, (40, 36, 40, 255), (sx, sy), 9)
                pygame.draw.circle(A, (120, 110, 100, 255), (sx, sy), 9, 2)
                if armed and int(t * 4) % 2:
                    glows.append((x, y, 12, (255, 40, 30)))
                pygame.draw.circle(A, (255, 60, 40, 255) if armed else (120, 120, 120, 255), (sx, sy), 3)
            elif k == 'b':
                _, x, y, a, L, w, active, elem = h[:8]
                pteam = len(h) > 8 and h[8]
                col = ELEM_COLORS.get(elem, (230, 120, 255)) if elem else ((150, 120, 255) if pteam else (220, 120, 255))
                sx, sy = x - ox, y - oy
                ex, ey = sx + math.cos(a) * L, sy + math.sin(a) * L
                if not active:
                    if int(t * 14) % 2:
                        pygame.draw.line(A, (255, 60, 60, 170), (sx, sy), (ex, ey), 3)
                    poly = self.rect_poly(sx, sy, a, L, w)
                    pygame.draw.polygon(A, (255, 60, 60, 40), poly)
                else:
                    poly = self.rect_poly(sx, sy, a, L, w)
                    pygame.draw.polygon(A, (*col, 170), poly)
                    pygame.draw.line(A, (255, 255, 255, 240), (sx, sy), (ex, ey), max(2, w // 4))
                    for i in range(3):
                        d = self.rng.uniform(40, L)
                        glows.append((x + math.cos(a) * d, y + math.sin(a) * d, w, shade(col, 0.6)))
                    lights.append((x + math.cos(a) * L / 2, y + math.sin(a) * L / 2, L * 0.6, col))
            elif k == 'f':
                _, x, y, r, kind, dur = h
                sx, sy = x - ox, y - oy
                fade = min(1.0, dur / 0.6)
                if kind in ('tornado', 'remolino'):
                    self.draw_ext_field(A, kind, x, y, sx, sy, r, fade, lights)
                elif kind == 'cera':
                    self.il_draw_wax(A, x, y, sx, sy, r, fade, lights)                    # client_ilse.py
                elif kind == 'fuego':
                    pygame.draw.circle(A, (255, 110, 30, int(60 * fade)), (sx, sy), r)
                    for _ in range(3):
                        a = self.rng.random() * TAU
                        d = math.sqrt(self.rng.random()) * r
                        self.parts.add(x + math.cos(a) * d, y + math.sin(a) * d, 0, -50, 0.6, 6, (255, 140, 40), 1)
                    lights.append((x, y, r * 1.5, (255, 130, 50)))
                elif kind == 'sangre':
                    pygame.draw.circle(A, (120, 6, 18, int(120 * fade)), (sx, sy), r)
                    pygame.draw.circle(A, (200, 20, 40, int(160 * fade)), (sx, sy), r, 2)
                    if self.rng.random() < 0.4:
                        a = self.rng.random() * TAU
                        d = math.sqrt(self.rng.random()) * r
                        self.parts.add(x + math.cos(a) * d, y + math.sin(a) * d, 0, -30, 0.5, 3, (220, 30, 50), 0)
                elif kind == 'hielo':
                    pygame.draw.circle(A, (170, 225, 255, int(70 * fade)), (sx, sy), r)
                    pygame.draw.circle(A, (230, 245, 255, int(140 * fade)), (sx, sy), r, 2)
                    for j in range(5):
                        a_ = j * 1.3
                        pygame.draw.line(A, (255, 255, 255, int(120 * fade)), (sx, sy), (sx + math.cos(a_) * r * 0.8, sy + math.sin(a_) * r * 0.8), 1)
                elif kind == 'tinta':
                    pygame.draw.circle(A, (6, 14, 18, int(170 * fade)), (sx, sy), r)
                    pygame.draw.circle(A, (60, 230, 190, int(120 * fade)), (sx, sy), r, 2)
                    for i in range(3):
                        a = t * 0.6 + i * 2.1 + x * 0.01
                        pygame.draw.circle(A, (60, 230, 190, int(90 * fade)), (sx + math.cos(a) * r * 0.5, sy + math.sin(a) * r * 0.4),
                                           int(4 + 3 * math.sin(t * 3 + i)), 1)
                elif kind == 'fuego_negro':
                    pygame.draw.circle(A, (20, 4, 14, int(120 * fade)), (sx, sy), r)
                    pygame.draw.circle(A, (255, 90, 30, int(170 * fade)), (sx, sy), r, 3)
                    for i in range(14):
                        a = t * 0.6 + i / 14 * TAU
                        rr = r * (0.94 + 0.05 * math.sin(t * 5 + i))
                        pygame.draw.circle(A, (255, 110, 30, int(160 * fade)), (sx + math.cos(a) * rr, sy + math.sin(a) * rr), 5)
                    for _ in range(3):
                        a = self.rng.random() * TAU
                        d = math.sqrt(self.rng.random()) * r
                        if self.rng.random() < 0.35:
                            self.parts.add(x + math.cos(a) * d, y + math.sin(a) * d, 0, -90, 0.45, 6, (24, 8, 20), 3)
                        self.parts.add(x + math.cos(a) * d, y + math.sin(a) * d, self.rng.uniform(-10, 10), -80, 0.5, 4, (255, 100, 30), 1)
                    lights.append((x, y, r * 1.4, (180, 60, 40)))
                elif kind == 'glaciar':
                    pygame.draw.circle(A, (170, 230, 255, int(90 * fade)), (sx, sy), r)
                    pygame.draw.circle(A, (230, 250, 255, 220), (sx, sy), r, 3)
                    for i in range(10):
                        a = i / 10 * TAU + 0.3
                        pygame.draw.line(A, (240, 255, 255, 200), (sx, sy), (sx + math.cos(a) * r * 0.95, sy + math.sin(a) * r * 0.95), 2)
                    if self.rng.random() < 0.7:
                        a = self.rng.random() * TAU
                        d = math.sqrt(self.rng.random()) * r
                        self.parts.add(x + math.cos(a) * d, y + math.sin(a) * d, 0, -20, 0.8, 3, (230, 250, 255), 1)
                    lights.append((x, y, r * 1.5, (170, 230, 255)))
                elif kind == 'lunaroja':
                    pygame.draw.circle(A, (120, 0, 20, int(70 * fade)), (sx, sy), r)
                    pygame.draw.circle(A, (230, 30, 60, 200), (sx, sy), int(r * (0.3 + 0.7 * fade)), 3)
                    pygame.draw.circle(A, (230, 30, 60, 230), (sx, sy - 60), 26)
                    for _ in range(4):
                        a = self.rng.random() * TAU
                        self.parts.add(x + math.cos(a) * r, y + math.sin(a) * r, -math.cos(a) * r * 1.6, -math.sin(a) * r * 1.6, 0.5, 4, (220, 30, 50), 1)
                    lights.append((x, y, r * 1.2, (230, 40, 60)))
                elif kind == 'agujero':
                    pulse = 0.5 + 0.5 * math.sin(t * 8)
                    pygame.draw.circle(A, (40, 0, 60, int(80 * fade)), (sx, sy), r)
                    for i in range(5):
                        pts_ = []
                        for j in range(14):
                            a = -t * 3 + i / 5 * TAU + j * 0.33
                            rr = r * (1 - j / 14)
                            pts_.append((sx + math.cos(a) * rr, sy + math.sin(a) * rr))
                        pygame.draw.lines(A, (170, 90, 255, 200), False, pts_, 2)
                    pygame.draw.circle(A, (0, 0, 0, 255), (sx, sy), int(26 + 6 * pulse))
                    pygame.draw.circle(A, (220, 170, 255, 255), (sx, sy), int(28 + 6 * pulse), 2)
                    for _ in range(4):
                        a = self.rng.random() * TAU
                        self.parts.add(x + math.cos(a) * r, y + math.sin(a) * r, -math.cos(a) * r * 2.2, -math.sin(a) * r * 2.2, 0.45, 3, (200, 140, 255), 1)
                    lights.append((x, y, r * 1.3, (160, 90, 255)))
                elif kind == 'veneno':
                    pygame.draw.circle(A, (110, 200, 50, int(70 * fade)), (sx, sy), r)
                    if self.rng.random() < 0.6:
                        a = self.rng.random() * TAU
                        d = math.sqrt(self.rng.random()) * r
                        self.parts.add(x + math.cos(a) * d, y + math.sin(a) * d, 0, -20, 1.0, 6, (130, 220, 60), 3)
                elif kind == 'sagrado':
                    pygame.draw.circle(A, (255, 230, 150, int(50 * fade)), (sx, sy), r)
                    pygame.draw.circle(A, (255, 240, 180, int(200 * fade)), (sx, sy), r, 2)
                    for i in range(8):
                        a = t * 0.8 + i / 8 * TAU
                        pygame.draw.circle(A, (255, 240, 190, int(220 * fade)), (sx + math.cos(a) * r * 0.85, sy + math.sin(a) * r * 0.85), 4)
                    lights.append((x, y, r * 1.6, (255, 230, 170)))
                    if self.rng.random() < 0.4:
                        self.parts.add(x + self.rng.uniform(-r, r) * 0.7, y + self.rng.uniform(-r, r) * 0.7, 0, -50, 0.9, 4, (255, 230, 150), 1)
                elif kind == 'flechas':
                    pygame.draw.circle(A, (255, 255, 255, 30), (sx, sy), r)
                    pygame.draw.circle(A, (230, 230, 200, 150), (sx, sy), r, 1)
                    for _ in range(4):
                        a = self.rng.random() * TAU
                        d = math.sqrt(self.rng.random()) * r
                        self.fx.append(['bolt', x + math.cos(a) * d - 30, y + math.sin(a) * d - 120, x + math.cos(a) * d, y + math.sin(a) * d, 0.0, 0.06, None])
                elif kind == 'cupula':
                    pygame.draw.circle(A, (120, 180, 255, int(45 * fade)), (sx, sy), r)
                    pygame.draw.circle(A, (200, 230, 255, int(200 * fade)), (sx, sy), r, 3)
                    for i in range(12):
                        a = t * 0.5 + i / 12 * TAU
                        pygame.draw.line(A, (200, 230, 255, int(90 * fade)), (sx, sy), (sx + math.cos(a) * r, sy + math.sin(a) * r), 1)
                    lights.append((x, y, r * 1.5, (160, 200, 255)))
                elif kind == 'anillo':
                    pygame.draw.circle(A, (255, 110, 30, int(40 * fade)), (sx, sy), r)
                    pygame.draw.circle(A, (255, 170, 60, int(200 * fade)), (sx, sy), r, 3)
                    for _ in range(4):
                        aa = self.rng.random() * TAU
                        self.parts.add(x + math.cos(aa) * r, y + math.sin(aa) * r, 0, -70, 0.5, 6, (255, 130, 40), 1)
                    lights.append((x, y, r * 1.6, (255, 130, 50)))
                elif kind == 'rayos':
                    pygame.draw.circle(A, (120, 140, 255, int(40 * fade)), (sx, sy), r)
                    pygame.draw.circle(A, (180, 200, 255, int(170 * fade)), (sx, sy), r, 2)
                    lights.append((x, y, r * 1.3, (140, 150, 255)))
                elif kind == 'reflejo':
                    pygame.draw.circle(A, (150, 200, 255, 60), (sx, sy), r)
                    pygame.draw.circle(A, (220, 240, 255, 220), (sx, sy), r, 3)
                    for i in range(6):
                        aa = -t * 2 + i / 6 * TAU
                        pygame.draw.line(A, (220, 240, 255, 160), (sx + math.cos(aa) * r * 0.6, sy + math.sin(aa) * r * 0.6), (sx + math.cos(aa + 0.5) * r, sy + math.sin(aa + 0.5) * r), 2)
                elif kind == 'refugio':
                    pygame.draw.circle(A, (255, 220, 120, 60), (sx, sy), r)
                    pygame.draw.circle(A, (255, 235, 160, 230), (sx, sy), r, 4)
                    glows.append((x, y, r, (120, 100, 40)))
                    lights.append((x, y, r * 2, (255, 230, 150)))
                elif kind == 'humo':
                    for i in range(6):
                        a_ = t * 0.8 + i
                        pygame.draw.circle(A, (120, 120, 130, int(110 * fade)), (sx + math.cos(a_) * r * 0.5, sy + math.sin(a_ * 1.3) * r * 0.4), int(r * 0.6))
                elif kind == 'estandarte':
                    pygame.draw.circle(A, (200, 40, 40, int(26 * fade)), (sx, sy), r)
                    pygame.draw.circle(A, (230, 70, 60, int(120 * fade)), (sx, sy), r, 2)
                    pygame.draw.line(A, (90, 60, 40, 255), (sx, sy + 10), (sx, sy - 48), 3)
                    wv = math.sin(t * 5) * 4
                    pygame.draw.polygon(A, (190, 30, 30, 255), [(sx, sy - 48), (sx + 26, sy - 42 + wv), (sx + 24, sy - 28 + wv), (sx, sy - 30)])
                    pygame.draw.circle(A, (240, 200, 90, 255), (sx + 12, sy - 38 + wv / 2), 3)
                elif kind == 'vortice':
                    for i in range(6):
                        a0 = -t * 3 + i / 6 * TAU
                        pts = [(sx + math.cos(a0 + j * 0.25) * r * (1 - j / 14), sy + math.sin(a0 + j * 0.25) * r * (1 - j / 14)) for j in range(14)]
                        pygame.draw.lines(A, (160, 60, 255, 140), False, pts, 3)
                    pygame.draw.circle(A, (60, 0, 100, 60), (sx, sy), r)
            elif k == 'l':
                _, x, y, a, L, w, prog = h[:7]
                sty = h[7] if len(h) > 7 else 0
                poly = self.rect_poly(x - ox, y - oy, a, L, w)
                lc = {2: (60, 230, 180), 3: (250, 240, 110), 4: (190, 215, 255), 5: (200, 170, 255)}.get(sty, (255, 60, 40))
                if sty == 4:
                    ca_, sa_ = math.cos(a), math.sin(a)
                    pygame.draw.line(A, (255, 255, 255, int(80 + 160 * prog)), (x - ox, y - oy), (x - ox + ca_ * L, y - oy + sa_ * L), 1)
                pygame.draw.polygon(A, (*lc, int(40 + 80 * prog)), poly)
                pygame.draw.polygon(A, (*mix(lc, (255, 255, 255), 0.2), 160), poly, 2)
                if sty == 1:
                    ca_, sa_ = math.cos(a), math.sin(a)
                    for j in range(int(L // 90)):
                        d_ = 45 + j * 90
                        bx_, by_ = x - ox + ca_ * d_, y - oy + sa_ * d_ - (1 - prog) * 220
                        pygame.draw.line(A, (220, 220, 235, 220), (bx_, by_ - 26), (bx_, by_ + 8), 4)
                        pygame.draw.line(A, (200, 160, 80, 220), (bx_ - 7, by_ - 18), (bx_ + 7, by_ - 18), 3)
            elif k == 'a':
                _, x, y, a, rng, arc, prog = h
                sx, sy = x - ox, y - oy
                pts = [(sx, sy)] + [(sx + math.cos(a - arc / 2 + arc * i / 12) * rng, sy + math.sin(a - arc / 2 + arc * i / 12) * rng) for i in range(13)]
                pygame.draw.polygon(A, (255, 60, 40, int(40 + 90 * prog)), pts)
                pygame.draw.polygon(A, (255, 90, 60, 170), pts, 2)

    def draw_decals(self, A, ox, oy):
        keep = []
        for dc in self.decals:
            lines, t0, dur = dc
            age = self.t - t0
            if age > dur:
                continue
            keep.append(dc)
            a = int(170 * (1 - age / dur))
            for pts in lines:
                sp = [(px_ - ox, py_ - oy) for px_, py_ in pts]
                if len(sp) > 1 and -300 < sp[0][0] < W + 300 and -300 < sp[0][1] < H + 300:
                    pygame.draw.lines(A, (25, 18, 15, a), False, sp, 3)
                    pygame.draw.lines(A, (70, 60, 50, a // 2), False, [(q[0] + 1, q[1] + 1) for q in sp], 1)
        self.decals = keep

    def rect_poly(self, sx, sy, a, L, w):
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa * w / 2, ca * w / 2
        return [(sx + nx, sy + ny), (sx + ca * L + nx, sy + sa * L + ny), (sx + ca * L - nx, sy + sa * L - ny), (sx - nx, sy - ny)]

    # ------------------------------------------------------------ botín
    def draw_loot(self, s, ox, oy, lights, glows):
        t = self.t
        for l in self.loot:
            lid, x, y, kind, it = l
            sx, sy = x - ox, y - oy
            if not (-60 < sx < W + 60 and -120 < sy < H + 60):
                continue
            if kind == 's':
                bob = math.sin(t * 3) * 3
                glows.append((x, y - 10 + bob, 26, (120, 255, 160)))
                pygame.draw.circle(s, (180, 255, 200), (sx, sy - 10 + bob), 5)
                lights.append((x, y, 120, (120, 255, 160)))
                continue
            r = it['r']
            col = RARITY_COLORS[r]
            if self.story:
                # como en Dark Souls: solo un brillo blanco; qué es se sabe al cogerlo
                bob = math.sin(t * 2.2 + lid) * 2
                glows.append((x, y - 8 + bob, 30, (200, 210, 230)))
                lights.append((x, y, 110, (190, 200, 230)))
                pygame.draw.circle(s, (235, 240, 255), (sx, sy - 8 + bob), 4)
                pygame.draw.circle(s, (255, 255, 255), (sx, sy - 8 + bob), 2)
                if self.rng.random() < 0.12:
                    self.parts.add(x + self.rng.uniform(-6, 6), y - 4, 0, -36, 0.9, 2, (220, 230, 255), 1)
                continue
            if it.get('u'):
                col = mix((255, 120, 255), (255, 220, 120), 0.5 + 0.5 * math.sin(t * 3))
                glows.append((x, y - 30, 40, col))
                if self.rng.random() < 0.5:
                    self.parts.add(x + self.rng.uniform(-10, 10), y, 0, -90, 1.2, 4, col, 1)
            # pilar de luz
            hgt = 40 + r * 18 + (60 if it.get('u') else 0)
            beam = pygame.Surface((10, hgt), pygame.SRCALPHA)
            for i in range(hgt):
                a = int(150 * (i / hgt) ** 1.5)
                pygame.draw.line(beam, (*col, a), (0, i), (9, i))
            s.blit(beam, (sx - 5, sy - hgt))
            shadow(s, sx + 2, sy + 4, 10, 4, 80)
            if it['t'] == 'w':
                ic = gfx.weapon_icon(it['c'], 30, r, it['e'])
            elif it['t'] == 'c':
                ic = cons_icon(it['k'], 30)
            else:
                ic = gfx.talisman_icon(it['k'], 30, r)
            seen = self.loot_seen.setdefault(lid, t)
            age = t - seen
            hop = 40 * math.sin(math.pi * min(1.0, age / 0.45)) if age < 0.45 else (6 * math.sin(math.pi * min(1.0, (age - 0.45) / 0.2)) if age < 0.65 else 0)
            s.blit(ic, (sx - 15, sy - 18 + math.sin(t * 2.5 + lid) * 2 - hop))
            glows.append((x, y - 8, 18 + r * 5, col))
            if r >= 2:
                lights.append((x, y, 100 + r * 30, col))
                if self.rng.random() < 0.05 * r:
                    self.parts.add(x + self.rng.uniform(-6, 6), y, 0, -60, 1.0, 3, col, 1)

    # ------------------------------------------------------------ entidades
    def draw_corpses(self, s, ox, oy):
        keep = []
        for c in self.corpses:
            d, x, y, face, t0, dur = c[:6]
            kb = c[6] if len(c) > 6 else 0.0
            p = (self.t - t0) / dur
            if p >= 1:
                continue
            keep.append(c)
            data = BOSSES.get(d[1]) if d[8] & 4 else ENEMIES.get(d[1])
            if not data:
                continue
            r = data['r']
            S = int(r * 7 + 90)
            boss = d[8] & 4
            push = (1 - (1 - min(1.0, p * 3.5)) ** 2) * (8 if boss else 30)
            x_, y_ = x + math.cos(kb) * push, y + math.sin(kb) * push
            sx, sy = x_ - ox, y_ - oy
            if not (-S < sx < W + S and -S < sy < H + S):
                continue
            surf = pygame.Surface((S, S), pygame.SRCALPHA)
            cv = View(x_, y_, d)
            cv.face = face
            self.draw_enemy(surf, cv, x_ - S / 2, y_ - S / 2, [], [])
            k = 1 - 0.2 * p
            w_, h_ = max(1, int(S * k)), max(1, int(S * k * (1 - 0.3 * p)))
            img = pygame.transform.smoothscale(surf, (w_, h_))
            if p < 0.12:
                img.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
            elif boss and int(p * 20) % 2 == 0:
                img.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
            tilt = (1 if math.cos(kb) >= 0 else -1) * -28 * min(1.0, p * 3)
            if not boss:
                img = pygame.transform.rotate(img, tilt)
                w_, h_ = img.get_size()
            col = data['col']
            # se deshace desde abajo
            cut = 0.0 if p < 0.3 else (p - 0.3) / 0.7
            top = sy - h_ / 2 + 6 * p
            if cut > 0:
                vis = max(1, min(h_, int(h_ / 2 + r * 1.3 * (1 - 2 * cut))))
                img = img.subsurface((0, 0, w_, vis))
                ly = top + vis + oy
                for i in range(2 if not boss else 4):
                    self.parts.add(x_ + self.rng.uniform(-r, r), ly + self.rng.uniform(-3, 3), self.rng.uniform(-10, 10), -self.rng.uniform(40, 90),
                                   0.8, self.rng.uniform(2, 4), shade(col, 0.55), 3)
            img.set_alpha(int(255 * min(1.0, (1 - p) * 2.2)))
            s.blit(img, (sx - w_ / 2, top))
            if self.rng.random() < (0.9 if boss else 0.4):
                self.parts.add(x_ + self.rng.uniform(-r, r), y_ + self.rng.uniform(-r, r) * 0.6, 0, -70, 0.7, 4, col, 1)
        self.corpses = keep

    def draw_entities(self, s, ox, oy, lights, glows):
        self.draw_corpses(s, ox, oy)
        items = []
        gm = self.gm
        myz = gm.in_dungeon(self.px, self.py) if gm.dungeons else None
        for v in self.ents.values():
            if gm.dungeons and (myz is not None or v.y > gm.ih * TILE) and gm.in_dungeon(v.x, v.y) is not myz:
                continue
            items.append((v.y, 0, v))
        for v in self.others.values():
            y = self.py if v.d[0] == self.myid else v.y
            items.append((y, 1, v))
        # lo alto del escenario (árboles, columnas, muros) entra en el mismo orden que las criaturas
        CS = CHUNK * TILE
        for cy in range(int(oy // CS), int((oy + H + 140) // CS) + 1):
            for cx in range(int((ox - 60) // CS), int((ox + W + 60) // CS) + 1):
                meta = self.terrain.meta.get((cx, cy))
                if not meta or len(meta) < 8:
                    continue
                for it in meta[6]:
                    if -130 < it[0] - ox < W + 130 and -8 < it[1] - oy < H + 260:
                        items.append((it[1], 2, it))
                for st_ in meta[7]:
                    if -st_[3].get_height() < st_[2] - oy < H:
                        items.append((st_[0], 3, st_))
        if self.story:
            items.extend(self.mg_npc_items(ox, oy))
            items.extend(self.ar_npc_items(ox, oy))
            items.extend(self.pr_items(ox, oy))
            items.extend(self.cs_items(ox, oy))
            items.extend(self.vc_items(ox, oy))
            items.extend(self.eb_items(ox, oy))
            items.extend(self.ec_items(ox, oy))
            items.extend(self.ca_items(ox, oy))
            items.extend(self.jf_dead_items(ox, oy))
            items.extend(self.zh_items(ox, oy))         # la yegua suelta y el muro de tormenta (client_zahir.py)
        items.sort(key=lambda q: q[0])
        fade = (self.px - ox, self.py - oy - 20)
        for _, typ, v in items:
            if typ == 0:
                self.draw_enemy(s, v, ox, oy, lights, glows)
            elif typ == 1:
                self.draw_player(s, v, ox, oy, lights, glows)
            elif typ == 2:
                gfx34.draw_decor(s, v, ox, oy, self.t, self.sway_at(v[0], v[1]), fade)
            elif typ == 4:
                v(s, ox, oy, lights, glows)
            else:
                s.blit(v[3], (v[1] - ox, v[2] - oy))

    def draw_enemy(self, s, v, ox, oy, lights, glows):
        d = v.d
        eid, kind, _, _, hp, mhp, _, st, fl, anim, lvl = d[:11]
        x, y = v.x, v.y
        sx, sy = x - ox, y - oy
        boss = fl & 4
        data = BOSSES.get(kind) if boss else ENEMIES.get(kind)
        if data is None:
            return
        r = data['r'] * self.d_scale(d)
        if not (-r * 3 - 60 < sx < W + r * 3 + 60 and -r * 3 - 60 < sy < H + r * 3 + 60):
            return
        t = self.t + eid * 0.37
        face = v.face
        flash = bool(fl & 256)
        moving = v.mv > 0.4
        col, col2 = data['col'], data.get('col2', shade(data['col'], 1.3))
        shape = data['shape']
        style = data.get('style', '')
        hidden = fl & 2
        ally = fl & 128
        if st == 1:
            # preparación de ataque: aviso
            pulse = 0.5 + 0.5 * math.sin(self.t * 25)
            glows.append((x, y, r * 2.2, (int(180 + 70 * pulse), 40, 30)))
            sx += self.rng.uniform(-0.7, 0.7)
        if fl & 1 and not boss:
            glows.append((x, y, r * 2.6, (200, 160, 50)))
        if boss:
            glows.append((x, y, r * 1.5, shade(col2, 0.35)))
            lights.append((x, y, r * 5, shade(col2, 0.8)))
        if data.get('glow') or kind in ('brasa', 'golem_magma', 'senor_magma', 'polilla', 'centinela', 'coloso', 'golem_cristal'):
            glows.append((x, y, r * 2, col2 if shape != 'blob' else col))
            lights.append((x, y, r * 6, col2 if shape != 'blob' else col))
        if ally:
            glows.append((x, y, r * 2.2, (60, 160, 150)))
            lights.append((x, y, 120, (120, 240, 230)))
        if flash:
            r = r * 1.08
        hp_ = (self.t - v.hit) / 0.18
        if 0 <= hp_ < 1:
            kbk = (1 - hp_) ** 2 * (7 if not boss else 3)
            sx += math.cos(v.hdir) * kbk
            sy += math.sin(v.hdir) * kbk
            r = r * (1 + 0.07 * (1 - hp_))
        if boss:
            ia = self.intro_anim.get(eid)
            if ia is not None:
                pi_ = (self.t - ia) / 1.3
                if pi_ < 1:
                    r = r * (0.5 + 0.5 * ease(pi_))
                    if self.rng.random() < 0.8:
                        a_ = self.rng.random() * TAU
                        self.parts.add(x + math.cos(a_) * r * 1.4, y + math.sin(a_) * r * 0.7, math.cos(a_) * 60, -40, 0.6, 9, (140, 125, 100), 3)
                else:
                    del self.intro_anim[eid]
            ta = self.trans_anim.get(eid)
            if ta is not None:
                pt_ = (self.t - ta[0]) / 1.8
                if pt_ < 1:
                    r = r * (1 + 0.28 * math.sin(math.pi * pt_) * (1 if ta[1] == 1 else 1.4))
                    for i in range(4):
                        glows.append((x, y - 30 - i * 45 * pt_, r * (1.2 - i * 0.2), shade(col2, 0.7)))
                    for i in range(3):
                        a_ = self.t * 6 + i * 2.1
                        rr = r * 3 * (1 - pt_)
                        self.parts.add(x + math.cos(a_) * rr, y + math.sin(a_) * rr, -math.cos(a_) * rr * 2, -math.sin(a_) * rr * 2, 0.4, 6, col2, 1)
                    if pt_ > 0.85:
                        glows.append((x, y, r * 4, (255, 255, 255)))
                else:
                    del self.trans_anim[eid]
            if anim > 0.05 and not hidden:
                ch = min(1.0, anim / 1.2)
                pygame.draw.circle(s, mix(col2, (255, 255, 255), 0.3), (sx, sy), int(r * (1.3 + 0.2 * math.sin(self.t * 18))), 2)
                for i in range(2):
                    a_ = self.rng.random() * TAU
                    rr = r * (2.6 + ch)
                    self.parts.add(x + math.cos(a_) * rr, y + math.sin(a_) * rr, -math.cos(a_) * rr * 3, -math.sin(a_) * rr * 3, 0.3, 5, col2, 1)
                glows.append((x, y, r * (1.2 + ch), shade(col2, 0.5 + 0.3 * ch)))
            if v.mv > 4:
                for i in range(2):
                    self.parts.add(x + self.rng.uniform(-r, r) * 0.5, y + self.rng.uniform(-r, r) * 0.5, 0, 0, 0.35, r * 0.4, shade(col2, 0.8), 1)
        if fl & 16384:
            glows.append((x, y, r * 2.2, (200, 40, 30)))
        if boss and fl & 1024:
            stage = 2 if fl & 4096 else 1
            r = r * (1.12 if stage == 1 else 1.26)
            col = mix(col, col2, 0.22 if stage == 1 else 0.4)
            glows.append((x, y, r * (1.8 if stage == 1 else 2.4), shade(col2, 0.45 if stage == 1 else 0.7)))
            if self.rng.random() < (0.3 if stage == 1 else 0.7):
                a_ = self.rng.random() * TAU
                self.parts.add(x + math.cos(a_) * r, y + math.sin(a_) * r, 0, -60, 0.7, 5, col2, 1)
        k = r / 14
        top_y = sy - r
        if hidden and shape != 'worm':
            if boss and shape == 'worm':
                pass
            elif boss:
                for i in range(2):
                    self.parts.add(x + self.rng.uniform(-r, r), y + self.rng.uniform(-r, r) * 0.5, 0, -20, 0.5, 6, (60, 40, 80), 3)
                return
            else:
                if self.rng.random() < 0.3:
                    self.parts.add(x + self.rng.uniform(-r, r), y + self.rng.uniform(-r, r), 0, -15, 0.4, 3, (90, 80, 110), 0)
                return
        if boss and kind in gfx34.BOSS_STYLES and self.draw_dboss_ent(s, v, kind, data, sx, sy, x, y, face, r, fl, flash, lights, glows):
            top_y = sy - 50 * r / 15
            self.draw_enemy_d(s, d, sx, sy, r, boss, ally, hp, mhp, shape, glows)
            return
        if boss and (kind in FINALS or kind in DBOSSES):
            tl = gfx34.Tilt(r * 2.4)
            gfx34.no_shadows(True)
            try:
                fn = self.draw_final_ent if kind in FINALS else self.draw_dboss_ent
                done = fn(tl.surf, v, kind, data, tl.c, tl.c, x, y, face, r, fl, flash, lights, glows)
            finally:
                gfx34.no_shadows(False)
            if done:
                tl.put(s, sx, sy, r, 0.55)
                return
        if shape == 'jefe_h':
            self.jf_draw(s, v, sx, sy, data, flash, lights, glows)
            return
        if shape == 'dummy':
            gfx.draw_dummy(s, sx, sy, self.t, flash, 1.0 if flash else 0.0)
            if hp < mhp:
                bw = 40
                pygame.draw.rect(s, (20, 10, 10), (sx - bw / 2 - 1, sy - 44, bw + 2, 5))
                pygame.draw.rect(s, (220, 190, 80), (sx - bw / 2, sy - 43, bw * max(0, hp / mhp), 3))
            return
        if shape == 'humanoid':
            kk = k if not boss else r / 15
            wpn = data.get('wpn')
            wang = self.gest_enemy(eid, v, st, face, wpn, moving, fl & 512)
            if ally:
                gfx.draw_ghost(s, sx, sy, face, col, t, kk, flash, 120)
            gfx.draw_humanoid(s, sx, sy, face, col, col2, style, t, kk, wpn, wang, flash, moving)
            gfx34.set_act()
            top_y = sy - 47 * kk
            if style in ('lich', 'nigromante', 'faraon', 'heraldo', 'errante'):
                glows.append((x + math.cos(face) * 6 * kk, y + math.sin(face) * 6 * kk, 14 * kk, col2))
        if shape == 'quad':
            kq = k * (0.9 if boss else 1)
            self.gest_enemy(eid, v, st, face, None, moving, fl & 512, 'quad')
            gfx.draw_quad(s, sx, sy, face, col, col2, style, t, kq, flash, moving or st == 3)
            gfx34.set_act()
            top_y = sy - 34 * kq
        elif shape == 'big':
            self.gest_enemy(eid, v, st, face, None, moving, fl & 512, 'big')
            gfx.draw_big(s, sx, sy, face, col, col2, style, t, r / 20, flash, moving)
            gfx34.set_act()
            top_y = sy - 72 * r / 20
        if shape not in ('dummy', 'humanoid', 'quad', 'big'):
            tl = gfx34.Tilt(r * (2.6 if shape in ('dragon', 'hydra', 'nightlord') else 1.6))
            s0, sx0, sy0 = s, sx, sy
            s, sx, sy = tl.surf, tl.c, tl.c
            gfx34.no_shadows(True)
            try:
                if False:
                    pass
                elif shape == 'spider':
                    gfx.draw_spider(s, sx, sy, face, col, col2, t, k, flash, moving)
                    if boss:
                        glows.append((x + math.cos(face) * r * 0.4, y + math.sin(face) * r * 0.4, 16, (255, 40, 40)))
                elif shape == 'scorpion':
                    gfx.draw_scorpion(s, sx, sy, face, col, t, k, flash, moving or st == 3, style == 'escarabajo')
                elif shape == 'blob':
                    gfx.draw_blob(s, sx, sy, col, t, r, flash, data.get('glow', False), face)
                elif shape == 'swarm':
                    gfx.draw_swarm(s, sx, sy, col, t, r * 1.3, flash)
                elif shape == 'worm':
                    gfx.draw_worm(s, sx, sy, face, col, col2, t, k * (0.75 if boss else 1), flash, hidden)
                    if hidden:
                        for i in range(2):
                            self.parts.add(x + self.rng.uniform(-r, r), y + self.rng.uniform(-6, 6), self.rng.uniform(-30, 30), -40, 0.5, 4, (150, 130, 90), 0, 150)
                elif shape == 'mushroom':
                    gfx.draw_mushroom(s, sx, sy, face, col, col2, t, k, flash, st == 1)
                elif shape == 'ghost':
                    gfx.draw_ghost(s, sx, sy, face, col, t, k, flash, 120 if ally else 175)
                    glows.append((x, y, r * 1.6, shade(col, 0.6)))
                    lights.append((x, y, 100, col))
                elif shape == 'flyer':
                    gfx.draw_flyer(s, sx, sy, face, col, col2, style, t, k, flash)
                elif shape == 'turret':
                    gfx.draw_turret(s, sx, sy, face, col, style, t, k, flash, st == 1)
                    glows.append((x, y - 4, 20, col))
                    lights.append((x, y, 140, col))
                elif shape == 'hydra':
                    gfx.draw_hydra(s, sx, sy, face, col, col2, t, r / 30, flash)
                elif shape == 'dragon':
                    gfx.draw_dragon(s, sx, sy, face, col, col2, t, r / 36, flash)
                    if st == 1 or fl & 1024:
                        glows.append((x + math.cos(face) * r * 1.2, y + math.sin(face) * r * 1.2, 20, col2))
                elif shape == 'nightlord':
                    gfx.draw_nightlord(s, sx, sy, face, col, col2, t, r / 40, flash, bool(fl & 1024))
                    glows.append((x, y - 14, r * 1.4, (120, 40, 200) if not fl & 1024 else (255, 170, 60)))
                    lights.append((x, y, 500, (200, 120, 255)))
            finally:
                gfx34.no_shadows(False)
            s, sx, sy = s0, sx0, sy0
            tl.put(s, sx, sy, r, gfx34.LIFT_BY_SHAPE.get(shape, 0.5), shadow_k=0.5 if shape in ('flyer', 'swarm', 'ghost') else 1.0)
            if shape in ('flyer', 'swarm', 'ghost'):
                top_y = sy - r * (1 + gfx34.LIFT_BY_SHAPE.get(shape, 0.5))
            else:
                top_y = sy - r * (0.75 + gfx34.LIFT_BY_SHAPE.get(shape, 0.5))
        if fl & 8192:
            pts_ = [(sx + math.cos(face + o) * (r + 10), sy + math.sin(face + o) * (r + 10)) for o in [(-0.9 + i * 0.15) for i in range(13)]]
            pygame.draw.lines(s, (180, 220, 255), False, pts_, 3)
            glows.append((x + math.cos(face) * (r + 8), y + math.sin(face) * (r + 8), 20, (120, 170, 255)))
        if data.get('shield') and not fl & 8192:
            pts_ = [(sx + math.cos(face + o) * (r + 6), sy + math.sin(face + o) * (r + 6)) for o in [(-0.7 + i * 0.14) for i in range(11)]]
            pygame.draw.lines(s, (140, 150, 170), False, pts_, 2)
        # estados
        if fl & 16 and self.rng.random() < 0.5:
            self.parts.add(x + self.rng.uniform(-r, r) * 0.6, y + self.rng.uniform(-r, r) * 0.5, 0, -50, 0.5, 4, (255, 130, 40), 1)
        if fl & 32 and self.rng.random() < 0.3:
            self.parts.add(x + self.rng.uniform(-r, r) * 0.6, y, 0, -30, 0.6, 3, (130, 220, 60), 0)
        if fl & 8:
            pygame.draw.circle(s, (170, 220, 255), (sx, sy), r + 3, 2)
        if fl & 64:
            pygame.draw.circle(s, (255, 60, 60), (sx, top_y - 14), 6, 2)
            pygame.draw.line(s, (255, 60, 60), (sx - 9, top_y - 14), (sx + 9, top_y - 14), 1)
            pygame.draw.line(s, (255, 60, 60), (sx, top_y - 23), (sx, top_y - 5), 1)
        if fl & 512:
            for i in range(3):
                a = self.t * 5 + i / 3 * TAU
                pygame.draw.circle(s, (255, 240, 120), (sx + math.cos(a) * 10, top_y - 8 + math.sin(a) * 3), 2)
        # barra de vida
        if not boss and hp < mhp and not ally:
            bw = max(26, r * 2.2)
            by = top_y - 12 - (8 if shape == 'flyer' else 0)
            pygame.draw.rect(s, (20, 10, 10), (sx - bw / 2 - 1, by - 1, bw + 2, 5))
            pygame.draw.rect(s, (200, 40, 40) if not fl & 1 else (230, 180, 60), (sx - bw / 2, by, bw * max(0, hp / mhp), 3))
            if fl & 1 and not self.d_extra(d)[1]:
                self.F.blit(s, 'tiny', ENEMIES[kind]['n'], sx, by - 15, (240, 210, 130), 'tc')
        say = getattr(self, 'e_says', {}).get(eid)
        if say and self.t < say[1]:
            self.vc_bubble(s, say[0], sx, top_y - 14, min(1.0, (say[1] - self.t) * 2))
        self.draw_enemy_d(s, d, sx, sy, r, boss, ally, hp, mhp, shape, glows)

    def draw_player(self, s, v, ox, oy, lights, glows):
        d = v.d
        pid, _, _, aim, hp, mhp, char, fl, wcat, wr, name, lvl, rev, score, kills, welem = d[:16]
        skin = d[16] if len(d) > 16 else ''
        self._hero_lk = self.st_looks.get(pid) if self.story else None
        me = pid == self.myid
        if me:
            x, y = self.px, self.py
            aim = self.facing
            moving = self.moving
        else:
            x, y = v.x, v.y
            aim = v.face
            moving = v.mv > 0.4
        sx, sy = x - ox, y - oy
        c = CHARACTERS[char]
        if fl & 2:
            # muerto: alma flotante
            glows.append((x, y - 10, 20, (160, 160, 255)))
            return
        if fl & 4 and not me and self.mode == 'pvp':
            return
        lights.append((x, y, 300 if me else 220, (255, 220, 180)))
        t = self.t + pid
        sw = self.swings.get(pid)
        lift = 0
        if sw and self.t - sw['t0'] >= sw['dur'] + client_anim.GEST_TAIL:
            self.swings.pop(pid, None)
            sw = None
        if sw and self.t - sw['t0'] < sw['dur'] and sw['anim'] not in ('spin', 'whirl'):
            aim = sw['ang']
        scale = 1.0
        if fl & 512:
            return
        if me and self.land_t > 0:
            pr = self.land_t
            scale = 1 + 1.6 * pr
            lift = 520 * pr * pr
            shadow(s, sx + 3, sy + 6, 14 * (1.4 - pr * 0.6), 7, int(60 + 60 * (1 - pr)))
            if self.rng.random() < 0.8:
                self.parts.add(x + self.rng.uniform(-14, 14), y - lift + self.rng.uniform(-10, 10), 0, -300, 0.2, 3, (230, 230, 255), 2)
        elif me and self.leap and self.dash_t > 0:
            pr = 1 - self.dash_t / max(0.01, self.dash_tot)
            scale = 1 + 0.6 * math.sin(math.pi * pr)
            lift = 40 * math.sin(math.pi * pr)
        if fl & 1:
            # caído
            surf = pygame.Surface((80, 80), pygame.SRCALPHA)
            gfx.draw_humanoid(surf, 40, 66, math.pi / 2, shade(c['col'], 0.6), shade(c['col2'], 0.6), char, 0, 1.0, None, None, False, False)
            surf = pygame.transform.rotate(surf, 90 if math.cos(aim) < 0 else -90)
            s.blit(surf, (sx - 40, sy - 52))
            pygame.draw.circle(s, (255, 60, 60), (sx, sy - 34), 12, 2)
            if rev > 0:
                pts = [(sx, sy - 34)] + [(sx + math.sin(i / 20 * TAU * rev / 2.5) * 12, sy - 34 - math.cos(i / 20 * TAU * rev / 2.5) * 12) for i in range(21)]
                pygame.draw.polygon(s, (120, 255, 150), pts)
            self.F.blit(s, 'tiny', '+', sx, sy - 41, (255, 255, 255), 'tc')
            lights.append((x, y, 140, (255, 80, 80)))
            return
        if fl & 16:
            glows.append((x, y, 46, (200, 30, 20)))
            if self.rng.random() < 0.3:
                self.parts.add(x + self.rng.uniform(-12, 12), y + self.rng.uniform(-12, 12), 0, -40, 0.5, 4, (255, 60, 40), 1)
        if fl & 32:
            glows.append((x, y, 50, (90, 110, 255)))
            if self.rng.random() < 0.4:
                a = self.rng.random() * TAU
                self.fx.append(['bolt', x, y, x + math.cos(a) * 30, y + math.sin(a) * 30, 0.0, 0.08, self.jag(x, y, x + math.cos(a) * 30, y + math.sin(a) * 30, 3)])
        if fl & 64 and self.rng.random() < 0.4:
            self.parts.add(x + self.rng.uniform(-8, 8), y, 0, -50, 0.5, 4, (255, 130, 40), 1)
        if fl & 128 and self.rng.random() < 0.3:
            self.parts.add(x + self.rng.uniform(-8, 8), y, 0, -30, 0.6, 3, (130, 220, 60), 0)
        glowc = ELEM_COLORS.get(welem) if welem else (RARITY_COLORS[wr] if wr >= 3 else None)
        if c.get('icon') == 'alma' or char == 'invocadora':
            for i in range(3):
                a = self.t * 2 + i / 3 * TAU
                glows.append((x + math.cos(a) * 22, y + math.sin(a) * 22 - 6, 8, (100, 230, 220)))
        if char == 'piromante' and self.rng.random() < 0.15:
            self.parts.add(x + self.rng.uniform(-8, 8), y - 4, 0, -40, 0.7, 3, (255, 140, 40), 1)
        if char == 'guardiana':
            glows.append((x + math.cos(aim) * 1, y + math.sin(aim) * 1, 14, (200, 170, 90)))
        if fl & 4096:
            tcol = CHARACTERS[char]['col2']
            glows.append((x, y - 4, 58, shade(tcol, 0.8)))
            lights.append((x, y, 360, tcol))
            scale *= 1.12
            if self.rng.random() < 0.6:
                a_ = self.rng.random() * TAU
                self.parts.add(x + math.cos(a_) * 18, y + math.sin(a_) * 18, 0, -80, 0.6, 4, tcol, 1)
        if fl & 2048:
            hang = self.move_ang if me else getattr(v, 'mang', aim)
            if not me:
                mvx, mvy = v.x - v.lx, v.y - v.ly
                if abs(mvx) + abs(mvy) > 0.5:
                    v.mang = math.atan2(mvy, mvx)
                    hang = v.mang
            if self.story:
                # Ceniza, el caballo del caballero sin blasón; al galope levanta polvo
                saddle = gfx.draw_horse(s, sx, sy - lift + 2, hang, t, moving, coat='ceniza')
                sy = saddle + 12 + lift
                if moving and self.rng.random() < 0.35:
                    self.parts.add(x - math.cos(hang) * 22 + self.rng.uniform(-6, 6), y + 2, self.rng.uniform(-15, 15), -18, 0.6, 5,
                                   (150, 136, 110), 1)
            else:
                saddle = gfx.draw_horse(s, sx, sy - lift + 2, hang, t, moving)
                glows.append((x + math.cos(hang) * 30, y - 34 + math.sin(hang) * 10, 16, (60, 160, 150)))
                sy = saddle + 12 + lift
                if moving and self.rng.random() < 0.4:
                    self.parts.add(x - math.cos(hang) * 26, y - math.sin(hang) * 26, 0, -10, 0.5, 5, (90, 230, 220), 1)
        inv = fl & 4
        roll = me and self.roll_t > 0
        if not me and abs(v.x - v.lx) + abs(v.y - v.ly) > 0.3:
            v.mang = math.atan2(v.y - v.ly, v.x - v.lx)
        wang = self.gest_player(pid, x, y, aim, sw, WEAPON_CATS[wcat]['kind'] == 'melee', self.move_ang if me else v.mang)
        form = WEAPON_CATS.get(wcat, {}).get('form')
        bdx, bdy, bk, red = self.body_mods(pid, v, x, y, moving, me)
        scale *= bk
        if not form and not fl & 2048 and lift == 0:
            self.draw_feet(s, pid, v, x, y, sx + bdx, sy + bdy, moving, me, c['col'])
        if roll and not form and not fl & 2048:
            self.draw_tumble(s, sx, sy, aim, char, skin, wcat, t, scale, glowc, x, y, lights, glows)
        elif inv or roll or red > 0:
            surf = pygame.Surface((200, 200), pygame.SRCALPHA)
            self.draw_body(surf, 100, 100, aim, char, skin, wcat, t, scale, wang, moving, glowc, x, y, lights, glows)
            self.tint_red(surf, red)
            if inv or roll:
                surf.set_alpha(80 if inv else 170)
            s.blit(surf, (sx - 100 + bdx, sy - 100 - lift + bdy))
        else:
            self.draw_body(s, sx + bdx, sy - lift + bdy, aim, char, skin, wcat, t, scale, wang, moving, glowc, x, y, lights, glows)
        gfx34.set_act()
        if sw and WEAPON_CATS[sw['cat']]['kind'] == 'thrust':
            p = (self.t - sw['t0']) / sw['dur']
        if not me:
            col = (140, 220, 255) if self.mode == 'coop' else (255, 120, 110)
            self.F.blit(s, 'tiny', f'{name}  Nv{lvl}', sx, sy - 74, col, 'tc')
            bw = 34
            pygame.draw.rect(s, (20, 10, 10), (sx - bw / 2 - 1, sy - 60, bw + 2, 5))
            pygame.draw.rect(s, (80, 220, 110) if self.mode == 'coop' else (220, 70, 60), (sx - bw / 2, sy - 59, bw * max(0, hp / max(1, mhp)), 3))

    def draw_tumble(self, s, sx, sy, aim, char, skin, wcat, t, scale, glowc, x, y, lights, glows):
        """La voltereta: el cuerpo se encoge y da una vuelta entera hacia donde rueda, con polvo y dos estelas."""
        vx, vy = self.roll_v
        tot = max(getattr(self, 'roll_tot', 0.3), self.roll_t, 0.01)
        p = 1 - self.roll_t / tot
        side = 1 if vx > 0 or (vx == 0 and math.cos(aim) >= 0) else -1
        tuck = math.sin(math.pi * p)
        g = self.gest.get(self.myid) or {'c': (0, 0)}
        gfx34.set_act({'crouch': 9.0 * tuck, 'push': 4.0 * tuck, 'ph': p * 6, 'mang': math.atan2(vy, vx), 'cape': tuple(g['c'])})
        surf = pygame.Surface((160, 160), pygame.SRCALPHA)
        gfx34.no_shadows(True)
        try:
            face = math.atan2(vy * 0.5, vx) if vx else aim
            self.draw_body(surf, 80, 98, face, char, skin, wcat, t, scale, face + 2.6, False, glowc, x, y, lights, glows)
        finally:
            gfx34.no_shadows(False)
            gfx34.set_act()
        shadow(s, sx, sy + 2, 13, 5, 90)
        turn = p * p * (3 - 2 * p) * 360
        hop = 5 * tuck
        cy = sy - 18 + 7 * tuck - hop                     # el centro del cuerpo baja al hacerse una bola
        for back, al in ((0.16, 50), (0.08, 95), (0.0, 255)):
            if back and p < back:
                continue
            img = pygame.transform.rotozoom(surf, -side * (turn - back * 360), 1.0 - 0.10 * tuck)
            img.set_alpha(al)
            s.blit(img, (sx - vx * back * tot - img.get_width() / 2, cy - vy * back * tot - img.get_height() / 2))
        if self.rng.random() < 0.6:
            self.parts.add(x - vx * 0.03 + self.rng.uniform(-6, 6), y + 3, -vx * 0.12, -vy * 0.12 - 12, 0.45, 5,
                           client_anim.DUST_COL.get(self.gm.tile(int(x // TILE), int(y // TILE)), (150, 140, 125)), 3)

    def draw_body(self, s, sx, sy, aim, char, skin, wcat, t, scale, wang, moving, glowc, x, y, lights, glows):
        col, col2, style, aura = gfx_ext.char_look(char, skin)
        if wcat in ('f_bestia', 'f_dragon', 'f_espectro'):
            # formas de transformación: dibujo cenital inclinado (vista 3/4)
            R = 26 * scale
            tl = gfx34.Tilt(R * 1.6)
            gfx34.no_shadows(True)
            try:
                self.draw_form(tl.surf, tl.c, tl.c, aim, col, col2, wcat, t, scale, moving, x, y, lights, glows)
            finally:
                gfx34.no_shadows(False)
            tl.put(s, sx, sy, R, 0.6 if wcat != 'f_espectro' else 1.0, shadow_k=0.8)
        elif self._hero_lk:
            heroe.draw_hero(s, sx, sy, aim, self._hero_lk[1], self._hero_lk[0], t, scale, wcat, wang, moving, glowc,
                            arm=self._hero_lk[2] if len(self._hero_lk) > 2 else None)
        else:
            gfx_ext.draw_char(s, sx, sy, aim, char, skin, t, scale, wcat, wang, moving, glowc)
        if aura and self.rng.random() < 0.35:
            self._aura_parts(aura, x, y, glows)

    def draw_form(self, s, sx, sy, aim, col, col2, wcat, t, scale, moving, x, y, lights, glows):
        if wcat == 'f_bestia':
            gfx_ext.draw_beast(s, sx, sy, aim, col, col2, t, 2.0 * scale, moving)
            glows.append((x, y, 40, (160, 30, 30)))
            if self.rng.random() < 0.2:
                self.parts.add(x + self.rng.uniform(-14, 14), y + self.rng.uniform(-10, 10), 0, -20, 0.5, 4, shade(col, 0.6), 3)
        elif wcat == 'f_dragon':
            gfx_ext.draw_dragon_form(s, sx, sy, aim, col, col2, t, 1.8 * scale)
            glows.append((x, y - 10, 50, (255, 120, 40)))
            lights.append((x, y, 260, (255, 160, 80)))
            if self.rng.random() < 0.5:
                self.parts.add(x - math.cos(aim) * 20, y - 10 - math.sin(aim) * 20, 0, -30, 0.5, 5, (255, 140, 40), 1)
        elif wcat == 'f_espectro':
            gfx_ext.draw_specter(s, sx, sy, aim, col, col2, t, 1.9 * scale)
            glows.append((x, y - 8, 46, shade(col2, 0.7)))
            if self.rng.random() < 0.6:
                self.parts.add(x + self.rng.uniform(-10, 10), y + self.rng.uniform(-6, 6), 0, -40, 0.7, 4, col2, 1)

    def _aura_parts(self, aura, x, y, glows):
        if True:
            ac = gfx_ext.AURA_COL.get(aura, (255, 255, 255))
            a_ = self.rng.random() * TAU
            r_ = self.rng.uniform(8, 20)
            px_, py_ = x + math.cos(a_) * r_, y + math.sin(a_) * r_ * 0.7
            if aura in ('nieve', 'petalos', 'plumas', 'hojas', 'ceniza'):
                self.parts.add(px_, py_ - 20, self.rng.uniform(-15, 15), 25, 0.9, 3, ac, 0)
            elif aura in ('sombras',):
                self.parts.add(px_, py_, 0, -25, 0.8, 7, ac, 3)
            elif aura == 'sangre':
                self.parts.add(px_, py_, 0, 30, 0.6, 3, ac, 0, 200)
            elif aura == 'burbujas':
                self.parts.add(px_, py_, 0, -35, 0.9, 3, ac, 0)
            else:
                self.parts.add(px_, py_, 0, -45, 0.6, 3, ac, 1)
            if aura in ('llamas', 'llamas_azules', 'estrellas', 'almas', 'chispas'):
                glows.append((x, y, 22, shade(ac, 0.4)))

    # ------------------------------------------------------------ proyectiles
    def proj_col(self, kind, mine):
        return {'flecha': (230, 220, 190), 'flecha_p': (255, 250, 200), 'virote': (210, 210, 220), 'orbe': (150, 120, 255), 'orbe_g': (180, 140, 255),
                'luz': (255, 225, 140), 'marca': (255, 70, 70), 'bolafuego': (255, 140, 40), 'alma': (110, 240, 225), 'fuego': (255, 120, 40),
                'hielo': (150, 220, 255), 'telarana': (235, 235, 235), 'espina': (120, 200, 70), 'hueso': (230, 225, 210), 'roca': (170, 140, 100),
                'cristal': (240, 150, 255), 'sangre': (230, 30, 50), 'sombra': (170, 80, 255), 'sagrado': (255, 230, 150),
                'veneno': (140, 230, 60)}.get(kind, (255, 255, 255))

    def draw_projectiles(self, s, ox, oy, lights, glows):
        dtp = min(self.proj_t, 0.1)
        for pid, kind, x, y, vx, vy, mine in self.projs:
            x += vx * dtp
            y += vy * dtp
            if -40 < x - ox < W + 40 and -40 < y - oy < H + 40:
                gfx.shadow(s, x - ox, y - oy, 6, 2.5, 60)
            y -= gfx34.LIFT          # vuelan a la altura del pecho
            sx, sy = x - ox, y - oy
            if not (-40 < sx < W + 40 and -40 < sy < H + 40):
                continue
            a = math.atan2(vy, vx)
            col = self.proj_col(kind, mine)
            ca, sa = math.cos(a), math.sin(a)
            if self.draw_dg_proj(s, pid, kind, x, y, sx, sy, a, vx, vy, glows, lights):
                continue
            if kind == 'daga_luz':
                self.jf_draw_dagger(s, x, y, sx, sy, a, vx, vy, glows, lights)
                continue
            if kind == 'cuervo':
                self.jf_draw_crow(s, x, y, sx, sy, a, vx, vy, glows, lights)
                continue
            if self.sg_draw_proj(s, kind, x, y, sx, sy, a, vx, vy, glows, lights) or self.zh_draw_proj(s, kind, x, y, sx, sy, a, lights, glows):
                continue
            if self.story and self.mg_draw_proj(s, kind, x, y, sx, sy, a, vx, vy, glows, lights):
                continue
            if self.draw_ext_proj(s, pid, kind, x, y, sx, sy, a, vx, vy, glows, lights):
                continue
            if kind == 'onda':
                col = (210, 230, 255) if mine else (255, 120, 120)
                pts = [(sx + math.cos(a + o) * 26 - ca * 18, sy + math.sin(a + o) * 26 - sa * 18) for o in [(-0.9 + i * 0.15) for i in range(13)]]
                inner = [(sx + math.cos(a + o) * 16 - ca * 18, sy + math.sin(a + o) * 16 - sa * 18) for o in [(0.9 - i * 0.15) for i in range(13)]]
                pygame.draw.polygon(s, col, pts + inner)
                pygame.draw.lines(s, (255, 255, 255), False, pts, 2)
                glows.append((x, y, 34, col))
                lights.append((x, y, 120, col))
                continue
            if kind in ('media_luna', 'luna'):
                big = 75 if kind == 'media_luna' else 36
                col = (255, 120, 30) if kind == 'media_luna' else (190, 215, 255)
                core = (255, 230, 160) if kind == 'media_luna' else (255, 255, 255)
                pts = [(sx + math.cos(a + o) * big - ca * big * 0.6, sy + math.sin(a + o) * big - sa * big * 0.6) for o in [(-1.1 + i * 0.11) for i in range(21)]]
                inner = [(sx + math.cos(a + o) * big * 0.62 - ca * big * 0.6, sy + math.sin(a + o) * big * 0.62 - sa * big * 0.6) for o in [(1.1 - i * 0.11) for i in range(21)]]
                pygame.draw.polygon(s, col, pts + inner)
                pygame.draw.lines(s, core, False, pts, 3)
                glows.append((x, y, big * 1.4, col))
                lights.append((x, y, big * 3, col))
                for i in range(3 if kind == 'media_luna' else 1):
                    o = self.rng.uniform(-1, 1)
                    self.parts.add(x + math.cos(a + o) * big * 0.8 - ca * big * 0.6, y + math.sin(a + o) * big * 0.8 - sa * big * 0.6,
                                   -vx * 0.1, -vy * 0.1 - 40, 0.5, 7, col if i else (30, 10, 20), 1 if i else 3)
                continue
            if kind == 'onda_s':
                pts = [(sx + math.cos(a + o) * 40 - ca * 26, sy + math.sin(a + o) * 40 - sa * 26) for o in [(-1.0 + i * 0.125) for i in range(17)]]
                inner = [(sx + math.cos(a + o) * 24 - ca * 26, sy + math.sin(a + o) * 24 - sa * 26) for o in [(1.0 - i * 0.125) for i in range(17)]]
                pygame.draw.polygon(s, (170, 10, 30), pts + inner)
                pygame.draw.lines(s, (255, 120, 120), False, pts, 2)
                glows.append((x, y, 50, (220, 20, 40)))
                if self.rng.random() < 0.6:
                    self.parts.add(x, y, -vx * 0.1, -vy * 0.1, 0.5, 4, (200, 20, 40), 0, 200)
                continue
            if kind == 'ojo':
                pygame.draw.circle(s, (230, 235, 220), (sx, sy), 9)
                pygame.draw.circle(s, (60, 230, 180), (sx + ca * 3, sy + sa * 3), 5)
                pygame.draw.circle(s, (0, 0, 0), (sx + ca * 4, sy + sa * 4), 2)
                glows.append((x, y, 22, (60, 230, 180)))
                continue
            if kind == 'lanza_rayo':
                pygame.draw.line(s, (255, 240, 140), (sx - ca * 34, sy - sa * 34), (sx + ca * 10, sy + sa * 10), 4)
                pygame.draw.line(s, (255, 255, 255), (sx - ca * 30, sy - sa * 30), (sx + ca * 8, sy + sa * 8), 1)
                glows.append((x, y, 34, (250, 240, 110)))
                lights.append((x, y, 160, (250, 240, 140)))
                if self.rng.random() < 0.5:
                    self.fx.append(['bolt', x, y, x + self.rng.uniform(-40, 40), y + self.rng.uniform(-40, 40), 0.0, 0.08,
                                    self.jag(x, y, x + self.rng.uniform(-40, 40), y + self.rng.uniform(-40, 40), 4)])
                continue
            if kind == 'guadana_s':
                spin = self.t * 20 + pid
                gfx.draw_unique_weapon(s, 'u_carmesi', sx - math.cos(spin) * 20, sy - math.sin(spin) * 20, spin, 0.9)
                glows.append((x, y, 30, (230, 30, 60)))
                continue
            if kind == 'estrella':
                for i in range(5):
                    aa = self.t * 6 + i / 5 * TAU
                    pygame.draw.line(s, (200, 220, 255), (sx, sy), (sx + math.cos(aa) * 9, sy + math.sin(aa) * 9), 2)
                pygame.draw.circle(s, (255, 255, 255), (sx, sy), 4)
                glows.append((x, y, 24, (150, 180, 255)))
                self.parts.add(x, y, 0, 0, 0.4, 4, (170, 200, 255), 1)
                continue
            if kind in ('flecha_d', 'flecha_dx'):
                pygame.draw.line(s, (120, 40, 20), (sx - ca * 18, sy - sa * 18), (sx, sy), 3)
                pygame.draw.polygon(s, (255, 150, 60), [(sx + ca * 7, sy + sa * 7), (sx - sa * 4, sy + ca * 4), (sx + sa * 4, sy - ca * 4)])
                glows.append((x, y, 22 if kind == 'flecha_d' else 36, (255, 120, 40)))
                self.parts.add(x, y, 0, -20, 0.35, 5 if kind == 'flecha_d' else 8, (255, 130, 40), 1)
                continue
            if kind in ('hacha_v', 'chakram'):
                spin = self.t * 22 + pid
                if kind == 'hacha_v':
                    gfx.draw_weapon(s, 'hacha', sx - math.cos(spin) * 14, sy - math.sin(spin) * 14, spin, 0.9)
                else:
                    pygame.draw.circle(s, (220, 225, 235), (sx, sy), 10, 3)
                    for i in range(6):
                        aa = spin + i / 6 * TAU
                        pygame.draw.line(s, (250, 250, 255), (sx + math.cos(aa) * 8, sy + math.sin(aa) * 8), (sx + math.cos(aa + 0.4) * 14, sy + math.sin(aa + 0.4) * 14), 2)
                    glows.append((x, y, 18, (200, 210, 240)))
                continue
            if kind == 'cuchillo':
                pygame.draw.polygon(s, (230, 232, 240), [(sx + ca * 9, sy + sa * 9), (sx - sa * 2.5, sy + ca * 2.5), (sx - ca * 7, sy - sa * 7), (sx + sa * 2.5, sy - ca * 2.5)])
                pygame.draw.line(s, (90, 70, 50), (sx - ca * 7, sy - sa * 7), (sx - ca * 11, sy - sa * 11), 2)
                continue
            if kind == 'llama':
                glows.append((x, y, 22, (255, 120, 30)))
                pygame.draw.circle(s, (255, 190, 80), (sx, sy), 5)
                if self.rng.random() < 0.5:
                    self.parts.add(x, y, vx * 0.1, vy * 0.1 - 30, 0.3, 6, (255, 130, 40), 1)
                lights.append((x, y, 90, (255, 130, 50)))
                continue
            if kind == 'virote_x':
                pygame.draw.line(s, (120, 60, 40), (sx - ca * 14, sy - sa * 14), (sx, sy), 4)
                pygame.draw.circle(s, (255, 90, 40), (sx, sy), 5)
                glows.append((x, y, 24, (255, 80, 30)))
                self.parts.add(x, y, 0, 0, 0.3, 4, (255, 120, 40), 1)
                continue
            if kind in ('flecha', 'flecha_p', 'virote', 'marca', 'hueso'):
                L = 16 if kind != 'virote' else 12
                pygame.draw.line(s, (90, 70, 50) if kind == 'flecha' else col, (sx - ca * L, sy - sa * L), (sx, sy), 2 if kind != 'virote' else 3)
                pygame.draw.polygon(s, (230, 230, 240), [(sx + ca * 5, sy + sa * 5), (sx - sa * 3, sy + ca * 3), (sx + sa * 3, sy - ca * 3)])
                if kind in ('flecha_p', 'marca'):
                    glows.append((x, y, 18, col))
                    self.parts.add(x, y, 0, 0, 0.25, 4, col, 1)
                elif not mine:
                    glows.append((x, y, 12, (255, 80, 60)))
            elif kind == 'telarana':
                pygame.draw.circle(s, col, (sx, sy), 7, 1)
                for i in range(4):
                    aa = i / 4 * math.pi
                    pygame.draw.line(s, col, (sx - math.cos(aa) * 7, sy - math.sin(aa) * 7), (sx + math.cos(aa) * 7, sy + math.sin(aa) * 7), 1)
            elif kind in ('hielo', 'cristal', 'espina'):
                pygame.draw.polygon(s, col, [(sx + ca * 10, sy + sa * 10), (sx - sa * 4, sy + ca * 4), (sx - ca * 8, sy - sa * 8), (sx + sa * 4, sy - ca * 4)])
                pygame.draw.line(s, (255, 255, 255), (sx - ca * 6, sy - sa * 6), (sx + ca * 8, sy + sa * 8), 1)
                glows.append((x, y, 16, col))
            elif kind == 'roca':
                pygame.draw.circle(s, shade(col, 0.7), (sx, sy), 8)
                pygame.draw.circle(s, col, (sx - 2, sy - 2), 5)
            else:
                r = {'orbe_g': 13, 'bolafuego': 13, 'alma': 8, 'luz': 6, 'orbe': 8}.get(kind, 8)
                pygame.draw.circle(s, col, (sx, sy), r)
                pygame.draw.circle(s, (255, 255, 255), (sx - r * 0.25, sy - r * 0.25), max(2, r * 0.45))
                if not mine:
                    pygame.draw.circle(s, shade(col, 0.5), (sx, sy), r + 1, 2)
                glows.append((x, y, r * 3, col))
                if self.rng.random() < 0.6:
                    self.parts.add(x, y, -vx * 0.05 + self.rng.uniform(-15, 15), -vy * 0.05 + self.rng.uniform(-15, 15), 0.3, r * 0.6, col, 1)
            if kind in ('fuego', 'bolafuego', 'orbe', 'orbe_g', 'sombra', 'alma', 'luz', 'sagrado', 'cristal'):
                lights.append((x, y, 110, col))

    # ------------------------------------------------------------ efectos
    def fx_pos(self, pid):
        """Posición de los efectos de un jugador: a la altura del pecho (vista 3/4)."""
        if pid == self.myid:
            return self.px, self.py - gfx34.LIFT
        v = self.others.get(pid)
        return (v.x, v.y - gfx34.LIFT) if v else None

    def draw_fx(self, s, ox, oy, glows):
        for f in self.fx:
            if f[0] == 'thrust':
                _, pid, ang, rng, tt, dur, col = f
                pos = self.fx_pos(pid)
                if not pos:
                    continue
                p = tt / dur
                sx, sy = pos[0] - ox, pos[1] - oy
                ca, sa = math.cos(ang), math.sin(ang)
                L = rng * (0.5 + 0.6 * ease(p))
                w = 9 * (1 - p)
                tip = (sx + ca * L, sy + sa * L)
                base = (sx + ca * 18, sy + sa * 18)
                pygame.draw.polygon(s, mix(col, (255, 255, 255), 0.5), [(base[0] - sa * w, base[1] + ca * w), tip, (base[0] + sa * w, base[1] - ca * w)])
                pygame.draw.line(s, (255, 255, 255), base, tip, 2)
                continue
            if f[0] == 'whirl':
                _, pid, r, tt, dur, col = f
                pos = self.fx_pos(pid)
                if not pos:
                    continue
                sx, sy = pos[0] - ox, pos[1] - oy
                for j in range(3):
                    a0 = self.t * 20 + j * TAU / 3
                    pts = [(sx + math.cos(a0 - i * 0.12) * r, sy + math.sin(a0 - i * 0.12) * r) for i in range(9)]
                    pygame.draw.lines(s, mix(col, (255, 255, 255), 0.4), False, pts, 3)
                continue
            if f[0] == 'portal':
                _, x, y, tt, dur, col = f
                p = tt / dur
                sx, sy = x - ox, y - oy
                rr = 34 * math.sin(math.pi * min(1, p * 1.2))
                for i in range(10):
                    a_ = i / 10 * TAU + self.t * 4
                    pygame.draw.line(s, col, (sx + math.cos(a_) * rr, sy + math.sin(a_) * rr * 0.5),
                                     (sx + math.cos(a_ + 0.3) * rr, sy + math.sin(a_ + 0.3) * rr * 0.5), 3)
                continue
            if f[0] == 'lblast':
                _, x, y, a, L, w, tt, dur, col = f
                p = tt / dur
                poly = self.rect_poly(x - ox, y - oy, a, L, w * (1 - p * 0.6))
                pygame.draw.polygon(s, mix(col, (255, 255, 255), 0.5 * (1 - p)), poly)
                continue
            if f[0] == 'whip':
                _, x1, y1, x2, y2, tt, dur = f
                p = tt / dur
                pts = [(x1 + (x2 - x1) * i / 10 - ox + math.sin(i * 1.4 + self.t * 30) * 6 * (1 - p), y1 + (y2 - y1) * i / 10 - oy + math.cos(i * 1.4) * 6 * (1 - p)) for i in range(11)]
                pygame.draw.lines(s, (140, 90, 60), False, pts, 3)
                continue
            if f[0] == 'slash':
                _, pid, ang, rng, arc, dirn, tt, dur, col, spin = f
                v = self.others.get(pid)
                if pid == self.myid:
                    x, y = self.px, self.py
                elif v:
                    x, y = v.x, v.y
                else:
                    continue
                p = tt / dur
                sx, sy = x - ox, y - oy - gfx34.LIFT
                if spin:
                    a0, a1 = ang, ang + TAU * min(1, p * 1.6) * dirn
                else:
                    a0 = ang - dirn * arc / 2
                    a1 = a0 + dirn * arc * min(1.0, ease(p) * 1.15)
                n = 12
                outer, inner = [], []
                for i in range(n + 1):
                    a = a0 + (a1 - a0) * i / n
                    w = math.sin(math.pi * i / n)
                    outer.append((sx + math.cos(a) * rng, sy + math.sin(a) * rng))
                    inner.append((sx + math.cos(a) * (rng - 4 - 16 * w), sy + math.sin(a) * (rng - 4 - 16 * w)))
                fade = 1 - p
                cc = mix((255, 255, 255), col, 0.5)
                if len(outer) > 2:
                    pygame.draw.polygon(s, shade(cc, 0.5 + 0.5 * fade), outer + inner[::-1])
                    pygame.draw.lines(s, (255, 255, 255), False, outer, 2)
            elif f[0] == 'eslash':
                _, x, y, ang, rng, arc, tt, dur, col = f
                p = tt / dur
                sx, sy = x - ox, y - oy
                a0 = ang - arc / 2
                a1 = a0 + arc * ease(p)
                pts = [(sx + math.cos(a0 + (a1 - a0) * i / 10) * rng, sy + math.sin(a0 + (a1 - a0) * i / 10) * rng) for i in range(11)]
                pygame.draw.lines(s, col, False, pts, 3)
            elif f[0] == 'ring':
                _, x, y, r, tt, dur, col = f
                p = tt / dur
                pygame.draw.circle(s, mix(col, (255, 255, 255), 0.3 * (1 - p)), (x - ox, y - oy), max(2, r * (0.3 + 0.8 * ease(p))), max(1, int(6 * (1 - p))))
            elif f[0] == 'bolt':
                _, x1, y1, x2, y2, tt, dur, pts = f
                if pts is None:
                    pygame.draw.line(s, (230, 230, 210), (x1 - ox, y1 - oy), (x2 - ox, y2 - oy), 1)
                    continue
                sp = [(px_ - ox, py_ - oy) for px_, py_ in pts]
                pygame.draw.lines(s, (180, 200, 255), False, sp, 4)
                pygame.draw.lines(s, (255, 255, 255), False, sp, 2)

    def draw_fx_glow(self, s, ox, oy):
        for f in self.fx:
            if f[0] == 'flash':
                _, x, y, r, tt, dur, col = f
                p = tt / dur
                add_glow(s, x - ox, y - oy, r * (1 - p * 0.5), shade(col, 0.55 * (1 - p)))
            elif f[0] == 'bolt' and f[7]:
                for (px_, py_) in f[7][::2]:
                    add_glow(s, px_ - ox, py_ - oy, 18, (120, 130, 220))

    def draw_texts(self, s, ox, oy):
        for x, y, text, col, key, vy, life, ml in self.texts:
            a = 255 if life > 0.3 else int(255 * life / 0.3)
            self.F.blit(s, key, text, x - ox, y - oy, col, 'c', alpha=a)

    # ------------------------------------------------------------ tormenta
    def draw_void(self, s, ox, oy):
        sm = self.storm
        cx, cy, r = sm[0], sm[1], sm[2]
        sx, sy = cx - ox, cy - oy
        far = max(math.hypot(sx - px_, sy - py_) for px_, py_ in ((0, 0), (W, 0), (0, H), (W, H)))
        if far <= r:
            return
        L = self.storm_layer
        L.fill((6, 2, 12, 235))
        pygame.draw.circle(L, (0, 0, 0, 0), (sx, sy), r)
        for i in range(3):
            pygame.draw.circle(L, (120, 40, 200, 140 - i * 40), (sx, sy), r + 4 + i * 10, 4)
        s.blit(L, (0, 0))
        t = self.t
        for i in range(36):
            a = i / 36 * TAU + t * 0.05
            ex, ey = sx + math.cos(a) * (r + 30 + 25 * math.sin(t * 1.3 + i)), sy + math.sin(a) * (r + 30 + 25 * math.sin(t * 1.3 + i))
            if -40 < ex < W + 40 and -40 < ey < H + 40:
                pygame.draw.circle(s, (60, 40, 80), (ex, ey), 4 + (i % 3) * 2)
                add_glow(s, ex, ey, 22, (60, 20, 90))
        if r < self.prev_storm_r - 0.5:
            for i in range(4):
                a = self.rng.random() * TAU
                self.parts.add(cx + math.cos(a) * r, cy + math.sin(a) * r, math.cos(a) * 60, math.sin(a) * 60, 1.2, 9, (70, 60, 80), 3, 0, 1)
        self.prev_storm_r = r

    def draw_arena(self, A, ox, oy):
        fx, fy = self.gm.final_arena
        sx, sy = fx - ox, fy - oy
        R = getattr(self.gm, 'final_r', 30) * TILE
        if not (-R < sx < W + R and -R < sy < H + R):
            return
        t = self.t
        for k, (rr, n, sp) in enumerate(((180, 12, 0.2), (430, 24, -0.12), (700, 36, 0.07))):
            pygame.draw.circle(A, (150, 80, 220, 70), (sx, sy), rr, 2)
            for i in range(n):
                a = i / n * TAU + t * sp
                x1, y1 = sx + math.cos(a) * (rr - 10), sy + math.sin(a) * (rr - 10)
                x2, y2 = sx + math.cos(a + 0.05) * (rr + 10), sy + math.sin(a + 0.05) * (rr + 10)
                pygame.draw.line(A, (200, 140, 255, 110), (x1, y1), (x2, y2), 2)
        pygame.draw.circle(A, (120, 60, 180, 40), (sx, sy), 90)

    def draw_storm(self, s, ox, oy):
        if self.storm[9] == 'final':
            if not self.draw_final_world(s, ox, oy):
                self.draw_void(s, ox, oy)
            return
        if self.storm[9] == 'alba' and self.me.get('arena'):
            return
        sm = self.storm
        cx, cy, r = sm[0], sm[1], sm[2]
        nx, ny, nr = sm[6], sm[7], sm[8]
        sx, sy = cx - ox, cy - oy
        far = max(math.hypot(sx - px_, sy - py_) for px_, py_ in ((0, 0), (W, 0), (0, H), (W, H)))
        if nr < r - 10 and nr > 0:
            pygame.draw.circle(s, (240, 240, 255), (nx - ox, ny - oy), nr, 1)
        if far <= r:
            return
        L = self.storm_layer
        pulse = 0.5 + 0.5 * math.sin(self.t * 2)
        L.fill((60 + int(20 * pulse), 10, 70, 125))
        pygame.draw.circle(L, (0, 0, 0, 0), (sx, sy), r)
        pygame.draw.circle(L, (230, 70, 200, 200), (sx, sy), r + 3, 4)
        pygame.draw.circle(L, (255, 160, 240, 120), (sx, sy), r + 10, 2)
        s.blit(L, (0, 0))
        R = self.rng
        for _ in range(10):
            x, y = R.uniform(0, W), R.uniform(0, H)
            if (x - sx) ** 2 + (y - sy) ** 2 > r * r:
                pygame.draw.line(s, (200, 150, 230), (x, y), (x - 6, y + 18), 1)
        if R.random() < 0.03:
            a = R.random() * TAU
            for _ in range(20):
                a = R.random() * TAU
                ex, ey = sx + math.cos(a) * r, sy + math.sin(a) * r
                if 0 < ex < W and 0 < ey < H:
                    self.fx.append(['bolt', ex + ox + R.uniform(-40, 40), ey + oy - 300, ex + ox, ey + oy, 0.0, 0.15,
                                    self.jag(ex + ox + R.uniform(-40, 40), ey + oy - 300, ex + ox, ey + oy, 10)])
                    break

    def draw_weather(self, s):
        for f in self.fog:
            g = getattr(self, '_fog', None)
            if g is None:
                g = pygame.Surface((400, 260), pygame.SRCALPHA)
                for i in range(12, 0, -1):
                    pygame.draw.ellipse(g, (170, 170, 190, 6), (200 - i * 16, 130 - i * 10, i * 32, i * 20))
                self._fog = g
            s.blit(g, (f[0], f[1]))
        for w_ in self.weather:
            x, y, vx, vy, life, size, k = w_[:7]
            if len(w_) > 7:
                self.draw_amb_weather(s, w_)
            elif k == 'n':
                pygame.draw.circle(s, (240, 245, 255), (x, y), size)
            elif k == 'b':
                add_glow(s, x, y, int(size * 4), (255, 120, 40))
            elif k == 'a':
                pygame.draw.line(s, (220, 190, 140), (x, y), (x - 14, y), 1)
            elif k == 'e':
                pygame.draw.circle(s, (170, 210, 120), (x, y), size)
            elif k == 'l':
                if math.sin(self.t * 3 + x) > 0:
                    add_glow(s, x, y, 12, (220, 240, 90))
            elif k == 'p':
                s.set_at((int(x), int(y)), (255, 250, 200))
            elif k == 'd':
                if math.sin(self.t * 8 + x) > 0.3:
                    add_glow(s, x, y, 9, (230, 160, 255))

    # ================================================================ HUD
    def draw_hud(self, s):
        me = self.me
        F = self.F
        if not me:
            F.blit(s, 'med', 'Conectando...', W / 2, H / 2, anchor='c')
            return
        mhp = max(1, me['mhp'])
        f = me['hp'] / mhp
        if f < 0.3 and not me.get('dead'):
            v = self.red_vig.copy()
            v.set_alpha(int(120 + 100 * math.sin(self.t * 5)))
            s.blit(v, (0, 0))
        mychar = me.get('char') or (self.others[self.myid].d[6] if self.myid in self.others else 'vanguardia')
        c = CHARACTERS[mychar]
        scene = self.story and self.pr_scene_on()       # escena medio cinemática: sin HUD
        if self.story:
            if not (getattr(self, 'jf_intro', None) or (self.cine and self.cine['kind'] == 'boss') or scene):
                self.hud_story(s, me, c, mychar)
        else:
            self.draw_hud_top(s, me, c, mychar)
        self.draw_ext_hud(s, me)
        # --- aliados
        y0 = 152
        for v in sorted(self.others.values(), key=lambda q: q.d[0]):
            d = v.d
            if d[0] == self.myid:
                continue
            panel(s, (12, y0, 200, 40), 170, (120, 110, 90))
            s.blit(pygame.transform.smoothscale(self.portraits[d[6]], (34, 34)), (16, y0 + 3))
            F.blit(s, 'tiny', f"{d[10]}  Nv{d[11]}", 54, y0 + 4, (220, 220, 230))
            hpf = d[4] / max(1, d[5])
            pygame.draw.rect(s, (30, 10, 12), (54, y0 + 22, 150, 8))
            colb = (80, 200, 100) if self.mode == 'coop' else (210, 70, 60)
            if d[7] & 1:
                colb = (220, 60, 60)
                F.blit(s, 'tiny', 'CAÍDO', 204, y0 + 4, (255, 90, 90), 'tr')
            if d[7] & 2:
                F.blit(s, 'tiny', 'MUERTO', 204, y0 + 4, (160, 160, 160), 'tr')
            pygame.draw.rect(s, colb, (54, y0 + 22, int(150 * max(0, hpf)), 8))
            y0 += 46
        # --- jefe
        if not (self.cine and self.cine['kind'] in ('boss', 'trans')) and not getattr(self, 'jf_intro', None):
            self.draw_boss_bar(s)
        if self.story:
            self.jf_draw_sub(s)
        # --- fase y tiempo
        self.draw_phase(s)
        # --- minimapa
        if not self.d_blind() and not scene and not getattr(self, 'jf_intro', None):
            self.draw_minimap(s)
        self.draw_d_runinfo(s)
        # --- avisos (debajo del panel de eventos del mundo)
        y = 262 + (44 * len(self.wevs) + 4 if self.wevs and not self.over else 0) + (self.d_quests_hud_h() if not self.over else 0)
        for text, col, tl in self.notes:
            a = 255 if tl > 1 else int(255 * tl)
            F.blit(s, 'small', text, W - 16, y, col, 'tr', alpha=a)
            y += 20
        # --- interacción
        if not self.cine and not (self.story and (self.pr_fall or self.pr_cam)) and not scene:
            self.draw_prompt(s, me)
        if self.story and not self.cine:
            self.ec_draw_ui(s)
            self.a2_draw_relato(s)
            self.vc_draw_dlg(s)
            if self.ca_menu:
                self.ca_draw_menu(s)
        if self.story:
            self.pr_draw_hud(s, self.ox, self.oy)
            if not scene:
                self.mol_draw_hud(s, self.ox, self.oy)
        # --- banners
        cine_on = bool(self.cine) and self.cine['kind'] != 'intro'
        if self.banners and not (self.show_help or self.show_inv or self.show_map or cine_on or (self.story and self.jf_beat())):
            title, sub, tl, tt = self.banners[0]
            p = 1 - tl / tt
            a = min(1.0, p * 4, tl * 1.5)
            bar = pygame.Surface((W, 120), pygame.SRCALPHA)
            bar.fill((0, 0, 0, int(140 * a)))
            s.blit(bar, (0, H * 0.3 - 60))
            pygame.draw.line(s, shade(GOLD, a), (W / 2 - 300 * a, H * 0.3 + 32), (W / 2 + 300 * a, H * 0.3 + 32), 1)
            F.blit(s, 'banner', title, W / 2, H * 0.3 - 10, (240, 220, 170), 'c', alpha=255 * a)
            if sub:
                F.blit(s, 'sub', sub, W / 2, H * 0.3 + 46, (220, 210, 200), 'c', alpha=255 * a)
        # --- muerte / caído
        if me.get('dn'):
            F.blit(s, 'big', 'HAS CAÍDO', W / 2, H / 2 - 120, (230, 70, 60), 'c')
            F.blit(s, 'ui', f"Un aliado puede reanimarte manteniendo E  ·  {me.get('dt', 0):.0f}s", W / 2, H / 2 - 84, (230, 220, 210), 'c')
        elif me.get('dead') and self.story and self.md_draw(s):
            pass
        elif me.get('dead'):
            F.blit(s, 'big', 'HAS MUERTO', W / 2, H / 2 - 120, (200, 60, 60), 'c')
            rt = me.get('rt', 0)
            msg = f"Reapareces en {rt:.0f}s (pierdes la mitad de tus runas: recupéralas donde caíste)" if rt >= 0 else \
                'Espera a que tus aliados derroten a la pesadilla nocturna...'
            F.blit(s, 'ui', msg, W / 2, H / 2 - 84, (230, 220, 210), 'c')
        # --- superposiciones
        self.menus_overlay_dim(s)
        self.draw_overlay(s, 'table', self.table_menu, self.draw_table)
        self.draw_overlay(s, 'metashop', self.metashop, self.draw_metashop)
        self.draw_overlay(s, 'journal', self.journal, self.draw_journal)
        self.draw_overlay(s, 'vestidor', self.vestidor, self.draw_vestidor)
        self.draw_overlay(s, 'caliz', self.caliz, self.draw_caliz)
        self.draw_overlay(s, 'arsenal', self.arsenal, lambda surf: self.draw_arsenal(surf, me))
        self.draw_overlay(s, 'shop', self.shop, lambda surf: self.draw_shop(surf, me))
        self.draw_overlay(s, 'smith', self.smith, lambda surf: self.draw_smith(surf, me))
        self.draw_overlay(s, 'obras', self.obras_menu, self.draw_obras)
        self.draw_overlay(s, 'npc', self.npc_dlg, self.draw_npc_dlg)
        if me.get('drop'):
            self.draw_drop(s, me)
        self.draw_overlay(s, 'grace', self.grace_menu, lambda surf: (self.story_draw_grace if self.story else self.draw_grace)(surf, me))
        self.draw_overlay(s, 'map', self.show_map, self.draw_bigmap)
        if self.story:
            self.draw_overlay(s, 'quest', self.show_quest, self.qs_draw)
        self.draw_overlay(s, 'inv', self.show_inv, lambda surf: (self.inv_draw(surf, me) if self.story else self.draw_inventory(surf, me, c)))
        if self.story:
            self.draw_overlay(s, 'mirla', bool(self.mg_mirla), lambda surf: self.mg_draw_mirla(surf, me))
            self.draw_overlay(s, 'anselmo', bool(self.ar_smith), lambda surf: self.ar_draw_smith(surf, me))
        if self.story and not (self.show_inv or self.shop or self.show_map or self.grace_menu or self.pause or self.mg_mirla or self.ar_smith):
            self.story_draw_cards(s)
        self.draw_kbnav(s)
        if self.show_help:
            self.draw_controls(s, self.t - self.menu_t.get('help', -9))
        if self.pause:
            self.draw_pause(s)
        elif self.srv_paused and not self.over:
            self.draw_remote_pause(s)
        if self.over:
            self.draw_end(s)
        else:
            self.end_t = None
        if self.cine:
            self.draw_cine(s)
        if self.story:
            self.pr_draw_cine(s)
            if self.pr_intro:
                self.pr_draw_intro(s)
        # cursor
        if not self.over:
            mx, my = pygame.mouse.get_pos()
            pygame.draw.circle(s, (0, 0, 0), (mx, my), 9, 3)
            pygame.draw.circle(s, (240, 220, 170), (mx, my), 8, 1)
            pygame.draw.circle(s, (255, 255, 255), (mx, my), 2)

    def draw_hud_top(self, s, me, c, mychar):
        """Modo normal: retrato, barras, despertar, estados y la barra de habilidades de abajo."""
        F = self.F
        mhp = max(1, me['mhp'])
        f = me['hp'] / mhp
        # --- marco superior izquierdo
        panel(s, (12, 12, 372, 96))
        pygame.draw.circle(s, (20, 18, 26), (56, 60), 38)
        pc = me.get('pc') if self.story else None
        if pc and self.myid in self.st_looks:
            s.blit(self.story_hud_portrait(self.st_looks[self.myid]), (18, 22))
        else:
            s.blit(self.portraits[mychar], (24, 26))
        pygame.draw.circle(s, GOLD, (56, 60), 38, 2)
        pygame.draw.circle(s, (20, 18, 26), (84, 90), 14)
        pygame.draw.circle(s, GOLD, (84, 90), 14, 1)
        F.blit(s, 'uib', str(me['lvl']), 84, 90, (255, 230, 160), 'c')
        F.blit(s, 'ui', pc['n'] if pc else f"{self.name}", 104, 18, (240, 230, 210))
        if pc:
            import personaje
            o = personaje.ORIGINS.get(pc['o'], personaje.ORIGINS['caballero'])
            F.blit(s, 'small', o['name'], 370, 20, shade(o['col2'], 1.0) if sum(o['col2']) > 200 else (200, 200, 220), 'tr')
        else:
            F.blit(s, 'small', c['name'], 370, 20, shade(c['col2'], 1.0) if sum(c['col2']) > 200 else (200, 200, 220), 'tr')
        bx, by, bw = 104, 42, 268
        pygame.draw.rect(s, (30, 10, 12), (bx, by, bw, 16))
        pygame.draw.rect(s, (230, 210, 160), (bx, by, int(bw * self.hp_trail), 16))
        pygame.draw.rect(s, (170, 30, 36), (bx, by, int(bw * max(0, f)), 16))
        pygame.draw.rect(s, (220, 60, 60), (bx, by, int(bw * max(0, f)), 5))
        pygame.draw.rect(s, (90, 60, 50), (bx, by, bw, 16), 1)
        F.blit(s, 'tiny', f"{int(me['hp'])} / {int(mhp)}", bx + bw / 2, by + 1, (255, 240, 230), 'tc')
        sf = me['st'] / max(1, me['mst'])
        sth = 6 if self.story else 8
        pygame.draw.rect(s, (14, 26, 14), (bx, by + 20, bw * 0.85, sth))
        pygame.draw.rect(s, (90, 190, 90), (bx, by + 20, int(bw * 0.85 * max(0, sf)), sth))
        pygame.draw.rect(s, (50, 80, 50), (bx, by + 20, bw * 0.85, sth), 1)
        if self.story:
            self.mg_draw_fp_bar(s, me, bx, by + 28, bw)
        cost = me['cost']
        ru = me['ru']
        rc = (255, 214, 120) if ru < cost else (140, 255, 160)
        F.blit(s, 'small', f"◈ {ru}", bx, by + 34, rc)
        mxl = 713 if self.story else MAX_LEVEL
        F.blit(s, 'tiny', f"Siguiente nivel: {cost}" if me['lvl'] < mxl else "Nivel máximo", bx + 90, by + 36, (190, 180, 160))
        if ru >= cost and me['lvl'] < mxl:
            F.blit(s, 'tiny', '¡Sube de nivel con Ébano, en Brezal!' if self.story else '¡Sube de nivel en un Lugar de Gracia!', bx + 268, by + 50, (140, 255, 160), 'tr', alpha=150 + 100 * math.sin(self.t * 4))
        # despertar
        tfn = CHAR_TF[mychar][0]
        bx2, by2 = 18, 114
        pygame.draw.rect(s, (20, 16, 26), (bx2, by2, 220, 12))
        if me.get('tf', 0) > 0:
            pygame.draw.rect(s, mix(c['col2'], (255, 255, 255), 0.3 + 0.3 * math.sin(self.t * 8)), (bx2, by2, int(220 * me['tf'] / CHAR_TF[mychar][3]), 12))
            F.blit(s, 'tiny', f"¡{tfn}! {me['tf']:.0f}s", bx2 + 228, by2 - 1, (255, 230, 160))
        elif me.get('tfcd', 0) > 0:
            F.blit(s, 'tiny', f"Despertar disponible en {me['tfcd']:.0f}s", bx2 + 228, by2 - 1, (150, 140, 140))
        else:
            pygame.draw.rect(s, shade(c['col2'], 0.8), (bx2, by2, int(220 * me.get('tfm', 0)), 12))
            F.blit(s, 'tiny', f"Despertar: {CHAR_TF[mychar][1]}", bx2 + 228, by2 - 1, (200, 190, 175))
        pygame.draw.rect(s, GOLD, (bx2, by2, 220, 12), 1)
        # estados
        ix = 18
        for k_, tleft in list(me.get('stt', {}).items()) + list(me.get('bf', {}).items()):
            name = {'burn': ('Ardiendo', (255, 130, 40)), 'poison': ('Envenenado', (130, 220, 60)), 'slow': ('Ralentizado', (150, 210, 255)),
                    'bleedb': ('Hemorragia', (220, 40, 50)), 'furia': ('Furia', (255, 70, 50)), 'tormenta': ('Tormenta', (130, 150, 255))}.get(k_)
            if not name:
                continue
            w_, h_ = F.blit(s, 'tiny', f"{name[0]} {tleft:.0f}s", ix, 130, name[1])
            ix += w_ + 12
        if me.get('inv'):
            F.blit(s, 'tiny', 'Invisible', ix, 130, (190, 150, 255))
        # --- barra inferior
        self.draw_slots(s, me, c)

    def draw_cine(self, s):
        C = self.cine
        F = self.F
        t, dur, kind, lvl = C['t'], C['dur'], C['kind'], C['lvl']
        fin = min(1.0, t / 0.35)
        fout = min(1.0, (dur - t) / 0.45)
        a = max(0.0, min(fin, fout))
        if kind == 'intro':
            dim = pygame.Surface((W, H), pygame.SRCALPHA)
            dim.fill((4, 2, 10, int(255 * min(1.0, (dur - t) / 1.2))))
            s.blit(dim, (0, 0))
            lines = [(0.3, 'Limhaven, la isla olvidada por el sol.', 'sub'), (1.4, 'Tres días antes de que caiga la Noche Eterna.', 'sub'),
                     (2.6, 'NOCTURNA', 'title')]
            for t0, txt, key in lines:
                if t > t0:
                    al = min(1.0, (t - t0) / 0.6) * min(1.0, (dur - t) / 1.0)
                    yy = H / 2 - 60 + (lines.index((t0, txt, key))) * 50
                    F.blit(s, key, txt, W / 2, yy, (240, 220, 170) if key == 'title' else (210, 200, 210), 'c', alpha=255 * al)
            if t > 2.6:
                gfx.add_glow(s, W / 2, H / 2 + 40, int(80 + 40 * math.sin(t * 2)), (60, 20, 90))
            return
        bar = int(78 * a) if kind != 'tf' else int(40 * a)
        if (lvl >= 1 or kind == 'tf') and kind != 'fintro':
            tint = pygame.Surface((W, H), pygame.SRCALPHA)
            tint.fill((*C.get('tint', (30, 0, 50)), int((70 if lvl == 1 else 120) * a)) if kind != 'tf' else (*CHARACTERS[self.me.get('char', 'vanguardia')]['col2'], int(40 * a)))
            s.blit(tint, (0, 0))
        if kind in ('boss', 'trans') and lvl == 2:
            sx, sy = self.world_to_screen(C['x'], C['y'])
            rr = int(60 + t * 120)
            pygame.draw.circle(s, (255, 190, 90), (sx, sy - 10), rr, max(1, int(6 * a)))
            rc = C.get('ring', (190, 80, 255))
            pygame.draw.circle(s, rc, (sx, sy - 10), int(rr * 0.8), max(1, int(3 * a)))
            gc = (90, 30, 120) if 'ring' not in C else (rc[0] // 2, rc[1] // 2, rc[2] // 3)
            gfx.add_glow(s, sx, sy - 10, int(rr * 0.9), (int(gc[0] * a), int(gc[1] * a), int(gc[2] * a)))
            if t < 1.2:
                self.shake = max(self.shake, 6)
        pygame.draw.rect(s, (0, 0, 0), (0, 0, W, bar))
        pygame.draw.rect(s, (0, 0, 0), (0, H - bar, W, bar))
        t_title = (dur - 1.9) if kind == 'fintro' else 0.35
        if t > t_title:
            reveal = min(1.0, (t - t_title) / (0.6 if lvl < 2 else 1.0))
            title = C['title'][:max(1, int(len(C['title']) * reveal))]
            key = 'title' if (lvl >= 1 or kind == 'tf') else 'banner'
            col = (255, 220, 160) if lvl == 0 else ((210, 170, 255) if lvl == 1 else (255, 200, 120))
            if kind == 'tf':
                col = mix(CHARACTERS[self.me.get('char', 'vanguardia')]['col2'], (255, 255, 255), 0.4)
            yy = H - bar - 120
            F.blit(s, key, title, W / 2, yy, col, 'c', alpha=255 * a)
            ln = int(320 * reveal * a)
            pygame.draw.line(s, shade(GOLD, a), (W / 2 - ln, yy + 40), (W / 2 + ln, yy + 40), 1)
            if reveal >= 1:
                F.blit(s, 'sub', C['sub'], W / 2, yy + 64, (225, 215, 205), 'c', alpha=255 * a)
                if C.get('lore'):
                    F.blit(s, 'small', C['lore'], W / 2, yy + 96, (196, 188, 176), 'c', alpha=255 * a * max(0.0, min(1.0, (t - t_title - 0.8) / 0.6)))
            if kind == 'tf':
                F.blit(s, 'uib', '¡DESPERTAR!', W / 2, yy - 52, (255, 240, 200), 'c', alpha=255 * a)

    def draw_slots(self, s, me, c):
        F = self.F
        sz = 56
        gap = 8
        total = 3 * sz + 5 * sz + gap * 8 + 24
        x0 = W / 2 - total / 2
        y0 = H - sz - 16
        panel(s, (x0 - 10, y0 - 10, total + 20, sz + 20), 180)
        ws = me['ws']
        for i in range(3):
            x = x0 + i * (sz + gap)
            w_ = ws[i] if i < len(ws) else None
            sel = i == me['sl']
            pygame.draw.rect(s, (24, 22, 30), (x, y0, sz, sz))
            if w_:
                rc = RARITY_COLORS[w_['r']]
                s.blit(gfx.weapon_icon(w_['c'], sz - 6, w_['r'], w_['e']), (x + 3, y0 + 3))
                pygame.draw.rect(s, shade(rc, 0.8 if not sel else 1.0), (x, y0, sz, sz), 2 if not sel else 3)
            else:
                pygame.draw.rect(s, (60, 56, 60), (x, y0, sz, sz), 1)
            if sel:
                pygame.draw.rect(s, (255, 240, 200), (x - 3, y0 - 3, sz + 6, sz + 6), 1)
            F.blit(s, 'tiny', str(i + 1), x + 3, y0 + 1, (220, 210, 190))
        if self.story:
            self.mg_draw_hud(s, me, x0, y0, sz)
        x = x0 + 3 * (sz + gap) + 24
        # habilidad
        ac, am = me.get('ac', 0), me.get('am', 1)
        cwp = ws[me['sl']] if me['sl'] < len(ws) and ws[me['sl']] else None
        self._art_w = cwp
        ab = [('C', WEAPON_CATS[cwp['c']]['art']['n'] if cwp else '', ac / max(0.01, am) if ac > 0 else 0, ac, (180, 220, 255)),
              ('Q', c['skill'][0], me['qc'] / max(0.01, me['qm']) if me['qc'] > 0 else 0, me['qc'], c['col2']),
              ('R', c['ult'][0], 1 - me['ug'] / 100, None, (255, 200, 90)),
              ('F', 'Frasco', 0 if me['fl'] > 0 else 1, None, (230, 80, 70)),
              ('V', 'Caballo', me.get('hcd', 0) / 20 if me.get('hcd', 0) > 0 else 0, me.get('hcd', 0), (90, 230, 220))]
        for j, (key, name, cdf, cdt, col) in enumerate(ab):
            xx = x + j * (sz + gap)
            pygame.draw.rect(s, (24, 22, 30), (xx, y0, sz, sz))
            self.draw_ability_icon(s, key, xx, y0, sz, mychar=me.get('char', 'vanguardia'))
            if cdf > 0:
                ov = pygame.Surface((sz, sz), pygame.SRCALPHA)
                pts = [(sz / 2, sz / 2)] + [(sz / 2 + math.sin(-i / 24 * TAU * cdf) * sz, sz / 2 - math.cos(-i / 24 * TAU * cdf) * sz) for i in range(25)]
                pygame.draw.polygon(ov, (0, 0, 0, 170), pts)
                s.blit(ov, (xx, y0), area=None)
                if cdt:
                    F.blit(s, 'uib', f"{cdt:.0f}", xx + sz / 2, y0 + sz / 2, (255, 255, 255), 'c')
            ready = cdf <= 0
            bc = col if ready else (70, 66, 70)
            if key == 'R' and ready:
                bc = mix((255, 200, 90), (255, 255, 255), 0.5 + 0.5 * math.sin(self.t * 6))
            pygame.draw.rect(s, bc, (xx, y0, sz, sz), 2)
            F.blit(s, 'tiny', key, xx + 3, y0 + 1, (230, 220, 200))
            if key == 'F':
                F.blit(s, 'uib', f"{me['fl']}/{me['mfl'] - me.get('fbl', 0)}", xx + sz - 3, y0 + sz - 20, (255, 230, 220), 'tr')
            if key == 'R' and not ready:
                F.blit(s, 'tiny', f"{me['ug']:.0f}%", xx + sz / 2, y0 + sz - 16, (255, 220, 150), 'tc')
        # talismanes
        tx = 16
        for i, tl in enumerate(me['ta']):
            yy = H - 60
            pygame.draw.rect(s, (24, 22, 30), (tx + i * 52, yy, 46, 46))
            if tl:
                s.blit(gfx.talisman_icon(tl['k'], 42, tl['r']), (tx + i * 52 + 2, yy + 2))
                pygame.draw.rect(s, RARITY_COLORS[tl['r']], (tx + i * 52, yy, 46, 46), 2)
            else:
                pygame.draw.rect(s, (60, 56, 60), (tx + i * 52, yy, 46, 46), 1)
        F.blit(s, 'tiny', 'Talismanes', tx, H - 78, (180, 170, 150))
        cw = ws[me['sl']] if me['sl'] < len(ws) else None
        if cw:
            F.blit(s, 'small', cw['n'], W / 2, y0 - 50, RARITY_COLORS[cw['r']], 'tc')
            combo, heavy, art = move_names(cw['c'])
            F.blit(s, 'tiny', f"Combo: {combo}   ·   Fuerte: {heavy}   ·   [C] {art}", W / 2, y0 - 31, (200, 195, 185), 'tc')

    def draw_ability_icon(self, s, key, x, y, sz, mychar):
        cx, cy = x + sz / 2, y + sz / 2
        c = CHARACTERS[mychar]
        if key == 'V':
            ang = -0.3
            gfx.draw_horse(s, cx - 4, cy + 2, ang, self.t, False, 0.6)
            if self.me.get('mnt'):
                pygame.draw.rect(s, (30, 10, 10), (x + 6, y + sz - 9, sz - 12, 4))
                pygame.draw.rect(s, (90, 230, 220), (x + 6, y + sz - 9, int((sz - 12) * self.me.get('hhp', 1)), 4))
            return
        if key == 'C':
            w_ = getattr(self, '_art_w', None)
            if w_:
                add_glow(s, cx, cy, 22, (60, 90, 140))
                s.blit(gfx.weapon_icon(w_['c'], sz - 14, w_['r'], w_['e']), (x + 7, y + 7))
                pygame.draw.circle(s, (180, 220, 255), (x + sz - 9, y + 9), 4)
            return
        if key == 'F':
            pygame.draw.polygon(s, (60, 50, 50), [(cx - 9, cy - 4), (cx + 9, cy - 4), (cx + 12, cy + 14), (cx - 12, cy + 14)])
            pygame.draw.polygon(s, (210, 50, 40), [(cx - 10, cy + 2), (cx + 10, cy + 2), (cx + 12, cy + 14), (cx - 12, cy + 14)])
            pygame.draw.rect(s, (150, 120, 80), (cx - 4, cy - 14, 8, 10))
            pygame.draw.circle(s, (255, 160, 140), (cx - 5, cy + 7), 2)
            return
        icon = c['icon']
        col = c['col2'] if key == 'Q' else (255, 210, 110)
        if key == 'R':
            add_glow(s, cx, cy, 24, shade(col, 0.6))
        gfx_ext.ability_icon(s, icon, cx, cy, col, self.t)
        if icon == 'escudo':
            pygame.draw.polygon(s, col, [(cx - 12, cy - 14), (cx + 12, cy - 14), (cx + 12, cy), (cx, cy + 16), (cx - 12, cy)])
            pygame.draw.polygon(s, (40, 60, 120), [(cx - 8, cy - 10), (cx + 8, cy - 10), (cx + 8, cy - 1), (cx, cy + 10), (cx - 8, cy - 1)])
        elif icon == 'arco':
            pygame.draw.arc(s, col, (cx - 14, cy - 16, 20, 32), -1.4, 1.4, 3)
            pygame.draw.line(s, (255, 255, 255), (cx - 10, cy), (cx + 14, cy), 2)
            pygame.draw.polygon(s, (255, 80, 80) if key == 'Q' else col, [(cx + 14, cy - 4), (cx + 20, cy), (cx + 14, cy + 4)])
        elif icon == 'fuego':
            for i, r in enumerate((14, 10, 6)):
                pygame.draw.circle(s, [(200, 60, 20), (255, 140, 40), (255, 230, 140)][i], (cx, cy + 4 - i * 3), r)
        elif icon == 'daga':
            pygame.draw.polygon(s, (220, 220, 230), [(cx - 3, cy + 8), (cx + 10, cy - 14), (cx + 4, cy + 10)])
            pygame.draw.line(s, (160, 60, 220), (cx - 8, cy + 6), (cx + 6, cy + 12), 3)
        elif icon == 'hacha':
            pygame.draw.line(s, (120, 80, 50), (cx - 10, cy + 14), (cx + 8, cy - 12), 3)
            pygame.draw.polygon(s, col, [(cx + 2, cy - 6), (cx + 6, cy - 18), (cx + 18, cy - 8), (cx + 10, cy - 2)])
        elif icon == 'alma':
            for i in range(3):
                a = i / 3 * TAU + self.t
                pygame.draw.circle(s, (110, 230, 220), (cx + math.cos(a) * 9, cy + math.sin(a) * 9), 5)
            pygame.draw.circle(s, (220, 255, 250), (cx, cy), 4)
        elif icon == 'rayo':
            pygame.draw.polygon(s, (250, 230, 110), [(cx + 2, cy - 16), (cx - 8, cy + 2), (cx, cy + 2), (cx - 4, cy + 16), (cx + 10, cy - 4), (cx + 2, cy - 4)])
        elif icon == 'sagrado':
            pygame.draw.circle(s, col, (cx, cy), 13, 2)
            pygame.draw.line(s, (255, 250, 220), (cx, cy - 10), (cx, cy + 10), 3)
            pygame.draw.line(s, (255, 250, 220), (cx - 7, cy - 3), (cx + 7, cy - 3), 3)
        if key == 'R':
            pygame.draw.circle(s, (255, 230, 150), (cx, cy), 20, 1)

    def draw_boss_bar(self, s):
        self._bb = False
        best = None
        bd = 1100 ** 2
        for v in self.ents.values():
            d = v.d
            if d[8] & 4 and d[8] & 2048 and not d[8] & 32768:
                if self.gm.dungeons and self.gm.in_dungeon(v.x, v.y) is not self.gm.in_dungeon(self.px, self.py):
                    continue
                dd = (v.x - self.px) ** 2 + (v.y - self.py) ** 2
                if dd < bd:
                    best, bd = v, dd
        if not best:
            return
        if self.story and self.sg_bars(s, best):
            self._bb = True                       # los que pelean en pareja: una barra cada uno
            return
        d = best.d
        b = BOSSES[d[1]]
        self._bb = True
        bw = 640
        x = W / 2 - bw / 2
        y = H - 128
        name, title = b['n'], b['t']
        if b.get('story'):
            pass
        elif d[8] & 4096:
            title = 'Forma verdadera'
            if d[1] == 'nocturnus':
                name = 'Nocturnus, Sol Negro'
        elif d[8] & 1024:
            title = 'Forma desatada'
        self.F.blit(s, 'med', name, x, y - 30, (240, 225, 190) if not d[8] & 1024 else (255, 170, 140))
        self.F.blit(s, 'small', title, x + bw, y - 22, (190, 170, 150), 'tr')
        f = d[4] / max(1, d[5])
        pygame.draw.rect(s, (10, 6, 8), (x - 2, y - 2, bw + 4, 14))
        pygame.draw.rect(s, (150, 20, 30) if not d[8] & 1024 else (200, 60, 20), (x, y, int(bw * f), 10))
        pygame.draw.rect(s, (230, 60, 60) if not d[8] & 1024 else (255, 150, 60), (x, y, int(bw * f), 3))
        pygame.draw.rect(s, GOLD, (x - 2, y - 2, bw + 4, 14), 1)
        pygame.draw.line(s, (240, 230, 200), (x + bw / 2, y - 2), (x + bw / 2, y + 12), 1)
        self.draw_boss_posture(s, d, x, y, bw)

    def draw_phase(self, s):
        sm = self.storm
        ph, tl, day = sm[9], sm[10], sm[11]
        mm, ss = int(tl) // 60, int(tl) % 60
        if ph == 'historia':
            return
        if ph == 'hub':
            panel(s, (W / 2 - 220, 8, 440, 74), 170)
            self.F.blit(s, 'med', 'BASTIÓN DEL CREPÚSCULO', W / 2, 12, (240, 220, 170), 'tc')
            host = self.cfg.get('host') == self.myid
            fk = self.cfg.get('final', 'nocturnus')
            fname = BOSSES[fk]['n'] if fk in BOSSES else 'al azar'
            sub = ('Mesa Redonda: partir' if host else 'Esperando al anfitrión') + f'  ·  Presa: {fname}  ·  [B] Arsenal'
            self.F.blit(s, 'small', sub, W / 2, 40, (220, 210, 200), 'tc')
            if self.cfg.get('lan'):
                self.F.blit(s, 'tiny', f"Invita a tus amigos: 'Unirse a partida LAN' · IP {self.cfg.get('ip', '')}", W / 2, 60, (160, 210, 255), 'tc')
            return
        if ph == 'caida':
            title, sub, col = f'DÍA {day}', 'Elige dónde caer', (240, 225, 190)
        elif ph == 'explora':
            title, sub, col = f'DÍA {day}', f'La lluvia nocturna avanzará en {mm}:{ss:02d}', (240, 225, 190)
        elif ph == 'cierre':
            title, sub, col = f'DÍA {day}', f'¡La lluvia se cierra!  {mm}:{ss:02d}', (255, 140, 140)
        elif ph == 'noche':
            title, sub, col = f'NOCHE {day}', 'Derrota a la pesadilla nocturna', (190, 170, 255)
        elif ph == 'alba':
            if self.me.get('arena'):
                title, sub, col = 'EL ECLIPSE', 'Esperando a tus compañeros...', (220, 150, 255)
            else:
                title, sub, col = 'DÍA 3', f'Entra en el Portal del Eclipse  {mm}:{ss:02d}', (255, 200, 160)
        else:
            fk_ = (self.fk or ['nocturnus'])[0]
            title, sub, col = 'EL ECLIPSE', f"Derrota a {BOSSES.get(fk_, BOSSES['nocturnus'])['n']}", (220, 150, 255)
        panel(s, (W / 2 - 180, 8, 360, 54), 170)
        self.F.blit(s, 'med', title, W / 2, 12, col, 'tc')
        self.F.blit(s, 'small', sub, W / 2, 40, (220, 210, 200), 'tc')
        # día 1..3 indicadores
        for i in range(3):
            done = i < day - 1 or (ph == 'final')
            cur = i == day - 1
            xx = W / 2 - 160 + i * 16
            pygame.draw.circle(s, (255, 210, 120) if done else ((200, 200, 220) if cur else (70, 66, 70)), (xx, 35), 4)
        if self.mode == 'pvp':
            self.F.blit(s, 'tiny', f"PvP · Puntos {self.me.get('sc', 0)} · Bajas {self.me.get('k', 0)}", W / 2, 66, (255, 150, 140), 'tc')

    def draw_minimap(self, s):
        size = 210
        x0, y0 = W - size - 14, 12
        sc = 1 if self.story else 3
        pxm, pym = self.px / TILE * sc, self.py / TILE * sc
        area = pygame.Rect(pxm - size / 2, pym - size / 2, size, size)
        mm = pygame.Surface((size, size))
        mm.fill((10, 20, 40))
        f = sc / TILE
        ox, oy = area.x, area.y
        dgm = self.cur_dungeon()
        if dgm:
            self.draw_dungeon_minimap(mm, dgm, size, f, ox, oy)
            pygame.draw.circle(mm, (255, 255, 255), (pxm - ox, pym - oy), 3)
        elif self.story:
            self.story_minimap(mm, ox, oy, sc)
            for (x, y) in self.gm.graces:
                X, Y = x * f - ox, y * f - oy
                if -5 < X < size + 5 and -5 < Y < size + 5:
                    pygame.draw.polygon(mm, (255, 210, 90), [(X, Y - 4), (X + 3, Y), (X, Y + 4), (X - 3, Y)])
            for st in self.gm.sites_near(self.px, self.py, 2):
                if st['id'] in self.st_sites:
                    X, Y = st['x'] * sc - ox, st['y'] * sc - oy
                    if -6 < X < size + 6 and -6 < Y < size + 6:
                        self.story_site_icon(mm, st, X, Y, 1.0)
            for v in self.others.values():
                if v.d[0] != self.myid:
                    pygame.draw.circle(mm, (100, 200, 255), (v.x * f - ox, v.y * f - oy), 3)
            X, Y = self.px * f - ox, self.py * f - oy
            a = self.facing
            pygame.draw.polygon(mm, (255, 255, 255), [(X + math.cos(a) * 6, Y + math.sin(a) * 6), (X + math.cos(a + 2.5) * 4, Y + math.sin(a + 2.5) * 4),
                                                      (X + math.cos(a - 2.5) * 4, Y + math.sin(a - 2.5) * 4)])
            self.draw_map_mark(mm, f, ox, oy, 1.0)
        else:
            mm.blit(self.mm3, (0, 0), area)
            sm = self.storm
            pygame.draw.circle(mm, (230, 80, 200), (sm[0] * f - ox, sm[1] * f - oy), sm[2] * f, 2)
            if sm[8] < sm[2] - 10:
                pygame.draw.circle(mm, (255, 255, 255), (sm[6] * f - ox, sm[7] * f - oy), sm[8] * f, 1)
            self.draw_map_icons(mm, f, ox, oy, 1.0)
        panel(s, (x0 - 4, y0 - 4, size + 8, size + 8), 220)
        s.blit(mm, (x0, y0))
        pygame.draw.rect(s, GOLD, (x0, y0, size, size), 1)
        b = self.gm.biome_at(self.px, self.py)
        dg = self.gm.in_dungeon(self.px, self.py) if self.gm.dungeons else None
        zname = dg['name'] if dg else ('Bastión del Crepúsculo' if self.hub else (self.gm.region_name(self.px, self.py) if self.story else BIOMES[b]['name']))
        self.F.blit(s, 'small', zname, x0 + size / 2, y0 + size + 8, (220, 210, 190) if not dg else (210, 170, 255), 'tc')
        self.F.blit(s, 'tiny', '[J] Diario  [Tab] Inventario  [H] Ayuda' if self.story else '[M] Mapa  [Tab] Inventario  [H] Ayuda',
                    x0 + size / 2, y0 + size + 28, (150, 140, 130), 'tc')

    def draw_map_icons(self, mm, f, ox, oy, k):
        t = self.t
        for p in self.gm.pois:
            x, y = p['x'] * f - ox, p['y'] * f - oy
            if p['k'] == 'camp':
                pygame.draw.polygon(mm, (230, 140, 60), [(x, y - 3 * k), (x + 3 * k, y + 2 * k), (x - 3 * k, y + 2 * k)])
            elif p['k'] == 'ruin':
                pygame.draw.rect(mm, (170, 170, 180), (x - 2 * k, y - 2 * k, 4 * k, 4 * k))
        for i, (x, y) in enumerate(self.gm.churches):
            col = (255, 255, 255) if i not in self.me.get('ch', []) else (110, 110, 110)
            pygame.draw.line(mm, col, (x * f - ox, y * f - oy - 4 * k), (x * f - ox, y * f - oy + 4 * k), 2)
            pygame.draw.line(mm, col, (x * f - ox - 3 * k, y * f - oy - 1 * k), (x * f - ox + 3 * k, y * f - oy - 1 * k), 2)
        if self.portal:
            X, Y = self.portal[0] * f - ox, self.portal[1] * f - oy
            pygame.draw.circle(mm, (255, 255, 255), (X, Y), 7 * k, 2)
            pygame.draw.circle(mm, (190, 110, 255), (X, Y), 5 * k)
        for p in self.gm.pois:
            if p['k'] == 'dungeon':
                X, Y = p['x'] * f - ox, p['y'] * f - oy
                pygame.draw.polygon(mm, (30, 10, 40), [(X - 5 * k, Y - 4 * k), (X + 5 * k, Y - 4 * k), (X, Y + 5 * k)])
                pygame.draw.polygon(mm, (190, 120, 255), [(X - 4 * k, Y - 3 * k), (X + 4 * k, Y - 3 * k), (X, Y + 4 * k)])
        for mid, x, y in self.merchants:
            X, Y = x * f - ox, y * f - oy
            pygame.draw.circle(mm, (60, 40, 10), (X, Y), 4.5 * k)
            pygame.draw.circle(mm, (255, 200, 70), (X, Y), 3.5 * k)
            pygame.draw.circle(mm, (180, 130, 30), (X, Y), 1.5 * k)
        for (x, y) in self.gm.graces:
            X, Y = x * f - ox, y * f - oy
            pygame.draw.polygon(mm, (255, 210, 90), [(X, Y - 4 * k), (X + 3 * k, Y), (X, Y + 4 * k), (X - 3 * k, Y)])
        mychar = self.me.get('char', '')
        if mychar == 'cazadora' or 'observatorio' in self.save.get('obras', []):
            for cid, (x, y, tier) in self.gm.chests.items():
                if cid not in self.opened:
                    pygame.draw.rect(mm, (200, 150, 80), (x * f - ox - 2, y * f - oy - 2, 4, 4))
        for fb in self.fb:
            x, y, kind, night = fb
            X, Y = x * f - ox, y * f - oy
            col = (255, 60, 60) if not night else (190, 80, 255)
            pygame.draw.circle(mm, (20, 0, 0), (X, Y), 6 * k)
            pygame.draw.circle(mm, col, (X, Y), 5 * k)
            pygame.draw.circle(mm, (255, 255, 255), (X - 1.5 * k, Y - 1 * k), 1.2 * k)
            pygame.draw.circle(mm, (255, 255, 255), (X + 1.5 * k, Y - 1 * k), 1.2 * k)
        for v in self.others.values():
            d = v.d
            if d[0] == self.myid:
                continue
            if self.mode == 'pvp' and d[7] & 4:
                continue
            pygame.draw.circle(mm, (100, 200, 255) if self.mode == 'coop' else (255, 90, 80), (v.x * f - ox, v.y * f - oy), 3 * k)
        X, Y = self.px * f - ox, self.py * f - oy
        a = self.facing
        pygame.draw.polygon(mm, (255, 255, 255), [(X + math.cos(a) * 6 * k, Y + math.sin(a) * 6 * k), (X + math.cos(a + 2.5) * 4 * k, Y + math.sin(a + 2.5) * 4 * k),
                                                  (X + math.cos(a - 2.5) * 4 * k, Y + math.sin(a - 2.5) * 4 * k)])
        self.draw_d_map(mm, f, ox, oy, k)
        self.draw_map_mark(mm, f, ox, oy, k)

    def draw_drop(self, s, me):
        F = self.F
        s.fill((8, 8, 16))
        size = 640
        x0, y0 = W / 2 - size / 2 - 150, H / 2 - size / 2 + 20
        f = size / (self.gm.w * TILE)
        mm = self.big_map.copy()
        sm = self.storm
        ov = pygame.Surface((size, size), pygame.SRCALPHA)
        ov.fill((80, 10, 80, 120))
        pygame.draw.circle(ov, (0, 0, 0, 0), (sm[0] * f, sm[1] * f), sm[2] * f)
        mm.blit(ov, (0, 0))
        pygame.draw.circle(mm, (230, 80, 200), (sm[0] * f, sm[1] * f), min(2000, sm[2] * f), 2)
        self.draw_map_icons(mm, f, 0, 0, 1.3)
        panel(s, (x0 - 10, y0 - 50, size + 20, size + 60), 230)
        s.blit(mm, (x0, y0))
        F.blit(s, 'big', 'Elige dónde caer', x0 + size / 2, y0 - 46, (255, 225, 160), 'tc')
        mx, my = pygame.mouse.get_pos()
        self.drop_hover = None
        info = None
        if x0 <= mx < x0 + size and y0 <= my < y0 + size:
            wx, wy = (mx - x0) / f, (my - y0) / f
            tx, ty = int(wx // TILE), int(wy // TILE)
            t = self.gm.tile(tx, ty)
            b = self.gm.biome_at(wx, wy)
            ok = t not in (T_DEEP, T_SHALLOW, T_LAVA) and b != B_OCEAN and not self.gm.is_solid(tx, ty) \
                and (wx - sm[0]) ** 2 + (wy - sm[1]) ** 2 < (sm[2] * 0.9) ** 2
            fx, fy = self.gm.final_arena
            if math.hypot(wx - fx, wy - fy) < 37 * TILE or self.gm.in_dungeon(wx, wy):
                ok = False
            col = (120, 255, 140) if ok else (255, 90, 80)
            pygame.draw.circle(s, col, (mx, my), 10, 2)
            pygame.draw.line(s, col, (mx - 16, my), (mx - 6, my), 2)
            pygame.draw.line(s, col, (mx + 6, my), (mx + 16, my), 2)
            pygame.draw.line(s, col, (mx, my - 16), (mx, my - 6), 2)
            pygame.draw.line(s, col, (mx, my + 6), (mx, my + 16), 2)
            if ok:
                self.drop_hover = (wx, wy)
                dc = math.hypot(tx - self.gm.w / 2, ty - self.gm.ih / 2) / (self.gm.w / 2)
                tier = max(1, min(3, BIOMES[b]['tier'] + (1 if dc > 0.62 else 0) - (1 if dc < 0.2 else 0)))
                info = (BIOMES[b]['name'], tier)
        # panel lateral
        px_ = x0 + size + 30
        panel(s, (px_, y0 - 50, 270, size + 60), 220)
        F.blit(s, 'med', f'Día {sm[11]}', px_ + 135, y0 - 40, (240, 225, 190), 'tc')
        F.blit(s, 'uib', f"{me.get('dropt', 0):.0f} s", px_ + 135, y0 - 8, (255, 200, 150), 'tc')
        y = y0 + 30
        if info:
            F.blit(s, 'ui', info[0], px_ + 16, y, (255, 235, 200))
            y += 26
            stars = '★' * info[1] + '☆' * (3 - info[1])
            F.blit(s, 'ui', f"Peligro: {stars}", px_ + 16, y, [(140, 230, 140), (240, 200, 90), (255, 100, 90)][info[1] - 1])
            y += 26
            F.blit(s, 'small', 'Clic izquierdo: caer aquí', px_ + 16, y, (200, 200, 210))
        else:
            for ln in wrap('Pasa el ratón por el mapa y haz clic donde quieras aterrizar. Las zonas lejanas del centro son más peligrosas pero tienen mejor botín.',
                           F.f['small'], 240):
                F.blit(s, 'small', ln, px_ + 16, y, (200, 195, 185))
                y += 18
        y = y0 + 200
        if sm[11] > 1:
            for ln in wrap('Clic derecho o Espacio: quedarte donde estás.', F.f['small'], 240):
                F.blit(s, 'small', ln, px_ + 16, y, (170, 210, 255))
                y += 18
        y += 16
        F.blit(s, 'uib', 'Compañeros', px_ + 16, y, (255, 215, 140))
        y += 24
        for v in self.others.values():
            if v.d[0] == self.myid:
                continue
            st = 'eligiendo...' if v.d[7] & 512 else 'en tierra'
            F.blit(s, 'small', f"{v.d[10]} ({CHARACTERS[v.d[6]]['name']}): {st}", px_ + 16, y, (220, 215, 205))
            if not v.d[7] & 512:
                pygame.draw.circle(s, (100, 200, 255), (x0 + v.x * f, y0 + v.y * f), 5)
            y += 20
        mx, my = pygame.mouse.get_pos()
        pygame.draw.circle(s, (255, 255, 255), (mx, my), 2)

    def draw_prompt(self, s, me):
        if me.get('dead') or me.get('dn'):
            return
        x, y = self.px, self.py
        prompt = None
        item = None
        best = 75 ** 2
        for l in self.loot:
            if l[3] != 'i':
                continue
            d = (l[1] - x) ** 2 + (l[2] - y) ** 2
            if d < best:
                best = d
                item = l[4]
        if self.hub:
            for poi in self.gm.pois:
                d2 = (poi['x'] - x) ** 2 + (poi['y'] - y) ** 2
                if poi['k'] == 'pedestal' and d2 < 70 ** 2:
                    c = CHARACTERS[poi['char']]
                    prompt = f"[E] Encarnar a {c['name']}, {c['title']}" if poi['char'] in self.save['chars'] else \
                        f"{c['name']} está bloqueado"
                    self.draw_char_card(s, poi['char'])
                    item = None
                elif poi['k'] == 'table' and d2 < 115 ** 2:
                    prompt = '[E] La Mesa Redonda: preparar la expedición'
                    item = None
                elif self.hub_prompt(poi, d2):
                    prompt = self.hub_prompt(poi, d2)
                elif poi['k'] == 'obras' and d2 < 95 ** 2:
                    prompt = '[E] Maestra de obras: ampliar el Bastión'
                    item = None
                elif self.ext_prompt(poi, d2):
                    prompt = self.ext_prompt(poi, d2)
                    item = None
                elif poi['k'] == 'arsenal' and d2 < 90 ** 2:
                    prompt = '[E] Arsenal: armas, talismanes y personajes'
                    item = None
        if item and self.story:
            prompt = '[E] Coger objeto'
        elif item:
            prompt = f"[E] Recoger: {item['n']}" + ('  (copia de prueba)' if self.hub else '')
            self.draw_tooltip(s, item, me)
        else:
            for cid, (cx, cy, tier) in self.gm.chests_near(x, y):
                if cid not in self.opened and (cx - x) ** 2 + (cy - y) ** 2 < 70 ** 2:
                    prompt = '[E] Abrir cofre'
                    break
            if not prompt and self.portal and (self.portal[0] - x) ** 2 + (self.portal[1] - y) ** 2 < 260 ** 2:
                prompt = 'Camina hacia el portal para entrar en la Arena del Eclipse'
            if not prompt:
                for poi in self.gm.pois:
                    d2 = (poi['x'] - x) ** 2 + (poi['y'] - y) ** 2
                    if poi['k'] == 'dungeon' and d2 < 80 ** 2:
                        prompt = f"[E] Entrar: {poi['name']}"
                    elif poi['k'] == 'dexit' and d2 < 70 ** 2:
                        prompt = '[E] Salir de la mazmorra'
            if not prompt:
                for mid, mx, my in self.merchants:
                    if (mx - x) ** 2 + (my - y) ** 2 < 80 ** 2:
                        prompt = '[E] Comerciar con el mercader'
                        break
            if not prompt and self.story:
                prompt = self.ec_prompt(x, y) or self.pr_prompt(x, y) or self.jf_prompt(x, y) or self.mg_prompt(x, y) or self.ar_prompt(x, y) or \
                    self.a2_tilo_prompt(x, y) or \
                    self.ca_prompt(x, y) or self.mol_prompt(x, y) or self.cg_prompt(x, y) or self.pe_prompt(x, y) or self.ct_prompt(x, y) or self.hu_prompt(x, y) or \
                    self.at_prompt(x, y) or \
                    self.vc_prompt(x, y) or self.a2_prompt(x, y) or self.si_prompt(x, y)
            if not prompt:
                prompt = self.d_smith_prompt(x, y)
            if not prompt:
                prompt = self.d_npc_prompt(x, y)
            if not prompt:
                for g in self.gm.graces:
                    if (g[0] - x) ** 2 + (g[1] - y) ** 2 < 95 ** 2:
                        prompt = '[E] Descansar en el Lugar de Gracia'
                        break
            if not prompt:
                for i, (cx, cy) in enumerate(self.gm.churches):
                    if (cx - x) ** 2 + (cy - y) ** 2 < 110 ** 2:
                        prompt = '[E] Rezar en la iglesia (+1 frasco)' if i not in me.get('ch', []) else 'Iglesia (ya bendecida)'
                        break
            if not prompt and self.mode == 'coop':
                for v in self.others.values():
                    if v.d[0] != self.myid and v.d[7] & 1 and (v.x - x) ** 2 + (v.y - y) ** 2 < 75 ** 2:
                        prompt = f'[Mantén E] Reanimar a {v.d[10]}'
                        break
        if prompt:
            if PAD.used:
                prompt = prompt.replace('[E]', '[A]').replace('[Mantén E]', '[Mantén A]')
            w_, h_ = self.F.f['ui'].size(prompt)
            py_ = H - 176 - (52 if getattr(self, '_bb', False) else 0)
            panel(s, (W / 2 - w_ / 2 - 14, py_, w_ + 28, 30), 200)
            self.F.blit(s, 'ui', prompt, W / 2, py_ + 5, (250, 240, 220), 'tc')

    def draw_char_card(self, s, ch):
        c = CHARACTERS[ch]
        F = self.F
        w_ = 340
        lines = []
        for lab, (nm, desc, *rest) in (('Pasiva', c['passive']), ('Q', c['skill']), ('R', c['ult'])):
            lines.append((f"{lab} · {nm}", (255, 215, 140), 'uib'))
            for ln in wrap(desc, F.f['small'], w_ - 30):
                lines.append((ln, (215, 210, 200), 'small'))
        h_ = 70 + len(lines) * 19
        x0, y0 = W - w_ - 16, 290
        panel(s, (x0, y0, w_, h_), 225)
        F.blit(s, 'med', c['name'], x0 + 14, y0 + 8, (255, 225, 170))
        F.blit(s, 'small', f"{c['title']} · Vida {c['hp']}", x0 + 14, y0 + 40, (190, 180, 160))
        for i, (txt, col, key) in enumerate(lines):
            F.blit(s, key, txt, x0 + 14, y0 + 64 + i * 19, col)

    def draw_tooltip(self, s, it, me):
        F = self.F
        lines = item_lines(it)
        w_ = 300
        h_ = 50 + len(lines) * 20 + 30
        w_ = 340
        x0, y0 = W - w_ - 16, min(400, H - h_ - 190)
        panel(s, (x0, y0, w_, h_), 225, RARITY_COLORS[it['r']])
        F.blit(s, 'uib', it['n'], x0 + 12, y0 + 8, RARITY_COLORS[it['r']])
        F.blit(s, 'tiny', RARITY_NAMES[it['r']], x0 + 12, y0 + 30, shade(RARITY_COLORS[it['r']], 0.8))
        for i, ln in enumerate(lines):
            F.blit(s, 'small', ln, x0 + 12, y0 + 50 + i * 20, (225, 220, 210))
        yy = y0 + 50 + len(lines) * 20 + 6
        if it['t'] == 'w':
            cur = me['ws'][me['sl']] if me['sl'] < len(me['ws']) else None
            if cur:
                diff = it['d'] - cur['d']
                col = (120, 255, 140) if diff >= 0 else (255, 110, 100)
                if None in me['ws']:
                    F.blit(s, 'small', 'Hueco libre: se añadirá', x0 + 12, yy, col)
                else:
                    txt = f"{'▲' if diff > 0 else ('▼' if diff < 0 else '=')} {'+' if diff >= 0 else ''}{diff:.0f} daño"
                    dr = it['r'] - cur['r']
                    if dr:
                        txt += f"   ·   rareza {'▲' if dr > 0 else '▼'}"
                    F.blit(s, 'small', txt, x0 + 12, yy, col)
                    F.blit(s, 'tiny', 'NUEVA', x0 + w_ - 12, y0 + 10, (150, 230, 160), 'tr')
                    # ficha del arma equipada al lado, para comparar
                    cl = item_lines(cur)
                    ch_ = 44 + len(cl) * 17 + 8
                    cx0 = x0
                    cy0 = y0 + h_ + 8 if y0 + h_ + 8 + ch_ <= H - 4 else y0 - ch_ - 8
                    panel(s, (cx0, cy0, w_, ch_), 215, shade(RARITY_COLORS[cur['r']], 0.7))
                    F.blit(s, 'tiny', 'EQUIPADA', cx0 + w_ - 12, cy0 + 10, ui.DIM, 'tr')
                    F.blit(s, 'uib', cur['n'], cx0 + 12, cy0 + 6, shade(RARITY_COLORS[cur['r']], 0.85))
                    F.blit(s, 'tiny', RARITY_NAMES[cur['r']], cx0 + 12, cy0 + 26, shade(RARITY_COLORS[cur['r']], 0.7))
                    for i, ln in enumerate(cl):
                        F.blit(s, 'tiny', ln, cx0 + 12, cy0 + 44 + i * 17, (185, 180, 172))
        else:
            F.blit(s, 'small', 'Sustituye al talismán de menor rareza' if None not in me['ta'] else 'Hueco libre: se añadirá', x0 + 12, yy, (200, 200, 220))

    def draw_grace(self, s, me):
        F = self.F
        w_, h_ = 520, 330
        x0, y0 = W / 2 - w_ / 2, H / 2 - h_ / 2
        panel(s, (x0, y0, w_, h_), 235)
        add_glow(s, W / 2, y0 + 40, 60, (120, 90, 30))
        F.blit(s, 'big', 'Lugar de Gracia', W / 2, y0 + 16, (255, 220, 140), 'tc')
        F.blit(s, 'small', 'Has descansado: vida y frascos restaurados', W / 2, y0 + 60, (210, 200, 180), 'tc')
        cost = me['cost']
        lv = me['lvl']
        st = me.get('stats', {})
        F.blit(s, 'med', f"Nivel {lv}" + ("  →  " + str(lv + 1) if lv < MAX_LEVEL else ''), W / 2, y0 + 92, (240, 230, 210), 'tc')
        F.blit(s, 'ui', f"Runas: {me['ru']}    Coste: {cost if lv < MAX_LEVEL else '-'}", W / 2, y0 + 128,
               (140, 255, 160) if me['ru'] >= cost else (255, 150, 130), 'tc')
        F.blit(s, 'small', f"Vida {int(me['mhp'])}  ·  Aguante {int(me['mst'])}  ·  Daño x{st.get('dmg', 1):.2f}", W / 2, y0 + 160, (200, 200, 210), 'tc')
        F.blit(s, 'small', 'Cada nivel: +9% vida, +3% aguante, +8% daño', W / 2, y0 + 182, (170, 165, 160), 'tc')
        bw_, bh_ = 240, 44
        bx, by = W / 2 - bw_ / 2, y0 + 220
        can = me['ru'] >= cost and lv < MAX_LEVEL
        hov = pygame.Rect(bx, by, bw_, bh_).collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(s, (60, 50, 30) if can else (40, 36, 36), (bx, by, bw_, bh_))
        pygame.draw.rect(s, (255, 220, 140) if (can and hov) else GOLD, (bx, by, bw_, bh_), 2)
        F.blit(s, 'ui', 'Subir de nivel  [Enter]', W / 2, by + 12, (255, 240, 200) if can else (120, 110, 100), 'tc')
        self.grace_btn = (bx, by, bw_, bh_)
        F.blit(s, 'tiny', '[Esc] Salir', W / 2, y0 + h_ - 22, (160, 150, 140), 'tc')

    def draw_inventory(self, s, me, c):
        F = self.F
        w_, h_ = 900, 560
        x0, y0 = W / 2 - w_ / 2, H / 2 - h_ / 2
        panel(s, (x0, y0, w_, h_), 238)
        s.blit(pygame.transform.smoothscale(self.portraits[me.get('char', 'vanguardia')], (96, 96)), (x0 + 16, y0 + 16))
        F.blit(s, 'big', c['name'], x0 + 124, y0 + 18, (240, 225, 190))
        F.blit(s, 'sub', c['title'], x0 + 124, y0 + 60, (190, 180, 160))
        y = y0 + 124
        for lab, (nm, desc, *rest) in (('Pasiva', c['passive']), ('Habilidad [Q]', c['skill']), ('Definitiva [R]', c['ult'])):
            F.blit(s, 'uib', f"{lab}: {nm}" + (f"  ({rest[0]:.0f}s)" if rest else ''), x0 + 20, y, (255, 215, 140))
            y += 22
            for ln in wrap(desc, F.f['small'], 400):
                F.blit(s, 'small', ln, x0 + 28, y, (215, 210, 200))
                y += 18
            y += 8
        st = me.get('stats', {})
        y += 6
        F.blit(s, 'uib', 'Atributos', x0 + 20, y, (255, 215, 140))
        y += 24
        rows = [('Nivel', me['lvl']), ('Vida', f"{int(me['hp'])}/{int(me['mhp'])}"), ('Aguante', int(me['mst'])), ('Daño', f"x{st.get('dmg', 1):.2f}"),
                ('Vel. ataque', f"x{st.get('aspd', 1):.2f}"), ('Crítico', f"{st.get('crit', 0) * 100:.0f}%"), ('Robo de vida', f"{st.get('ls', 0) * 100:.0f}%"),
                ('Reducción daño', f"{st.get('dr', 0) * 100:.0f}%"), ('Velocidad', int(st.get('spd', 0))), ('Frascos', f"{me['fl']}/{me['mfl']}")]
        for i, (k_, v_) in enumerate(rows):
            xx = x0 + 28 + (i % 2) * 200
            F.blit(s, 'small', f"{k_}: {v_}", xx, y + (i // 2) * 20, (215, 210, 200))
        # equipo
        ex = x0 + 470
        F.blit(s, 'uib', 'Armas  (1-3 cambiar · X soltar)', ex, y0 + 124, (255, 215, 140))
        yy = y0 + 150
        for i, w__ in enumerate(me['ws']):
            pygame.draw.rect(s, (24, 22, 30), (ex, yy, 50, 50))
            if w__:
                s.blit(gfx.weapon_icon(w__['c'], 46, w__['r'], w__['e']), (ex + 2, yy + 2))
                pygame.draw.rect(s, RARITY_COLORS[w__['r']], (ex, yy, 50, 50), 2 if i != me['sl'] else 3)
                F.blit(s, 'small', w__['n'], ex + 60, yy, RARITY_COLORS[w__['r']])
                for j, ln in enumerate(item_lines(w__)[:3]):
                    F.blit(s, 'tiny', ln, ex + 60, yy + 18 + j * 14, (200, 195, 185))
            else:
                pygame.draw.rect(s, (60, 56, 60), (ex, yy, 50, 50), 1)
                F.blit(s, 'tiny', 'Vacío', ex + 60, yy + 16, (120, 110, 100))
            yy += 70
        F.blit(s, 'uib', 'Talismanes', ex, yy + 4, (255, 215, 140))
        yy += 30
        for tl in me['ta']:
            pygame.draw.rect(s, (24, 22, 30), (ex, yy, 44, 44))
            if tl:
                s.blit(gfx.talisman_icon(tl['k'], 40, tl['r']), (ex + 2, yy + 2))
                pygame.draw.rect(s, RARITY_COLORS[tl['r']], (ex, yy, 44, 44), 2)
                F.blit(s, 'small', tl['n'], ex + 56, yy + 4, RARITY_COLORS[tl['r']])
                F.blit(s, 'tiny', f"+{tl['v']}{STAT_NAMES[tl['s']]}", ex + 56, yy + 24, (200, 195, 185))
            else:
                pygame.draw.rect(s, (60, 56, 60), (ex, yy, 44, 44), 1)
            yy += 54
        fam = tal_pair(me['ta'])
        if fam:
            F.blit(s, 'tiny', f'Pareja {TAL_FAMILIES[fam][0]}: {TAL_FAMILIES[fam][2]}', ex, yy - 4, TAL_FAMILIES[fam][1])
            yy += 14
        if self.mode == 'pvp':
            yy += 6
            F.blit(s, 'uib', 'Clasificación', ex, yy, (255, 150, 140))
            yy += 22
            for v in sorted(self.others.values(), key=lambda q: -q.d[13]):
                F.blit(s, 'small', f"{v.d[10]}: {v.d[13]} pts · {v.d[14]} bajas", ex + 8, yy, (230, 220, 210))
                yy += 18

    def draw_remote_pause(self, s):
        ui.vignette_dim(s, 170)
        ui.glow_text(s, self.F, 'title', 'Pausa', W / 2, H / 2 - 50, (245, 225, 175), (110, 60, 170), 'c', self.t, shine=False)
        self.F.blit(s, 'ui', 'El anfitrión ha pausado la partida', W / 2, H / 2 + 10, (230, 220, 210), 'c')


def mundo_grace_name(i):
    import mundo
    try:
        return mundo.plan().grace_names[i]
    except (IndexError, TypeError):
        return ''
