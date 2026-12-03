# Pruebas sin ventana

Ejecutar desde la carpeta del juego con el Python del entorno:

    .venv/bin/python pruebas/t_dg_srv.py            # servidor: 8 jefes de mazmorra (despertar, ataques, fase 2, arma)
    .venv/bin/python pruebas/t_dg_cli.py vanguardia [jefe...]   # capturas de cada mazmorra
    .venv/bin/python pruebas/t_fin_cli.py           # capturas de las 4 arenas finales por fase
    .venv/bin/python pruebas/fuzz.py 1 25           # semilla, iteraciones: habilidades/armas/reliquias al azar
    .venv/bin/python pruebas/grid.py rey_ceniza     # junta capturas en una cuadrícula (G_<jefe>.png)
    .venv/bin/python pruebas/t_amb_cli.py [B_PLAINS...]  # escenario vivo por bioma + coste por fotograma
    .venv/bin/python pruebas/t_anim_cli.py [personaje]  # andar con huellas, golpes, muertes y manchas
    .venv/bin/python pruebas/t_menus.py [titulo|pausa|...]  # capturas de los menús (M_*.png)

Usan `HOME` en una carpeta temporal (`/tmp/nocturna_pruebas/home`) para no tocar el guardado real,
y dejan las capturas en `/tmp/nocturna_pruebas/capturas`.
