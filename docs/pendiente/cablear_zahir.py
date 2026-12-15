# -*- coding: utf-8 -*-
"""PENDIENTE (III-b, Zahir): conecta server_zahir.py y client_zahir.py con el resto del juego. SIN EJECUTAR NI PROBAR.

Se ejecuta UNA vez desde la carpeta del juego (python3 docs/pendiente/cablear_zahir.py); cambia los archivos y para si
algún trozo no aparece justo una vez (los anteriores ya quedan cambiados: git checkout para volver atrás). Después falta:
- la pieza D_STORM en gfx_pueblo.prop (un reguero de arena bajo; el muro lo dibuja client_zahir.zh_wall);
- la prueba t_zahir, y el dibujo del arma u_lanza_guia si no basta con look='lanza'.
Cuando esté hecho, este archivo se borra.
"""
import os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
def sub(f, *pairs):
    s=open(R+f).read()
    for a,b in pairs:
        assert s.count(a)==1, (f, s.count(a), a[:80])
        s=s.replace(a,b)
    open(R+f,'w').write(s)

# --- datos
sub('data.py',
 ("D_MELT, D_RIB_L, D_RIB_R, D_SKULL, D_DUNE = 74, 75, 76, 77, 78\n",
  "D_MELT, D_RIB_L, D_RIB_R, D_SKULL, D_DUNE = 74, 75, 76, 77, 78\nD_STORM = 79      # el muro de tormenta de la Garganta (III-b): no se pasa; lo que se ve lo dibuja client_zahir.py\n"),
 ("VILLAGE_DECOR |= {D_MELT, D_RIB_L, D_RIB_R, D_SKULL, D_DUNE}", "VILLAGE_DECOR |= {D_MELT, D_RIB_L, D_RIB_R, D_SKULL, D_DUNE, D_STORM}"),
 ("BOSSES['corvina'] = dict(", """# III-b: Zahir, el Jinete del Simún, en la Garganta, entre las dunas y Arena Eterna (jefes.ARENAS['garganta'], server_zahir.py)
BOSSES['zahir'] = dict(n='Zahir, el Jinete del Simún', t='El que mira las caras', hp=5000, dmg=28, spd=205, r=28,
                       shape='jefe_h', col=(170, 148, 112), col2=(44, 58, 104), elem='', atks=[], runes=9400,
                       story=True)
BOSSES['corvina'] = dict("""),
 ("""                     art=A(t='whirl', dur=1.2, r=132, tick=0.24, m=0.55, acd=10, st=20, n='Corona de velas')),
}""", """                     art=A(t='whirl', dur=1.2, r=132, tick=0.24, m=0.55, acd=10, st=20, n='Corona de velas')),
    # III-b: la lanza de Zahir, la que usaba para tantear las dunas y abrir camino a la caravana. Muy larga y ligera; el
    # arte es su carga, pero a pie.
    'u_lanza_guia': dict(name='Lanza del Guía', kind='melee', dmg=22, cd=0.5, st=13, kb=200, unique=True, story=True,
                         look='lanza', ucol=(206, 168, 104), elem='', upass='frenesi',
                         udesc='La lanza con la que Zahir tanteaba las dunas para que la caravana no pisara en falso. Lleva '
                               'atado un cordón rojo, de los que se ponen a los niños para no perderlos en una tormenta.',
                         combo=[A(t='thrust', rng=164, w=22, lunge=26, cd=0.46, n='Tantear la duna'),
                                A(t='arc', rng=148, arc=150, dir=-1, cd=0.5, n='Abrir camino'),
                                A(t='thrust', rng=172, w=26, m=1.35, lunge=60, cd=0.6, n='Lanzazo de jinete')],
                         heavy=A(t='thrust', rng=200, w=30, m=2.0, lunge=110, cd=0.9, st=22, n='A fondo'),
                         art=A(t='dash', dist=330, m=2.3, acd=8, st=18, n='Carga del Simún')),
}"""))
sub('gfx34.py', ("               (92, 84, 74), (112, 74, 44)),\n}", """               (92, 84, 74), (112, 74, 44)),
    # la yegua de Zahir: color de duna, la crin casi blanca de sol y la manta añil de los guías de caravanas
    'simun': ((190, 152, 100), (134, 98, 60), (236, 218, 176), (222, 190, 138), (120, 84, 60), (60, 46, 36),
              (44, 58, 104), (120, 56, 36)),
}"""))

