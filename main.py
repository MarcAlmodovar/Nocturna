# -*- coding: utf-8 -*-
"""NOCTURNA — roguelite de acción 2D cooperativo / PvP en LAN.

Uso:
    python main.py              -> menú del juego
    python main.py --servidor   -> servidor dedicado sin ventana
"""
import json
import math
import os
import random
import sys
import time

import pygame

from data import *
from net import Conn, Discovery, local_ip
from client import GameClient, Fonts, panel, wrap, W, H, GOLD
from sfx import Sfx
import gfx
import ui
import ajustes
from mando import PAD
from client_menus import draw_controls_panel, TIPS

CFG = os.path.join(os.path.expanduser('~'), '.nocturna.json')


def load_cfg():
    try:
        with open(CFG) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


ERRLOG = os.path.join(os.path.expanduser('~'), '.local', 'share', 'nocturna', 'errores.log')
_last_err = ['']


def log_error():
    import traceback
    tb = traceback.format_exc()
    if tb == _last_err[0]:
        return
    _last_err[0] = tb
    sys.stderr.write(tb)
    try:
        os.makedirs(os.path.dirname(ERRLOG), exist_ok=True)
        with open(ERRLOG, 'a') as f:
            f.write(time.strftime('--- %Y-%m-%d %H:%M:%S\n') + tb + '\n')
    except OSError:
        pass


def save_cfg(c):
    try:
        with open(CFG, 'w') as f:
            json.dump(c, f)
    except OSError:
        pass


