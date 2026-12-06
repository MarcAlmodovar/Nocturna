# -*- coding: utf-8 -*-
"""Cliente: efectos de los personajes nuevos, armas nuevas, HUD de reliquias, Vestidor de aspectos y Cáliz de reliquias."""
import math
import pygame
from data import *
import gfx
import gfx_ext
from gfx import shade, mix, add_glow, shadow
import meta

TAU = math.tau
EXT_EVENTS = ('form', 'timestop', 'rewind', 'puppet', 'flask', 'transmute', 'gold', 'soul', 'song')
SONG_COL = [(255, 110, 80), (140, 230, 200), (140, 255, 140), (250, 220, 120)]


def _ui():
    import client
    return client.panel, client.wrap, client.W, client.H, client.GOLD


class ExtUI:
    def ext_init(self):
        self.vestidor = None
        self.caliz = None
        self.ext_rects = []
        self.timestops = []

    def ext_blocking(self):
        return bool(self.vestidor) or bool(self.caliz)

    # ------------------------------------------------------------ eventos
    def on_ext_ev(self, ev):
        k = ev[0]
        P = self.parts
        if k == 'form':
            pid, form, x, y = ev[1:5]
            col = {'f_bestia': (200, 60, 50), 'f_dragon': (255, 140, 40), 'f_espectro': (150, 240, 200)}.get(form, (220, 220, 230))
            self.fx.append(['ring', x, y, 200, 0.0, 0.5, col])
            self.fx.append(['flash', x, y, 180, 0.0, 0.35, col])
            P.burst(x, y, 50, col, 340, 0.8, 5, 1)
            if form:
                self.sfx.play('roar', 0.9)
                if pid == self.myid:
                    nm = WEAPON_CATS[form]['name'].upper()
                    self.cine = dict(kind='tf', x=x, y=y, title=nm, sub='[Clic] ataque · [Clic dcho.] fuerte · [C] especial', lvl=0, t=0.0, dur=1.8)
                    self.shake = max(self.shake, 8)
            else:
                P.burst(x, y, 20, (200, 200, 210), 150, 0.6, 6, 3)
        elif k == 'timestop':
            x, y, r, dur = ev[1:5]
            self.timestops.append([x, y, r, self.t, dur])
            self.fx.append(['ring', x, y, r, 0.0, 0.6, (230, 210, 140)])
            self.sflash = [0.3, 0.3, (60, 60, 80)]
            self.sfx.play('bell', 0.9)
        elif k == 'rewind':
            x1, y1, x2, y2 = ev[1:5]
            for i in range(16):
                f = i / 15
                P.add(x1 + (x2 - x1) * f, y1 + (y2 - y1) * f, 0, -20, 0.6, 4, (230, 210, 140), 1)
            self.fx.append(['ring', x2, y2, 90, 0.0, 0.4, (230, 210, 140)])
            self.sfx.play('magic', 0.8)
        elif k == 'puppet':
            x1, y1, x2, y2 = ev[1:5]
            self.fx.append(['lblast', x1, y1, math.atan2(y2 - y1, x2 - x1), math.hypot(x2 - x1, y2 - y1), 3, 0.0, 0.5, (240, 220, 240)])
            P.burst(x2, y2, 20, (240, 200, 230), 160, 0.6, 3, 1)
            self.sfx.play('magic', 0.6)
        elif k == 'flask':
            x1, y1, x2, y2, kind = ev[1:6]
            col = {'fuego': (255, 120, 40), 'hielo': (140, 210, 255), 'veneno': (140, 230, 70), 'sagrado': (255, 235, 160)}[kind]
            for i in range(12):
                f = i / 11
                hgt = math.sin(f * math.pi) * 80
                P.add(x1 + (x2 - x1) * f, y1 + (y2 - y1) * f - hgt, 0, 0, 0.25 + f * 0.2, 4, col, 1)
            P.burst(x2, y2, 24, col, 220, 0.6, 4, 1)
            self.sfx.play('swing', 0.5)
        elif k == 'transmute':
            x, y, r = ev[1:4]
            self.fx.append(['ring', x, y, r, 0.0, 0.7, (255, 215, 90)])
            self.fx.append(['flash', x, y, r * 1.2, 0.0, 0.5, (255, 220, 120)])
            self.sflash = [0.35, 0.35, (90, 70, 10)]
            self.sfx.play('bell', 1.0)
        elif k == 'gold':
            x, y = ev[1], ev[2]
            P.burst(x, y, 26, (255, 210, 80), 220, 0.9, 4, 1, 300)
            P.burst(x, y, 8, (255, 250, 200), 120, 0.5, 6, 1)
        elif k == 'soul':
            x, y, pid = ev[1:4]
            v = self.others.get(pid)
            tx, ty = (self.px, self.py) if pid == self.myid else ((v.x, v.y) if v else (x, y))
            for i in range(6):
                P.add(x, y, (tx - x) * 1.6, (ty - y) * 1.6, 0.6, 4, (150, 240, 200), 1)
        elif k == 'song':
            pid, i, x, y = ev[1:5]
            col = SONG_COL[i]
            self.fx.append(['ring', x, y, 360 if i < 3 else 520, 0.0, 0.6, col])
            for j in range(10):
                a = j / 10 * TAU
                P.add(x, y, math.cos(a) * 160, math.sin(a) * 160 - 40, 0.8, 4, col, 1)
            self.sfx.play('bell' if i == 3 else 'magic', 0.6)

    # ------------------------------------------------------------ proyectiles y campos
    def draw_ext_proj(self, s, pid, kind, x, y, sx, sy, a, vx, vy, glows, lights):
        ca, sa = math.cos(a), math.sin(a)
        if kind in ('bumeran', 'hoz'):
            spin = self.t * 20 + pid
            cat = 'bumeran' if kind == 'bumeran' else 'hoces'
            gfx_ext.draw_ext_weapon(s, cat, sx - math.cos(spin) * 8, sy - math.sin(spin) * 8, spin, 1.1)
            return True
        if kind == 'arpon':
            gfx_ext.draw_ext_weapon(s, 'arpon', sx - ca * 44, sy - sa * 44, a, 1.0)
            return True
        if kind in ('bala', 'perdigon'):
            pygame.draw.line(s, (255, 230, 160), (sx - ca * 14, sy - sa * 14), (sx, sy), 3 if kind == 'bala' else 2)
            pygame.draw.circle(s, (255, 250, 220), (sx, sy), 3 if kind == 'bala' else 2)
            glows.append((x, y, 16, (255, 200, 120)))
            return True
        if kind == 'carta':
            r = pygame.Rect(0, 0, 9, 12)
            r.center = (int(sx), int(sy))
            pygame.draw.rect(s, (245, 240, 230), r, border_radius=1)
            pygame.draw.rect(s, (200, 40, 50), r, 1, border_radius=1)
            glows.append((x, y, 14, (255, 220, 200)))
            return True
        return False

    def draw_ext_field(self, A, kind, x, y, sx, sy, r, fade, lights):
        t = self.t
        if kind == 'tornado':
            for i in range(4):
                pts = []
                for j in range(16):
                    a = t * 5 + i / 4 * TAU + j * 0.4
                    rr = r * (1 - j / 16)
                    pts.append((sx + math.cos(a) * rr, sy + math.sin(a) * rr * 0.7 - j * 3))
                pygame.draw.lines(A, (220, 235, 240, int(170 * fade)), False, pts, 2)
            if self.rng.random() < 0.6:
                a = self.rng.random() * TAU
                self.parts.add(x + math.cos(a) * r, y + math.sin(a) * r, -math.sin(a) * 200, math.cos(a) * 200 - 60, 0.6, 3, (210, 220, 210), 3)
        elif kind == 'remolino':
            pygame.draw.circle(A, (30, 90, 140, int(90 * fade)), (sx, sy), r)
            for i in range(3):
                pts = []
                for j in range(18):
                    a = -t * 3 + i / 3 * TAU + j * 0.35
                    rr = r * (1 - j / 18)
                    pts.append((sx + math.cos(a) * rr, sy + math.sin(a) * rr))
                pygame.draw.lines(A, (150, 220, 255, int(180 * fade)), False, pts, 2)
            lights.append((x, y, r * 1.3, (120, 200, 255)))

    def draw_timestops(self, A, ox, oy):
        keep = []
        for ts in self.timestops:
            x, y, r, t0, dur = ts
            el = self.t - t0
            if el > dur:
                continue
            keep.append(ts)
            a = min(1.0, el / 0.3, (dur - el) / 0.4)
            sx, sy = x - ox, y - oy
            pygame.draw.circle(A, (180, 190, 220, int(45 * a)), (sx, sy), r)
            pygame.draw.circle(A, (230, 210, 140, int(160 * a)), (sx, sy), r, 3)
            for i in range(12):
                aa = i / 12 * TAU
                pygame.draw.line(A, (230, 210, 140, int(160 * a)), (sx + math.cos(aa) * (r - 14), sy + math.sin(aa) * (r - 14)),
                                 (sx + math.cos(aa) * r, sy + math.sin(aa) * r), 3)
            pygame.draw.line(A, (230, 210, 140, int(120 * a)), (sx, sy), (sx + math.cos(el * 0.3 - 1.5) * r * 0.7, sy + math.sin(el * 0.3 - 1.5) * r * 0.7), 4)
            pygame.draw.line(A, (230, 210, 140, int(120 * a)), (sx, sy), (sx + math.cos(el * 4 - 1.5) * r * 0.9, sy + math.sin(el * 4 - 1.5) * r * 0.9), 2)
        self.timestops = keep

    # ------------------------------------------------------------ HUD
    def draw_ext_hud(self, s, me):
        panel, wrap, W, H, GOLD = _ui()
        F = self.F
        rel = me.get('rel') or []
        for i, rk in enumerate(rel):
            if rk in RELICS:
                x, y = W - 60 - i * 40, H - 124
                pygame.draw.rect(s, (16, 14, 22), (x - 2, y - 2, 36, 36))
                pygame.draw.rect(s, shade(RELICS[rk]['col'], 0.7), (x - 2, y - 2, 36, 36), 1)
                s.blit(gfx_ext.relic_icon(rk, 32), (x, y))
        if rel:
            F.blit(s, 'tiny', 'Reliquias', W - 14, H - 142, (170, 160, 150), 'tr')
        ch = me.get('char', '')
        x0, y0 = W / 2 - 280, H - 116
        if ch == 'segador':
            n = me.get('souls', 0)
            for i in range(20):
                c = (150, 240, 200) if i < n else (40, 50, 50)
                pygame.draw.circle(s, c, (x0 + i * 10, y0), 4)
            F.blit(s, 'tiny', f'Almas {n}/20 (+{2 * n}% daño)', x0, y0 - 18, (170, 240, 210))
        elif ch == 'juglar':
            sg = me.get('song', -1)
            if sg >= 0:
                bf = me.get('bf', {}).get('cancion_' + ['guerra', 'viento', 'vida'][sg], 0)
                F.blit(s, 'tiny', ['♪ Guerra', '♪ Viento', '♪ Vida'][sg] + (f'  {bf:.0f}s' if bf else ''), x0, y0 - 18, SONG_COL[sg])
        if me.get('form'):
            ft = me.get('formt', 0)
            nm = WEAPON_CATS[me['form']]['name']
            F.blit(s, 'uib', f'{nm}: {ft:.0f}s', W / 2, H - 152, (255, 220, 160), 'tc')
        if me.get('csh'):
            F.blit(s, 'tiny', '◆ Escudo de cristal', W - 14, H - 160, (220, 170, 255), 'tr')

    # ------------------------------------------------------------ estaciones del Bastión
    def draw_ext_station(self, s, poi, sx, sy, lights, glows):
        t = self.t
        F = self.F
        k = poi['k']
        if k == 'vestidor':
            shadow(s, sx + 6, sy + 12, 46, 14, 90)
            pygame.draw.rect(s, (70, 46, 30), (sx - 40, sy - 34, 80, 46), border_radius=4)
            pygame.draw.rect(s, (130, 96, 60), (sx - 40, sy - 34, 80, 46), 2, border_radius=4)
            ch = self.me.get('char', 'vanguardia')
            skins = [k_ for k_, v in SKINS.items() if v['char'] == ch]
            for i, sk in enumerate(skins[:3]):
                col = SKINS[sk]['col']
                pygame.draw.polygon(s, col, [(sx - 28 + i * 24, sy - 26), (sx - 20 + i * 24, sy - 26), (sx - 16 + i * 24, sy + 4), (sx - 32 + i * 24, sy + 4)])
                pygame.draw.line(s, (200, 180, 120), (sx - 30 + i * 24, sy - 27), (sx - 18 + i * 24, sy - 27), 2)
            glows.append((poi['x'], poi['y'] - 10, 40, (160, 120, 80)))
            lights.append((poi['x'], poi['y'], 220, (255, 220, 180)))
            F.blit(s, 'small', 'Vestidor', sx, sy + 18, (255, 225, 160), 'tc')
            F.blit(s, 'tiny', f"{len(self.save['skins'])}/{len(SKINS)} aspectos", sx, sy + 36, (210, 190, 150), 'tc')
            return True
        if k == 'caliz':
            shadow(s, sx + 6, sy + 12, 40, 14, 90)
            pygame.draw.polygon(s, (60, 50, 70), [(sx - 14, sy + 14), (sx + 14, sy + 14), (sx + 6, sy), (sx - 6, sy)])
            pygame.draw.line(s, (180, 150, 80), (sx, sy), (sx, sy - 14), 4)
            pygame.draw.ellipse(s, (200, 170, 80), (sx - 22, sy - 30, 44, 20))
            pygame.draw.ellipse(s, (120, 20, 40), (sx - 18, sy - 28, 36, 14))
            for i in range(3):
                a = t * 1.2 + i / 3 * TAU
                rk = (self.save['relic_eq'] + [None, None, None])[i]
                c = RELICS[rk]['col'] if rk else (90, 80, 100)
                pygame.draw.circle(s, c, (sx + math.cos(a) * 30, sy - 26 + math.sin(a) * 10), 5)
                glows.append((poi['x'] + math.cos(a) * 30, poi['y'] - 26 + math.sin(a) * 10, 14, c))
            glows.append((poi['x'], poi['y'] - 22, 46, (150, 40, 70)))
            lights.append((poi['x'], poi['y'], 260, (255, 160, 200)))
            F.blit(s, 'small', 'Cáliz de Reliquias', sx, sy + 20, (255, 190, 220), 'tc')
            F.blit(s, 'tiny', f"{len(self.save['relic_eq'])}/{MAX_RELICS} equipadas", sx, sy + 38, (220, 180, 200), 'tc')
            return True
        return False

    def ext_prompt(self, poi, d2):
        if poi['k'] == 'vestidor' and d2 < 90 ** 2:
            return '[E] Vestidor: aspectos de los personajes'
        if poi['k'] == 'caliz' and d2 < 90 ** 2:
            return '[E] Cáliz de Reliquias: equipa hasta 3 reliquias'
        return None

    # ------------------------------------------------------------ menús
    def _btn(self, s, rect, text, act, sel=False, col=(240, 230, 210), enabled=True, key='small'):
        mpos = pygame.mouse.get_pos()
        hov = pygame.Rect(rect).collidepoint(mpos)
        pygame.draw.rect(s, (52, 42, 30) if (sel or hov) and enabled else (20, 17, 24), rect)
        pygame.draw.rect(s, (255, 225, 150) if sel else ((214, 182, 110) if hov else (90, 80, 70)), rect, 2 if sel else 1)
        if text:
            self.F.blit(s, key, text, rect[0] + rect[2] / 2, rect[1] + rect[3] / 2, col if enabled else (120, 110, 110), 'c')
        self.ext_rects.append((rect, act))
        return hov

    def ext_event(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_e):
            self.vestidor = self.caliz = None
            return
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for r, act in list(self.ext_rects):
                if pygame.Rect(r).collidepoint(ev.pos):
                    self.ext_action(act)
                    self.sfx.play('ui', 0.6)
                    break

    def ext_action(self, act):
        k = act[0]
        sv = self.save
        if k == 'close':
            self.vestidor = self.caliz = None
        elif k == 'vchar':
            self.vestidor['char'] = act[1]
        elif k == 'skin':
            ch, sid = act[1], act[2]
            if sid and sid not in sv['skins']:
                if meta.buy_item(sv, 'skin', sid):
                    self.notify(f"Aspecto desbloqueado: {SKINS[sid]['name']}", (255, 220, 130))
                    self.sfx.play('lvl', 0.7)
                else:
                    self.notify('Bloqueado · ' + meta.item_hint('skin', sid), (255, 160, 160))
                    return
            if sid:
                sv['skin'][ch] = sid
            else:
                sv['skin'].pop(ch, None)
            meta.save(sv)
            self.send_meta()
        elif k == 'rsel':
            self.caliz['sel'] = act[1]
        elif k == 'rbuy':
            rk = act[1]
            if meta.buy_item(sv, 'relic', rk):
                self.notify(f"Reliquia desbloqueada: {RELICS[rk]['n']}", (255, 200, 230))
                self.sfx.play('lvl', 0.7)
            else:
                self.notify('Bloqueada · ' + meta.item_hint('relic', rk), (255, 160, 160))
        elif k == 'requip':
            rk = act[1]
            eq = sv['relic_eq']
            if rk in eq:
                eq.remove(rk)
            elif len(eq) >= MAX_RELICS:
                self.notify(f'Solo puedes llevar {MAX_RELICS} reliquias. Quita una primero.', (255, 180, 160))
                return
            else:
                eq.append(rk)
            meta.save(sv)
            self.send_meta()

    def draw_vestidor(self, s):
        panel, wrap, W, H, GOLD = _ui()
        F = self.F
        self.ext_rects = []
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 170))
        s.blit(dim, (0, 0))
        x0, y0, w_, h_ = 70, 40, W - 140, H - 80
        panel(s, (x0, y0, w_, h_), 242)
        F.blit(s, 'big', 'Vestidor', x0 + 24, y0 + 12, (255, 225, 160))
        F.blit(s, 'small', f"{self.save['ecos']} {meta.CURRENCY}  ·  {len(self.save['skins'])}/{len(SKINS)} aspectos", x0 + w_ - 24, y0 + 24,
               (200, 170, 255), 'tr')
        V = self.vestidor
        ch = V['char']
        for i, c in enumerate(CHAR_ORDER):
            r = (x0 + 24 + (i % 8) * 70, y0 + 60 + (i // 8) * 70, 64, 64)
            self._btn(s, r, '', ('vchar', c), c == ch)
            s.blit(pygame.transform.smoothscale(self.portraits[c], (54, 54)), (r[0] + 5, r[1] + 4))
        opts = [None] + [k for k, v in SKINS.items() if v['char'] == ch]
        cur = self.save['skin'].get(ch)
        for i, sid in enumerate(opts):
            cx = x0 + 24 + i * 268
            cy = y0 + 210
            r = (cx, cy, 256, 330)
            sel = (sid == cur) or (sid is None and not cur)
            pygame.draw.rect(s, (36, 30, 26) if sel else (20, 17, 24), r)
            pygame.draw.rect(s, (255, 225, 150) if sel else (90, 80, 70), r, 2 if sel else 1)
            col, col2, style, aura = gfx_ext.char_look(ch, sid or '')
            if aura:
                add_glow(s, cx + 128, cy + 110, 70, shade(gfx_ext.AURA_COL.get(aura, (200, 200, 200)), 0.4))
            gfx_ext.draw_char(s, cx + 128, cy + 182, math.pi / 2 + math.sin(self.t) * 0.6, ch, sid or '', self.t, 3.0, CHARACTERS[ch]['weapon'],
                              math.pi / 2 + 0.7, False)
            name = SKINS[sid]['name'] if sid else 'Original'
            F.blit(s, 'uib', name, cx + 128, cy + 196, (255, 235, 200), 'tc')
            if sid:
                F.blit(s, 'tiny', 'Aura: ' + (aura or 'ninguna').replace('_', ' '), cx + 128, cy + 222, (190, 180, 170), 'tc')
            owned = sid is None or sid in self.save['skins']
            if sel:
                lab = 'Equipado'
            elif owned:
                lab = 'Equipar'
            else:
                lab = meta.item_hint('skin', sid)
                lab = ('Comprar · ' + lab) if SKINS[sid]['cost'] else lab
            if not owned and not SKINS[sid]['cost']:
                for j, ln in enumerate(wrap(lab, F.f['tiny'], 230)[:3]):
                    F.blit(s, 'tiny', ln, cx + 128, cy + 250 + j * 15, (230, 160, 160), 'tc')
            else:
                self._btn(s, (cx + 28, cy + 270, 200, 36), lab, ('skin', ch, sid), sel)
        if ch not in self.save['chars']:
            F.blit(s, 'small', 'Este personaje aún está bloqueado, pero puedes preparar sus aspectos.', x0 + 24, y0 + h_ - 34, (230, 170, 170))
        F.blit(s, 'tiny', '[Esc] cerrar', x0 + w_ - 24, y0 + h_ - 24, (150, 140, 130), 'tr')
        pygame.draw.circle(s, (240, 220, 170), pygame.mouse.get_pos(), 8, 1)

    def draw_caliz(self, s):
        panel, wrap, W, H, GOLD = _ui()
        F = self.F
        self.ext_rects = []
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 170))
        s.blit(dim, (0, 0))
        x0, y0, w_, h_ = 90, 40, W - 180, H - 80
        panel(s, (x0, y0, w_, h_), 242)
        F.blit(s, 'big', 'Cáliz de Reliquias', x0 + 24, y0 + 12, (255, 190, 220))
        F.blit(s, 'small', f"{self.save['ecos']} {meta.CURRENCY}", x0 + w_ - 24, y0 + 24, (200, 170, 255), 'tr')
        F.blit(s, 'small', 'Las reliquias cambian tu forma de jugar en cada expedición. Puedes llevar 3.', x0 + 24, y0 + 56, (200, 190, 200))
        C = self.caliz
        eq = self.save['relic_eq']
        for i in range(MAX_RELICS):
            r = (x0 + w_ - 24 - (MAX_RELICS - i) * 64, y0 + 54, 56, 56)
            pygame.draw.rect(s, (30, 20, 30), r)
            pygame.draw.rect(s, (200, 140, 180), r, 1)
            if i < len(eq):
                s.blit(gfx_ext.relic_icon(eq[i], 48), (r[0] + 4, r[1] + 4))
                self.ext_rects.append((r, ('rsel', eq[i])))
        for i, rk in enumerate(RELIC_ORDER):
            r = (x0 + 24 + (i % 6) * 92, y0 + 124 + (i // 6) * 118, 84, 110)
            owned = rk in self.save['relics']
            self._btn(s, r, '', ('rsel', rk), rk == C['sel'])
            ic = gfx_ext.relic_icon(rk, 56)
            if not owned:
                ic = ic.copy()
                ic.set_alpha(70)
            s.blit(ic, (r[0] + 14, r[1] + 8))
            if rk in eq:
                pygame.draw.circle(s, (120, 255, 150), (r[0] + 74, r[1] + 10), 6)
            nm = RELICS[rk]['n']
            for j, ln in enumerate(wrap(nm, F.f['tiny'], 80)[:2]):
                F.blit(s, 'tiny', ln, r[0] + 42, r[1] + 70 + j * 14, (240, 230, 220) if owned else (140, 130, 130), 'tc')
        rk = C['sel']
        R = RELICS[rk]
        dx = x0 + 600
        s.blit(gfx_ext.relic_icon(rk, 96), (dx + 90, y0 + 130))
        F.blit(s, 'med', R['n'], dx + 138, y0 + 236, R['col'], 'tc')
        yy = y0 + 272
        for ln in wrap(R['d'], F.f['small'], 270):
            F.blit(s, 'small', ln, dx + 138, yy, (225, 215, 210), 'tc')
            yy += 20
        owned = rk in self.save['relics']
        if owned:
            self._btn(s, (dx + 38, yy + 20, 200, 40), 'Quitar' if rk in eq else 'Equipar', ('requip', rk), rk in eq, key='uib')
        elif R['cost']:
            self._btn(s, (dx + 38, yy + 20, 200, 40), f"Comprar · {R['cost']} {meta.CURRENCY}", ('rbuy', rk), key='uib',
                      enabled=self.save['ecos'] >= R['cost'])
        else:
            for j, ln in enumerate(wrap(meta.item_hint('relic', rk), F.f['small'], 270)):
                F.blit(s, 'small', ln, dx + 138, yy + 20 + j * 20, (230, 160, 160), 'tc')
        F.blit(s, 'tiny', '[Esc] cerrar', x0 + w_ - 24, y0 + h_ - 24, (150, 140, 130), 'tr')
        pygame.draw.circle(s, (240, 220, 170), pygame.mouse.get_pos(), 8, 1)
