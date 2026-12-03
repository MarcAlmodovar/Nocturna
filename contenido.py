# -*- coding: utf-8 -*-
"""Contenido desbloqueable: personajes nuevos, armas nuevas, formas de transformación, aspectos y reliquias."""


def A(**k):
    return k


# ================================================================ personajes nuevos
NEW_CHARS = {
    'licantropa': dict(
        name='Licántropa', title='La Sangre de la Luna', hp=135, st=110, spd=214,
        col=(96, 74, 62), col2=(205, 205, 225), weapon='punos', icon='lobo',
        passive=('Instinto', 'Tus golpes provocan sangrado. Si pasas 4 s sin recibir daño, regeneras un 2% de vida por segundo.'),
        skill=('Aullido', 'Aterroriza a los enemigos cercanos (quedan paralizados 1.5 s) y ganas +30% de velocidad 5 s.', 9.0),
        ult=('Forma de bestia', 'Te transformas en un lobo gigante durante 14 s: zarpazos frenéticos, abalanzarte y desgarro giratorio. '
                                '+30% de velocidad y -30% de daño recibido.')),
    'dracona': dict(
        name='Dracónida', title='Heredera del Último Dragón', hp=128, st=100, spd=200,
        col=(150, 56, 40), col2=(250, 190, 80), weapon='lanza', icon='dragon',
        passive=('Escamas ígneas', 'Inmune a quemaduras y a la lava. +25% de daño de fuego.'),
        skill=('Aliento ígneo', 'Escupes un torrente de fuego en cono durante 1.2 s.', 7.0),
        ult=('Ascensión dracónica', 'Te conviertes en dragón 12 s: vuelas sobre los peligros del suelo, escupes bolas de fuego, '
                                    'aliento continuo y picado ardiente.')),
    'cronomante': dict(
        name='Cronomante', title='El Reloj Roto', hp=96, st=110, spd=206,
        col=(60, 90, 120), col2=(230, 210, 140), weapon='chakram', icon='reloj',
        passive=('Paradoja', 'Tu habilidad [Q] se recarga un 25% más rápido. Cada 6 s tu siguiente golpe se repite un instante después.'),
        skill=('Rebobinar', 'Vuelves al lugar donde estabas hace 3 s y recuperas la vida que hayas perdido desde entonces.', 10.0),
        ult=('Tiempo detenido', 'Congelas el tiempo 5 s: enemigos y proyectiles cercanos quedan paralizados en el aire.')),
    'titiritera': dict(
        name='Titiritera', title='La Dama de los Hilos', hp=100, st=105, spd=208,
        col=(120, 50, 90), col2=(240, 200, 230), weapon='latigo', icon='hilos',
        passive=('Hilos invisibles', 'Los enemigos que golpeas quedan ralentizados un 30% durante 2 s.'),
        skill=('Marioneta', 'Enhebra al enemigo más cercano al cursor (no jefes): luchará a tu lado 14 s.', 9.0),
        ult=('Gran Títere', 'Invoca un títere gigante de madera y acero que aplasta a tus enemigos durante 22 s.')),
    'alquimista': dict(
        name='Alquimista', title='El Transmutador', hp=106, st=100, spd=200,
        col=(70, 110, 60), col2=(230, 200, 90), weapon='vara', icon='matraz',
        passive=('Destilación', 'Tus frascos curan un 40% más y te dan un efecto aleatorio: velocidad, fuerza o escudo.'),
        skill=('Frasco inestable', 'Lanzas un elixir al azar: fuego que arde, escarcha que congela, ponzoña que corroe o luz que cura.', 3.5),
        ult=('Gran Transmutación', 'Los enemigos normales cercanos se convierten en oro (mueren y sueltan el triple de runas). '
                                   'Élites y jefes sufren un daño enorme.')),
    'segador': dict(
        name='Segador', title='Pastor de Almas', hp=118, st=105, spd=210,
        col=(40, 36, 50), col2=(150, 240, 200), weapon='guadana', icon='calavera',
        passive=('Cosecha', 'Cada enemigo que matas te da un alma (máx. 20). Cada alma da +2% de daño. Las pierdes si caes.'),
        skill=('Liberar almas', 'Lanzas todas tus almas como espíritus que persiguen a los enemigos (mínimo 3).', 6.0),
        ult=('Forma espectral', 'Te vuelves un espectro 9 s: -50% daño recibido, +40% velocidad, 20% de robo de vida y '
                                'un arsenal de siegas y almas.')),
    'juglar': dict(
        name='Juglar', title='La Balada Eterna', hp=110, st=110, spd=212,
        col=(170, 60, 60), col2=(250, 220, 120), weapon='baraja', icon='nota',
        passive=('Melodía', 'Tú y los aliados cercanos tenéis +10% de daño y velocidad.'),
        skill=('Cambiar de canción', 'Alterna la canción: Guerra (+25% daño), Viento (+30% velocidad) o Vida (regeneración). Dura 10 s.', 4.0),
        ult=('Réquiem', 'Tres ondas de sonido que aturden y dañan a los enemigos y curan un 30% a los aliados.')),
}
NEW_CHAR_ORDER = list(NEW_CHARS)

