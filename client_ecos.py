# -*- coding: utf-8 -*-
"""Modo historia: los ecos (2026-12-09, paso 6a; datos en ecos.py). Mixin de GameClient, todo del cliente.

Una mancha de luz azulada en el suelo de un sitio; con [E] se ve una escena corta del pasado: figuras fantasmales que
andan y hablan (subtítulos abajo) mientras el mundo se tiñe de azul. [E] otra vez, o alejarse, la corta. Los ecos vistos
se guardan con el mapa de la ranura (st_map['ecos']) y su mancha se queda más tenue.
"""
import math
import pygame
import gfx34
import mundo
import planos
import ecos as EC
from data import TILE
from client_prologo import _hair
from gfx import add_glow

W, H = 1280, 720
GHOST = (150, 200, 255)


def _style(look):
    st = dict(look)
    hair = st.pop('hair', None)
    if hair is not None and not st.get('helm'):
        st['hair_fn'] = _hair(hair, kerchief=st.get('kerchief'), braids=st.get('braids', False))
    return st


class EcosUI:
    def ec_all(self):
        """{clave: eco con sus puntos en píxeles} (se calcula una vez)."""
        if getattr(self, '_ec', None) is None:
            sites = {st['k']: st for st in mundo.plan().sites}
            out = {}
            for k, e in EC.ECOS.items():
                st = sites.get(e['site'])
                if st is None:
                    continue

                def P(pt, st=st):
                    if isinstance(pt[0], str):
                        mx, my = planos.find(st['plan'], pt[0])[0]
                        x, y = st['sx'] + mx + pt[1], st['sy'] + my + pt[2]
                    else:
                        x, y = st['x'] + pt[0], st['y'] + pt[1]
                    return x * TILE + TILE // 2, y * TILE + TILE // 2
                acts = {a: dict(d, pos=P(d['at']), style=_style(d['look'])) for a, d in e['actors'].items()}
                beats = [dict(b, mv={a: P(q) for a, q in b.get('mv', {}).items()}) for b in e['beats']]
                out[k] = dict(e, k=k, pos=P(e['at']), acts=acts, beats=beats, dur=sum(b['d'] for b in e['beats']))
            self._ec = out
        return self._ec

    def ec_seen(self):
        return set(self.st_map.get('ecos', [])) if hasattr(self, 'st_map') else set()

    # ------------------------------------------------------------ [E]
    def ec_near(self, x, y, rad=60):
        for e in self.ec_all().values():
            if (e['pos'][0] - x) ** 2 + (e['pos'][1] - y) ** 2 < rad * rad:
                return e
        return None

    def ec_prompt(self, x, y):
        if not self.story:
            return None
        if getattr(self, 'ec_play', None):
            return None                 # con [E] se corta, pero no tapa los subtítulos
        return '[E] Tocar el eco' if self.ec_near(x, y) else None

    def ec_key_e(self):
        if not self.story:
            return False
        if getattr(self, 'ec_play', None):
            self.ec_stop()
            return True
        e = self.ec_near(self.px, self.py)
        if e is None:
            return False
        self.ec_start(e)
        return True

    # ------------------------------------------------------------ reproducir
    def ec_start(self, e):
        acts = {a: dict(x=d['pos'][0], y=d['pos'][1], face=d.get('face', math.pi / 2), to=None, spd=0.0,
                        vis=0.0 if d.get('hidden') else 1.0, want=0.0 if d.get('hidden') else 1.0, moving=False)
                for a, d in e['acts'].items()}
        self.ec_play = dict(e=e, t=0.0, bi=-1, bt=0.0, acts=acts, say=None, fade=0.0)
        self.vc_dlg = None
        self.sfx.play('grace', 0.5)

    def ec_stop(self):
        p = self.ec_play
        self.ec_play = None
        if p and p['t'] > p['e']['dur'] * 0.6:
            seen = self.ec_seen()
            seen.add(p['e']['k'])
            self.st_map['ecos'] = sorted(seen)

    def ec_update(self, dt):
        p = getattr(self, 'ec_play', None)
        if not p:
            return
        e = p['e']
        if (self.px - e['pos'][0]) ** 2 + (self.py - e['pos'][1]) ** 2 > 750 ** 2:
            self.ec_stop()
            return
        p['t'] += dt
        p['bt'] -= dt
        p['fade'] = min(1.0, p['t'] / 1.2, max(0.0, (e['dur'] + 1.6 - p['t']) / 1.2))
        if p['bt'] <= 0:
            p['bi'] += 1
            if p['bi'] >= len(e['beats']):
                if p['t'] > e['dur'] + 1.6:
                    self.ec_stop()
                p['say'] = None
                p['bt'] = 0.1
                p['bi'] = len(e['beats'])
            else:
                self.ec_beat(p, e['beats'][p['bi']])
        for a, s in p['acts'].items():
            s['vis'] += max(-dt * 1.5, min(dt * 1.5, s['want'] - s['vis']))
            if s['to'] is None:
                s['moving'] = False
                continue
            dx, dy = s['to'][0] - s['x'], s['to'][1] - s['y']
            d = math.hypot(dx, dy)
            st = s['spd'] * dt
            if d <= st:
                s['x'], s['y'] = s['to']
                s['to'] = None
                s['moving'] = False
            else:
                s['x'] += dx / d * st
                s['y'] += dy / d * st
                s['face'] = math.atan2(dy, dx)
                s['moving'] = True
        # efectos que duran todo el beat
        b = e['beats'][p['bi']] if 0 <= p['bi'] < len(e['beats']) else {}
        fx = b.get('fx')
        R = self.rng
        x0, y0 = e['pos']
        if fx == 'fuego' and R.random() < dt * 30:
            self.parts.add(x0 + R.uniform(-8, 8), y0 - 30, R.uniform(-8, 8), R.uniform(-60, -30), 0.7, 4, (150, 210, 255), 1)
        elif fx == 'almas' and R.random() < dt * 14:
            tgt = next(iter(p['acts'].values()))
            a_ = R.uniform(0, math.tau)
            sx, sy = tgt['x'] + math.cos(a_) * 160, tgt['y'] - 20 + math.sin(a_) * 110
            self.parts.add(sx, sy, (tgt['x'] - sx) * 1.1, (tgt['y'] - 20 - sy) * 1.1, 0.9, 5, (200, 230, 255), 1)
        elif fx == 'humo' and R.random() < dt * 8:
            self.parts.add(x0 + R.uniform(-160, -60), y0 - 60, R.uniform(-5, 5), -25, 2.5, 7, (120, 140, 170), 0)
        elif fx == 'tiza' and R.random() < dt * 10:
            c = next(iter(p['acts'].values()))
            self.parts.add(c['x'] + R.uniform(-6, 6), c['y'] - 22, R.uniform(-10, 10), R.uniform(-10, 4), 0.5, 2, (230, 240, 255), 0)

    def ec_beat(self, p, b):
        p['bt'] = b['d']
        p['say'] = b.get('say')
        acts = p['acts']
        for a in b.get('show', ()):
            acts[a]['want'] = 1.0
        for a in b.get('hide', ()):
            acts[a]['want'] = 0.0
        for a, q in b.get('mv', {}).items():
            s = acts[a]
            d = math.hypot(q[0] - s['x'], q[1] - s['y'])
            s['to'] = q
            s['spd'] = max(55.0, d / max(0.5, b['d'] * 0.75))
        for a, f in b.get('face', {}).items():
            if isinstance(f, str):
                o = acts[f]
                acts[a]['face'] = math.atan2(o['y'] - acts[a]['y'], o['x'] - acts[a]['x'])
            else:
                acts[a]['face'] = f
        if b.get('fx') == 'cuervos' and hasattr(self, '_new_flock'):
            self.flocks.append(self._new_flock('crow', p['e']['pos'][0], p['e']['pos'][1]))

    # ------------------------------------------------------------ dibujo
    def ec_items(self, ox, oy):
        out = []
        seen = self.ec_seen()
        for e in self.ec_all().values():
            x, y = e['pos']
            if -80 < x - ox < W + 80 and -80 < y - oy < H + 80:
                out.append((y - 40, 4, (lambda s, ox_, oy_, li, gl, e=e, x=x, y=y: self.ec_draw_patch(s, e, x - ox_, y - oy_, gl,
                                                                                                       e['k'] in seen))))
        p = getattr(self, 'ec_play', None)
        if p:
            for a, st in p['acts'].items():
                if st['vis'] > 0.02:
                    out.append((st['y'], 4, (lambda s, ox_, oy_, li, gl, a=a, st=st: self.ec_draw_actor(s, p, a, st, ox_, oy_,
                                                                                                       gl))))
        return out

    def ec_draw_patch(self, s, e, x, y, glows, seen):
        t = self.t
        k = 0.45 if seen else 1.0
        if getattr(self, 'ec_play', None) and self.ec_play['e'] is e:
            k = 0.25
        for i in range(3):
            r = 16 + i * 9 + math.sin(t * 2 + i) * 3
            pygame.draw.ellipse(s, (120, 170, 230), (x - r, y - r * 0.45, r * 2, r * 0.9), 1)
        glows.append((e['pos'][0], e['pos'][1], 46 * k, (60, 110, 180)))
        for i in range(4):
            a = t * 1.3 + i * 1.57
            h = (t * 22 + i * 13) % 40
            add_glow(s, x + math.cos(a) * 12, y - h, 4 * k, (110, 170, 240))

    def ec_draw_actor(self, s, p, a, st, ox, oy, glows):
        d = p['e']['acts'][a]
        sc = d['style'].get('scale', 1.0)
        surf = pygame.Surface((90, 110), pygame.SRCALPHA)
        gfx34.draw_humanoid(surf, 45, 100, st['face'], d['style'].get('armc', (150, 150, 150)), d['style'].get('legc'),
                            '_ec_' + a, self.t, sc, None, None, False, st['moving'], None, styles={'_ec_' + a: d['style']})
        surf.fill((*GHOST, 255), special_flags=pygame.BLEND_RGBA_MULT)
        surf.fill((40, 60, 90, 0), special_flags=pygame.BLEND_RGBA_ADD)
        al = int(170 * st['vis'] * p['fade'] * (0.85 + 0.15 * math.sin(self.t * 3 + len(a))))
        surf.fill((255, 255, 255, al), special_flags=pygame.BLEND_RGBA_MULT)
        s.blit(surf, (st['x'] - ox - 45, st['y'] - oy - 100))
        glows.append((st['x'], st['y'] - 20, 26 * st['vis'] * p['fade'], (40, 70, 120)))

    def ec_draw_ui(self, s):
        """El tinte azul de la escena, su nombre y los subtítulos."""
        p = getattr(self, 'ec_play', None)
        if not p:
            return
        f = p['fade']
        tint = getattr(self, '_ec_tint', None)
        if tint is None:
            tint = self._ec_tint = pygame.Surface((W, H), pygame.SRCALPHA)
            tint.fill((30, 60, 110, 255))
        tint.set_alpha(int(52 * f))
        s.blit(tint, (0, 0))
        F = self.F
        if p['t'] < 4.0:
            a = int(255 * min(1.0, p['t'] / 0.8, (4.0 - p['t']) / 0.8))
            F.blit(s, 'small', 'ECO', W / 2, 92, (170, 210, 255), 'tc', alpha=a)
            F.blit(s, 'med', p['e']['name'], W / 2, 112, (220, 236, 255), 'tc', alpha=a)
        if p['say']:
            who, text = p['say']
            font = F.f['small']
            rows, cur = [], ''
            for wd in text.split():
                t_ = (cur + ' ' + wd).strip()
                if font.size(t_)[0] > 860 and cur:
                    rows.append(cur)
                    cur = wd
                else:
                    cur = t_
            rows.append(cur)
            y = H - 190 - 22 * len(rows)
            if who:
                F.blit(s, 'small', who, W / 2, y - 24, (170, 210, 255), 'tc')
            for i, r in enumerate(rows):
                F.blit(s, 'small', ('«' if i == 0 and who else '') + r + ('»' if i == len(rows) - 1 and who else ''),
                       W / 2, y + i * 22, (236, 244, 255) if who else (200, 214, 236), 'tc')
