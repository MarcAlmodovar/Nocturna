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
        for col, pts in self.mountains:
            pygame.draw.polygon(s, col, pts)
        if random.random() < 0.4:
            self.embers.append([random.uniform(0, W), H + 5, random.uniform(-15, 15), random.uniform(-70, -30), random.uniform(3, 7)])
        for e in self.embers:
            e[0] += e[2] * dt
            e[1] += e[3] * dt
            e[4] -= dt
            gfx.add_glow(s, e[0], e[1], 9, (255, 120, 40))
        self.embers = [e for e in self.embers if e[4] > 0]


# =================================================================== widgets
class Button:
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
        pygame.draw.rect(s, (16, 14, 22), self.rect)
        pygame.draw.rect(s, (255, 220, 150) if self.active else gfx.shade(GOLD, 0.7), self.rect, 2 if self.active else 1)
        if self.label:
            F.blit(s, 'small', self.label, self.rect.x, self.rect.y - 20, (200, 190, 170))
        cur = '|' if self.active and int(time.time() * 2) % 2 else ''
        F.blit(s, 'ui', self.text + cur, self.rect.x + 10, self.rect.centery - 10, (240, 235, 225))


# =================================================================== aplicación
class App:
    def __init__(self):
        os.environ.setdefault('SDL_VIDEO_CENTERED', '1')
        pygame.init()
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

    def frame(self):
        dt = min(0.05, self.clock.tick(60) / 1000)
        evs = pygame.event.get()
        for ev in evs:
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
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
            elif state == 'join':
                state = self.join()
            elif state == 'quit':
                pygame.quit()
                return

    # --------------------------------------------------------- título
    def title(self):
        pygame.mouse.set_visible(True)
        nf = TextField((W / 2 - 150, 330, 300, 40), self.name, 16, 'Tu nombre')
        bts = [Button((W / 2 - 150, 400, 300, 46), 'Jugar en solitario', 'solo'),
               Button((W / 2 - 150, 456, 300, 46), 'Crear partida LAN', 'host'),
               Button((W / 2 - 150, 512, 300, 46), 'Unirse a partida LAN', 'join'),
               Button((W / 2 - 150, 568, 300, 46), 'Salir', 'quit')]
        while True:
            dt, evs = self.frame()
            for ev in evs:
                nf.handle(ev)
                for b in bts:
                    if b.hit(ev):
                        self.sfx.play('ui')
                        self.name = nf.text.strip() or 'Errante'
                        self.cfg['name'] = self.name
                        save_cfg(self.cfg)
                        return b.key
            s = self.screen
            self.bg.draw(s, dt)
            self.F.blit(s, 'title', 'NOCTURNA', W / 2, 150, (240, 220, 170), 'c')
            self.F.blit(s, 'sub', 'Tres días. Una noche eterna.', W / 2, 212, (210, 190, 200), 'c')
            pygame.draw.line(s, GOLD, (W / 2 - 200, 240), (W / 2 + 200, 240), 1)
            nf.draw(s, self.F)
            for b in bts:
                b.draw(s, self.F)
            self.F.blit(s, 'tiny', f'IP local: {local_ip()}  ·  Puerto {PORT}  ·  F11 pantalla completa', W / 2, H - 24, (150, 140, 140), 'tc')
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
    def start_host(self, lan):
        from server import Server
        try:
            srv = Server(self.name, lan=lan)
        except OSError as e:
            return self.error(f'No se pudo abrir el puerto {PORT}: {e}')
        conn = srv.add_local()
        conn.send({'t': 'hello', 'name': self.name, 'char': self.cfg.get('char', 'vanguardia')})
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
            self.loading('Entrando en el Santuario...' if welcome.get('hub') else 'Viajando a Limhaven...')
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
                        return self.error('Error grave. Detalles en ' + ERRLOG)
                    continue
                if isinstance(res, tuple) and res[0] == 'welcome':
                    welcome, pre = res[1], res[2]
                    break
                pygame.display.flip()
                if res == 'menu':
                    conn.close()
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