NEW_TF = {
    'licantropa': ('Luna Llena', 'Mata 10 enemigos en forma de bestia', 10, 14),
    'dracona': ('Furia del Wyrm', 'Quema a 25 enemigos', 25, 12),
    'cronomante': ('Bucle Infinito', 'Usa 6 habilidades o definitivas', 6, 10),
    'titiritera': ('Maestra del Teatro', 'Ten 3 marionetas a la vez', 3, 14),
    'alquimista': ('Piedra Filosofal', 'Lanza 10 frascos', 10, 12),
    'segador': ('Ángel de la Muerte', 'Acumula 20 almas', 20, 10),
    'juglar': ('Gran Concierto', 'Cambia de canción 6 veces', 6, 14),
}
NEW_TF_DESC = {
    'licantropa': '+25% robo de vida y +30% de daño. Tu forma de bestia dura mientras dure el despertar.',
    'dracona': 'Todos tus golpes estallan en llamas.',
    'cronomante': 'Tu [Q] apenas tiene recarga y todos tus golpes se repiten.',
    'titiritera': 'Tus marionetas hacen el doble de daño y [Q] se recarga casi al instante.',
    'alquimista': 'Tu [Q] lanza los cuatro elixires a la vez.',
    'segador': 'Los enemigos por debajo del 20% de vida mueren al golpearlos.',
    'juglar': 'Las tres canciones suenan a la vez.',
}

# estilos visuales (para gfx.HUMAN_STYLES)
NEW_STYLES = {
    'licantropa': dict(head=(120, 96, 80), helm='orejas', cape=(70, 56, 48), fur=True),
    'dracona': dict(head=(170, 70, 50), helm='cuernos', cape=(130, 40, 30), pauldron=True, wings_d=True),
    'cronomante': dict(head=(210, 190, 160), helm='sombrero', cape=(40, 60, 90), robe=True, clock=True),
    'titiritera': dict(head=(240, 220, 225), helm='velo', cape=(90, 30, 70), robe=True, strings=True),
    'alquimista': dict(head=(200, 170, 130), helm='capucha', cape=(60, 90, 50), sash=(230, 200, 90), vials=True),
    'segador': dict(head=(230, 228, 220), helm='calavera', cape=(26, 22, 34), robe=True, wisps=True),
    'juglar': dict(head=(230, 190, 150), helm='sombrero', cape=(150, 40, 50), scarf=(250, 220, 120)),
}