# --- jefes.py
sub('jefes.py',
 ("    'molino': dict(name='Prado del Molino', boss='bestia'", """    # III-b: la Garganta del Simún, donde la vaguada de las dunas se estrecha antes de Arena Eterna. La tormenta no para
    # nunca; cuando Zahir te ve, se cierra en corro. Detrás, el muro de arena que tapa el paso (atajos.GATES['simun']).
    'garganta': dict(name='La Garganta del Simún', boss='zahir', at=('caravana_enterrada', -60, 77), r=800, close='simun',
                     story='El paso entre las dunas y la llanura de Arena Eterna. Hace treinta y cuatro años que sopla '
                           'el mismo viento. Dentro se oye trotar un caballo, siempre dando vueltas.'),
    'molino': dict(name='Prado del Molino', boss='bestia'"""),
 ("# los jefes que pelean en pareja: el primero manda", """# III-b: Zahir, el Jinete del Simún (HISTORIA.md 2.7). El mejor guía de caravanas del desierto. Llevaba doce niños para la
# escuela de gladiadores del Patrono y un cofre del Gremio con un Resquicio; uno de los niños era Hamid, su hijo. Rompió la
# jaula, lo mandó correr a los huesos del Costillar y abrió el cofre para que el viento parase a los demás. Los paró a todos
# y no ha parado. Busca la cara de un niño de catorce años en cada uno que pasa (server_zahir.py).
DEFS['zahir'] = dict(
    n='Zahir, el Jinete del Simún', t='El que mira las caras', hp=5000, dmg=55, spd=205, r=28, scale=1.5,
    runes=9400, p2=0.5, retreat=False,
    col=(170, 148, 112), col2=(44, 58, 104),
    say={'start': ['Para. Quiero verte la cara.', 'Nadie cruza hasta que yo lo encuentre.'],
         'p2': ['(Se baja el velo. Debajo no hay barba ni boca: hay arena, que se va con el viento.) ¡Sopla! ¡Que no pase nadie!',
                '¡Le pedí que no pasara nadie! ¡Y no pasa nadie! ¡¿Dónde está mi hijo?!'],
         'heal': ['Bebe. En el Pozo del Patrono te cobrarían por eso.', 'El agua no se bebe deprisa en el desierto.'],
         'mirar': ['Quieto. Déjame verte.', 'La cara. Enséñame la cara.', '¿Hamid?'],
         'no_eres': ['No eres tú.', 'No. Tú no silbas.', 'Tampoco.'],
         'simun': ['¡Cerrad los ojos, caravana!', '¡Agachaos! ¡Que viene!', '¡Viento!'],
         'caida': ['¡La yegua! ¡Sujetad la yegua!', 'A pie también sé el camino.', '(Escupe arena.) Treinta años sin pisar el suelo.'],
         'silba': ['(Silba tres notas.)'],
         'kill': ['No era. Que siga la caravana.', 'La arena te tapa mejor que una manta.'],
         'die': ['(Silba tres notas, y espera.) ...Ya no sopla. ¿Lo oyes, Hamid? Ya puedes mirar.']})

# los jefes que pelean en pareja: el primero manda"""),
 ("'ilse': 'nana', 'reina': 'marea'}", "'ilse': 'nana', 'reina': 'marea', 'zahir': 'simun'}"),
 ("    'reina': dict(\n        intro=[", """    'zahir': dict(
        intro=[(None, '(En medio de la tormenta, un hombre a caballo da vueltas, despacio. Lleva la cara tapada con un velo '
                      'añil, y en la lanza, atado, un cordón rojo de niño.)'),
               (None, 'Alto la caravana. Uno por uno. Que os vea la cara.'),
               (None, 'Tiene catorce años. Silba. Le dije que corriera a los huesos y que no mirase.'),
               (None, 'Tú tampoco. Nunca es ninguno. Pues de aquí no pasa nadie.')],
        lore='El mejor guía de caravanas del desierto. Abrió un cofre que no era suyo para que el viento parase a los que se '
             'llevaban a su hijo. Desde entonces es el viento el que guía.',
        epitaph='Zahir cae de rodillas, de cara al norte, hacia el Costillar, y el viento se para por primera vez en treinta '
                'y cuatro años. La yegua se acerca y le empuja el hombro con el hocico. Lo que queda de él es arena, y se va '
                'posando, muy despacio, sin que nadie la empuje. En la mano tenía medio silbato de caña.'),
    'reina': dict(
        intro=["""))