# =================================================================== fondo animado
class Backdrop:
    def __init__(self):
        r = random.Random(3)
        self.stars = [(r.uniform(0, W), r.uniform(0, H * 0.7), r.uniform(0.5, 2), r.uniform(0, 6)) for _ in range(220)]
        self.sky = pygame.Surface((W, H))
        for y in range(H):
            t = y / H
            c = gfx.mix((8, 6, 20), (60, 24, 54), t ** 1.4)
            pygame.draw.line(self.sky, c, (0, y), (W, y))
        self.mountains = []
        for layer, (col, base, amp) in enumerate([((26, 18, 36), 470, 120), ((18, 12, 26), 540, 90), ((10, 8, 16), 610, 60)]):
            pts = [(0, H)]
            x = 0
            while x <= W + 40:
                y = base - abs(math.sin(x * 0.006 + layer * 2)) * amp - r.uniform(0, amp * 0.4)
                pts.append((x, y))
                x += r.randint(20, 60)
            pts.append((W, H))
            self.mountains.append((col, pts))
        self.embers = []
        self.t = 0
        # castillo sobre la cresta media
        cx, base = W * 0.3, 452
        self.castle = []
        for (dx, w, h) in ((-70, 26, 90), (-40, 40, 60), (-6, 30, 120), (24, 44, 70), (64, 22, 96), (90, 34, 50)):
            self.castle.append((cx + dx, base - h, w, h))
        self.windows = [(cx + r.uniform(-66, 110), base - r.uniform(20, 100), r.uniform(0, 6)) for _ in range(14)]
        self.windows = [w_ for w_ in self.windows if any(x <= w_[0] <= x + w - 4 and y + 6 <= w_[1] <= y + h - 6 for x, y, w, h in self.castle)]
        self.fog = [[r.uniform(-300, W), r.uniform(430, 640), r.uniform(8, 22), r.uniform(260, 520)] for _ in range(7)]
        self.bats = []
        self.fog_img = pygame.Surface((520, 120), pygame.SRCALPHA)
        for i in range(10, 0, -1):
            pygame.draw.ellipse(self.fog_img, (150, 130, 180, 7), (260 - i * 26, 60 - i * 6, i * 52, i * 12))

    def draw(self, s, dt):
        self.t += dt
        s.blit(self.sky, (0, 0))
        for x, y, sz, ph in self.stars:
            a = 0.5 + 0.5 * math.sin(self.t * 1.5 + ph)
            c = int(120 + 135 * a)
            pygame.draw.circle(s, (c, c, min(255, c + 20)), (x, y), sz)
        mx, my = W * 0.83, 150
        gfx.add_glow(s, mx, my, 240, (90, 40, 130))
        pygame.draw.circle(s, (230, 220, 255), (mx, my), 74)
        pygame.draw.circle(s, (6, 4, 12), (mx - 10 + math.sin(self.t * 0.2) * 4, my + 4), 70)
        for i in range(24):
            a = i / 24 * math.tau + self.t * 0.1
            pygame.draw.line(s, (200, 120, 255), (mx + math.cos(a) * 78, my + math.sin(a) * 78),
                             (mx + math.cos(a) * (90 + 8 * math.sin(self.t * 2 + i)), my + math.sin(a) * (90 + 8 * math.sin(self.t * 2 + i))), 2)
        mx_ = (pygame.mouse.get_pos()[0] - W / 2) / W if pygame.mouse.get_focused() else 0
        for li, (col, pts) in enumerate(self.mountains):
            off = -mx_ * (6 + li * 10)
            pygame.draw.polygon(s, col, [(x + off, y) for x, y in pts])
            if li == 0:
                for (x, y, w, h) in self.castle:
                    x += off
                    pygame.draw.rect(s, (14, 10, 22), (x, y, w, h + 60))
                    for k in range(0, int(w), 8):
                        pygame.draw.rect(s, (14, 10, 22), (x + k, y - 6, 5, 6))
                    pygame.draw.polygon(s, (14, 10, 22), [(x - 3, y), (x + w / 2, y - 26 - w * 0.4), (x + w + 3, y)])
                for (x, y, ph) in self.windows:
                    a = 0.6 + 0.4 * math.sin(self.t * 3 + ph * 7) * math.sin(self.t * 1.3 + ph)
                    c = (int(255 * a), int(170 * a), int(70 * a))
                    pygame.draw.rect(s, c, (x + off, y, 3, 5))
                    gfx.add_glow(s, x + off + 1, y + 2, 8, (int(90 * a), int(50 * a), 10))
        for f in self.fog:
            f[0] += f[2] * dt
            if f[0] > W + 50:
                f[0] = -f[3] - 50
            img = pygame.transform.scale(self.fog_img, (int(f[3]), int(f[3] * 0.25)))
            s.blit(img, (f[0], f[1]))
        if random.random() < dt * 0.25 and len(self.bats) < 3:
            y0 = random.uniform(200, 380)
            self.bats.append([[-40 - random.uniform(0, 80), y0 + random.uniform(-30, 30), random.uniform(0, 6)] for _ in range(random.randint(3, 7))])
        for fl in self.bats:
            for b in fl:
                b[0] += 150 * dt
                b[1] += math.sin(self.t * 2 + b[2]) * 20 * dt
                w_ = 7 * (0.4 + 0.6 * abs(math.sin(self.t * 18 + b[2])))
                pygame.draw.lines(s, (8, 6, 12), False, [(b[0] - 7, b[1] - w_ * 0.6), (b[0] - 3, b[1]), (b[0], b[1] - 2), (b[0] + 3, b[1]), (b[0] + 7, b[1] - w_ * 0.6)], 2)
        self.bats = [fl for fl in self.bats if fl[0][0] < W + 120]
        if random.random() < 0.4:
            self.embers.append([random.uniform(0, W), H + 5, random.uniform(-15, 15), random.uniform(-70, -30), random.uniform(3, 7)])
        for e in self.embers:
            e[0] += e[2] * dt
            e[1] += e[3] * dt
            e[4] -= dt
            gfx.add_glow(s, e[0], e[1], 9, (255, 120, 40))
        self.embers = [e for e in self.embers if e[4] > 0]


# =================================================================== widgets
Button = ui.Button


class _OldButton:
    def __init__(self, rect, text, key=None):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.key = key

    def draw(self, s, F, enabled=True, selected=False):
        hov = self.rect.collidepoint(pygame.mouse.get_pos()) and enabled
        bg = (40, 32, 26) if hov or selected else (20, 17, 24)
        pygame.draw.rect(s, bg, self.rect)
        pygame.draw.rect(s, (255, 220, 150) if hov or selected else gfx.shade(GOLD, 0.7), self.rect, 2 if hov or selected else 1)
        col = (255, 240, 210) if enabled else (110, 100, 95)
        F.blit(s, 'ui', self.text, self.rect.centerx, self.rect.centery, col, 'c')

    def hit(self, ev):
        return ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(ev.pos)


