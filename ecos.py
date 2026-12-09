# -*- coding: utf-8 -*-
"""Los ecos del Acto I (2026-12-09, paso 6a; HISTORIA.md: «manchas de luz que, al tocarlas, reproducen una escena corta
del pasado con figuras fantasmales»). Los reproduce el cliente (client_ecos.py); no hace falta el servidor.

Cada eco está en un sitio (mundo.DESIGNED_SITES) y tiene:
  at      dónde está la mancha de luz
  actors  {clave: dict(look=aspecto de vecinos._look, at=punto, face=ángulo, scale)}
  beats   [dict(d=duración, say=(quién, texto), mv={actor: punto}, face={actor: ángulo o actor}, show=[...], hide=[...],
          fx=efecto)] en orden. Un actor anda hasta su punto durante el beat (a su paso, sin pasarse del beat).
Los puntos son (marca del plano, dx, dy) en casillas desde la marca, o (dx, dy) desde el centro del sitio.
Efectos: 'fuego' (una hoguera fantasma), 'almas' (luces que entran en alguien), 'cuervos', 'humo', 'tiza'.
"""
import math
from vecinos import _look, S1, S2, S3, S4

U, D, L, R = -math.pi / 2, math.pi / 2, math.pi, 0.0      # arriba, abajo, izquierda, derecha

SOLDADO = _look(S2, (112, 114, 124), (78, 80, 88), helm='yelmo')
CAPITAN = _look(S3, (112, 114, 124), (78, 80, 88), helm='yelmo', cape=(150, 152, 160))
ALDEANO = _look(S2, (120, 100, 76), (80, 70, 56))
ALDEANA = _look(S1, (130, 90, 80), (90, 70, 56), robe=True)
NINO = _look(S1, (110, 100, 90), (80, 70, 60), scale=0.7)
PRIMERO = _look(S4, (200, 196, 180), (180, 176, 160), robe=True, helm='capucha', head=(210, 206, 190))