# --- servidor
sub('server_jefes.py',
 ("            self.rn_clear(b.arena)\n        b.x, b.y = getattr(b, 'home'", "            self.rn_clear(b.arena)\n        if b.kind == 'zahir':\n            self.zh_reset(b)\n        b.x, b.y = getattr(b, 'home'"),
 ("            self.rn_tick(b, dt)         # el remolino que tira y el agarre que ahoga (server_reina.py)\n",
  "            self.rn_tick(b, dt)         # el remolino que tira y el agarre que ahoga (server_reina.py)\n        elif b.kind == 'zahir':\n            self.zh_tick(b, dt)         # lo que aguanta a pie y las rachas de viento (server_zahir.py)\n"),
 ("            spd *= self.rn_speed(b)\n", "            spd *= self.rn_speed(b)\n        elif b.kind == 'zahir':\n            spd *= self.zh_speed(b)\n"),
 ("        ux, uy = dx / dist, dy / dist\n        if dist > 150:\n", "        ux, uy = dx / dist, dy / dist\n        if b.kind == 'zahir' and b.mount:\n            self.zh_ride(b, tgt, dist, dt)          # a caballo, da vueltas alrededor\n        elif dist > 150:\n"),
 ("            return self.j_choose_reina(b, tgt, dist, behind)         # (server_reina.py)\n", "            return self.j_choose_reina(b, tgt, dist, behind)         # (server_reina.py)\n        if b.kind == 'zahir':\n            return self.j_choose_zahir(b, tgt, dist, behind)         # (server_zahir.py)\n"),
 ("'daggers', 'marca', 'velas'} |", "'daggers', 'marca', 'velas', 'montar', 'mirar'} |"),
 ("        self.ev('shake', e.x, e.y, 18)\n", "        if e.kind == 'zahir':\n            self.zh_open()               # se para el viento: se abre el paso a Arena Eterna (server_zahir.py)\n        self.ev('shake', e.x, e.y, 18)\n"))
sub('server_d.py', ("                e.gen = None\n                e.hidden = False\n", "                e.gen = None\n                e.hidden = False\n                if e.kind == 'zahir' and hasattr(self, 'zh_fall'):\n                    self.zh_fall(e)              # se cae del caballo (server_zahir.py)\n"))
sub('server.py',
 ("from server_desierto import DesiertoMixin\n", "from server_desierto import DesiertoMixin\nfrom server_zahir import ZahirMixin\n"),
 ("AtajosMixin, DesiertoMixin):", "AtajosMixin, DesiertoMixin, ZahirMixin):"),
 ("10 if h.get('agua') else 7", "10 if h.get('agua') else 11 if h.get('arena') else 7"))
sub('server_story.py', ("            out.update(self.de_snap_me(p))\n", "            out.update(self.de_snap_me(p))\n            out.update(self.zh_snap_me(p))           # Zahir: montado o a pie (server_zahir.py)\n"))