# ================================================================ armas nuevas (desbloqueables)
NEW_WEAPONS = {
    'alabarda': dict(name='Alabarda', kind='melee', dmg=24, cd=0.62, st=15, kb=220, look='lanza', ext=True,
                     combo=[A(t='arc', rng=146, arc=120, cd=0.55, n='Tajo de asta'), A(t='thrust', rng=170, w=28, m=1.2, cd=0.55, n='Pica'),
                            A(t='spin', r=150, m=1.3, cd=0.8, n='Molino de guerra')],
                     heavy=A(t='yank', len=240, w=40, m=1.6, cd=0.9, st=22, n='Gancho de alabarda'),
                     art=A(t='uppercut', r=170, m=2.6, acd=8, st=24, n='Lanzamiento al cielo')),
    'nunchaku': dict(name='Nunchakus', kind='melee', dmg=9, cd=0.18, st=6, kb=60, look='mangual', ext=True,
                     combo=[A(t='multi', hits=3, iv=0.05, rng=70, arc=110, m=0.6, cd=0.26, n='Remolino'),
                            A(t='multi', hits=3, iv=0.05, rng=70, arc=110, m=0.6, cd=0.26, n='Remolino'),
                            A(t='spin', r=80, m=1.3, cd=0.4, n='Barrido de cadenas')],
                     heavy=A(t='dash', dist=240, m=2.2, cd=0.7, st=14, n='Embestida del dragón'),
                     art=A(t='whirl', r=96, dur=2.6, tick=0.1, m=0.5, acd=8, st=20, n='Tormenta de golpes')),
    'bumeran': dict(name='Bumerán', kind='ranged', dmg=15, cd=0.5, st=8, kb=90, look='chakram', ext=True,
                    combo=[A(t='boomerang', proj='bumeran', spd=640, dist=300, m=1.0, cd=0.45, n='Lanzamiento')],
                    heavy=A(t='boomerang', proj='bumeran', np=3, spread=0.6, spd=600, dist=320, m=1.0, cd=0.9, st=16, n='Trío'),
                    art=A(t='boomerang', proj='bumeran', np=10, spread=6.28, spd=560, dist=280, m=1.2, acd=9, st=22, n='Rosa de los vientos')),
    'arpon': dict(name='Arpón', kind='melee', dmg=19, cd=0.55, st=12, kb=150, look='lanza', ext=True, elem='hielo',
                  combo=[A(t='thrust', rng=150, w=26, cd=0.5, n='Arponazo'), A(t='thrust', rng=150, w=26, cd=0.5, n='Arponazo'),
                         A(t='yank', len=280, w=30, m=1.1, cd=0.7, n='Recoger el sedal')],
                  heavy=A(t='proj', proj='arpon', spd=1000, m=2.2, life=0.6, pierce=3, cd=0.9, st=18, n='Arpón arrojadizo'),
                  art=A(t='pull', r=320, m=2.2, acd=9, st=22, n='Remolino abisal')),
    'paves': dict(name='Pavés', kind='melee', dmg=20, cd=0.6, st=14, kb=300, look='rodela', ext=True, innate={'dr': 15},
                  combo=[A(t='bash', dist=110, m=1.0, cd=0.55, n='Empujón'), A(t='arc', rng=80, arc=140, cd=0.5, n='Canto del escudo')],
                  heavy=A(t='quake', cnt=2, m=1.4, cd=1.1, st=24, n='Clavar el pavés'),
                  art=A(t='reflect', dur=3.0, acd=9, n='Muralla viviente')),
    'abanicos': dict(name='Abanicos de guerra', kind='melee', dmg=13, cd=0.34, st=8, kb=110, look='cuchillos', ext=True,
                     combo=[A(t='wave', m=0.9, spd=760, life=0.4, w=26, np=1, cd=0.3, n='Ráfaga'),
                            A(t='wave', m=0.8, spd=760, life=0.4, w=26, np=2, spread=0.3, cd=0.34, n='Doble ráfaga')],
                     heavy=A(t='wave', m=1.0, spd=700, life=0.5, w=30, np=5, spread=1.1, cd=0.8, st=16, n='Abanico de cuchillas'),
                     art=A(t='field', kind='tornado', at='aim', r=170, dur=4.0, dps=0.9, pull=1, acd=10, st=22, n='Tornado')),
    'arcabuz': dict(name='Arcabuz', kind='ranged', dmg=40, cd=1.0, st=8, kb=260, look='ballesta', ext=True,
                    combo=[A(t='proj', proj='bala', spd=1500, m=1.0, life=0.6, pierce=2, cd=0.95, n='Disparo')],
                    heavy=A(t='proj', proj='perdigon', np=7, spread=0.6, spd=1000, m=0.45, life=0.32, cd=1.2, st=18, n='Escopetazo'),
                    art=A(t='mines', np=5, m=2.2, acd=12, st=20, n='Barriles de pólvora')),
    'campana': dict(name='Campana del Juicio', kind='melee', dmg=27, cd=0.8, st=18, kb=260, look='martillo', ext=True, elem='sagrado',
                    combo=[A(t='slam', off=64, aoe=96, m=1.1, cd=0.75, n='Tañido'), A(t='slam', off=64, aoe=96, m=1.1, cd=0.75, n='Tañido')],
                    heavy=A(t='quake', cnt=3, m=1.1, cd=1.2, st=26, n='Repique'),
                    art=A(t='strikes', np=7, r=95, m=2.2, acd=10, st=24, n='Campanadas del cielo')),
    'serpentina': dict(name='Espada serpiente', kind='melee', dmg=17, cd=0.45, st=11, kb=120, look='espada', ext=True, elem='veneno',
                       combo=[A(t='arc', rng=92, arc=120, cd=0.4, n='Corte'), A(t='yank', len=260, w=26, m=1.1, cd=0.55, n='Látigo de acero')],
                       heavy=A(t='thrust', rng=260, w=22, m=1.8, cd=0.9, st=18, n='Mordisco de la serpiente'),
                       art=A(t='whirl', r=210, dur=1.4, tick=0.14, m=0.6, acd=9, st=22, n='Nido de víboras')),
    'orbes': dict(name='Orbes arcanos', kind='ranged', dmg=14, cd=0.4, st=7, kb=70, look='sello', ext=True,
                  combo=[A(t='proj', proj='orbe', spd=620, m=1.0, life=1.3, homing=3.0, cd=0.36, n='Orbe buscador')],
                  heavy=A(t='beam', len=420, w=26, dur=0.7, tick=0.1, m=0.6, cd=1.0, st=16, n='Rayo arcano'),
                  art=A(t='orbit', np=6, r=90, dur=10, m=0.8, vis='orbe', acd=14, n='Satélites')),
    'guanteletes': dict(name='Guanteletes de magma', kind='melee', dmg=14, cd=0.26, st=8, kb=110, look='punos', ext=True, elem='fuego',
                        combo=[A(t='arc', rng=58, arc=90, cd=0.22, trail='fuego', n='Puño ardiente'),
                               A(t='arc', rng=58, arc=90, dir=-1, cd=0.22, trail='fuego', n='Puño ardiente'),
                               A(t='uppercut', r=90, m=1.5, cd=0.5, n='Erupción')],
                        heavy=A(t='quake', cnt=2, m=1.2, cd=1.0, st=20, n='Suelo de lava'),
                        art=A(t='field', kind='fuego', at='follow', r=120, dur=7.0, dps=1.0, acd=12, st=22, n='Aura de magma')),
    'hoces': dict(name='Hoces gemelas', kind='melee', dmg=12, cd=0.24, st=7, kb=70, look='daga', ext=True, elem='sangrado', crit=0.12,
                  combo=[A(t='arc', rng=78, arc=220, cd=0.22, n='Siega'), A(t='arc', rng=78, arc=220, dir=-1, cd=0.22, n='Siega'),
                         A(t='spin', r=92, m=1.2, cd=0.42, n='Torbellino')],
                  heavy=A(t='boomerang', proj='hoz', np=2, spread=0.5, spd=640, dist=300, m=1.3, cd=0.8, st=14, n='Hoces voladoras'),
                  art=A(t='omnislash', hits=7, r=400, m=1.4, acd=12, st=24, n='Danza de la siega')),
    'tridente': dict(name='Tridente abisal', kind='melee', dmg=21, cd=0.55, st=13, kb=180, look='lanza', ext=True, elem='hielo',
                     combo=[A(t='thrust', rng=140, w=56, cd=0.5, n='Triple punta'), A(t='thrust', rng=140, w=56, cd=0.5, n='Triple punta'),
                            A(t='arc', rng=130, arc=160, m=1.2, cd=0.62, n='Ola')],
                     heavy=A(t='icefan', lines=3, cnt=8, sp=46, r=36, m=1.4, cd=1.0, st=22, n='Mareas heladas'),
                     art=A(t='field', kind='remolino', at='aim', r=200, dur=4.5, dps=0.8, pull=1, acd=11, st=24, n='Maelstrom')),
    'baraja': dict(name='Baraja del Destino', kind='ranged', dmg=11, cd=0.32, st=6, kb=60, look='tomo', ext=True,
                   combo=[A(t='proj', proj='carta', np=3, spread=0.3, spd=900, m=0.8, life=0.7, cd=0.3, n='Abanico de naipes')],
                   heavy=A(t='proj', proj='carta', np=8, spread=1.4, spd=820, m=0.7, life=0.9, homing=1.5, cd=0.8, st=14, n='Mano ganadora'),
                   art=A(t='meteors', np=8, r=75, spread=190, delay=0.7, iv=0.1, m=2.0, acd=10, st=22, n='As de picas')),
}
NEW_WEAPON_NAMES = {
    'alabarda': ['Alabarda', 'Bisarma', 'Partesana'], 'nunchaku': ['Nunchakus', 'Mayales gemelos'], 'bumeran': ['Bumerán', 'Kylie'],
    'arpon': ['Arpón', 'Arpón ballenero'], 'paves': ['Pavés', 'Escudo de torre'], 'abanicos': ['Abanicos de guerra', 'Tessen'],
    'arcabuz': ['Arcabuz', 'Trabuco', 'Mosquete'], 'campana': ['Campana sagrada', 'Esquila del templo'],
    'serpentina': ['Espada serpiente', 'Urumi'], 'orbes': ['Orbes arcanos', 'Esferas rúnicas'], 'guanteletes': ['Guanteletes de magma', 'Puños de forja'],
    'hoces': ['Hoces gemelas', 'Kamas'], 'tridente': ['Tridente abisal', 'Fuscina'], 'baraja': ['Baraja del destino', 'Naipes afilados'],
}
NEW_LEGENDARY = {
    'alabarda': ['Alabarda del Rey Caído'], 'nunchaku': ['Cadenas del Dragón de Jade'], 'bumeran': ['Bumerán del Viento del Sur'],
    'arpon': ['Arpón del Leviatán'], 'paves': ['Muro de los Mil Asedios'], 'abanicos': ['Alas de la Emperatriz'], 'arcabuz': ['Trueno de Pólvora Negra'],
    'campana': ['Campana del Fin de los Días'], 'serpentina': ['Colmillo de Jörmungandr'], 'orbes': ['Constelación Cautiva'],
    'guanteletes': ['Puños del Volcán Durmiente'], 'hoces': ['Hoces de la Cosecha Roja'], 'tridente': ['Tridente del Mar sin Fondo'],
    'baraja': ['Baraja de la Muerte Sonriente'],
}

