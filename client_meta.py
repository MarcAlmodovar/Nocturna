# -*- coding: utf-8 -*-
"""Interfaz del Bastión del Crepúsculo: Custodio (mejoras permanentes), Gestas (logros), mesa de expedición y recompensas."""
import math
import pygame
from data import *
import gfx
from gfx import shade, mix, shadow
import meta

TAU = math.tau


def _ui():
    import client
    return client.panel, client.wrap, client.W, client.H, client.GOLD




def _mark(s, x, y, ok):
    """Marca de desbloqueado (rombo dorado relleno) o bloqueado (rombo apagado hueco)."""
    import ui
    if ok:
        ui.diamond(s, x, y, 5, (240, 200, 110))
        ui.diamond(s, x, y, 2, (255, 250, 220))
    else:
        ui.diamond(s, x, y, 4, (90, 84, 90), fill=False)

class MetaUI:
    def meta_init(self):
        self.save = meta.load()
        self.metashop = None
        self.journal = None
        self.meta_rects = []
        self.rewarded = False
        self.reward = None
        self.table_ro = False
        self.send_meta()
        last = self.save.get('last')
        if self.hub and last:
            if last.get('gain'):
                self.notify(f"Has traído {last['gain']} {meta.CURRENCY} de la expedición. Gástalos con el Custodio.", (200, 170, 255))
            for aid in last.get('new', []):
                a = meta.ACH.get(aid)
                if a:
                    ut = meta.unlock_text(a[4], aid)
                    self.notify(f"Logro: {a[1]}" + (('  ·  ' + ut) if ut else ''), (255, 220, 130))
            self.save['last'] = None
            meta.save(self.save)

    def send_meta(self):
        up = dict(self.save['up'])
        up['_chars'] = list(self.save['chars'])
        up['_weapons'] = list(self.save['weapons'])
        up['_skins'] = dict(self.save['skin'])
        up['_relics'] = list(self.save['relic_eq'])
        for k in self.save.get('obras', []):
            up['o_' + k] = 1
        self.conn.send({'t': 'meta', 'up': up})

    def meta_blocking(self):
        return bool(self.metashop) or bool(self.journal) or self.ext_blocking()

    # ------------------------------------------------------------ recompensas de fin de partida
    def check_reward(self):
        if self.rewarded or not self.over:
            return
        rs = self.me.get('rs')
        if not rs:
            return
        self.rewarded = True
        before = set(self.save['ach'])
        gained, new = meta.apply_run(self.save, rs)
        self.reward = {'gain': gained, 'new': new, 't': self.t}
        if new:
            self.sfx.play('lvl', 0.9)

    def draw_reward(self, s):
        if not self.reward:
            return
        panel, wrap, W, H, GOLD = _ui()
        F = self.F
        R = self.reward
        x0, y0 = W / 2 - 330, 400
        w_ = 660
        new = R['new']
        h_ = 46 + 26 * min(len(new), 5)
        panel(s, (x0, y0, w_, h_), 220)
        yy = y0 + 12
        k = min(1.0, (self.t - R['t']) / 1.2)
        F.blit(s, 'uib', f"+{int(R['gain'] * k)} {meta.CURRENCY} de la Noche   (total: {self.save['ecos']})", W / 2, yy, (190, 170, 255), 'tc')
        yy += 30
        for aid in new[:5]:
            a = meta.ACH[aid]
            txt = f"LOGRO: {a[1]}  (+{a[3]})"
            ut = meta.unlock_text(a[4], aid)
            if ut:
                txt += '  ·  ' + ut
            F.blit(s, 'small', txt, W / 2, yy, (255, 220, 130), 'tc')
            yy += 26

    # ------------------------------------------------------------ dibujo de estaciones del Bastión
    def draw_hub_floor(self, s, ox, oy):
        t = self.t
        for poi in self.gm.pois:
            if poi['k'] != 'rug':
                continue
            sx, sy = poi['x'] - ox, poi['y'] - oy
            if poi['shape'] == 'c':
                r = poi['r']
                if -r < sx < 1280 + r and -r < sy < 720 + r:
                    pygame.draw.circle(s, (70, 22, 30), (sx, sy), r)
                    pygame.draw.circle(s, (150, 110, 50), (sx, sy), r, 3)
                    pygame.draw.circle(s, (150, 110, 50), (sx, sy), r - 12, 1)
                    for i in range(16):
                        a = i / 16 * TAU
                        pygame.draw.line(s, (110, 40, 46), (sx + math.cos(a) * (r * 0.45), sy + math.sin(a) * (r * 0.45)),
                                         (sx + math.cos(a) * (r - 16), sy + math.sin(a) * (r - 16)), 2)
            else:
                w, h = poi['w'], poi['h']
                rr = pygame.Rect(0, 0, w, h)
                rr.center = (sx, sy)
                if rr.colliderect((0, 0, 1280, 720)):
                    pygame.draw.rect(s, (70, 22, 30), rr)
                    pygame.draw.rect(s, (150, 110, 50), rr, 2)
                    pygame.draw.rect(s, (110, 40, 46), rr.inflate(-14, -14), 1)

    def draw_hub_station(self, s, poi, sx, sy, lights, glows):
        """Dibuja las estaciones nuevas. Devuelve True si la ha dibujado."""
        t = self.t
        k = poi['k']
        F = self.F
        if k == 'rug':
            return True
        if k == 'banner':
            col = tuple(poi['col'])
            sway = math.sin(t * 1.5 + poi['x'] * 0.01) * 2
            pygame.draw.line(s, (120, 100, 60), (sx - 14, sy - 16), (sx + 14, sy - 16), 3)
            pts = [(sx - 11, sy - 15), (sx + 11, sy - 15), (sx + 11 + sway, sy + 22), (sx + sway, sy + 14), (sx - 11 + sway, sy + 22)]
            pygame.draw.polygon(s, shade(col, 0.8), pts)
            pygame.draw.polygon(s, (200, 170, 90), pts, 1)
            pygame.draw.circle(s, (230, 200, 120), (sx + sway * 0.5, sy), 4)
            return True
        if k == 'custodio':
            face = math.atan2(self.py - poi['y'], self.px - poi['x'])
            shadow(s, sx + 6, sy + 10, 40, 14, 90)
            pygame.draw.rect(s, (60, 44, 40), (sx - 46, sy + 4, 92, 22), border_radius=3)
            pygame.draw.rect(s, (130, 100, 60), (sx - 46, sy + 4, 92, 22), 2, border_radius=3)
            for i in range(4):
                cx_ = sx - 34 + i * 22
                c = [(170, 110, 255), (90, 220, 255), (255, 160, 80), (140, 255, 160)][i]
                pygame.draw.circle(s, c, (cx_, sy + 12), 5)
                glows.append((poi['x'] - 34 + i * 22, poi['y'] + 12, 14, c))
            gfx.draw_humanoid(s, sx, sy - 12, face, (60, 50, 90), (170, 130, 255), 'nigromante', t, 1.25, 'baston', face + 0.6, False, False)
            lx, ly = sx + math.cos(face + 1.2) * 18, sy - 12 + math.sin(face + 1.2) * 18
            pygame.draw.circle(s, (200, 170, 255), (lx, ly - 20), 4)
            glows.append((poi['x'], poi['y'] - 20, 50, (110, 80, 200)))
            lights.append((poi['x'], poi['y'], 260, (200, 170, 255)))
            if self.rng.random() < 0.15:
                self.parts.add(poi['x'] + self.rng.uniform(-30, 30), poi['y'], 0, -30, 1.4, 3, (190, 160, 255), 1)
            F.blit(s, 'small', 'El Custodio', sx, sy + 30, (210, 180, 255), 'tc')
            F.blit(s, 'tiny', f"{self.save['ecos']} {meta.CURRENCY}", sx, sy + 48, (180, 160, 230), 'tc')
            return True
        if k == 'gestas':
            shadow(s, sx + 6, sy + 12, 30, 12, 90)
            pygame.draw.polygon(s, (70, 48, 32), [(sx - 8, sy + 20), (sx + 8, sy + 20), (sx + 5, sy - 4), (sx - 5, sy - 4)])
            pygame.draw.polygon(s, (110, 76, 46), [(sx - 26, sy - 4), (sx + 26, sy - 4), (sx + 20, sy - 20), (sx - 20, sy - 20)])
            pygame.draw.rect(s, (235, 225, 200), (sx - 18, sy - 18, 17, 13))
            pygame.draw.rect(s, (235, 225, 200), (sx + 1, sy - 18, 17, 13))
            for i in range(3):
                pygame.draw.line(s, (120, 110, 100), (sx - 15, sy - 15 + i * 4), (sx - 4, sy - 15 + i * 4), 1)
                pygame.draw.line(s, (120, 110, 100), (sx + 4, sy - 15 + i * 4), (sx + 15, sy - 15 + i * 4), 1)
            glows.append((poi['x'], poi['y'] - 14, 40, (200, 170, 90)))
            lights.append((poi['x'], poi['y'], 230, (255, 220, 160)))
            for i in range(3):
                a = t * 0.8 + i * 2.1
                pygame.draw.circle(s, (255, 230, 160), (sx + math.cos(a) * 30, sy - 30 + math.sin(a) * 8), 2)
            n = len(self.save['ach'])
            F.blit(s, 'small', 'Libro de las Gestas', sx, sy + 26, (255, 225, 160), 'tc')
            F.blit(s, 'tiny', f'{n}/{len(meta.ACHIEVEMENTS)} logros', sx, sy + 44, (210, 190, 150), 'tc')
            return True
        if k == 'altar':
            kind = self.cfg.get('final', 'nocturnus')
            shadow(s, sx + 6, sy + 14, 54, 20, 100)
            pts = [(sx + math.cos(i / 6 * TAU) * 50, sy + 6 + math.sin(i / 6 * TAU) * 28) for i in range(6)]
            pygame.draw.polygon(s, (40, 30, 50), pts)
            pygame.draw.polygon(s, (150, 90, 220), pts, 2)
            col2 = BOSSES.get(kind, BOSSES['nocturnus'])['col2'] if kind in BOSSES else (200, 200, 200)
            if kind in BOSSES:
                self.draw_final_figure(s, kind, sx, sy - 22, -math.pi / 2 + 0.0001, t, 0.55, statue=True)
            else:
                pygame.draw.circle(s, (20, 10, 30), (sx, sy - 30), 26)
                F.blit(s, 'big', '?', sx, sy - 30, (220, 200, 255), 'c')
            glows.append((poi['x'], poi['y'] - 20, 70, shade(col2, 0.6)))
            lights.append((poi['x'], poi['y'], 300, col2))
            name = BOSSES[kind]['n'] if kind in BOSSES else 'Al azar'
            F.blit(s, 'small', 'Altar de los Señores de la Noche', sx, sy + 34, (220, 190, 255), 'tc')
            F.blit(s, 'tiny', f'Presa elegida: {name}', sx, sy + 52, (200, 180, 230), 'tc')
            return True
        return False

    def hub_prompt(self, poi, d2):
        k = poi['k']
        if k == 'custodio' and d2 < 95 ** 2:
            return f"[E] El Custodio: mejoras permanentes  ({self.save['ecos']} {meta.CURRENCY})"
        if k == 'gestas' and d2 < 95 ** 2:
            return '[E] Libro de las Gestas: logros y desbloqueos'
        if k == 'altar' and d2 < 105 ** 2:
            return '[E] Altar de los Señores de la Noche'
        return None

    # ------------------------------------------------------------ Custodio (tienda de mejoras)
    def metashop_event(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_e):
            self.metashop = None
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for r, act in self.meta_rects:
                if pygame.Rect(r).collidepoint(ev.pos):
                    if act[0] == 'buy':
                        if meta.buy(self.save, act[1]):
                            self.sfx.play('lvl', 0.7)
                            self.send_meta()
                            self.notify(f"Mejora adquirida: {meta.UPG[act[1]][0]}", (200, 170, 255))
                        else:
                            self.sfx.play('ui', 0.5)
                            self.notify(f'No tienes suficientes {meta.CURRENCY}', (255, 150, 150))
                    elif act[0] == 'refund':
                        n = meta.refund_all(self.save)
                        self.send_meta()
                        self.notify(f'Se te devuelven {n} {meta.CURRENCY}', (200, 170, 255))
                    elif act[0] == 'close':
                        self.metashop = None
                    break

    def draw_metashop(self, s):
        panel, wrap, W, H, GOLD = _ui()
        F = self.F
        self.meta_rects = R = []
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 170))
        s.blit(dim, (0, 0))
        x0, y0, w_, h_ = 120, 50, W - 240, H - 100
        panel(s, (x0, y0, w_, h_), 240)
        F.blit(s, 'big', 'El Custodio', x0 + 30, y0 + 14, (210, 180, 255))
        F.blit(s, 'small', '«Los ecos de cada noche que sobrevives se quedan conmigo. Dámelos y te haré más fuerte... para siempre.»',
               x0 + 30, y0 + 58, (190, 180, 210))
        F.blit(s, 'med', f"{self.save['ecos']} {meta.CURRENCY}", x0 + w_ - 30, y0 + 22, (200, 170, 255), 'tr')
        mpos = pygame.mouse.get_pos()
        cw, ch = (w_ - 80) // 2, 62
        for i, (key, name, desc, costs) in enumerate(meta.UPGRADES):
            cx = x0 + 30 + (i % 2) * (cw + 20)
            cy = y0 + 92 + (i // 2) * (ch + 8)
            lv = meta.up_level(self.save, key)
            cost = meta.up_cost(self.save, key)
            hov = pygame.Rect(cx, cy, cw, ch).collidepoint(mpos)
            pygame.draw.rect(s, (34, 28, 46) if hov else (22, 18, 30), (cx, cy, cw, ch))
            pygame.draw.rect(s, (150, 120, 220) if hov else (80, 66, 110), (cx, cy, cw, ch), 1)
            F.blit(s, 'uib', name, cx + 12, cy + 8, (235, 225, 255))
            F.blit(s, 'small', desc, cx + 12, cy + 34, (200, 195, 215))
            for j in range(len(costs)):
                c = (190, 150, 255) if j < lv else (60, 50, 80)
                pygame.draw.rect(s, c, (cx + cw - 150 + j * 14, cy + 12, 10, 10))
            if cost is None:
                F.blit(s, 'small', 'MÁXIMO', cx + cw - 12, cy + 36, (255, 220, 130), 'tr')
            else:
                ok = self.save['ecos'] >= cost
                br = (cx + cw - 118, cy + 30, 106, 24)
                pygame.draw.rect(s, (60, 46, 90) if ok else (40, 30, 40), br)
                pygame.draw.rect(s, (200, 170, 255) if ok else (100, 80, 90), br, 1)
                F.blit(s, 'small', f'Comprar {cost}', br[0] + br[2] / 2, br[1] + br[3] / 2, (240, 230, 255) if ok else (150, 130, 130), 'c')
                R.append((br, ('buy', key)))
        by = y0 + h_ - 46
        rb = (x0 + 30, by, 230, 32)
        pygame.draw.rect(s, (40, 30, 40), rb)
        pygame.draw.rect(s, (150, 110, 110), rb, 1)
        F.blit(s, 'small', 'Devolver todas las mejoras', rb[0] + rb[2] / 2, rb[1] + 16, (230, 200, 200), 'c')
        R.append((rb, ('refund',)))
        F.blit(s, 'tiny', 'Las mejoras se aplican a todas tus expediciones. Ganas Ecos jugando y completando logros.  [Esc] cerrar',
               x0 + w_ - 30, by + 10, (160, 150, 170), 'tr')
        pygame.draw.circle(s, (240, 220, 170), mpos, 8, 1)

    # ------------------------------------------------------------ Libro de las Gestas (logros)
    def journal_event(self, ev):
        if self.d_journal_tabs_event(ev):
            return
        if self.journal.get('tab') == 'best':
            self.d_bestiary_event(ev)
            return
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_e):
            self.journal = None
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button in (4, 5):
            self.journal['scroll'] = max(0, self.journal['scroll'] + (1 if ev.button == 5 else -1))
        elif ev.type == pygame.KEYDOWN and ev.key in (pygame.K_DOWN, pygame.K_s):
            self.journal['scroll'] += 1
        elif ev.type == pygame.KEYDOWN and ev.key in (pygame.K_UP, pygame.K_w):
            self.journal['scroll'] = max(0, self.journal['scroll'] - 1)

    def draw_journal(self, s):
        if self.journal.get('tab') == 'best':
            self.d_draw_bestiary(s)
            self.d_draw_journal_tabs(s)
            return
        self._draw_gestas(s)
        self.d_draw_journal_tabs(s)

    def _draw_gestas(self, s):
        panel, wrap, W, H, GOLD = _ui()
        F = self.F
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 170))
        s.blit(dim, (0, 0))
        x0, y0, w_, h_ = 90, 40, W - 180, H - 80
        panel(s, (x0, y0, w_, h_), 242)
        sv = self.save
        T = sv['tot']
        F.blit(s, 'big', 'Libro de las Gestas', x0 + 30, y0 + 14, (255, 225, 160))
        F.blit(s, 'small', f"Logros: {len(sv['ach'])}/{len(meta.ACHIEVEMENTS)}   ·   Expediciones: {T['runs']}   ·   Victorias: {T.get('wins', 0)}   ·   "
                           f"Enemigos: {T['kills']}   ·   Jefes: {T['bosses']}   ·   Armas únicas: {len(sv['uniq'])}/{len(UNIQUE_ORDER)}",
               x0 + 30, y0 + 58, (210, 200, 185))
        rows = len(meta.ACHIEVEMENTS)
        per = 9
        sc = min(self.journal['scroll'], max(0, (rows + 1) // 2 - per))
        self.journal['scroll'] = sc
        cw = (w_ - 340) // 2
        for i, (aid, name, desc, rew, unl, cond) in enumerate(meta.ACHIEVEMENTS):
            row = i // 2 - sc
            if not (0 <= row < per):
                continue
            cx = x0 + 30 + (i % 2) * (cw + 14)
            cy = y0 + 90 + row * 58
            done = aid in sv['ach']
            pygame.draw.rect(s, (40, 34, 24) if done else (20, 18, 24), (cx, cy, cw, 52))
            pygame.draw.rect(s, (220, 180, 90) if done else (70, 64, 70), (cx, cy, cw, 52), 1)
            pygame.draw.circle(s, (255, 210, 100) if done else (60, 56, 64), (cx + 22, cy + 26), 12)
            if done:
                pygame.draw.lines(s, (60, 40, 10), False, [(cx + 15, cy + 26), (cx + 20, cy + 32), (cx + 30, cy + 19)], 3)
            old_clip = s.get_clip()
            s.set_clip(pygame.Rect(cx, cy, cw - 6, 52))
            F.blit(s, 'uib', name, cx + 44, cy + 5, (255, 230, 170) if done else (200, 195, 190))
            F.blit(s, 'tiny', desc, cx + 44, cy + 26, (200, 195, 185))
            ut = meta.unlock_text(unl, aid)
            extra = f'+{rew} {meta.CURRENCY}' + (('  ·  ' + ut) if ut else '')
            if F.f['tiny'].size(extra)[0] > cw - 52:
                while extra and F.f['tiny'].size(extra + '…')[0] > cw - 52:
                    extra = extra[:-1]
                extra += '…'
            F.blit(s, 'tiny', extra, cx + 44, cy + 39, (190, 160, 255) if not done else (160, 140, 200))
            s.set_clip(old_clip)
        # columna de desbloqueos
        dx = x0 + w_ - 290
        F.blit(s, 'med', 'Desbloqueos', dx, y0 + 90, (255, 215, 140))
        yy = y0 + 124
        F.blit(s, 'uib', 'Personajes', dx, yy, (230, 210, 170))
        yy += 24
        for i, ch in enumerate(CHAR_ORDER):
            ok = ch in sv['chars']
            _mark(s, dx + 12 + (i % 2) * 135, yy + (i // 2) * 19 + 9, ok)
            F.blit(s, 'small', CHARACTERS[ch]['name'], dx + 22 + (i % 2) * 135, yy + (i // 2) * 19,
                   (200, 230, 190) if ok else (150, 130, 130))
        yy += ((len(CHAR_ORDER) + 1) // 2) * 19 + 10
        F.blit(s, 'uib', 'Señores de la Noche', dx, yy, (230, 210, 170))
        yy += 24
        for k in FINALS:
            ok = k in sv['finals']
            nk = T['fk'].get(k, 0)
            _mark(s, dx + 12, yy + 9, ok)
            F.blit(s, 'small', BOSSES[k]['n'] + (f'  (x{nk})' if nk else ''), dx + 22, yy,
                   (200, 230, 190) if ok else (150, 130, 130))
            yy += 19
        yy += 10
        F.blit(s, 'uib', 'Armas únicas halladas', dx, yy, (230, 210, 170))
        yy += 24
        for i, u in enumerate(UNIQUE_ORDER):
            ok = u in sv['uniq']
            nm = WEAPON_CATS[u]['name'] if ok else '???'
            _mark(s, dx + 12 + (i % 2) * 135, yy + (i // 2) * 16 + 8, ok)
            F.blit(s, 'tiny', nm[:20], dx + 22 + (i % 2) * 135, yy + (i // 2) * 16, (255, 200, 120) if ok else (130, 120, 120))
        yy += ((len(UNIQUE_ORDER) + 1) // 2) * 16
        F.blit(s, 'tiny', 'Rueda del ratón / flechas: desplazar   ·   [Esc] cerrar', x0 + 30, y0 + h_ - 26, (150, 140, 130))

    # ------------------------------------------------------------ mesa de expedición
    def table_buttons(self):
        if getattr(self, 'table_sub', False):
            return self.d_sub_buttons()
        return self.table_base_buttons()

    def table_base_buttons(self):
        panel, wrap, W, H, GOLD = _ui()
        x0, y0 = W / 2 - 420, H / 2 - 320
        b = {'coop': (x0 + 30, y0 + 110, 200, 40), 'pvp': (x0 + 240, y0 + 110, 200, 40),
             0.6: (x0 + 30, y0 + 196, 133, 40), 1.0: (x0 + 168, y0 + 196, 133, 40), 1.5: (x0 + 306, y0 + 196, 133, 40),
             'daily': (x0 + 30, y0 + 438, 410, 40), 'pacts': (x0 + 30, y0 + 486, 410, 46), 'go': (x0 + 90, y0 + 556, 300, 54)}
        for i, k in enumerate(FINALS + ['azar']):
            b['f:' + k] = (x0 + 470 + (i % 2) * 180, y0 + 110 + (i // 2) * 128, 170, 120)
        return b

    def table_event(self, ev):
        host = not self.table_ro
        if getattr(self, 'table_sub', False):
            self.d_sub_event(ev, host)
            return
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and pygame.Rect(self.table_base_buttons()['pacts']).collidepoint(ev.pos):
            self.sfx.play('ui')
            self.table_sub = True
            return
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_e):
            self.table_menu = False
        elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_RETURN and host:
            self.conn.send({'t': 'start'})
            self.table_menu = False
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and host:
            for key, r in self.table_buttons().items():
                if pygame.Rect(r).collidepoint(ev.pos):
                    self.sfx.play('ui')
                    if key == 'daily':
                        self.conn.send({'t': 'cfg', 'daily': not self.cfg.get('daily')})
                    elif key in ('coop', 'pvp'):
                        self.conn.send({'t': 'cfg', 'mode': key})
                    elif key == 'go':
                        self.conn.send({'t': 'start'})
                        self.table_menu = False
                    elif isinstance(key, str) and key.startswith('f:'):
                        k = key[2:]
                        if k == 'azar' or k in self.save['finals']:
                            self.conn.send({'t': 'cfg', 'final': k, 'pool': list(self.save['finals'])})
                        else:
                            self.notify('Ese Señor de la Noche aún está sellado: ' + meta.final_unlock_hint(k), (255, 160, 160))
                    else:
                        self.conn.send({'t': 'cfg', 'speed': key})

    def draw_table(self, s):
        panel, wrap, W, H, GOLD = _ui()
        F = self.F
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 170))
        s.blit(dim, (0, 0))
        x0, y0 = W / 2 - 420, H / 2 - 320
        panel(s, (x0, y0, 840, 640), 240)
        F.blit(s, 'big', 'La Mesa Redonda', W / 2, y0 + 14, (255, 225, 160), 'tc')
        F.blit(s, 'small', 'Elige modo, duración y qué Señor de la Noche vais a cazar' if not self.table_ro else
               'Solo el anfitrión puede cambiar la expedición. Así está preparada:', W / 2, y0 + 58, (200, 195, 185), 'tc')
        F.blit(s, 'uib', 'Modo', x0 + 30, y0 + 86, (255, 215, 140))
        F.blit(s, 'uib', 'Duración', x0 + 30, y0 + 172, (255, 215, 140))
        F.blit(s, 'uib', 'Señor de la Noche', x0 + 470, y0 + 86, (220, 180, 255))
        mode, speed, fin = self.cfg.get('mode', 'coop'), self.cfg.get('speed', 1.0), self.cfg.get('final', 'nocturnus')
        labels = {'coop': 'Cooperativo', 'pvp': 'PvP', 0.6: 'Corta ~18 min', 1.0: 'Normal ~30 min', 1.5: 'Larga ~45 min', 'go': 'PARTIR  [Enter]'}
        mpos = pygame.mouse.get_pos()
        t = self.t
        for key, r in self.table_base_buttons().items():
            if key == 'pvp' and not self.cfg.get('lan'):
                continue
            if key == 'go' and self.table_ro:
                continue
            if key == 'pacts':
                self.d_draw_pacts_button(s, r, pygame.Rect(r).collidepoint(mpos))
                continue
            if key == 'daily':
                self.d_draw_daily_button(s, r, pygame.Rect(r).collidepoint(mpos))
                continue
            hov = pygame.Rect(r).collidepoint(mpos) and not self.table_ro
            if isinstance(key, str) and key.startswith('f:'):
                k = key[2:]
                sel = k == fin
                unl = k == 'azar' or k in self.save['finals']
                pygame.draw.rect(s, (40, 28, 54) if (sel or hov) else (18, 14, 24), r)
                pygame.draw.rect(s, (230, 190, 255) if sel else ((170, 130, 230) if hov else (80, 66, 110)), r, 2 if sel else 1)
                cx, cy = r[0] + r[2] / 2, r[1] + 52
                if k == 'azar':
                    F.blit(s, 'big', '?', cx, cy - 4, (220, 200, 255), 'c')
                    F.blit(s, 'small', 'Al azar', cx, r[1] + r[3] - 22, (230, 220, 255), 'c')
                elif unl:
                    self.draw_final_figure(s, k, cx, cy, -math.pi / 2 + 0.0001, t, 0.5, statue=False)
                    F.blit(s, 'small', BOSSES[k]['n'], cx, r[1] + r[3] - 30, (240, 225, 255), 'c')
                    F.blit(s, 'tiny', BOSSES[k]['t'], cx, r[1] + r[3] - 14, (190, 170, 220), 'c')
                else:
                    pygame.draw.circle(s, (12, 8, 16), (cx, cy - 4), 30)
                    pygame.draw.circle(s, (90, 70, 110), (cx, cy - 4), 30, 2)
                    pygame.draw.rect(s, (110, 100, 120), (cx - 9, cy - 6, 18, 14))
                    pygame.draw.arc(s, (110, 100, 120), (cx - 7, cy - 18, 14, 16), 0, math.pi, 2)
                    F.blit(s, 'small', 'Sellado', cx, r[1] + r[3] - 22, (150, 130, 150), 'c')
                continue
            sel = key == mode or key == speed
            pygame.draw.rect(s, (50, 40, 28) if (sel or hov) else (20, 17, 24), r)
            pygame.draw.rect(s, (255, 225, 150) if sel else (GOLD if hov else shade(GOLD, 0.6)), r, 2 if sel else 1)
            F.blit(s, 'ui' if key != 'go' else 'uib', labels[key], r[0] + r[2] / 2, r[1] + r[3] / 2, (255, 240, 210), 'c')
        # descripción del señor elegido o señalado
        hk = None
        for key, r in self.table_base_buttons().items():
            if isinstance(key, str) and key.startswith('f:') and pygame.Rect(r).collidepoint(mpos):
                hk = key[2:]
        hk = hk or fin
        yy = y0 + 270
        if hk in BOSSES:
            unl = hk in self.save['finals']
            F.blit(s, 'med', f"{BOSSES[hk]['n']}, {BOSSES[hk]['t']}" if unl else 'Señor sellado', x0 + 30, yy, (230, 200, 255))
            yy += 34
            txt = FINAL_INFO[hk]['lore'] if unl else meta.final_unlock_hint(hk)
            for ln in wrap(txt, F.f['small'], 400):
                F.blit(s, 'small', ln, x0 + 30, yy, (210, 200, 220))
                yy += 19
            if unl:
                F.blit(s, 'small', 'Fases: ' + FINAL_INFO[hk]['phases'], x0 + 30, yy + 6, (190, 170, 230))
                nk = self.save['tot']['fk'].get(hk, 0)
                F.blit(s, 'tiny', f'Derrotado {nk} veces' if nk else 'Nunca derrotado', x0 + 30, yy + 30, (170, 160, 180))
        else:
            F.blit(s, 'med', 'Al azar', x0 + 30, yy, (230, 200, 255))
            F.blit(s, 'small', 'Cualquiera de los Señores que hayas liberado puede esperaros al final.', x0 + 30, yy + 34, (210, 200, 220))
        F.blit(s, 'tiny', '[Esc] cerrar', W / 2, y0 + 618, (150, 140, 130), 'tc')
        if getattr(self, 'table_sub', False):
            self.d_draw_sub(s)
        pygame.draw.circle(s, (240, 220, 170), mpos, 8, 1)