# --- cliente
sub('client.py',
 ("from client_desierto import DesiertoUI  # noqa: E402\n", "from client_desierto import DesiertoUI  # noqa: E402\nfrom client_zahir import ZahirUI  # noqa: E402\n"),
 ("HundidaUI, DesiertoUI):", "HundidaUI, DesiertoUI, ZahirUI):"),
 ("        elif k == 'de':\n", "        elif k == 'zhciego':\n            self.zh_pev(pe)                       # arena en los ojos (client_zahir.py)\n        elif k == 'de':\n"),
 ("'rnond', 'rnahoga', 'rnmarea')) and", "'rnond', 'rnahoga', 'rnmarea') or k[:2] == 'zh') and"),
 ("            self.rn_draw_ground(self.alpha, ox, oy)      # las ondas y la marea del Salón del Trono (client_reina.py)\n", "            self.rn_draw_ground(self.alpha, ox, oy)      # las ondas y la marea del Salón del Trono (client_reina.py)\n            self.zh_draw_ground(self.alpha, ox, oy)      # por dónde va a cruzar el Simún (client_zahir.py)\n"),
 ("            items.extend(self.jf_dead_items(ox, oy))\n", "            items.extend(self.jf_dead_items(ox, oy))\n            items.extend(self.zh_items(ox, oy))         # la yegua suelta y el muro de tormenta (client_zahir.py)\n"),
 ("            self.jf_draw_fx(s, ox, oy)\n", "            self.jf_draw_fx(s, ox, oy)\n            self.zh_draw_storm(s)                        # la tormenta de la Garganta (client_zahir.py)\n"),
 ("                    col = (70, 170, 220)                                       # el agua de la Reina Ahogada\n", "                    col = (70, 170, 220)                                       # el agua de la Reina Ahogada\n                elif typ == 11:\n                    col = (230, 160, 70)                                       # la arena de Zahir\n"),
 ("                    self.rn_draw_water(A, x, y, sx, sy, r, prog, glows)              # client_reina.py\n", "                    self.rn_draw_water(A, x, y, sx, sy, r, prog, glows)              # client_reina.py\n                elif typ == 11:\n                    self.zh_draw_burst(A, x, y, sx, sy, r, prog)                     # client_zahir.py\n"),
 ("            if self.sg_draw_proj(s, kind, x, y, sx, sy, a, vx, vy, glows, lights):\n                continue\n", "            if self.sg_draw_proj(s, kind, x, y, sx, sy, a, vx, vy, glows, lights) or self.zh_draw_proj(s, kind, x, y, sx, sy, a, lights, glows):\n                continue\n"))
