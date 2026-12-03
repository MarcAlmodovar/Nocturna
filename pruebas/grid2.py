import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os,pygame
from data import FINALS
D=os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas')
tw,th=480,270
g=pygame.Surface((tw*3,th*4))
for r,k in enumerate(FINALS):
    for c in range(3):
        f=f'{D}/F_{k}_{c}.png'
        if os.path.exists(f): g.blit(pygame.transform.smoothscale(pygame.image.load(f),(tw,th)),(c*tw,r*th))
pygame.image.save(g,f'{D}/G_finales.png')
