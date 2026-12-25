# Pruebas sin ventana

Ejecutar desde la carpeta del juego con el Python del entorno:

    .venv/bin/python pruebas/t_dg_srv.py            # servidor: 8 jefes de mazmorra (despertar, ataques, fase 2, arma)
    .venv/bin/python pruebas/t_dg_cli.py vanguardia [jefe...]   # capturas de cada mazmorra
    .venv/bin/python pruebas/t_fin_cli.py           # capturas de las 4 arenas finales por fase
    .venv/bin/python pruebas/fuzz.py 1 25           # semilla, iteraciones (~180 fotogramas cada una): todo al azar
    .venv/bin/python pruebas/grid.py rey_ceniza     # junta capturas en una cuadrícula (G_<jefe>.png)
    .venv/bin/python pruebas/t_amb_cli.py [B_PLAINS...]  # escenario vivo por bioma + coste por fotograma
    .venv/bin/python pruebas/t_anim_cli.py [personaje]  # andar con huellas, golpes, muertes y manchas
    .venv/bin/python pruebas/t_menus.py [titulo|pausa|...]  # capturas de los menús (M_*.png)

Fase D (mecánicas y contenido):

    .venv/bin/python pruebas/t_d_srv.py             # élites, postura y debilidades (servidor)
    .venv/bin/python pruebas/t_d_cli.py             # élites y postura (capturas)
    .venv/bin/python pruebas/t_eventos.py           # eventos del mundo (luna, meteoro, caravana, errante, grieta)
    .venv/bin/python pruebas/t_pactos.py            # pactos y Niveles de Noche
    .venv/bin/python pruebas/t_herrero.py           # herrera: mejorar, reforjar, renombrar
    .venv/bin/python pruebas/t_bestiario.py         # bestiario y páginas
    .venv/bin/python pruebas/t_senales.py           # señales entre dos jugadores
    .venv/bin/python pruebas/t_consumibles.py       # consumibles e invocaciones
    .venv/bin/python pruebas/t_talismanes.py        # familias de talismanes y parejas
    .venv/bin/python pruebas/t_clima.py             # lluvia, tormenta, niebla y variantes
    .venv/bin/python pruebas/t_cazador.py           # cazadores de la noche
    .venv/bin/python pruebas/t_diario.py            # reto diario
    .venv/bin/python pruebas/t_obras.py             # obras del Bastión
    .venv/bin/python pruebas/t_catacumbas.py        # catacumbas con trampas
    .venv/bin/python pruebas/t_zonas.py             # coliseo, torre, ciudad hundida, bosque de setas
    .venv/bin/python pruebas/t_enemigos_d.py        # enemigos nuevos por bioma y sus rasgos
    .venv/bin/python pruebas/t_encargos.py          # personajes y encargos
    .venv/bin/python pruebas/t_sonido.py            # sonido: música/ambiente según la situación, posicional, formas de onda

Fase H0 (vista 3/4):

    .venv/bin/python pruebas/t_vista34.py [jefes]   # todos los enemigos (o jefes) de pie en filas (V_enemigos_N.png)
    .venv/bin/python pruebas/t_vista34_jug.py      # Bastión, caballo, formas y jugador caído (V_*.png)
    .venv/bin/python pruebas/t_vista34_montana.py  # junto a una montaña: acantilados (V_montana.png)

Fase H1 (mundo grande del modo historia):

    .venv/bin/python pruebas/t_historia.py          # lugares y regiones (H_*.png), cabalgar midiendo ms, mapa, guardar y restaurar
    HISTORIA=1 .venv/bin/python pruebas/fuzz.py 41 40   # fuzz en el modo historia (teletransportes por todo el mundo)
    .venv/bin/python pruebas/t_magia.py             # magia de la historia: hechizos, PM, gracia, Mirla y almas (M_*.png)
    .venv/bin/python pruebas/t_armas.py             # armas de la historia: botín, sitios, tiendas, Anselmo y ataques (A_*.png)
    .venv/bin/python pruebas/t_prologo.py           # prólogo de la historia, de la introducción a Brezal (P_*.png; ORIGEN=clerigo...)
    .venv/bin/python pruebas/t_inventario.py        # HUD e inventario por categorías de la historia, una sola arma (I_*.png)
    .venv/bin/python pruebas/t_pueblos.py           # cada pueblo con su plano, gracia, mercader y tejados (V_*.png)
    .venv/bin/python pruebas/t_vecinos.py           # vecinos: rutas andables, pasean, frases sueltas, [E] (N_*.png)
    .venv/bin/python pruebas/t_casa.py              # la casa: comprar en Brezal y el Puerto, módulos, muebles, guardado (C_*.png)
    .venv/bin/python pruebas/t_molino.py            # H4b: Benita, la llave, el molino, la Bestia (2 fases), vecinos y guardado (B_*.png)
    .venv/bin/python pruebas/t_castillo.py          # H4c: el diezmo, el rastrillo, la guarnición, Bodo, la celda, el atajo y la vuelta (G_*.png)
    .venv/bin/python pruebas/t_ciervo.py            # H4e: el Claro del Ciervo, el Ciervo de Musgo (raíces, embestidas, fase 2), alma, Mirla y Diario (U_*.png)
    .venv/bin/python pruebas/t_corvina.py           # H4d: la torre, Lady Corvina (cuervos, desaparecer, estocadas, fase 2), alma y Diario (V_*.png)
    .venv/bin/python pruebas/t_misiones.py          # el Diario: rumores, misiones nuevas y cumplidas, seguir una, [J], ratón y mapa (Q_*.png)
    .venv/bin/python pruebas/t_muerte.py            # pantalla de muerte: quién, frase, runas, dónde despiertas, contador (M_*.png)
    .venv/bin/python pruebas/t_mando.py             # mando: sticks, RB/RT, A, B, Start y Back, menús (sin capturas)

Las pruebas de la historia que no son del prólogo ponen `NOCTURNA_SIN_PROLOGO=1` (la ranura nueva empieza ya en Brezal).

Fase H2 (personaje):

    .venv/bin/python pruebas/t_h2.py                # ranura, origen, gracias, subir nivel, viajar, armaduras, mancha, guardado (H2_*.png)
    .venv/bin/python pruebas/t_creador.py           # creador: deslizadores, teclado, deshacer, azar por pestaña, nombre (H2_creador_tab*.png)

Ayuda para probar a mano (con el juego cerrado; deja copia .bak):

    .venv/bin/python pruebas/desbloquear_mapa.py 1  # ranura 1: todo el mapa, todos los lugares y todas las gracias

Fase H3 (jefes):

    .venv/bin/python pruebas/t_h3.py                # niebla, pelea, poses, fase 2, reinicio al morir, victoria, botín, guardado (H3_*.png)

En las pruebas `g.frame` ya hace avanzar el servidor local; no hace falta llamar a `srv.update`.

Usan `HOME` en una carpeta temporal (`/tmp/nocturna_pruebas/home`) para no tocar el guardado real,
y dejan las capturas en `/tmp/nocturna_pruebas/capturas`.

Capturas sueltas del modo historia (V_*.png en capturas): un lugar o sitio por nombre, o una casilla «x,y»:

    .venv/bin/python pruebas/vista.py castillo brezal 1184,3808

Toda la batería, varias pruebas a la vez (`JOBS=8` para más; al final dice cuántas van bien y mal, y la salida de cada una
queda en `/tmp/nocturna_bateria/out`):

    sh pruebas/todas.sh > /tmp/bateria.txt 2>&1
