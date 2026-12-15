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

    # =============================================================================== Acto II, II-c: la Ciénaga
    # ------------------------------------------------------------------------------- el Árbol de los Zuecos
    # hace veinte años: Mirla y Junco, de niños, atan la cinta por Ébano y por Tilo (ebano.py)
    'zuecos': dict(site='arbol_zuecos', name='Recuerda', at=('W', 0, 2),
        actors={'mirla': dict(look=_look(S2, (120, 96, 60), (80, 66, 50), hair=(40, 30, 24), braids=True, scale=0.68),
                              at=('W', -1, 3), face=U),
                'junco': dict(look=_look(S3, (96, 110, 70), (80, 74, 56), hair=(50, 60, 40), scale=0.66), at=('W', 0, 3),
                              face=U)},
        beats=[dict(d=4.2, mv={'mirla': ('2', 0, 1), 'junco': ('2', -2, 1)},
                    say=('Junco, de niño', '¿Y si nos ven los de la barca? Nos llevan a nosotros también.')),
               dict(d=4.4, face={'mirla': 'junco'},
                    say=('Mirla, de niña', 'A nosotros no. Cantamos fatal. Tú, sobre todo.')),
               dict(d=4.6, fx='tiza', face={'mirla': U},
                    say=('Mirla, de niña', '«Tilo». «Ébano». Y debajo, como en el Árbol Hueco: «recuerda». Esto no lo saben '
                         'leer en la Catedral.')),
               dict(d=4.4, face={'junco': 'mirla'},
                    say=('Junco, de niño', 'Ébano me dijo que volvería. Que la Santa deja volver a los que cantan bien.')),
               dict(d=3.6, say=('Mirla, de niña', 'Entonces que cante mal. Que cante muy mal.')),
               dict(d=4.6, mv={'mirla': ('W', -1, 4), 'junco': ('W', 0, 4)},
                    say=('', 'Veinte años después, Mirla sigue cambiando la cinta cada invierno. Uno de los dos volvió.'))]),
    # ------------------------------------------------------------------------------- la Garita del Diezmo de Cera
    # el libro del diezmo dice «Casta: 37; faltan 3, se cobran en cantores» (sitios.py)
    'garita': dict(site='garita_diezmo', name='Treinta y siete', at=('1', 1, 1),
        actors={'escriba': dict(look=_look(S1, (226, 218, 198), (200, 194, 176), robe=True, helm='capucha',
                                           head=(186, 46, 40)), at=('J', -1, 0), face=R),
                'sargento': dict(look=_look(S3, (214, 206, 186), (190, 184, 166), robe=True, helm='capucha',
                                            head=(186, 46, 40), cape=(226, 218, 198)), at=('1', 4, 0), face=L),
                'casta': dict(look=_look(S2, (110, 96, 70), (80, 70, 56), robe=True, hair=(60, 40, 30), carry=True),
                              at=('1', 2, -1), face=L),
                'nina': dict(look=_look(S2, (130, 110, 80), (90, 76, 60), hair=(60, 40, 30), scale=0.66),
                             at=('1', 3, -1), face=L)},
        beats=[dict(d=3.8, mv={'casta': ('1', 1, 0), 'nina': ('1', 2, 1)},
                    say=('El escriba', 'Casta, de los Palafitos. Cuarenta velas.')),
               dict(d=4.8, say=('Casta', 'Treinta y siete, hermano. La crecida se llevó las colmenas. No hay cera en '
                                         'toda la Ciénaga.')),
               dict(d=2.8, fx='tiza', say=('El escriba', 'Faltan tres.')),
               dict(d=4.2, mv={'sargento': ('1', 3, 1)}, face={'sargento': 'nina'},
                    say=('El sargento', 'La niña canta, ¿no? En el coro de la Catedral siempre hay sitio.')),
               dict(d=4.0, mv={'casta': ('1', 2, 1)}, face={'casta': 'sargento'},
                    say=('Casta', '¡No canta! ¡Canta fatal, hermano, como un sapo! ¡Pregunte en los Palafitos!')),
               dict(d=3.6, face={'nina': 'sargento'},
                    say=('Alondra', '(Para que no le hagan daño a su madre, canta. Canta bien.)')),
               dict(d=3.6, fx='tiza', face={'escriba': 'nina'}, say=('El escriba', 'Canta regular. Apúntalo.')),
               dict(d=4.0, hide=['nina'], say=('', 'La barca blanca vino a por Alondra con la luna nueva.'))]),
    # ------------------------------------------------------------------------------- el Islote de los Herejes
    # el Hermano Teodulfo, el del sermón de la tabla, fue cantor de la Catedral y maestro de Tilo (ebano.py)
    'islote': dict(site='islote_herejes', name='Maestro', at=('F', 0, 2),
        actors={'teodulfo': dict(look=_look(S3, (220, 214, 196), (200, 194, 176), robe=True, helm='capucha',
                                            head=(230, 226, 210), sash=(186, 46, 40)), at=('F', -1, -3), face=D),
                'm1': dict(look=_look(S2, (220, 214, 196), (200, 194, 176), robe=True, hair=(70, 50, 40),
                                      sash=(186, 46, 40)), at=('F', 2, -1), face=L),
                'm2': dict(look=_look(S1, (220, 214, 196), (200, 194, 176), robe=True, hair=(120, 110, 100),
                                      sash=(186, 46, 40)), at=('F', 3, 1), face=L)},
        beats=[dict(d=4.6, mv={'teodulfo': ('F', -2, 0)}, fx='fuego',
                    say=('Hermano Teodulfo', 'Bajé al sótano a por cirios. La cera de la pared cantaba. Con voz de niño.')),
               dict(d=4.2, face={'m1': 'teodulfo'}, fx='fuego',
                    say=('Un monje', 'Será el viento en los tubos del órgano, hermano. Pasa en invierno.')),
               dict(d=5.0, fx='fuego', say=('Hermano Teodulfo', 'El órgano está arriba. Y el viento no sabe mi nombre. Me '
                                                                 'llamó «maestro». Era Tilo. Yo le enseñé a cantar.')),
               dict(d=3.6, fx='fuego', face={'m2': 'm1'}, say=('Otro monje', 'Tilo se fue a Solmeria con los mejores. Lo '
                                                                            'dijo el Hermano Bastian.')),
               dict(d=3.8, fx='fuego', say=('Hermano Teodulfo', 'Tilo no se fue a ninguna parte. Está en la pared.')),
               dict(d=4.2, fx='humo', mv={'m1': ('F', 1, 0)},
                    say=('Un monje', '(Se quita el hábito y lo echa al fuego.)')),
               dict(d=4.6, fx='humo', say=('', 'Esa noche doce monjes dejaron la Catedral de la Llama Velada. Ninguno volvió '
                                                'a cantar.'))]),
    # =============================================================================== Acto II, II-d: la Necrópolis
    # ------------------------------------------------------------------------------- la Cripta de los Cantores
    # el Hermano Ezequiel, maestro del coro antes que Odo, vio a los niños en la cera; Bastian lo tapió en su nicho
    'cripta': dict(site='cripta_cantores', name='Silencio', at=('1', 0, 2),
        actors={'ezequiel': dict(look=_look(S2, (220, 214, 196), (200, 194, 176), robe=True, hair=(150, 140, 130),
                                            sash=(186, 46, 40)), at=('1', 0, 1), face=D),
                'bastian': dict(look=_look(S3, (180, 170, 150), (150, 140, 124), robe=True, helm='mitra',
                                           head=(200, 190, 170), cape=(150, 30, 30)), at=('1', 0, 5), face=U),
                'p1': dict(look=_look(S2, (214, 206, 186), (190, 184, 166), robe=True, helm='capucha', head=(186, 46, 40)),
                           at=('1', -3, 5), face=U),
                'p2': dict(look=_look(S1, (214, 206, 186), (190, 184, 166), robe=True, helm='capucha', head=(186, 46, 40)),
                           at=('1', 3, 5), face=U)},
        beats=[dict(d=4.8, mv={'bastian': ('1', 0, 3)},
                    say=('Hermano Ezequiel', 'Hermano Bastian, los he visto. Debajo de la nave. Están dentro de la cera, de '
                                             'pie. ¡Están vivos!')),
               dict(d=3.4, say=('Hermano Bastian', 'Están santos, Ezequiel. Que es mejor.')),
               dict(d=4.2, face={'ezequiel': 'bastian'},
                    say=('Hermano Ezequiel', 'Se lo diré al Arzobispo. Se lo diré a la Ciénaga entera.')),
               dict(d=4.4, mv={'p1': ('1', -1, 2), 'p2': ('1', 1, 2)},
                    say=('Hermano Bastian', 'A la Ciénaga no. Al coro. Siempre te gustó tanto el coro.')),
               dict(d=4.0, mv={'ezequiel': ('1', 0, 0)}, face={'ezequiel': D},
                    say=('Hermano Bastian', 'Canta, hermano. Aquí dentro se oye muy bien.')),
               dict(d=3.4, fx='tiza', hide=['ezequiel'], say=('', '(Ladrillo. Argamasa. Ladrillo.)')),
               dict(d=5.0, mv={'bastian': ('1', 0, 6), 'p1': ('1', -1, 6), 'p2': ('1', 1, 6)},
                    say=('', 'El coro de la Catedral tuvo maestro nuevo esa misma semana: un monje joven que se llamaba '
                             'Odo.'))]),
    # =============================================================================== Acto III, III-a: el Desierto
    # ------------------------------------------------------------------------------- el Fielato del Oro
    'fielato': dict(site='fielato_oro', name='Lo que pesa un anillo', at=('1', 0, 2),
        actors={'escriba': dict(look=_look(S1, (226, 218, 198), (200, 194, 176), robe=True, helm='capucha',
                                           head=(186, 46, 40)), at=('1', 2, 0), face=L),
                'viudo': dict(look=_look(S2, (120, 104, 84), (90, 78, 64), hair=(120, 110, 100)), at=('1', -5, 0), face=R),
                'hijo': dict(look=_look(S2, (130, 110, 80), (90, 76, 60), hair=(80, 60, 44), scale=0.68), at=('1', -6, 0),
                             face=R)},
        beats=[dict(d=4.0, mv={'viudo': ('1', -1, 0), 'hijo': ('1', -2, 0)},
                    say=('El escriba', 'Una libra por cabeza. Dos cabezas, dos libras.')),
               dict(d=4.4, say=('Un peregrino', 'Es por mi mujer, hermano. Murió sin bendecir. Llevo todo lo que hay en casa.')),
               dict(d=3.4, fx='tiza', say=('El escriba', 'Falta.')),
               dict(d=3.8, say=('Un peregrino', '(Se saca el anillo. Tarda.) ¿Y ahora?')),
               dict(d=3.4, fx='tiza', say=('El escriba', 'Falta el de ella.')),
               dict(d=4.2, face={'hijo': 'viudo'}, say=('Un niño', 'Papá, el sonajero. El mío. Es de plata.')),
               dict(d=3.6, fx='tiza', face={'escriba': 'hijo'}, say=('El escriba', 'Justo. Que la Llama os guarde. Los zapatos, '
                                                                                'ahí.')),
               dict(d=4.6, mv={'viudo': ('1', 8, 0), 'hijo': ('1', 7, 0)},
                    say=('', 'La bendición la daba el Padre Benigno en la puerta del templo. Tardaba lo que se tarda en decirla.'))]),
    # ------------------------------------------------------------------------------- el Carro de los Santos
    # «Si cantan, no escuchar»: el carretero paró porque Alondra cantaba (desierto.py)
    'santos': dict(site='carro_santos', name='Si cantan, no escuchar', at=('c', 0, 3),
        actors={'carretero': dict(look=_look(S3, (120, 96, 70), (84, 70, 56), hair=(90, 70, 50), helm='capucha',
                                             head=(150, 120, 80)), at=('c', -3, 1), face=R),
                'alondra': dict(look=_look(S2, (222, 212, 184), (200, 188, 160), hair=(60, 40, 30), braids=True, scale=0.68),
                                at=('c', 2, 0), face=D, hidden=True)},
        beats=[dict(d=4.2, say=('El carretero', 'De noche, me dijeron. De noche, y sin parar. Ya falta poco, ya falta poco.')),
               dict(d=3.6, say=('', '(Bajo la lona, una voz de niña empieza a cantar.)')),
               dict(d=4.6, mv={'carretero': ('c', -1, 1)}, face={'carretero': R},
                    say=('El carretero', 'No. No escucho. Me lo pusieron con tiza... Esa me la cantaba mi madre.')),
               dict(d=4.4, say=('El carretero', 'La primera parte, nada más. La oigo entera y sigo.')),
               dict(d=3.6, fx='almas', say=('', 'La oyó entera. Cuando acabó, el sol estaba arriba.')),
               dict(d=4.2, show=['alondra'], fx='humo', face={'alondra': 'carretero'},
                    say=('Una niña', '¿Te sabes la segunda? A mí siempre se me olvida.')),
               dict(d=4.4, mv={'carretero': ('c', -9, -2)},
                    say=('', 'El carretero echó a correr. Dicen que todavía la va tarareando, por ahí, entre las dunas.'))]),
    # ------------------------------------------------------------------------------- la Caravana Enterrada
    # hace treinta y cuatro años: Zahir encuentra a su hijo en la jaula que él mismo lleva (server_zahir.py, desierto.py)
    'caravana': dict(site='caravana_enterrada', name='La canción de mi casa', at=('1', -3, 1),
        actors={'zahir': dict(look=_look(S4, (60, 90, 140), (180, 160, 120), helm='capucha', head=(60, 90, 140),
                                         sash=(200, 170, 80), cape=(50, 76, 120)), at=('1', -8, 2), face=R),
                'hamid': dict(look=_look(S4, (170, 150, 120), (120, 100, 80), hair=(20, 18, 16), scale=0.76), at=('1', 0, 0),
                              face=L),
                'g1': dict(look=_look(S2, (30, 28, 34), (40, 38, 44), sash=(200, 168, 70)), at=('1', -11, 5), face=R, hidden=True),
                'g2': dict(look=_look(S3, (30, 28, 34), (40, 38, 44), sash=(200, 168, 70)), at=('1', -11, 3), face=R, hidden=True)},
        beats=[dict(d=3.8, say=('', '(En el carro de barrotes, alguien silba. Tres notas, y otra vez.)')),
               dict(d=4.6, mv={'zahir': ('1', -2, 1)}, say=('Zahir', '¿Quién silba ahí? Esa canción es de mi casa. ¿Quién te la ha '
                                                                   'enseñado?')),
               dict(d=3.0, face={'hamid': 'zahir'}, say=('Hamid', '...Tú.')),
               dict(d=4.4, say=('Hamid', 'Vinieron a cobrar lo tuyo. Madre no tenía. Creía que sabías que era yo, y que no podías '
                                         'mirar.')),
               dict(d=3.6, fx='humo', mv={'zahir': ('1', -1, 0)}, say=('Zahir', '(La cerradura salta de un sablazo.)')),
               dict(d=4.0, show=['g1', 'g2'], mv={'g1': ('1', -5, 3), 'g2': ('1', -5, 1)},
                    say=('Un hombre del Gremio', '¡Guía! ¡La carga no se toca!')),
               dict(d=4.2, face={'zahir': 'hamid'}, say=('Zahir', 'Corre a los huesos, Hamid. Al Costillar. Y no mires atrás.')),
               dict(d=3.4, mv={'hamid': ('1', 4, -7)}, face={'zahir': 'g1'}, say=('', '(Hamid corre. Los otros once, detrás.)')),
               dict(d=4.8, fx='almas', mv={'zahir': ('2', 1, 0)},
                    say=('Zahir', 'Aquí dentro hay algo que cumple lo que se le pide, ¿no? Pues que sople. Que no pase nadie. '
                                  '¡Que no pase nadie!')),
               dict(d=4.8, fx='humo', hide=['g1', 'g2', 'zahir'],
                    say=('', 'No ha vuelto a pasar nadie. Ni siquiera el que él esperaba.'))]),
}
