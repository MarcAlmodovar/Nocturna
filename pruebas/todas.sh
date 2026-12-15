#!/bin/sh
# La batería de pruebas sin ventana (cada una imprime OK/ok al final) y dos pasadas de fuzz (ERRS 0 = sin errores).
# Uso: sh pruebas/todas.sh > /tmp/bateria.txt 2>&1   (tarda unos 25 minutos)
cd "$(dirname "$0")/.."
for t in t_zonas_fuga t_corrupcion t_atajos t_ebano t_bastian t_catedral t_ilse t_odo t_hundida t_reina t_desierto t_osric t_sanguijuela t_llama t_puestos t_caras t_fauna t_caminos t_sitios t_ecos t_escritos t_plantas t_montanas t_lisandro t_ciervo t_corvina t_misiones t_castillo t_molino t_pueblos t_vecinos t_casa t_muerte t_mando \
         t_inventario t_prologo t_h2 t_historia t_menus t_h3 t_magia t_armas t_creador t_vista34_jug t_consumibles t_herrero; do
    echo "== $t"
    timeout 900 .venv/bin/python pruebas/$t.py 2>&1 | grep -v "^pygame" | tail -2
done
echo "== fuzz historia"
HISTORIA=1 timeout 1500 .venv/bin/python pruebas/fuzz.py 41 40 2>&1 | grep -v "^pygame" | tail -1
echo "== fuzz"
timeout 1500 .venv/bin/python pruebas/fuzz.py 1 25 2>&1 | grep -v "^pygame" | tail -1