# formas de transformación (armas especiales que sustituyen a la tuya mientras dura la definitiva)
FORM_WEAPONS = {
    'f_bestia': dict(name='Forma de bestia', kind='melee', dmg=30, cd=0.28, st=6, kb=160, form=True, elem='sangrado', look='punos',
                     combo=[A(t='arc', rng=92, arc=150, cd=0.24, n='Zarpazo'), A(t='arc', rng=92, arc=150, dir=-1, cd=0.24, n='Zarpazo'),
                            A(t='multi', hits=4, iv=0.05, rng=98, arc=130, m=0.6, cd=0.4, n='Frenesí')],
                     heavy=A(t='leap', dist=320, aoe=130, m=2.0, cd=0.8, st=12, n='Abalanzarse'),
                     art=A(t='whirl', r=130, dur=1.6, tick=0.15, m=0.6, acd=6, st=12, n='Desgarro giratorio')),
    'f_dragon': dict(name='Forma de dragón', kind='ranged', dmg=26, cd=0.34, st=4, kb=150, form=True, elem='fuego', look='baston',
                     combo=[A(t='proj', proj='bolafuego', spd=720, m=1.2, life=1.0, boom=80, cd=0.32, n='Bola de fuego')],
                     heavy=A(t='cone', np=6, spread=0.32, spd=560, life=0.55, m=0.3, cd=0.1, st=3, n='Aliento'),
                     art=A(t='leap', dist=360, aoe=180, m=2.8, acd=6, st=10, n='Picado ígneo')),
    'f_espectro': dict(name='Forma espectral', kind='melee', dmg=24, cd=0.36, st=5, kb=140, form=True, elem='', look='guadana',
                       combo=[A(t='arc', rng=118, arc=220, cd=0.32, n='Siega espectral'), A(t='arc', rng=118, arc=220, dir=-1, cd=0.32, n='Siega'),
                              A(t='spin', r=136, m=1.3, cd=0.5, n='Remolino de almas')],
                       heavy=A(t='wave', m=1.3, spd=620, life=0.6, w=40, np=3, spread=0.5, cd=0.7, st=10, n='Almas cortantes'),
                       art=A(t='blink', r=420, m=3.0, acd=4, st=8, n='Paso del más allá')),
}