ECOS = {
    # ------------------------------------------------------------------------------- la Horca del Camino
    'horca': dict(site='horca_cruce', name='La última primavera', at=('1', 0, 2),
        actors={'capitan': dict(look=CAPITAN, at=('Y', 0, 6), face=U),
                's1': dict(look=SOLDADO, at=('Y', -2, 7), face=U), 's2': dict(look=SOLDADO, at=('Y', 2, 7), face=U),
                'ferran': dict(look=ALDEANO, at=('Y', -3, 1), face=D), 'ferran2': dict(look=ALDEANO, at=('Y', -2, 1), face=D),
                'tomas': dict(look=ALDEANO, at=('Y', -1, 1), face=D), 'lucia': dict(look=ALDEANA, at=('Y', 1, 1), face=D),
                'abel': dict(look=ALDEANO, at=('Y', 2, 1), face=D),
                'remedios': dict(look=_look(S2, (110, 70, 80), (70, 56, 60), robe=True, hair=(70, 46, 30)), at=('Y', 6, 4),
                                 face=L)},
        beats=[dict(d=4.0, mv={'capitan': ('Y', 0, 4), 's1': ('Y', -2, 5), 's2': ('Y', 2, 5)},
                    say=('Capitán de la Guardia', 'Brezal. La Cosecha pide cinco niños de la edad. Cinco niños, o cinco cuerdas.')),
               dict(d=4.2, say=('Ferrán', 'Cuenta otra vez, capitán. Aquí delante somos cinco.')),
               dict(d=4.6, mv={'remedios': ('Y', 4, 3)}, face={'remedios': 'ferran'},
                    say=('Remedios', '¡Ferrán, no! ¡Que se los lleven, que vuelven! ¡Siempre vuelven!')),
               dict(d=4.2, face={'ferran': 'remedios'}, say=('Ferrán', 'No vuelven, Remedios. Ninguno ha vuelto nunca.')),
               dict(d=3.4, face={'capitan': 's1'}, say=('Capitán de la Guardia', 'Como queráis. Las cuerdas, y luego los niños.')),
               dict(d=3.6, mv={'s1': ('Y', -2, 2), 's2': ('Y', 1, 2)}, fx='cuervos', hide=['remedios'],
                    say=('', 'Esa primavera la Guardia se llevó a los cinco niños igual.'))]),
    # ------------------------------------------------------------------------------- la Granja de los Olmedo
    'granja': dict(site='granja_olmedo', name='Cuarenta y tres', at=('2', -1, 1),
        actors={'cande': dict(look=_look(S1, (150, 130, 110), (90, 80, 70), hair=(150, 90, 40), scale=0.66), at=('o', 0, 1),
                              face=U),
                'senora': dict(look=_look(S3, (70, 96, 70), (60, 70, 50), robe=True, helm='capucha', head=(80, 110, 76)),
                               at=('o', 9, -3), face=L, hidden=True)},
        beats=[dict(d=4.4, fx='tiza', say=('Cande', 'Cuarenta y tres. Mamá dijo que esperara aquí hasta que no quedara humo.')),
               dict(d=4.0, show=['senora'], mv={'senora': ('o', 3, 0)}, fx='humo',
                    say=('Una mujer con capucha', '¿Eres la hija de los Olmedo? Tu madre me pidió que viniera a por ti.')),
               dict(d=3.8, face={'cande': 'senora'}, say=('Cande', '¿Tú eres la señora del bosque? Mamá decía que no existes.')),
               dict(d=4.6, mv={'senora': ('o', 1, 0)},
                    say=('Una mujer con capucha', 'Por eso me encuentra tan poca gente. Ven: el bosque no muerde a quien no '
                         'huele al Rey.')),
               dict(d=2.6, fx='tiza', say=('Cande', 'Espera. Que sepan dónde estoy.')),
               dict(d=4.0, mv={'cande': ('o', 8, -6), 'senora': ('o', 9, -6)},
                    say=('', 'Nadie volvió a ver a la hija de los Olmedo. En el pozo quedó escrito adónde fue.'))]),
    # ------------------------------------------------------------------------------- el Carro Volcado
    'carro': dict(site='carro_volcado', name='Los dientes pequeños', at=('1', 0, 2),
        actors={'s1': dict(look=SOLDADO, at=('c', -4, 2), face=R), 's2': dict(look=SOLDADO, at=('c', -2, 3), face=U),
                'nina': dict(look=_look(S1, (90, 70, 60), (70, 60, 50), hair=(30, 24, 22), scale=0.68), at=('c', 0, 0), face=L),
                'nino': dict(look=NINO, at=('c', 1, 0), face=L), 'nino2': dict(look=NINO, at=('c', 0, -1), face=D)},
        beats=[dict(d=4.2, fx='fuego', say=('Un soldado', 'Mañana, al Castillo. Pobres críos.')),
               dict(d=4.4, say=('Otro soldado', '¿Pobres? Allí comen tres veces al día. Más que en su pueblo. Duérmete.')),
               dict(d=4.2, face={'nina': 'nino'}, say=('Una niña', 'Ahora. Muerde la madera de la cerradura, que está blanda.')),
               dict(d=3.0, say=('Un niño', 'Me duelen los dientes.')),
               dict(d=3.6, say=('La niña', 'Más duele el Castillo. Muerde.')),
               dict(d=4.6, mv={'nino': ('c', 6, -4), 'nino2': ('c', 5, -6), 'nina': ('c', 2, -2)},
                    say=('', 'La jaula se abrió desde dentro. Los niños se fueron al bosque.')),
               dict(d=3.4, face={'nina': 's1'}, say=('La niña', 'Que digan que fueron los lobos.')),
               dict(d=2.4, mv={'nina': ('c', 7, -6)})]),
    # ------------------------------------------------------------------------------- el Recodo del Náufrago
    'recodo': dict(site='recodo', name='Otra vez el agua', at=('F', 0, 2),
        actors={'viejo': dict(look=_look(S3, (90, 92, 96), (70, 70, 74), hair=(170, 166, 160), cape=(80, 76, 70)),
                              at=('F', 12, 0), face=L),
                'tu': dict(look=_look(S2, (112, 114, 124), (78, 80, 88), hair=(60, 44, 30)), at=('F', 12, 1), face=L)},
        beats=[dict(d=5.6, mv={'viejo': ('W', 1, 0), 'tu': ('W', 1, 1)},
                    say=('', 'Un hombre mayor sale del río tirando de alguien. De ti.')),
               dict(d=3.6, mv={'viejo': ('F', -1, 0)}, fx='fuego', say=('El viejo', 'Respira. Eso es. Respira.')),
               dict(d=4.4, face={'viejo': 'tu'}, say=('El viejo', 'Otra vez el agua. Siempre el agua te trae hasta mí.')),
               dict(d=4.0, say=('El viejo', 'Has crecido. ...No. No me conoces. Duerme, que la hoguera ya prende sola.')),
               dict(d=3.6, mv={'viejo': ('D', 0, 0)}, face={'viejo': D},
                    say=('', 'Cuando despertaste, junto al fuego había un caballero sin blasón.'))]),
    # ------------------------------------------------------------------------------- la Ermita de la Llama Velada
    'ermita': dict(site='ermita_llama', name='La sonrisa', at=('A', 0, -3),
        actors={'pintor': dict(look=_look(S2, (170, 150, 120), (100, 90, 70), hair=(90, 70, 50)), at=('A', 0, -1), face=U),
                'cura': dict(look=_look(S1, (220, 214, 196), (200, 194, 176), robe=True, sash=(200, 120, 50),
                                        hair=(160, 156, 150)), at=('A', 1, -5), face=D)},
        beats=[dict(d=3.6, say=('', 'Un pintor repasa el cuadro del altar con un pincel fino.')),
               dict(d=4.4, mv={'cura': ('A', 2, -2)}, face={'cura': 'pintor'},
                    say=('Un sacerdote', 'Más sonrisa. El Dios murió contento: que se vea desde la puerta.')),
               dict(d=4.8, face={'pintor': 'cura'},
                    say=('El pintor', 'En el original no sonreía, padre. Lo copié de unas piedras del bosque, de los Primeros.')),
               dict(d=4.6, say=('El sacerdote', 'Las piedras del bosque no pagan, hijo. La Iglesia, sí. Sonrisa.')),
               dict(d=3.4, face={'pintor': U}, say=('', 'Y el pintor pintó la sonrisa.'))]),
    # ------------------------------------------------------------------------------- el Altar de las Raíces
    'altar': dict(site='altar_raices', name='Mil almas pequeñas', at=('1', 0, 2),
        actors={'hombre': dict(look=_look(S2, (230, 226, 210), (220, 216, 200), hair=(60, 44, 30)), at=('A', 0, -1), face=D),
                'p1': dict(look=PRIMERO, at=('A', -2, -1), face=R), 'p2': dict(look=PRIMERO, at=('A', 2, -1), face=L),
                'p3': dict(look=PRIMERO, at=('A', -2, 1), face=U), 'p4': dict(look=PRIMERO, at=('A', 2, 1), face=U),
                'p5': dict(look=PRIMERO, at=('A', 0, -3), face=D)},
        beats=[dict(d=4.6, fx='almas', say=('Uno de los Primeros', 'Con mil almas pequeñas, una grande. Que no se nos '
                                            'escape ninguna.')),
               dict(d=4.0, fx='almas', say=('Otro de los Primeros', 'Grita. ¿Por qué grita?')),
               dict(d=4.6, fx='almas', say=('Uno de los Primeros', 'Porque las oye a todas a la vez. Se le pasará. Ponle un '
                                            'nombre que no pese.')),
               dict(d=3.2, mv={'hombre': ('A', 0, 0)}, face={'hombre': 'p5'}, say=('Otro de los Primeros', 'Manolo.')),
               dict(d=4.2, say=('El hombre', '...¿Dónde están los que yo era?')),
               dict(d=4.6, say=('Uno de los Primeros', 'Dentro de ti. Para siempre. Perdónanos.'))]),
}
