# -*- coding: utf-8 -*-
"""Modo historia: la pantalla de muerte (paso 4 del plan, 2026-12-07: «pantalla de muerte con personalidad»).

Al morir, el mundo se apaga poco a poco y la luna de Nocturna se tiñe y se eclipsa. Se escribe «HAS MUERTO» letra a
letra y, debajo, una frase que depende de quién te ha matado y de dónde: los jefes dicen la suya (jefes.DEFS 'kill'),
algunos enemigos con historia tienen la suya, y si no, habla la tierra de la región. Luego, las cuentas: quién fue,
cuántas runas se quedan en el suelo y dónde despiertas. Las muertes se cuentan en la partida.

Nada de frases genéricas: cada una sale de lo que ya cuenta la historia (HISTORIA.md) de ese sitio o esa gente.
"""

# lo que dice la tierra de cada región (mundo.REGIONS) cuando cae alguien en ella
REGION = {
    'limhaven': ['La hierba de Limhaven crece mejor donde cae alguien. Los campesinos lo saben y no lo dicen.',
                 'En las Praderas nadie entierra a los forasteros. Para eso están los cuervos del Rey.'],
    'umbrio': ['El Bosque Umbrío no te mata: solo espera a que se te olvide por dónde viniste.',
               'Los árboles del Umbrío ya tienen nombre para ti. No es uno bonito.'],
    'cienaga': ['La Ciénaga Podrida se queda con todo: con las botas, con las runas, con el nombre.',
                'En la Ciénaga los muertos flotan un rato antes de decidir quedarse.'],
    'necropolis': ['En la Necrópolis Maldita morir es solo cambiar de vecinos.',
                   'Las lápidas de la Necrópolis tienen huecos sin nombre. Esta vez no era el tuyo. Todavía.'],
    'cumbres': ['En las Cumbres Gélidas el frío no mata. Solo te convence de que te sientes un momento.',
                'La nieve de las Cumbres lo tapa todo en una noche. Hasta la vergüenza.'],
    'cristal': ['El Bosque Cristalino guarda tu reflejo. Él no se ha muerto: te espera.',
                'Los cristales cantan cuando cae alguien. Hoy han cantado por ti.'],
    'volcan': ['Las Fauces del Volcán no dejan cadáver: dejan ceniza, y la ceniza no se queja.',
               'Los fundidores dicen que el Volcán tiene hambre. Hoy ha comido.'],
    'desierto': ['El Desierto de Ceniza Dorada bebe la sangre antes de que llegue al suelo.',
                 'En la arena no se cuentan los muertos. Se cuentan los que vuelven.'],
    'solmeria': ['Solmeria brilla igual con un cadáver más en sus calles. Brilla mejor, dicen los del Rey.',
                 'En la Ciudad Dorada hasta morir cuesta: el oro se queda, tú no.'],
}

# enemigos con historia propia (data.ENEMIES); si no está, habla la región
FOE = {
    'bandido': 'Los bandidos del camino no odian a nadie. Solo cobran. Hoy has pagado tú.',
    'guardia_norte': 'La Guardia del Norte no pregunta de dónde vienes. Solo apunta en el libro que ya no vienes.',
    'templario': 'Los templarios rezan antes de matar. Por ti no han rezado mucho.',
    'inquisidor': 'El Inquisidor ya tenía tu nombre escrito. Solo faltaba la fecha.',
    'cultista': 'Los cultistas cantan sobre los caídos. La canción no habla bien de ti.',
    'pirata': 'Los piratas de la costa no se quedan con los muertos: se quedan con sus bolsas.',
    'ahogado': 'Los ahogados solo quieren compañía. Ahora la tienen.',
    'lobo': 'Los lobos no te guardan rencor. Tenían hambre, y tú pasabas por allí.',
    'lobo_escarcha': 'Los lobos de escarcha aúllan a la luna cuando cazan. Hoy la luna ha mirado.',
    'oso': 'El oso no sabía quién eras. Tampoco le importaba.',
    'nigromante': 'El nigromante ya sabe tu nombre. Mala cosa: es lo único que le hace falta.',
    'caballero_maldito': 'El caballero maldito juró proteger el camino. Se le olvidó de quién.',
    'caballero_ceniza': 'Los caballeros de ceniza no recuerdan por qué luchan. Tú tampoco lo recordarás un rato.',
    'momia': 'Las momias del desierto tienen tiempo. Mucho tiempo. Y paciencia para quien vuelve.',
    'sacerdote_sol': 'El sacerdote del Sol te ha dado su bendición. Era esta.',
    'gul': 'Los gules no tienen prisa. Comen despacio.',
    'yeti': 'Dicen en el Bastión que el yeti no existe. Díselo a tus costillas.',
    'mamut': 'Nadie se pone delante de un mamut dos veces. Bueno: tú sí, si vuelves.',
    'djinn': 'El djinn te ha concedido un deseo: descansar. No lo pediste.',
    'espectro': 'El espectro solo quería que alguien lo viera. Ya lo has visto.',
    'banshee': 'La banshee lloraba por alguien. Ahora sabes por quién.',
    # la guarnición del Castillo Gris (castillo.py)
    'gris_soldado': 'Te criaste con ellos en el orfanato. Ellos no te han reconocido. O sí, y les ha dado igual.',
    'gris_ballestero': 'Desde las almenas del Castillo Gris se ve todo el camino. También se te veía venir a ti.',
    'gris_lancero': 'Los lanceros escoltan el carro de la Cosecha. Hoy llevarán uno más.',
    'sabueso_rey': 'Los sabuesos del Rey no muerden para matar. Muerden para llevarte al foso.',
    'gris_montero': 'Ilario apuntará tu nombre en el libro. Con buena letra.',
    'gris_carcelero': 'Bodo tiene celdas de sobra. Ninguna con tu nombre: no hace falta.',
    'cazarrecompensas': 'Cien coronas. Te ha salido barato morir.',
    'cazarrecompensas_arco': 'El cartel tenía tu cara. Ahora tiene una cruz encima.',
}

# la primera muerte de una partida
FIRST = 'La primera vez siempre pesa. Las demás pesan igual, pero ya sabes cuánto.'
# a partir de muchas muertes, la luna se ríe un poco
MANY = {10: 'Diez veces. La luna ya te conoce por el nombre.',
        25: 'Veinticinco. Hasta los cuervos se han cansado de esperarte.',
        50: 'Cincuenta muertes. Lo tuyo ya no es terquedad: es una religión.',
        100: 'Cien. En Brezal ya cuentan historias de ti. Ninguna termina bien, y todas empiezan otra vez.'}


def epitaph(kind, boss_line, region_key, deaths, seed=0):
    """La frase de debajo del título."""
    if deaths in MANY:
        return MANY[deaths]
    if deaths == 1:
        return FIRST
    if boss_line:
        return '«' + boss_line + '»'
    if kind in FOE:
        return FOE[kind]
    lines = REGION.get(region_key) or REGION['limhaven']
    return lines[seed % len(lines)]
