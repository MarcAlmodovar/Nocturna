# -*- coding: utf-8 -*-
"""Modo historia: los vecinos de los pueblos y ciudades en el cliente (mixin de GameClient). Los datos están en vecinos.py.

Cada vecino recorre su ruta con su propio reloj (se para mientras hablas con él), se dibuja como una persona más (en el
mismo orden que las criaturas), dice frases sueltas en un bocadillo cuando pasas cerca y con [E] te habla: un cuadro
abajo con su nombre y lo que dice, letra a letra. Es todo del cliente: no hace falta el servidor para pasear y charlar.
"""
import math
import random
import pygame
import gfx34
import mundo
import planos
import vecinos as VC
from data import TILE, SOLID_TILES
import plantas
from client_prologo import _hair
from ui import panel

W, H = 1280, 720


def _resolve(pl, pt):
    """Punto de la ruta → píxel del mundo. pt: (x, y) del plano, 'marca' o (marca, dx, dy)."""
    rows = planos.PLANOS[pl['plan']]
    sx, sy = pl['x'] - len(rows[0]) // 2, pl['y'] - len(rows) // 2
    if isinstance(pt, str):
        x, y = planos.find(pl['plan'], pt)[0]
    elif isinstance(pt[0], str):
        x, y = planos.find(pl['plan'], pt[0])[0]
        x, y = x + pt[1], y + pt[2]
    else:
        x, y = pt
    return (sx + x) * TILE + TILE // 2, (sy + y) * TILE + TILE // 2


def build():
    """Lista de vecinos con su ruta ya en píxeles del mundo."""
    out = []
    for place, lst in VC.VECINOS.items():
        pl = mundo.PLACE_BY_KEY.get(place)
        if pl is None and place in plantas.FLOORS:          # una planta bajo el mundo (los calabozos del castillo...)
            x_, y_ = mundo.anchor(place)
            pl = dict(plan=plantas.FLOORS[place]['plan'], x=x_, y=y_)
        if pl is None and place in mundo.SITE_BY_KEY and place in planos.PLANOS:   # un sitio (el Recodo de Aldren)
            x_, y_ = mundo.anchor(place)
            pl = dict(plan=place, x=x_, y=y_)
        if pl is None:
            continue
        for d in lst:
            pts = [_resolve(pl, p) for p in d['route']]
            r = random.Random(hash(d['k']) & 0xffff)
            n = dict(d, place=place, pts=pts, i=0, dirn=1, seg_t=0.0, wait_t=r.uniform(0, 3), x=pts[0][0], y=pts[0][1],
                     face=math.pi / 2, moving=False, hold=0.0, talks=0, bub=None, bub_t=r.uniform(3, 12), r=r)
            st = dict(d['look'])
            hair = st.pop('hair', None)
            if st.get('veil'):                           # Ébano (client_ebano.py): velo de encaje y máscara de cera
                from client_ebano import veil_hair
                st['hair_fn'] = veil_hair(hair, st['veil'], st.get('mask', (236, 226, 196)))
            elif hair is not None and not st.get('helm'):
                st['hair_fn'] = _hair(hair, kerchief=st.get('kerchief'), braids=st.get('braids', False))
            n['style'] = st
            out.append(n)
    for d in VC.VIAJEROS:                    # los viajeros de los caminos (paso 5b)
        pts = _road_pts(*d['road'])
        if pts and d.get('hasta'):           # se da la vuelta antes de la arena de un jefe (Bernarda, ante la tormenta)
            import jefes
            a = jefes.ARENAS[d['hasta']]
            cut = next((i for i, (x, y) in enumerate(pts) if math.hypot(x - a['x'], y - a['y']) < a['r'] + 260), len(pts))
            pts = pts[:cut]
        if not pts or len(pts) < 2:
            continue
        r = random.Random(hash(d['k']) & 0xffff)
        i = max(0, min(len(pts) - 2, int(d.get('at', 0) * (len(pts) - 1))))
        n = dict(d, place=None, pts=pts, i=i, dirn=1, seg_t=0.0, wait_t=0.0, x=pts[i][0], y=pts[i][1], face=0.0, moving=False,
                 hold=0.0, talks=0, bub=None, bub_t=r.uniform(3, 12), r=r, wait_mid=(0, 0))
        st = dict(d['look'])
        hair = st.pop('hair', None)
        if hair is not None and not st.get('helm'):
            st['hair_fn'] = _hair(hair, kerchief=st.get('kerchief'), braids=st.get('braids', False))
        n['style'] = st
        out.append(n)
    return out


