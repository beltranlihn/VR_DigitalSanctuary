# hoja.py SALIDA COLS ANCHO archivos... : ojo izquierdo, enderezado 14 grados no; recorte central
import sys; from PIL import Image, ImageDraw
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=sys.argv[4:]; h=int(w*0.8); r=-(-len(f)//c); H=Image.new('RGB',(c*w,r*h))
for i,x in enumerate(f):
    im=Image.open(x).convert('RGB'); im=im.crop((0,0,im.width//2,im.height)); W,A=im.size; im=im.rotate(-21,resample=Image.BICUBIC).crop((int(W*.08),int(A*.12),int(W*.98),int(A*.12)+int(W*.9*.8))).resize((w,h),Image.LANCZOS)
    H.paste(im,((i%c)*w,(i//c)*h)); ImageDraw.Draw(H).text(((i%c)*w+8,(i//c)*h+6),x[5:-4],fill=(255,60,60))
H.save(o,quality=88); print(H.size)
