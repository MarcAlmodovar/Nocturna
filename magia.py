# -*- coding: utf-8 -*-
"""Modo historia: magia como en los Souls (solo datos; los usan el servidor y el cliente).

- Catalizadores: bastones (hechicerías, escalan con Inteligencia) y sellos (milagros, escalan con Fe). Tienen potencia,
  escalado y requisitos; los hechizos no están en el arma: se encuentran por el mundo y se memorizan en una gracia.
- Puntos de magia (PM): salen de la Mente. Se recuperan con frascos azules (los frascos se reparten en la gracia).
- Almas de jefe: el jefe te da su alma al caer; Mirla, la herbolaria, la transforma en un arma con los ataques del jefe
  o en un hechizo suyo. También se puede consumir por runas.
"""
def A(**k):
    return k

# ---------------------------------------------------------------- catalizadores (categorías de arma propias de la historia)
_BASH = A(t='arc', rng=58, arc=100, cd=0.5, n='Golpe con el catalizador')
_THRUST = A(t='thrust', rng=70, w=22, m=1.2, cd=0.7, st=14, n='Empujón')
_FOCUS = A(t='focus', amt=0.15, acd=25, st=0, n='Concentración')

CATALYSTS = {
    'm_baston_aprendiz': dict(name='Bastón de aprendiz', school='h', pot=100, req={'int': 10}, look='baston', col=(90, 120, 200),
                              story='Los aprendices de la Torre de las Mil Lentes lo reciben al jurar que nunca mirarán al sol.'),
    'm_baston_ermitano': dict(name='Bastón torcido del ermitaño', school='h', pot=92, req={'int': 8}, look='baston', col=(120, 150, 110),
                              story='Un aprendiz que huyó de la Torre vivió y murió con él en los brezales. Torcido, pero obedece.'),
    'm_baston_primeros': dict(name='Bastón de los Primeros', school='h', pot=104, req={'int': 14, 'arc': 10}, look='baston',
                              col=(200, 170, 110), boost={'luna': 0.2},
                              story='Hueso pulido de un Primero. Las runas del mango solo las sabe leer Mirla.'),
    'm_baston_lentes': dict(name='Bastón de las Mil Lentes', school='h', pot=112, req={'int': 18}, look='baston', col=(150, 200, 255),
                            boost={'estrella': 0.15},
                            story='Lo llevaban los maestros de la Torre. En su cristal se ve el cielo de otra noche.'),
    'm_sello_llama': dict(name='Sello de la Llama Velada', school='m', pot=100, req={'fe': 10}, look='sello', col=(230, 190, 110),
                          story='El sello de los clérigos de la Iglesia. Promete la luz de Manolo; no dice cómo la consigue.'),
    'm_sello_peregrino': dict(name='Sello del peregrino', school='m', pot=92, req={'fe': 8}, look='sello', col=(200, 170, 120),
                              story='Gastado por las manos de un peregrino que nunca llegó a la Catedral.'),
    'm_sello_guardia': dict(name='Sello de la Guardia Gris', school='m', pot=100, req={'fe': 12, 'fue': 12}, look='sello',
                            col=(170, 175, 190), boost={'filo': 0.25},
                            story='Los capellanes de la Guardia Gris bendicen las espadas antes de la Cosecha. Este sello lo hacía.'),
}
CAT_SCALING = {'m_baston_aprendiz': dict(int='B'), 'm_baston_ermitano': dict(int='C', arc='D'), 'm_baston_primeros': dict(int='B', arc='B'),
               'm_baston_lentes': dict(int='S'), 'm_sello_llama': dict(fe='B'), 'm_sello_peregrino': dict(fe='C'),
               'm_sello_guardia': dict(fe='C', fue='C')}


def catalyst_cats():
    """Categorías de arma para data.WEAPON_CATS (los catalizadores golpean flojo si no lanzas nada)."""
    out = {}
    for k, c in CATALYSTS.items():
        out[k] = dict(name=c['name'], kind='ranged', dmg=10, cd=0.5, st=8, kb=80, look=c['look'], ucol=c['col'], cat=True, school=c['school'],
                      combo=[_BASH], heavy=_THRUST, art=_FOCUS)
    return out