def _road_pts(a, b):
    """El camino a–b de mundo.ROADS en píxeles, partido en tramos cortos (para que anden por encima de él)."""
    P = mundo.plan()
    for (ra, rb, _), pts in zip(P.road_info, P.roads):
        if {ra, rb} == {a, b}:
            break
    else:
        return None
    if ra != a:
        pts = pts[::-1]
    pts = mundo.road_inside(pts)               # mundo lineal: solo el tramo que queda dentro de las zonas
    if len(pts) < 2:
        return None

    def town(x, y):              # dentro del plano de un pueblo o de un sitio: ahí el viajero ya ha llegado
        for q in mundo.PLACES:
            rows = planos.PLANOS[q['plan']]
            if abs(x - q['x']) < len(rows[0]) / 2 + 3 and abs(y - q['y']) < len(rows) / 2 + 3:
                return True
        for st in P.sites:
            if st['sx'] - 2 <= x < st['sx'] + st['w'] + 2 and st['sy'] - 2 <= y < st['sy'] + st['h'] + 2:
                return True
        return False
    fine = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 2))
        fine += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    fine.append(pts[-1])
    # el tramo libre más largo (de pueblo a pueblo, o hasta el sitio que corta el camino)
    best, cur = (0, 0), None
    for i in range(len(fine) + 1):
        if i < len(fine) and not town(*fine[i]):
            cur = i if cur is None else cur
        elif cur is not None:
            if i - cur > best[1] - best[0]:
                best = (cur, i)
            cur = None
    if best[1] - best[0] < 2:
        return None
    pts = fine[best[0]:best[1]][::3] + [fine[best[1] - 1]]
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 6))
        for k in range(n):
            out.append(((x0 + (x1 - x0) * k / n) * TILE + TILE // 2, (y0 + (y1 - y0) * k / n) * TILE + TILE // 2))
    out.append((pts[-1][0] * TILE + TILE // 2, pts[-1][1] * TILE + TILE // 2))
    return out


def line_time(text):
    return 2.6 + len(text) * 0.05


class VecinosUI:
    def vc_ui_init(self):
        self.vc = None              # se construye la primera vez que hace falta
        self.vc_dlg = None          # {'n', 'text', 't', 'dur'}

    def vc_all(self):
        if self.vc is None:
            self.vc = build()
        if not self.story:
            return self.vc
        return [n for n in self.vc if self.vc_shown(n)]     # algunos solo están en ciertos momentos de la historia

    def vc_update(self, dt):
        if not self.story:
            return
        px, py = self.px, self.py
        for n in self.vc_all():
            # los lejanos no se mueven (no se ven); así no cuesta nada tener muchos. Los viajeros sí: van de camino
            if (abs(n['x'] - px) > 2200 or abs(n['y'] - py) > 1600) and not n.get('road'):
                continue
            if n['hold'] > 0:
                n['hold'] -= dt
                n['moving'] = False
                n['face'] = math.atan2(py - n['y'], px - n['x'])
                continue
            pts = n['pts']
            if len(pts) < 2:
                n['moving'] = False
                d2 = (px - n['x']) ** 2 + (py - n['y']) ** 2
                if d2 < 200 ** 2:
                    n['face'] = math.atan2(py - n['y'], px - n['x'])
                continue
            if n['wait_t'] > 0:
                n['wait_t'] -= dt
                n['moving'] = False
                continue
            j = n['i'] + n['dirn']
            if n.get('loop'):
                j %= len(pts)
            elif not 0 <= j < len(pts):
                n['dirn'] = -n['dirn']
                j = n['i'] + n['dirn']
            tx, ty = pts[j]
            dx, dy = tx - n['x'], ty - n['y']
            dist = math.hypot(dx, dy)
            step = n.get('speed', 52) * dt
            if dist <= step:
                n['x'], n['y'] = tx, ty
                n['i'] = j
                w0, w1 = n.get('wait', (1, 3)) if 'wait_mid' not in n or j in (0, len(pts) - 1) else n['wait_mid']
                n['wait_t'] = n['r'].uniform(w0, w1)
            else:
                n['x'] += dx / dist * step
                n['y'] += dy / dist * step
                n['face'] = math.atan2(dy, dx)
                n['moving'] = True
            # frases sueltas al pasar cerca
        for n in self.vc_all():
            if not n.get('amb'):
                continue
            if n['bub'] is not None:
                n['bub'][1] -= dt
                if n['bub'][1] <= 0:
                    n['bub'] = None
                continue
            if (n['x'] - px) ** 2 + (n['y'] - py) ** 2 > 260 ** 2:
                continue
            n['bub_t'] -= dt
            if n['bub_t'] <= 0:
                n['bub_t'] = n['r'].uniform(9, 18)
                txt = n['r'].choice(n['amb'])
                n['bub'] = [txt, line_time(txt)]
        # el diálogo se cierra solo o si te alejas
        if self.vc_dlg:
            d = self.vc_dlg
            d['t'] += dt
            n = d['n']
            if d['t'] > d['dur'] or (n['x'] - px) ** 2 + (n['y'] - py) ** 2 > 190 ** 2:
                self.vc_dlg = None

    def vc_near(self, x, y, rad=70):
        best, bd = None, rad * rad
        for n in self.vc_all():
            d2 = (n['x'] - x) ** 2 + (n['y'] - y) ** 2
            if d2 < bd:
                best, bd = n, d2
        return best

    def vc_prompt(self, x, y):
        if not self.story:
            return None
        n = self.vc_near(x, y)
        if n is None:
            return None
        if self.vc_dlg and self.vc_dlg['n'] is n:
            return '[E] Seguir hablando' if n['talks'] < len(n['lines']) else None
        return f"[E] Hablar con {n['name']}"

    def vc_talk(self):
        """[E] cerca de un vecino: dice la siguiente frase. Devuelve True si había alguien con quien hablar."""
        if not self.story:
            return False
        n = self.vc_near(self.px, self.py)
        if n is None:
            return False
        lines = self.mol_lines(n)
        i = n['talks'] if n['talks'] < len(lines) else 1 + (n['talks'] - 1) % max(1, len(lines) - 1) if len(lines) > 1 else 0
        n['talks'] += 1
        text = lines[i]
        n['hold'] = line_time(text) + 2.0
        n['bub'] = None
        self.vc_dlg = {'n': n, 'text': text, 't': 0.0, 'dur': line_time(text) + 1.5, 'opt': self.a2_vc_option(n) or self.de_vc_option(n) or self.mol_vc_option(n) or self.eb_vc_option(n) or self.ca_vc_option(n)}
        if self.vc_dlg['opt']:
            self.vc_dlg['dur'] += 4.0
        self.sfx.play('ui', 0.4)
        return True

    # ------------------------------------------------------------------ dibujo
    def vc_items(self, ox, oy):
        out = []
        if not self.story:
            return out
        for n in self.vc_all():
            if -60 < n['x'] - ox < W + 60 and -30 < n['y'] - oy < H + 120:
                out.append((n['y'], 4, (lambda s, ox_, oy_, li, gl, n=n: self.vc_draw(s, n, ox_, oy_))))
        return out

    def vc_draw(self, s, n, ox, oy):
        x, y = n['x'] - ox, n['y'] - oy
        st = n['style']
        sc = st.get('scale', 1.0)
        col = st.get('armc', (120, 110, 100))
        gfx34.draw_humanoid(s, x, y, n['face'], col, st.get('legc'), '_v_' + n['k'], self.t + (hash(n['k']) % 7), sc, None, None,
                            False, n['moving'], None, styles={'_v_' + n['k']: st})
        if st.get('carry'):              # los estibadores llevan una caja al hombro
            bx, by = x - 2, y - 52 * sc + (abs(math.sin(self.t * 10)) * 1.2 if n['moving'] else 0)
            pygame.draw.rect(s, (120, 88, 54), (bx - 11, by - 10, 22, 16))
            pygame.draw.rect(s, (84, 60, 36), (bx - 11, by - 10, 22, 16), 2)
            pygame.draw.line(s, (84, 60, 36), (bx - 11, by - 2), (bx + 11, by - 2), 1)
        d2 = (n['x'] - self.px) ** 2 + (n['y'] - self.py) ** 2
        if d2 < 150 ** 2 and not (self.vc_dlg and self.vc_dlg['n'] is n):
            self.F.blit(s, 'tiny', n['name'], x, y - 64 * sc, (236, 224, 196), 'tc')
        if n['bub'] is not None:
            self.vc_bubble(s, n['bub'][0], x, y - 66 * sc - (12 if d2 < 150 ** 2 else 0), min(1.0, n['bub'][1] * 2))

    def vc_bubble(self, s, text, x, y, a=1.0):
        f = self.F.f['tiny']
        w_ = min(260, f.size(text)[0] + 14)
        words, rows, cur = text.split(), [], ''
        for wd in words:
            t = (cur + ' ' + wd).strip()
            if f.size(t)[0] > 246 and cur:
                rows.append(cur)
                cur = wd
            else:
                cur = t
        rows.append(cur)
        h_ = 6 + 15 * len(rows)
        b = pygame.Surface((w_, h_ + 8), pygame.SRCALPHA)
        pygame.draw.rect(b, (246, 238, 218, 230), (0, 0, w_, h_), border_radius=7)
        pygame.draw.rect(b, (60, 50, 40, 230), (0, 0, w_, h_), 1, border_radius=7)
        pygame.draw.polygon(b, (246, 238, 218, 230), [(w_ / 2 - 6, h_ - 1), (w_ / 2 + 6, h_ - 1), (w_ / 2, h_ + 7)])
        for i, row in enumerate(rows):
            self.F.blit(b, 'tiny', row, w_ / 2, 3 + i * 15, (40, 32, 26), 'tc')
        if a < 1:
            b.set_alpha(int(255 * a))
        s.blit(b, (x - w_ / 2, y - h_ - 8))

    def vc_draw_dlg(self, s):
        """Cuadro de diálogo abajo: nombre del vecino y su frase, letra a letra."""
        d = self.vc_dlg
        if not d:
            return
        n = d['n']
        text = d['text']
        shown = text[:int(d['t'] * 55)]
        f = self.F.f['ui']
        face = self.cf_img(self.cf_key(n), 112, 134) is not None      # la cara de quien habla (client_caras)
        tx = 18 + (128 if face else 0)
        rows, cur = [], ''
        for wd in shown.split(' '):
            t = (cur + ' ' + wd) if cur else wd
            if f.size(t)[0] > 840 - tx and cur:
                rows.append(cur)
                cur = wd
            else:
                cur = t
        rows.append(cur)
        opt = d.get('opt')
        two = opt is not None and opt[0] == 'a2' and len(opt) > 4
        bw, bh = 880, 44 + 24 * max(2, len(rows)) + (30 if opt else 0) + (26 if two else 0)
        if face:
            bh = max(bh, 158)
        bx, by = W / 2 - bw / 2, H - 236 - bh
        a = min(1.0, d['t'] * 5, (d['dur'] - d['t']) * 2.5)
        box = pygame.Surface((bw, bh), pygame.SRCALPHA)
        panel(box, (0, 0, bw, bh), 215)
        if face:
            self.cf_draw(box, n, 12, 12)
        self.F.blit(box, 'small', n['name'], tx, 10, (240, 210, 140))
        for i, row in enumerate(rows):
            self.F.blit(box, 'ui', row, tx, 34 + i * 24, (236, 228, 210))
        if opt:
            import casas as CA
            if opt[0] == 'a2':
                txt = '[1] ' + opt[2]
            elif opt[0] == 'mol':
                txt = '[1] «Iré a ver a Ruperto»'
            elif opt[0] == 'ebano':
                txt = '[1] «Canta para mí»   (subir de nivel)'
            elif opt[0] == 'buy':
                txt = f"[1] Comprar {CA.PLOTS[opt[1]]['name']}  —  {opt[2]} runas   (tienes {self.me.get('ru', 0)})"
            else:
                txt = '[1] Encargar cuartos para tu casa'
            from mando import PAD
            if PAD.used:
                txt = txt.replace('[1]', '[Y]')
            self.F.blit(box, 'ui', txt, tx, bh - 34 - (26 if two else 0), (255, 214, 120))
            if two:
                self.F.blit(box, 'ui', ('[LS] ' if PAD.used else '[2] ') + opt[4], tx, bh - 34, (255, 214, 120))
        box.set_alpha(int(255 * max(0.0, a)))
        s.blit(box, (bx, by))