# ================================================================ desbloqueos
# Coste en Ecos o logro (clave del logro). Lo que no aparece está desbloqueado desde el principio.
WEAPON_UNLOCK = {
    'alabarda': 400, 'nunchaku': 350, 'bumeran': 350, 'arpon': 450, 'paves': 450, 'abanicos': 500, 'arcabuz': ('pesadillas',),
    'campana': 600, 'serpentina': 550, 'orbes': 500, 'guanteletes': 650, 'hoces': ('carnicero',), 'tridente': 700, 'baraja': ('juglar_u',),
}

# ================================================================ aspectos
# Cada aspecto cambia colores, casco, capa y añade un aura propia. 'cost' en Ecos o 'ach' (logro).
_S = []


def _sk(sid, char, name, col, col2, cost=0, ach=None, aura='', **style):
    _S.append(dict(id=sid, char=char, name=name, col=col, col2=col2, cost=cost, ach=ach, aura=aura, style=style))


_sk('van_obsidiana', 'vanguardia', 'Paladín de Obsidiana', (40, 36, 48), (200, 90, 255), 300, aura='sombras', helm='yelmo', cape=(30, 20, 50),
    head=(60, 50, 80))
_sk('van_sol', 'vanguardia', 'Guardián del Alba', (220, 190, 110), (255, 250, 220), 500, aura='chispas', helm='halo', cape=(240, 230, 200),
    head=(250, 230, 160), wings=True)