# ---------------------------------------------------------------- hechizos
# school: 'h' hechicería (bastón) o 'm' milagro (sello); fp: coste; req: atributos; sl: huecos de memoria;
# dmg: daño base (×potencia del catalizador ×escalado); fam: familia (para los bonos de los catalizadores); mv: movimiento.
SPELLS = {
    # --- hechicerías de la Torre de las Mil Lentes
    'saeta': dict(n='Saeta de estrella', school='h', fp=7, req={'int': 10}, sl=1, dmg=15, fam='estrella', col=(150, 200, 255),
                  mv=A(t='proj', proj='saeta', spd=780, life=0.9, cd=0.55),
                  desc='Arranca un poco de luz de una estrella y la lanza.',
                  story='La primera lección de la Torre: la luz de las estrellas está lejos, pero no tanto como parece.'),
    'lluvia': dict(n='Lluvia de estrellas', school='h', fp=20, req={'int': 16}, sl=1, dmg=9, fam='estrella', col=(170, 210, 255),
                   mv=A(t='proj', proj='saeta', np=5, spread=1.1, homing=1, spd=520, life=1.8, cd=0.9),
                   desc='Cinco saetas pequeñas que buscan al enemigo.',
                   story='Los maestros la usaban para enseñar paciencia: las estrellas siempre encuentran su sitio.'),
    'gran_saeta': dict(n='Gran saeta de estrella', school='h', fp=18, req={'int': 20}, sl=1, dmg=36, fam='estrella', col=(190, 220, 255),
                       mv=A(t='proj', proj='gran_saeta', spd=620, life=1.1, pierce=2, cd=1.0),
                       desc='Una saeta enorme que atraviesa a varios enemigos.',
                       story='Prohibida a los aprendices desde que uno abrió un agujero en la cúpula de la Torre.'),
    'hoja_lunar': dict(n='Hoja lunar', school='h', fp=14, req={'int': 14}, sl=1, dmg=24, fam='luna', col=(200, 220, 255),
                       mv=A(t='crescent', proj='luna', w=80, spd=560, life=0.45, cd=0.8),
                       desc='Una media luna de luz fría que corta de cerca.',
                       story='Los Primeros cortaban con la luz de la luna. Las ruinas la recuerdan en sus paredes.'),
    'escarcha': dict(n='Aliento de escarcha', school='h', fp=16, req={'int': 15}, sl=1, dmg=8, fam='hielo', elem='hielo',
                     col=(170, 230, 255), mv=A(t='icefan', lines=3, cnt=5, sp=34, r=30, cd=0.9),
                     desc='Tres hileras de hielo que brotan del suelo y frenan al enemigo.',
                     story='Los centinelas de la Ciudadela del Invierno la aprendieron de los vientos del norte.'),
    'rayo_lentes': dict(n='Rayo de las Mil Lentes', school='h', fp=32, req={'int': 28}, sl=2, dmg=7, fam='estrella', col=(220, 240, 255),
                        mv=A(t='beam', len=540, w=26, dur=1.2, tick=0.1, cd=1.4),
                        desc='Un rayo continuo de luz de estrellas. Ocupa dos huecos de memoria.',
                        story='El último secreto de la Torre: mil lentes que juntan la luz de mil noches.'),
    # --- milagros de la Llama Velada
    'curar': dict(n='Llama sanadora', school='m', fp=22, req={'fe': 10}, sl=1, dmg=0, fam='cura', col=(255, 220, 140),
                  mv=A(t='mheal', amt=0.32, r=170, cd=1.1),
                  desc='Te cura a ti y a los aliados cercanos (32% de la vida).',
                  story='En Brezal rezan con ella por los que se lleva la Cosecha. Nunca vuelven, pero el altar sigue caliente.'),
    'lanza_luz': dict(n='Lanza de la Llama', school='m', fp=9, req={'fe': 12}, sl=1, dmg=18, fam='lanza', elem='sagrado',
                      col=(255, 220, 120), mv=A(t='proj', proj='lanza_luz', spd=720, life=0.9, pierce=1, cd=0.65),
                      desc='Lanza una lanza de luz sagrada.',
                      story='Los peregrinos la aprenden en el camino a la Catedral, para defenderse de lo que hay en él.'),
    'onda_fe': dict(n='Onda de fe', school='m', fp=15, req={'fe': 14}, sl=1, dmg=16, fam='onda', elem='sagrado', col=(255, 235, 170),
                    mv=A(t='mnova', r=130, kb=460, cd=0.9),
                    desc='Una onda de luz a tu alrededor que empuja a todos.',
                    story='Los sacerdotes de la Catedral la usan para abrirse paso entre los fieles... y entre los que no lo son.'),
    'bendicion': dict(n='Bendición de la hoja', school='m', fp=20, req={'fe': 16}, sl=1, dmg=0, fam='filo', col=(255, 230, 150),
                      mv=A(t='mbuff', elem='sagrado', dur=40, cd=1.0),
                      desc='Tus armas hacen daño sagrado durante 40 segundos.',
                      story='Con ella bendice la Guardia Gris sus espadas antes de cada Cosecha.'),
    'juicio': dict(n='Juicio de la Llama', school='m', fp=28, req={'fe': 24}, sl=1, dmg=30, fam='juicio', elem='sagrado',
                   col=(255, 210, 110), mv=A(t='strikes', np=3, r=62, cd=1.2),
                   desc='Tres columnas de luz caen donde apuntas.',
                   story='La Iglesia dice que es la mano de Manolo. Manolo lleva mil años muerto.'),
    'llama_velada': dict(n='Aliento de la Llama Velada', school='m', fp=16, req={'fe': 18}, sl=1, dmg=7, fam='fuego', elem='fuego',
                         col=(255, 150, 70), mv=A(t='cone', np=9, spread=0.35, spd=420, life=0.45, cd=0.7),
                         desc='Llamas de cerca que queman.',
                         story='Los misioneros de la Iglesia la llevaron a los Palafitos. Los Palafitos aún huelen a humo.'),
    # --- de las almas de los jefes
    'dagas_heraldo': dict(n='Dagas del Heraldo', school='m', fp=24, req={'fe': 16}, sl=1, dmg=17, fam='lanza', elem='sagrado',
                          col=(255, 222, 120), mv=A(t='pdaggers', cnt=4, cd=0.9), boss='gaspar',
                          desc='Cuatro dagas de luz esperan en el aire y salen a destiempo hacia donde apuntas.',
                          story='La luz que el Rey le dio a Sir Gaspar. Ahora espera en el aire a que tú se lo digas.'),
    'diezmo': dict(n='Diezmo de la Cosecha', school='m', fp=26, req={'fe': 15}, sl=1, dmg=14, fam='cura', elem='sangrado',
                   col=(220, 70, 60), mv=A(t='tithe', r=130, cnt=2, heal=0.03, cd=1.0), boss='ulric',
                   desc='Dos hoces de luz roja giran a tu alrededor; cada golpe te devuelve un poco de vida.',
                   story='La Iglesia cobraba el diezmo de la Cosecha en vidas. Ulric era quien lo recogía.'),
    'rugido_molino': dict(n='Rugido del Molino', school='h', fp=18, req={'int': 12}, sl=1, dmg=13, fam='onda', elem='sangrado',
                          col=(200, 70, 50), mv=A(t='mnova', r=150, kb=560, cd=1.0), boss='bestia',
                          desc='Un rugido que empuja a todo lo que tienes cerca y lo hace sangrar.',
                          story='Ruperto rugía para que nadie entrara en el molino. No era rabia: era miedo a lo que haría.'),
    'aullido': dict(n='Aullido del foso', school='h', fp=18, req={'int': 10, 'fe': 10}, sl=1, dmg=9, fam='lanza', elem='',
                    col=(200, 210, 240), mv=A(t='howl', r=380, dur=3.0, slow=0.5, cd=1.0), boss='lisandro',
                    desc='Aúllas como el perro del Rey: a lo que esté cerca le tiemblan las piernas y va más lento un rato.',
                    story='Lisandro aullaba de noche en el foso. En el Bosque Umbrío decían que era el viento. No lo era.'),
    'raices': dict(n='Raíces del Umbrío', school='m', fp=22, req={'fe': 12}, sl=1, dmg=16, fam='lanza', elem='veneno',
                   col=(120, 170, 80), mv=A(t='spikes', cnt=9, sp=42, r=42, cd=1.0, root=1), boss='ciervo',
                   desc='Las raíces del bosque salen del suelo en línea, una detrás de otra, hacia donde apuntas.',
                   story='El Ciervo de Musgo hacía salir las raíces para cerrar el camino a los cazadores del Rey. A ti te abren paso.'),
    'bandada': dict(n='Bandada', school='h', fp=20, req={'int': 14}, sl=1, dmg=11, fam='lanza', elem='sangrado',
                    col=(150, 30, 60), mv=A(t='pdaggers', cnt=5, cd=0.9, pk='cuervo'), boss='corvina',
                    desc='Cinco cuervos esperan en el aire y se lanzan, uno detrás de otro, contra lo que tengas delante.',
                    story='Lady Corvina criaba a sus cuervos con migas de pan y nombres de niños. Ellos nunca olvidan un nombre.'),
    'sanguijuelas': dict(n='Las niñas de Senén', school='h', fp=20, req={'int': 13}, sl=1, dmg=10, fam='lanza',
                         elem='sangrado', col=(150, 40, 44), mv=A(t='pdaggers', cnt=3, cd=0.9, pk='sanguijuela', drain=0.5),
                         boss='abdon',
                         desc='Tres sanguijuelas esperan en el aire y saltan contra lo que tengas delante; lo que chupan te '
                              'lo devuelven a ti.',
                         story='Senén Sanguijuela llamaba «las niñas» a sus sanguijuelas, y les cantaba. Ahora te '
                               'obedecen a ti, que no les cantas.'),
    'fosas': dict(n='Fosas del Sepulturero', school='h', fp=22, req={'int': 14}, sl=1, dmg=16, fam='lanza', elem='',
                  col=(110, 84, 56), mv=A(t='spikes', cnt=8, sp=46, r=42, cd=1.0, grave=1), boss='osric',
                  desc='El suelo se abre en fila hacia donde apuntas, fosa tras fosa.',
                  story='Osric cavaba de noche para que nadie lo viera. Ahora la tierra se abre sola cuando tú se lo dices.'),
    'hoguera': dict(n='Hoguera del Inquisidor', school='m', fp=24, req={'fe': 16}, sl=1, dmg=24, fam='fuego', elem='fuego',
                    col=(230, 90, 40), mv=A(t='meteors', np=1, r=70, delay=0.55, spread=0, cd=1.1, pillar=1),
                    boss='bastian',
                    desc='Una columna de fuego cae donde apuntas y deja el suelo ardiendo un rato.',
                    story='El Hermano Bastian la llamaba «la luz que limpia». La usaba con los que preguntaban demasiado '
                          'por los niños que subían a cantar.'),
    'cera': dict(n='Cera de la Santa', school='m', fp=22, req={'fe': 18}, sl=1, dmg=18, fam='fuego', elem='fuego',
                 col=(250, 214, 140), mv=A(t='meteors', np=1, r=96, delay=0.5, spread=0, cd=1.1, wax=1),
                 boss='ilse',
                 desc='Cae cera caliente donde apuntas. Quema, y lo que pisa el charco se queda pegado al suelo.',
                 story='La Madre Ilse tapaba así a los niños que tenían frío. Nunca entendió por qué lloraban.'),
    'marea_reina': dict(n='Aliento de la Reina', school='h', fp=22, req={'int': 15}, sl=1, dmg=15, fam='onda', elem='hielo',
                        col=(110, 190, 220), mv=A(t='mnova', r=170, kb=620, cd=1.0), boss='reina',
                        desc='Respiras hondo y el agua del lago sale de ti en corro: empuja todo lo que tienes cerca y lo '
                             'deja helado.',
                        story='Nerea de Aguaclara le mandaba al agua que subiera, y el agua subía. Contigo solo sale un '
                              'momento, y vuelve.'),
    'simun': dict(n='Silbido del Simún', school='h', fp=23, req={'int': 16}, sl=1, dmg=20, fam='lanza', elem='',
                  col=(220, 176, 100), mv=A(t='pdaggers', cnt=4, cd=0.95, pk='jabalina'), boss='zahir',
                  desc='Silbas y cuatro jabalinas de arena esperan en el aire a tu alrededor; luego salen, una detrás de otra, '
                       'contra lo que tengas delante.',
                  story='Zahir silbaba tres notas para que la yegua volviera y para que su hijo le contestara. La yegua volvía '
                        'siempre.'),
}
SCHOOL_NAME = {'h': 'Hechicería', 'm': 'Milagro'}
SCHOOL_ATTR = {'h': 'int', 'm': 'fe'}