class TextField:
    def __init__(self, rect, text='', maxlen=16, label=''):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.maxlen = maxlen
        self.label = label
        self.active = False

    def handle(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.active = self.rect.collidepoint(ev.pos)
        elif ev.type == pygame.KEYDOWN and self.active:
            if ev.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif ev.key in (pygame.K_RETURN, pygame.K_TAB, pygame.K_ESCAPE):
                self.active = False
        elif ev.type == pygame.TEXTINPUT and self.active:
            if len(self.text) < self.maxlen:
                self.text += ev.text

    def draw(self, s, F):
        pygame.draw.rect(s, (0, 0, 0), self.rect.move(0, 3), border_radius=4)
        pygame.draw.rect(s, (16, 14, 22), self.rect, border_radius=4)
        hov = self.rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(s, (255, 220, 150) if self.active else gfx.shade(GOLD, 0.9 if hov else 0.6), self.rect, 2 if self.active else 1, border_radius=4)
        if self.label:
            F.blit(s, 'small', self.label, self.rect.x + 2, self.rect.y - 20, (200, 190, 170))
        cur = '|' if self.active and int(time.time() * 2) % 2 else ''
        F.blit(s, 'ui', self.text + cur, self.rect.x + 10, self.rect.centery - 10, (240, 235, 225))


# =================================================================== aplicación
class App:
    def __init__(self):
        os.environ.setdefault('SDL_VIDEO_CENTERED', '1')
        pygame.init()
        PAD.init()
        pygame.display.set_caption('Nocturna')
        flags = pygame.SCALED | pygame.RESIZABLE
        self.screen = pygame.display.set_mode((W, H), flags, vsync=1)
        self.clock = pygame.time.Clock()
        self.F = Fonts()
        self.sfx = Sfx()
        self.bg = Backdrop()
        self.cfg = load_cfg()
        self.name = self.cfg.get('name') or random.choice(['Errante', 'Peregrina', 'Sinluz', 'Ceniciento', 'Vagabunda', 'Lobo'])
        pygame.key.start_text_input()
        self.portraits = {c: gfx.char_portrait(c, 96) for c in CHARACTERS}
        ajustes.apply(self.sfx)
        self.first_title = True

    def frame(self):
        dt = min(0.05, self.clock.tick(60) / 1000)
        self.sfx.update(dt)
        evs = PAD.translate(pygame.event.get())
        for ev in evs:
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
                ajustes.set('fullscreen', int(bool(pygame.display.get_surface().get_flags() & pygame.FULLSCREEN)))
                ajustes.save()
        return dt, evs

    def run(self):
        state = 'title'
        while True:
            if state == 'title':
                state = self.title()
            elif state == 'solo':
                state = self.start_host(lan=False)
            elif state == 'host':
                state = self.start_host(lan=True)
            elif state == 'story':
                state = self.story_menu()
            elif state == 'join':
                state = self.join()
            elif state == 'quit':
                pygame.quit()
                return

    # --------------------------------------------------------- título
    def title(self):
        pygame.mouse.set_visible(True)
        self.sfx.listener = None
        self.sfx.music('menu')
        self.sfx.ambient(None, None)
        cx = W / 2
        nf = TextField((cx - 160, 300, 320, 40), self.name, 16, 'Tu nombre')
        items = [('Jugar en solitario', 'solo'), ('Modo historia (en pruebas)', 'story'), ('Crear partida LAN', 'host'),
                 ('Unirse a partida LAN', 'join'), ('Opciones', 'opts'), ('Controles', 'help'), ('Salir', 'quit')]
        bts = [Button((cx - 160, 352 + i * 44, 320, 38), t, k, danger=k == 'quit') for i, (t, k) in enumerate(items)]
        nav = ui.MenuNav(len(bts))
        sub = None
        opts = None
        t0 = 0.0
        fade = 1.0 if self.first_title else 0.35
        self.first_title = False
        tip_i = random.randrange(len(TIPS))
        while True:
            dt, evs = self.frame()
            t0 += dt
            act = None
            for ev in evs:
                if sub == 'opts':
                    if opts.event(ev) == 'close':
                        sub = None
                    continue
                if sub == 'help':
                    if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_h) or \
                            ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                        sub = None
                    continue
                nf.handle(ev)
                if not nf.active:
                    a = nav.handle(ev)
                    if a in ('up', 'down'):
                        self.sfx.play('ui', 0.3)
                    elif a == 'ok' and nav.sel >= 0:
                        act = bts[nav.sel].key
                    if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                        nav.sel = len(bts) - 1
                if ev.type == pygame.MOUSEMOTION:
                    for i, b in enumerate(bts):
                        if b.rect.collidepoint(ev.pos) and nav.sel != i:
                            nav.sel = i
                            self.sfx.play('ui', 0.25)
                for b in bts:
                    if b.hit(ev):
                        act = b.key
            if act:
                self.sfx.play('ui')
                if act == 'opts':
                    sub, opts = 'opts', ajustes.OptionsMenu(self.sfx, (W, H))
                elif act == 'help':
                    sub = 'help'
                    self.help_t = 0.0
                else:
                    self.name = nf.text.strip() or 'Errante'
                    self.cfg['name'] = self.name
                    save_cfg(self.cfg)
                    return act
            s = self.screen
            self.bg.draw(s, dt)
            ui.vignette_dim(s, 120)
            p = ui.ease_out(t0 / 1.2)
            if sub is None:
                ui.glow_text(s, self.F, 'title', 'NOCTURNA', cx, 150 - 20 * (1 - p), (244, 226, 178), (120, 60, 190), 'c', t0 + 1.5)
                self.F.blit(s, 'sub', 'Tres días. Una noche eterna.', cx, 196, (210, 190, 200), 'tc', alpha=255 * p)
                ui._hline(s, cx - 230, cx + 230, 236, GOLD)
                ui.diamond(s, cx, 236, 4, GOLD)
                nf.draw(s, self.F)
                for i, b in enumerate(bts):
                    bp = ui.ease_out((t0 - 0.2 - i * 0.06) / 0.35)
                    if bp <= 0:
                        continue
                    b.rect.x = int(cx - 160 - 30 * (1 - bp))
                    b.draw(s, self.F, selected=nav.sel == i, dt=dt)
                self.F.blit(s, 'small', 'Consejo: ' + TIPS[(tip_i + int(t0 / 10)) % len(TIPS)], cx, H - 52, (180, 170, 160), 'tc')
            elif sub == 'opts':
                opts.draw(s, self.F, dt)
            elif sub == 'help':
                self.help_t += dt
                draw_controls_panel(s, self.F, self.help_t, t0)
            self.F.blit(s, 'tiny', f'IP local: {local_ip()}  ·  Puerto {PORT}  ·  F11 pantalla completa', cx, H - 24, (150, 140, 140), 'tc')
            if fade > 0:
                fade = max(0.0, fade - dt * 0.9)
                ui.dim(s, int(255 * fade), (4, 2, 10)) if fade > 0.01 else None
            pygame.display.flip()

    # --------------------------------------------------------- loading
    def loading(self, text):
        s = self.screen
        self.bg.draw(s, 0.016)
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 120))
        s.blit(dim, (0, 0))
        self.F.blit(s, 'big', text, W / 2, H / 2, (240, 220, 170), 'c')
        pygame.display.flip()
        pygame.event.pump()

    # --------------------------------------------------------- anfitrión
    def story_menu(self):
        """Modo historia: ranuras de guardado y creador de personajes."""
        import creador
        r = creador.slots(self)
        if r is None:
            return 'title'
        kind, slot, sc = r
        return self.start_host(lan=False, story=slot, sc=sc)

    def start_host(self, lan, story=False, sc=None):
        from server import Server
        if story:
            self.loading('Despertando en las Tierras de Manolo...')
        try:
            srv = Server(self.name, lan=lan, story=story)
        except OSError as e:
            return self.error(f'No se pudo abrir el puerto {PORT}: {e}')
        conn = srv.add_local()
        hello = {'t': 'hello', 'name': sc['name'] if sc else self.name, 'char': self.cfg.get('char', 'vanguardia')}
        if sc:
            hello['sc'] = sc
        conn.send(hello)
        res = self.wait_welcome(conn, srv)
        srv.close()
        return res

    # --------------------------------------------------------- unirse
    def join(self):
        disc = Discovery()
        ipf = TextField((W / 2 - 200, 520, 260, 40), self.cfg.get('ip', ''), 40, 'IP del anfitrión')
        bconn = Button((W / 2 + 70, 520, 130, 40), 'Conectar')
        bback = Button((W / 2 - 100, 600, 200, 40), 'Volver')
        games = []
        msg = ''
        while True:
            dt, evs = self.frame()
            games = disc.poll()
            target = None
            for ev in evs:
                ipf.handle(ev)
                if bback.hit(ev) or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE and not ipf.active):
                    disc.close()
                    return 'title'
                if bconn.hit(ev) or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_RETURN and ipf.text):
                    target = ipf.text.strip()
                if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    for i, g in enumerate(games):
                        if pygame.Rect(W / 2 - 300, 200 + i * 56, 600, 48).collidepoint(ev.pos):
                            target = g['ip']
            s = self.screen
            self.bg.draw(s, dt)
            self.F.blit(s, 'big', 'Unirse a una partida', W / 2, 90, (240, 220, 170), 'c')
            self.F.blit(s, 'small', 'Partidas encontradas en tu red local:', W / 2, 160, (200, 190, 180), 'c')
            if not games:
                self.F.blit(s, 'ui', 'Buscando...' + '.' * (int(time.time() * 2) % 3), W / 2, 230, (170, 160, 150), 'c')
            for i, g in enumerate(games):
                r = pygame.Rect(W / 2 - 300, 200 + i * 56, 600, 48)
                hov = r.collidepoint(pygame.mouse.get_pos())
                panel(s, r, 200, (255, 220, 150) if hov else GOLD)
                st = 'en el santuario' if g.get('state') == 'hub' else 'en expedición (entrarás al vuelo)'
                mode = 'PvP' if g.get('mode') == 'pvp' else 'Cooperativo'
                self.F.blit(s, 'ui', f"{g['name']}  ·  {g['ip']}", r.x + 16, r.y + 12, (240, 230, 210))
                self.F.blit(s, 'small', f"{g.get('players', 0)} jugadores · {mode} · {st}", r.right - 16, r.y + 15, (190, 180, 170), 'tr')
            ipf.draw(s, self.F)
            bconn.draw(s, self.F)
            bback.draw(s, self.F)
            if msg:
                self.F.blit(s, 'small', msg, W / 2, 580, (255, 120, 110), 'c')
            pygame.display.flip()
            if target:
                self.loading(f'Conectando a {target}...')
                try:
                    conn = Conn.connect(target, PORT)
                except OSError as e:
                    msg = f'No se pudo conectar a {target}: {e}'
                    continue
                self.cfg['ip'] = target
                save_cfg(self.cfg)
                disc.close()
                conn.send({'t': 'hello', 'name': self.name, 'char': self.cfg.get('char', 'vanguardia')})
                return self.wait_welcome(conn, None)

    # --------------------------------------------------------- esperar bienvenida
    def wait_welcome(self, conn, srv):
        t0 = time.time()
        while time.time() - t0 < 15:
            dt, evs = self.frame()
            if srv:
                srv.update(dt)
            msgs = conn.recv()
            for i, m in enumerate(msgs):
                if m.get('t') == 'welcome':
                    return self.play(conn, m, srv, msgs[i + 1:])
            if not conn.alive:
                break
            self.loading('Entrando en el Santuario...')
        conn.close()
        return self.error('No se pudo entrar en la partida.')

    # --------------------------------------------------------- partida
    def play(self, conn, welcome, srv, pre):
        while True:
            self.loading('Entrando en el Santuario...' if welcome.get('hub') else
                         ('Despertando en las Tierras de Manolo...' if welcome.get('story') else 'Viajando a Limhaven...'))
            game = GameClient(self.screen, conn, welcome, srv, self.sfx, self.F, self.name, pre)
            fails = 0
            while True:
                dt, evs = self.frame()
                try:
                    res = game.frame(dt, evs)
                    fails = 0
                except Exception:
                    log_error()
                    fails += 1
                    if fails > 90:
                        conn.close()
                        PAD.ctx = None
                        return self.error('Error grave. Detalles en ' + ERRLOG)
                    continue
                if isinstance(res, tuple) and res[0] == 'welcome':
                    welcome, pre = res[1], res[2]
                    break
                pygame.display.flip()
                if res == 'menu':
                    conn.close()
                    PAD.ctx = None
                    pygame.mouse.set_visible(True)
                    return 'title'

    def error(self, text):
        bback = Button((W / 2 - 100, H / 2 + 60, 200, 44), 'Volver')
        while True:
            dt, evs = self.frame()
            for ev in evs:
                if bback.hit(ev) or (ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_RETURN)):
                    return 'title'
            self.bg.draw(self.screen, dt)
            self.F.blit(self.screen, 'ui', text, W / 2, H / 2, (255, 150, 140), 'c')
            bback.draw(self.screen, self.F)
            pygame.display.flip()


if __name__ == '__main__':
    # si el juego se cierra de golpe (un fallo de la biblioteca, no de Python), que quede apuntado dónde
    try:
        import faulthandler
        os.makedirs(os.path.dirname(ERRLOG), exist_ok=True)
        _flog = open(ERRLOG, 'a')
        _flog.write(time.strftime('--- %Y-%m-%d %H:%M:%S arranque\n'))
        _flog.flush()
        faulthandler.enable(_flog)
    except OSError:
        pass
    if '--servidor' in sys.argv:
        from server import run_dedicated
        run_dedicated(mode='pvp' if '--pvp' in sys.argv else 'coop')
    else:
        try:
            App().run()
        except SystemExit:
            raise
        except Exception:
            log_error()
            raise