_sk('van_vikingo', 'vanguardia', 'Jarl del Norte', (110, 80, 60), (210, 210, 220), 0, ach='superviviente', aura='nieve', helm='cuernos',
    cape=(60, 80, 120), fur=True)
_sk('caz_invierno', 'cazadora', 'Acechadora Invernal', (200, 215, 230), (130, 200, 255), 300, aura='nieve', helm='capucha', cape=(220, 230, 240),
    head=(230, 240, 250))
_sk('caz_noche', 'cazadora', 'Ojo de la Noche', (40, 30, 60), (200, 80, 255), 450, aura='estrellas', helm='velo', cape=(30, 20, 50))
_sk('caz_elfa', 'cazadora', 'Ranger de las Hojas', (90, 150, 70), (240, 210, 100), 0, ach='cazador', aura='hojas', helm='orejas',
    cape=(70, 120, 50), quiver=True)
_sk('pir_azul', 'piromante', 'Llama Azul', (40, 70, 160), (120, 200, 255), 400, aura='llamas_azules', helm='sombrero', cape=(30, 50, 130),
    robe=True, head=(60, 90, 180))
_sk('pir_ceniza', 'piromante', 'Señora de la Ceniza', (60, 56, 56), (255, 120, 40), 500, aura='ceniza', helm='capucha', cape=(40, 36, 36), robe=True)
_sk('pir_reina', 'piromante', 'Reina del Volcán', (180, 40, 20), (255, 210, 90), 0, ach='eclipse', aura='llamas', helm='corona', cape=(140, 20, 10),
    robe=True, wings=True)
_sk('som_carmesi', 'sombra', 'Hoja Carmesí', (120, 20, 30), (255, 60, 80), 350, aura='sangre', helm='capucha', cape=(80, 10, 20), scarf=(255, 40, 60))
_sk('som_fantasma', 'sombra', 'Fantasma Blanco', (220, 220, 230), (150, 200, 255), 450, aura='nieve', helm='velo', cape=(230, 230, 240),
    scarf=(160, 200, 255), ghost=True)
_sk('som_ninja', 'sombra', 'Shinobi del Vacío', (30, 30, 40), (170, 80, 255), 0, ach='invicto', aura='sombras', helm='capucha', cape=(20, 20, 30),
    scarf=(170, 80, 255))
_sk('ber_oso', 'berserker', 'Piel de Oso', (90, 60, 40), (170, 130, 90), 350, aura='ceniza', helm='orejas', fur=True, cape=(80, 56, 36))
_sk('ber_sangre', 'berserker', 'Rey de Sangre', (130, 20, 20), (255, 80, 60), 500, aura='sangre', helm='corona', fur=True, cape=(90, 10, 10))
_sk('ber_hielo', 'berserker', 'Furia Glacial', (150, 190, 220), (220, 245, 255), 0, ach='dia3', aura='nieve', helm='cuernos', fur=True,
    cape=(110, 150, 190))
_sk('inv_bruja', 'invocadora', 'Bruja del Pantano', (60, 90, 50), (180, 240, 90), 350, aura='burbujas', helm='sombrero', robe=True, cape=(50, 70, 40))
_sk('inv_reina', 'invocadora', 'Reina de los Muertos', (40, 30, 50), (200, 255, 220), 550, aura='almas', helm='corona', robe=True, cape=(30, 20, 40))
_sk('inv_flor', 'invocadora', 'Sacerdotisa Florida', (230, 170, 200), (255, 240, 250), 0, ach='coleccionista', aura='petalos', helm='halo',
    robe=True, cape=(240, 200, 220))
