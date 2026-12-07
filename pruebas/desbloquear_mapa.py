"""Ayuda para probar: desbloquea en una ranura del modo historia todo el mapa, todos los lugares y todas las gracias.
Uso (con el juego cerrado):  .venv/bin/python pruebas/desbloquear_mapa.py <ranura>   (hace copia .bak antes)."""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
import mundo
import historia_guardado as hg

n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
path, map_path = hg.slot_paths(n)
if not os.path.exists(path):
    sys.exit(f'La ranura {n} está vacía')
for f in (path, map_path):
    if os.path.exists(f):
        shutil.copy(f, f + '.bak')
P = mundo.plan()
DISC = 96
ND = mundo.WORLD // DISC
# mapa: todas las celdas vistas y todos los sitios descubiertos
m = hg._read(map_path) if os.path.exists(map_path) else {}
m['seen'] = [[x, y] for x in range(ND) for y in range(ND)]
m['sites'] = list(range(len(P.sites)))
hg.use_slot(n)
hg.save_map(m)
# gracias: todas encendidas para cada personaje guardado en la ranura
sv = hg._read(path)
for name, e in sv.get('players', {}).items():
    e['graces'] = list(range(len(P.graces)))
    print(f'{name}: {len(P.graces)} gracias encendidas')
hg._write(path, sv)
print(f'Ranura {n} ({sv.get("pj", {}).get("name")}): mapa entero ({ND}×{ND} celdas) y {len(P.sites)} lugares descubiertos')
