#!/bin/sh
# La batería de pruebas sin ventana, varias a la vez. Cada una lleva su propia carpeta temporal (partidas y capturas), así que
# no se pisan. Al final sale una línea por prueba: «ok» o «FALLA», lo que ha tardado y lo último que ha escrito.
# Uso: sh pruebas/todas.sh [carpeta de resultados]        JOBS=8 para correr más a la vez (de serie, 5)
#      Las capturas quedan en <carpeta>/t/<prueba>/nocturna_pruebas/capturas y la salida entera en <carpeta>/out.
cd "$(dirname "$0")/.."
D=${1:-${TMPDIR:-/tmp}/nocturna_bateria}; export D
PY=${PY:-$PWD/.venv/bin/python}; export PY
mkdir -p "$D/out" "$D/t"; : > "$D/res.txt"
una='set -- $1; id=$(echo "$*" | tr " " "_"); n=$1; shift; mkdir -p "$D/t/$id"; T0=$(date +%s)
[ "$id" = fuzz_41_40 ] && export HISTORIA=1
TMPDIR="$D/t/$id" timeout 1500 nice -n 10 "$PY" pruebas/$n.py "$@" > "$D/out/$id.txt" 2>&1; r=$?
u=$(grep -v "^pygame" "$D/out/$id.txt" | tail -1 | cut -c1-160)
case "$n $u" in fuzz*"ERRS 0"*) ;; fuzz*) r=ERRS ;; esac
[ "$r" = 0 ] && e=ok || e="FALLA($r)"
echo "$e $id $(($(date +%s) - T0))s · $u" | tee -a "$D/res.txt"'
printf '%s\n' "t_zahir caballo" "t_zahir pie" "t_zahir rabia" "fuzz 41 40" "fuzz 1 25" t_ilse t_catedral t_hundida t_reina t_corvina \
    t_bastian t_osric t_sanguijuela t_lisandro t_ciervo t_castillo t_desierto t_zonas_fuga t_corrupcion t_atajos t_ebano \
    t_odo t_llama t_puestos t_caras t_fauna t_caminos t_sitios t_ecos t_escritos t_plantas t_montanas t_misiones t_molino \
    t_pueblos t_vecinos t_casa t_muerte t_mando t_inventario t_prologo t_h2 t_historia t_menus t_h3 t_magia t_armas \
    t_creador t_vista34_jug t_consumibles t_herrero t_gestos t_vista34 t_anim_cli |
    xargs -P "${JOBS:-5}" -I{} sh -c "$una" sh {}
echo "== $(grep -c '^ok' "$D/res.txt") bien, $(grep -c '^FALLA' "$D/res.txt") mal"
grep '^FALLA' "$D/res.txt" && exit 1 || exit 0