_sk('tem_oni', 'tempestad', 'Oni del Trueno', (160, 40, 40), (255, 230, 90), 400, aura='chispas', helm='cuernos', cape=(120, 30, 30),
    sash=(250, 220, 90))
_sk('tem_monje', 'tempestad', 'Monje del Viento', (230, 220, 200), (130, 230, 200), 400, aura='hojas', helm='calvo', cape=(200, 190, 170),
    sash=(130, 230, 200))
_sk('tem_dios', 'tempestad', 'Avatar del Cielo', (60, 90, 200), (255, 255, 255), 0, ach='despertares', aura='chispas', helm='halo',
    cape=(40, 60, 180), wings=True)
_sk('gua_luna', 'guardiana', 'Guardiana Lunar', (150, 160, 210), (230, 240, 255), 400, aura='estrellas', helm='halo', robe=True, cape=(120, 130, 190))
_sk('gua_angel', 'guardiana', 'Serafín', (250, 245, 230), (255, 220, 120), 600, aura='plumas', helm='halo', robe=True, wings=True,
    cape=(255, 250, 235))
_sk('gua_oscura', 'guardiana', 'Inquisidora Caída', (50, 40, 50), (220, 60, 60), 0, ach='regicida', aura='sangre', helm='mitra', robe=True,
    cape=(40, 30, 40))
_sk('lic_blanca', 'licantropa', 'Loba Blanca', (220, 220, 230), (150, 210, 255), 400, aura='nieve', helm='orejas', fur=True, cape=(200, 200, 215))
_sk('lic_infernal', 'licantropa', 'Sabueso Infernal', (50, 20, 20), (255, 110, 30), 550, aura='llamas', helm='orejas', fur=True, cape=(40, 10, 10))
_sk('lic_lunar', 'licantropa', 'Hija del Eclipse', (40, 40, 70), (200, 160, 255), 0, ach='ojo', aura='estrellas', helm='orejas', fur=True,
    cape=(30, 30, 60))
_sk('dra_jade', 'dracona', 'Dragona de Jade', (40, 130, 90), (160, 255, 180), 450, aura='hojas', helm='cuernos', cape=(30, 100, 70), pauldron=True,
    wings_d=True)
_sk('dra_hielo', 'dracona', 'Wyrm de Escarcha', (150, 200, 230), (230, 250, 255), 550, aura='nieve', helm='cuernos', cape=(110, 160, 200),
    pauldron=True, wings_d=True)
_sk('dra_negra', 'dracona', 'Dragona del Abismo', (30, 26, 36), (190, 80, 255), 0, ach='senores', aura='sombras', helm='corona', cape=(20, 16, 30),
    pauldron=True, wings_d=True)
_sk('cro_dorado', 'cronomante', 'Relojero Dorado', (190, 150, 70), (255, 240, 180), 400, aura='engranajes', helm='sombrero', robe=True,
    cape=(150, 110, 50), clock=True)
_sk('cro_vacio', 'cronomante', 'Ecos del Vacío', (30, 20, 50), (120, 220, 255), 550, aura='estrellas', helm='capucha', robe=True,
    cape=(20, 10, 40), clock=True)
_sk('tit_payaso', 'titiritera', 'Arlequina', (200, 40, 60), (250, 250, 250), 400, aura='petalos', helm='sombrero', robe=True, cape=(30, 30, 30),
    strings=True)
_sk('tit_muneca', 'titiritera', 'Muñeca Rota', (230, 200, 210), (120, 220, 255), 550, aura='chispas', helm='velo', robe=True, cape=(200, 160, 180),
    strings=True)
_sk('alq_peste', 'alquimista', 'Doctor de la Peste', (30, 30, 30), (150, 230, 90), 400, aura='burbujas', helm='sombrero', cape=(20, 20, 20),
    vials=True)
_sk('alq_oro', 'alquimista', 'Señor del Oro', (220, 180, 60), (255, 250, 200), 600, aura='chispas', helm='corona', cape=(180, 140, 40),
    sash=(255, 240, 160), vials=True)