# ---------------------------------------------------------------- almas de jefe
SOULS = {
    'ulric': dict(n='Alma del Cosechador', runes=1600, col=(220, 80, 70),
                  story='Pesa como un saco de grano mojado. Dentro se oyen hoces.',
                  opts=[('w', 'u_hoces'), ('s', 'diezmo')]),
    'gaspar': dict(n='Luz arrancada del Heraldo', runes=3200, col=(255, 222, 120),
                   story='No es su alma: es la luz que el Rey le concedió y que tu golpe le arrancó. Sir Gaspar sigue vivo.',
                   opts=[('w', 'u_martillo_heraldo'), ('s', 'dagas_heraldo')]),
    'bestia': dict(n='Resquicio del molino', runes=1800, col=(200, 60, 50),
                   story='La piedrecita roja que Ruperto se tragó con la harina. Aún está caliente. Late, despacio, como si comiera.',
                   opts=[('w', 'u_garras'), ('s', 'rugido_molino')]),
    'lisandro': dict(n='Collar del Lobo', runes=3400, col=(210, 176, 80),
                     story='No es el Resquicio: ese se fue contigo. Es lo que quedaba de él en el collar: el miedo y el hambre.',
                     opts=[('w', 'u_cadena'), ('s', 'aullido')]),
    'ciervo': dict(n='Corazón de musgo', runes=2600, col=(120, 170, 80),
                   story='Una bola de musgo que late despacio, como si durmiera. Huele a tierra después de la lluvia.',
                   opts=[('w', 'u_asta'), ('s', 'raices')]),
    'abdon': dict(n='Tinaja de los Sanguijuela', runes=3600, col=(150, 40, 44),
                  story='Una tinaja pequeña llena de sangre que no se cuaja. Dentro algo se mueve, gordo y contento. '
                        'Huele a Ciénaga y a cera.',
                  opts=[('w', 'u_garfio'), ('s', 'sanguijuelas')]),
    'osric': dict(n='Cinta del Sepulturero', runes=3800, col=(110, 160, 90),
                  story='Una cinta verde, de las que los niños traían atadas a la muñeca. La última que guardó Osric. Pesa '
                        'más de lo que debería.',
                  opts=[('w', 'u_pala'), ('s', 'fosas')]),
    'bastian': dict(n='Antorcha del Inquisidor', runes=4200, col=(200, 60, 30),
                    story='La antorcha con la que el Hermano Bastian encendía las hogueras. Se apaga cuando la sueltas y '
                          'vuelve a prender cuando la coges, como si no supiera hacer otra cosa.',
                    opts=[('w', 'u_mangual'), ('s', 'hoguera')]),
    'ilse': dict(n='Vela de la Madre', runes=4800, col=(250, 210, 130),
                 story='Un cabo de vela de la corona de la Madre Ilse. Ya no arde, pero sigue caliente, y huele a pan y a '
                       'ropa limpia, como una casa con niños.',
                 opts=[('w', 'u_cirial'), ('s', 'cera')]),
    'reina': dict(n='Lágrima del lago', runes=4400, col=(110, 190, 220),
                  story='Una gota de agua del lago, grande como un huevo, que no se derrama. Por dentro sube y baja, '
                        'despacio, como una marea. Está fría, y huele a la ciudad cuando todavía tenía gente.',
                  opts=[('w', 'u_cantaro'), ('s', 'marea_reina')]),
    'zahir': dict(n='Medio silbato', runes=5000, col=(220, 176, 100),
                  story='La mitad de un silbato de caña, gastado de los dientes. Solo suenan las tres primeras notas. El resto '
                        'de la canción lo tiene quien llevaba la otra mitad.',
                  opts=[('w', 'u_lanza_guia'), ('s', 'simun')]),
    'corvina': dict(n='Pluma de la Castellana', runes=3000, col=(150, 30, 60),
                    story='Una pluma negra, más larga que una mano, que sigue caliente. Si la miras mucho rato, la pluma te mira a ti.',
                    opts=[('w', 'u_estoque'), ('s', 'bandada')]),
}

