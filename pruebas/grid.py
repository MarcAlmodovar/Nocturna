import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import os,sys,pygame
D=os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas')
kind=sys.argv[1]
names=['0entrada','intro1','intro2','intro3','intro4','combate','fase2','liberada']
tw,th=480,270
g=pygame.Surface((tw*4,th*2))
for i,n in enumerate(names):
    f=f'{D}/{kind}_{n}.png'
    if os.path.exists(f):
        g.blit(pygame.transform.smoothscale(pygame.image.load(f),(tw,th)),((i%4)*tw,(i//4)*th))
pygame.image.save(g,f'{D}/G_{kind}.png')