_sk('seg_dorado', 'segador', 'Parca Dorada', (200, 160, 60), (255, 240, 170), 450, aura='plumas', helm='calavera', robe=True, cape=(160, 120, 40))
_sk('seg_sangre', 'segador', 'Segador Carmesí', (100, 10, 20), (255, 60, 60), 550, aura='sangre', helm='calavera', robe=True, cape=(70, 0, 10),
    wisps=True)
_sk('jug_bufon', 'juglar', 'Bufón de la Corte', (120, 60, 160), (250, 220, 90), 350, aura='petalos', helm='sombrero', cape=(250, 200, 60),
    scarf=(120, 60, 160))
_sk('jug_sirena', 'juglar', 'Canto de Sirena', (60, 140, 170), (180, 250, 255), 500, aura='burbujas', helm='velo', cape=(40, 110, 140),
    scarf=(180, 250, 255))
SKINS = {d['id']: d for d in _S}

# ================================================================ reliquias
RELICS = {
    'fenix': dict(n='Pluma de Fénix', d='Una vez por día, al caer renaces entre llamas que arrasan todo a tu alrededor.', cost=900, col=(255, 140, 40)),
    'reloj': dict(n='Reloj de arena roto', d='Cada 25 s, los enemigos cercanos se congelan en el tiempo durante 2.5 s.', cost=700, col=(230, 210, 140)),
    'pacto': dict(n='Pacto de sangre', d='+45% de daño. No puedes beber frascos, pero cada enemigo que matas te cura un 6%.', cost=600,
                  col=(220, 30, 50)),
    'espejo': dict(n='Espejo de obsidiana', d='Los proyectiles enemigos tienen un 25% de rebotar contra quien los lanzó.', cost=650,
                   col=(150, 110, 200)),
    'semilla': dict(n='Semilla de tormenta', d='Cada 6.º golpe hace caer un rayo del cielo sobre tu objetivo.', cost=500, col=(250, 240, 110)),
    'totem': dict(n='Tótem de la manada', d='Un lobo espectral te acompaña siempre. Si muere, vuelve a los 25 s.', cost=800, col=(120, 230, 220)),
    'cadenas': dict(n='Cadenas del penitente', d='-35% de daño recibido y nada te empuja, pero eres un 15% más lento.', cost=550, col=(150, 150, 160)),
    'brujula': dict(n='Brújula del vacío', d='Al rodar dejas una explosión de sombra que daña a los enemigos.', cost=600, col=(170, 80, 255)),
    'moneda': dict(n='Moneda del avaro', d='Ganas el doble de runas, pero cada golpe que recibes te hace perder un 2% de ellas.', cost=400,
                   col=(255, 210, 90)),
    'lagrima': dict(n='Lágrima de luna', d='Tus frascos también curan a los aliados cercanos y te dan un escudo durante 4 s.', cost=500,
                    col=(180, 210, 255)),
    'calavera': dict(n='Calavera ardiente', d='Los enemigos que matas estallan en llamas.', cost=650, col=(255, 100, 40)),
    'pluma': dict(n='Pluma del viento', d='+20% de velocidad y rodar no gasta aguante.', cost=450, col=(200, 240, 230)),
    'grimorio': dict(n='Grimorio prohibido', d='Tu definitiva se carga el doble de rápido, pero usarla te cuesta un 20% de tu vida.', cost=700,
                     col=(140, 60, 200)),
    'ancla': dict(n='Ancla del gigante', d='Tus ataques fuertes liberan una onda de choque, pero atacas un 10% más lento.', cost=550,
                  col=(120, 140, 160)),
    'corona': dict(n='Corona del usurpador', d='Cada jefe derrotado en la expedición te da +6% de daño y +5% de vida.', cost=None, ach='matagigantes',
                   col=(240, 200, 90)),
    'ojo': dict(n='Ojo del abismo', d='+20% de probabilidad de crítico. Tus críticos ralentizan a los enemigos.', cost=None, ach='ojo',
                col=(70, 255, 200)),
    'cristal': dict(n='Corazón de cristal', d='-30% de vida máxima, pero cada 6 s un escudo de cristal bloquea el siguiente golpe.', cost=750,
                    col=(220, 160, 255)),
    'dado': dict(n='Dado del caos', d='Cada 15 s, un efecto al azar: furia, prisa, curación, invisibilidad o carga de definitiva.', cost=None,
                 ach='primera', col=(255, 255, 255)),
}
RELIC_ORDER = list(RELICS)
MAX_RELICS = 3