# ---------------------------------------------------------------- dónde se encuentra cada cosa (con su historia)
# at: clave del lugar (mundo.PLACES), dx/dy en casillas desde su centro; it: ('s', hechizo) o ('w', catalizador)
PICKUPS = [
    dict(k='peregrino_sello', at='brezal', dx=46, dy=-58, it=('w', 'm_sello_peregrino'),
         who='Un peregrino de la Llama Velada murió en el camino del Castillo Gris. Aún aprieta su sello.'),
    dict(k='peregrino_lanza', at='brezal', dx=48, dy=-56, it=('s', 'lanza_luz'),
         who='Una oración escrita en un trapo, junto al peregrino muerto.'),
    dict(k='ermitano_baston', at='brezal', dx=-44, dy=-26, it=('w', 'm_baston_ermitano'),
         who='Los huesos de un ermitaño entre los brezales. Huyó de la Torre de las Mil Lentes hace mucho.'),
    dict(k='ermitano_saeta', at='brezal', dx=-42, dy=-24, it=('s', 'saeta'),
         who='Un cuaderno de aprendiz con la primera lección de la Torre, mil veces repetida.'),
    dict(k='brezal_altar', at='brezal', dx='9', it=('s', 'curar'),
         who='En el altar de Brezal, entre velas, alguien dejó escrita la oración de la Llama sanadora.'),
    dict(k='capilla_sello', at='castillo_gris', dx='6', dy=None, it=('w', 'm_sello_guardia'),
         who='En la capilla de la Guardia Gris, sobre el reclinatorio del capellán.'),
    dict(k='capilla_bendicion', at='castillo_gris', dx='7', dy=None, it=('s', 'bendicion'),
         who='El misal del capellán, abierto por la bendición de las espadas.'),
    dict(k='primeros_baston', at='ruinas_primeros', dx=3, dy=-5, it=('w', 'm_baston_primeros'),
         who='Entre las piedras de las Ruinas de los Primeros, donde las paredes aún brillan de noche.'),
    dict(k='primeros_hoja', at='ruinas_primeros', dx=-4, dy=-5, it=('s', 'hoja_lunar'),
         who='Grabada en una losa caída. Solo se entiende si la lees como la leían los Primeros.'),
    dict(k='torre_baston', at='torre_lentes', dx=0, dy=-6, it=('w', 'm_baston_lentes'),
         who='Sobre la mesa del último maestro de la Torre, que no llegó a irse.'),
    dict(k='torre_gran', at='torre_lentes', dx=4, dy=-4, it=('s', 'gran_saeta'),
         who='Una página arrancada de la biblioteca de la Torre.'),
    dict(k='torre_lluvia', at='torre_lentes', dx=-4, dy=-4, it=('s', 'lluvia'),
         who='Los apuntes de un aprendiz paciente.'),
    dict(k='torre_rayo', at='torre_lentes', dx=0, dy=4, it=('s', 'rayo_lentes'),
         who='En el corazón de la Torre, bajo la lente más grande.'),
    dict(k='catedral_onda', at='catedral', dx=-6, dy=6, it=('s', 'onda_fe'),
         who='En un banco de la Catedral, entre libros de oraciones.'),
    dict(k='catedral_juicio', at='catedral', dx=6, dy=-6, it=('s', 'juicio'),
         who='Sobre el altar mayor de la Catedral de la Llama Velada.'),
    dict(k='catedral_sello', at='catedral', dx=0, dy=-8, it=('w', 'm_sello_llama'),
         who='El sello de un clérigo que dejó de creer.'),
    dict(k='ciudadela_escarcha', at='ciudadela', dx=5, dy=5, it=('s', 'escarcha'),
         who='En el puesto de un centinela de la Ciudadela del Invierno, congelado en su silla.'),
    dict(k='palafitos_llama', at='palafitos', dx=-5, dy=4, it=('s', 'llama_velada'),
         who='Entre las tablas quemadas de los Palafitos, donde predicaron los misioneros.'),
]