sub('client_jefes.py',
 ("BODY0 = (0, 0, 0, 0)\n", """# III-b, Zahir: la lanza en la derecha (a pie, la cimitarra); la izquierda, en las riendas
_I['zahir'] = ((0.8, 12, 2, 0.35, 0.5), (-0.4, 11, -2, 0.0, 0.0))
KF['zahir'] = dict(KF['gaspar'])
KF['zahir'].update({
    'stab_w': ((0.6, 9, 6, 0.08, 0.1), (-0.4, 10, 0, 0.0, 0.0), (-4, 2, 0, -0.1)),      # baja la lanza
    'stab_s': ((0.3, 20, 3, 0.0, 0.0), (-0.4, 10, 0, 0.0, 0.0), (7, 5, 0, 0)),           # ...y echado sobre el cuello
    'side_w': ((2.1, 13, 10, 2.4, 0.2), (-0.4, 10, 0, 0.0, 0.0), (-3, 0, 0, -0.3)),
    'side_s': ((-1.2, 22, 2, -1.5, 0.0), (-0.9, 9, 0, -0.6, 0.0), (6, 3, 0, 0.4)),
    'thr_w': ((2.0, 10, 22, 0.1, 0.1), (-0.3, 14, 6, 0.0, 0.0), (-5, 0, 0, -0.3)),       # la jabalina, por encima del hombro
    'thr_s': ((0.1, 24, 10, 0.0, 0.0), (-1.2, 9, 0, -0.6, 0.0), (7, 2, 0, 0.3)),
    'taunt': ((1.1, 12, 4, 0.7, 0.7), (-0.15, 18, 2, 0.0, 0.0), (9, 6, 0, 0)),           # se agacha a mirarte la cara
    'summon': ((0.5, 10, 28, 0.2, 1.0), (-0.3, 8, 16, 0.0, 0.4), (-4, 0, 0, 0)),         # levanta la lanza (o silba)
    'jump_w': ((0.7, 12, 12, 0.3, 0.6), (-0.3, 12, 4, 0.0, 0.0), (4, 2, 0, 0)),          # agarrado a la yegua en alto
    'jump_a': ((0.9, 12, 16, 0.5, 0.5), (-0.9, 12, 16, -0.5, 0.5), (4, 0, 34, 0)),
    'jump_s': ((0.3, 20, -2, 0.0, -0.3), (-0.3, 11, 0, 0.0, 0.0), (4, 6, 0, 0)),
    'back_w': ((1.3, 12, 2, 1.2, 0.2), (-0.3, 12, 0, 0.0, 0.0), (4, 3, 0, 0)),
    'back_s': ((1.5, 19, 4, 1.8, 0.0), (-0.3, 12, 0, 0.0, 0.0), (6, 4, 0, -0.3)),
    'spin_w': ((1.6, 14, 2, 1.6, 0.0), (-1.2, 10, 2, -1.0, 0.0), (0, 7, 0, 0)),
    'spin_s': ((1.6, 20, 0, 1.6, 0.0), (-1.6, 12, 0, -1.6, 0.0), (0, 7, 0, 0)),
})
BODY0 = (0, 0, 0, 0)
"""),
 ("GOLDL = (255, 222, 120)\n", """# Zahir: la túnica de guía, desteñida de sol, con la faja y la capa añiles; el turbante, el velo y los ojos van en
# client_zahir.zh_extra
STYLE['zahir'] = dict(helm='calvo', head=(92, 60, 42), skin=(92, 60, 42), eyes=(255, 214, 120), bw=1.2, shw=1.25, armw=1.25,
                      armc=(188, 166, 128), handc=(92, 60, 42), legc=(120, 100, 76), bootc=(70, 48, 34), cape=(38, 50, 92),
                      sash=(44, 58, 104), robe=False)
GOLDL = (255, 222, 120)
"""),
 ("        sty = dict(STYLE.get(kind, {}))\n", "        mounted = kind == 'zahir' and d[0] > 0 and self.zh_on()\n        if kind == 'zahir' and pose in ('gone', 'vanish', 'appear'):\n            self.zh_hide(s, v, sx, sy, k, pose, pp)\n            if pose == 'gone':\n                return                              # metido en la tormenta (client_zahir.py)\n        sty = dict(STYLE.get(kind, {}))\n"),
 ("        else:\n            beast_extra = None\n        if kind == 'ulric' and p2:", """        elif kind == 'zahir':                      # el turbante, el velo y los ojos de arena (client_zahir.py)
            up_ = 96 if mounted else 52
            beast_extra = lambda s_, x_, y_, hy, shy, dx, dy, kk, C: self.zh_extra(s_, x_, y_, hy, shy, dx, dy, kk, C, p2,
                                                                                   glows, v.x, v.y, up_)
        else:
            beast_extra = None
        if mounted:
            x, y = self.zh_seat(s, v, x, y, sx, sy, k, pose, pp, jump, flash)      # la yegua, debajo de él
        if kind == 'ulric' and p2:"""),
 ("        sty['wdraw'] = lambda s_, side, hand, a, kk, C: self.jf_weapon(s_, kind, side, hand, a, kk, C, pose, p2, glows)\n",
  "        sty['wdraw'] = lambda s_, side, hand, a, kk, C: self.jf_weapon(s_, kind, side, hand, a, kk, C, pose, p2, glows)\n        if kind == 'zahir':\n            sty['wdraw'] = lambda s_, side, hand, a, kk, C: self.zh_weapon(s_, side, hand, a, kk, C, pose, p2, mounted)\n"),
 ("                self.rn_dead_fx(d, t, k)                    # se le escurre el agua (client_reina.py)\n", "                self.rn_dead_fx(d, t, k)                    # se le escurre el agua (client_reina.py)\n            elif d['kind'] == 'zahir':\n                self.zh_dead_fx(d, t, k)                    # el viento se lo lleva en arena (client_zahir.py)\n"),
 ("            self.rn_barrier(s, sx, sy, i, h)              # una cortina de agua sobre la escalera (client_reina.py)\n", "            self.rn_barrier(s, sx, sy, i, h)              # una cortina de agua sobre la escalera (client_reina.py)\n        elif kind == 'simun':\n            self.zh_barrier(s, sx, sy, i, h)              # la tormenta se cierra en corro (client_zahir.py)\n"),
 ("        if k == 'jroots':\n", "        if k[:2] == 'zh':\n            return self.zh_ev(ev)                       # Zahir y el simún (client_zahir.py)\n        if k == 'jroots':\n"),
 ("        self.jf_dead_update(dt)\n", "        self.jf_dead_update(dt)\n        self.zh_update(dt)\n"),
 ("'hoguera': 'fire', 'cera': 'splash'}", "'hoguera': 'fire', 'cera': 'splash', 'simun': 'roar_big'}"))

