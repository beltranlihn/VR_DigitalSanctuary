# gen_terminar.py - T_ZemTerminar_Text.png: la etiqueta "TERMINAR" del boton, con la caja de T_Finish_Text (2048 x 509, letra de 190 a 306)
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
ref = Image.open(os.path.join(H, '..', '..', '..', 'VR_Test', 'Saved', 'ClaudeScripts', 'Demo', 'T_Finish_Text.png')); bb = ref.convert('L').getbbox(); print(ref.size, ref.mode, bb)
f = ImageFont.truetype(os.path.join(H, '..', '..', '..', 'web', 'zemdaris-lab', 'marca', 'fuentes', 'LibreFranklin-VF.ttf'), 165)
f.set_variation_by_axes([350]); s = 'TERMINAR'
a = f.getbbox('E'); f = f.font_variant(size=round(165 * (bb[3] - bb[1]) / (a[3] - a[1]))); f.set_variation_by_axes([350]); tr = 30
w = [f.getlength(c) for c in s]; im = Image.new('L', ref.size, 0); d = ImageDraw.Draw(im); x = (ref.size[0] - sum(w) - tr * (len(s) - 1)) / 2
for c, k in zip(s, w): d.text((x, 0), c, font=f, fill=255); x += k + tr
g = im.getbbox(); o = Image.new('L', ref.size, 0); o.paste(im.crop((0, g[1], ref.size[0], g[3])), (0, bb[1])); o = o.convert(ref.mode) if ref.mode != 'L' else o
o.save(os.path.join(H, 'T_ZemTerminar_Text.png')); print(o.getbbox())