# equipo de magia con el que empieza cada origen
ORIGIN_MAGIC = {
    'hechicero': dict(cat='m_baston_aprendiz', spells=['saeta'], blue=1),
    'clerigo': dict(cat='m_sello_llama', spells=['curar', 'lanza_luz'], blue=1),
}


# ---------------------------------------------------------------- fórmulas
def max_fp(men):
    """Puntos de magia máximos según la Mente (rinde menos a partir de 40 y 60)."""
    a = max(0, min(men, 40) - 10)
    b = max(0, min(men, 60) - 40)
    c = max(0, men - 60)
    return round(50 + 4 * a + 2 * b + 0.8 * c)


def slots(men):
    """Huecos de memoria para hechizos según la Mente."""
    return min(8, 2 + sum(1 for t in (14, 18, 24, 30, 38, 46) if men >= t))


def blue_amount(mfp):
    """PM que devuelve un frasco azul."""
    return max(30, round(mfp * 0.4))


def meets(attrs, req):
    """Atributos que faltan para un requisito: {atributo: valor pedido}."""
    return {a: v for a, v in req.items() if attrs.get(a, 10) < v}


def item_spell(key):
    """Objeto «hechizo» tal como se ve en el suelo y en las fichas."""
    s = SPELLS[key]
    return {'t': 'h', 'k': key, 'n': s['n'], 'r': 3 if s.get('boss') else 2}


def item_soul(boss):
    s = SOULS[boss]
    return {'t': 'o', 'k': boss, 'n': s['n'], 'r': 4}