# --- el muro de tormenta
sub('atajos.py',
 ("from data import D_BARS, D_FENCE_H, D_PORTCULLIS, D_STAKE,", "from data import D_BARS, D_FENCE_H, D_PORTCULLIS, D_STAKE, D_STORM,"),
 ("    # Las Lomas de Ceniza: la cadena que cierra", """    # La Garganta del Simún: la tormenta que abrió Zahir. No se abre a mano: se para cuando él cae (server_zahir.zh_open).
    'simun': dict(
        name='El muro del Simún', row=(1093, 4639), decor=D_STORM, need='jd:zahir', what='la tormenta',
        look=('El muro del Simún', 'Un muro de arena que sube hasta donde alcanza la vista y gira sin avanzar. Metes la mano '
              'y el viento te la devuelve. Dentro se oye silbar a alguien: tres notas, y luego espera.'),
        opened='El viento se para. Al fondo se ve la muralla de Arena Eterna'),
    # Las Lomas de Ceniza: la cadena que cierra"""))

# --- el alma, el hechizo y los requisitos
sub('magia.py',
 ("                              'momento, y vuelve.'),\n}", """                              'momento, y vuelve.'),
    'simun': dict(n='Silbido del Simún', school='h', fp=23, req={'int': 16}, sl=1, dmg=20, fam='lanza', elem='',
                  col=(220, 176, 100), mv=A(t='pdaggers', cnt=4, cd=0.95, pk='jabalina'), boss='zahir',
                  desc='Silbas y cuatro jabalinas de arena esperan en el aire a tu alrededor; luego salen, una detrás de otra, '
                       'contra lo que tengas delante.',
                  story='Zahir silbaba tres notas para que la yegua volviera y para que su hijo le contestara. La yegua volvía '
                        'siempre.'),
}"""),
 ("    'corvina': dict(n='Pluma de la Castellana'", """    'zahir': dict(n='Medio silbato', runes=5000, col=(220, 176, 100),
                  story='La mitad de un silbato de caña, gastado de los dientes. Solo suenan las tres primeras notas. El resto '
                        'de la canción lo tiene quien llevaba la otra mitad.',
                  opts=[('w', 'u_lanza_guia'), ('s', 'simun')]),
    'corvina': dict(n='Pluma de la Castellana'"""))
sub('armas_historia.py', ("UNIQUE_REQ = {", "UNIQUE_REQ = {'u_lanza_guia': dict(des=16, fue=12), "))
sub('personaje.py', ("'u_pala': dict(fue='A', fe='D'),", "'u_pala': dict(fue='A', fe='D'), 'u_lanza_guia': dict(des='B', fue='C'),"))

# --- cara
sub('caras.py',
 ("    # --- los jefes con cara de persona\n", """    # Zahir: lo que se le ve por encima del velo; la piel curtida, los ojos llenos de luz de arena, las cejas blancas de sol
    'zahir': _c('h', 66, face='Alargada', hair='Calvo', beard='Barba corta', eshape='Hundidos', esize=50, mexp=40, fwid=44,
                cheek=26, nose='Aguileña', brow='Pobladas', bags=85, eyes=(255, 214, 120), skin=(138, 94, 64),
                bcol=(214, 196, 160)),
    # --- los jefes con cara de persona
"""),
 ("'bastian', 'ilse', 'reina'}", "'bastian', 'ilse', 'reina', 'zahir'}"))
print('cableado')
