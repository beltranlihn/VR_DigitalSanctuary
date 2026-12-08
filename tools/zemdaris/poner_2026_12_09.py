"""poner_2026_12_09.py: deja en VR_Test/Saved/ClaudeScripts/Zemdaris/noche/ lo que lee el editor para la calibracion en dos partes, los resultados y el EEG del HUD (codigo.json, texturas y mallas)."""
import os, sys, json, shutil, subprocess
A = os.path.dirname(os.path.abspath(__file__)); O = os.path.abspath(os.path.join(A, '..', '..', 'VR_Test', 'Saved', 'ClaudeScripts', 'Zemdaris', 'noche')); os.makedirs(O, exist_ok=True)
sys.path.insert(0, os.path.join(A, 'paso')); import codigo as K
rd = lambda *p: open(os.path.join(A, *p), encoding='utf-8').read()
json.dump({'luz': K.luz, 'tinta': K.tinta, 'res': rd('resultados', 'atlas_rects.hlsl') + rd('resultados', 'ZemResultadosPS_body.hlsl')}, open(os.path.join(O, 'codigo.json'), 'w', encoding='utf-8'))
for c, n, v in (('paso', 'T_ZemPasoAtlas', 'D'), ('resultados', 'T_ZemResultadosAtlas', 'C'), ('hud', 'T_ZemHudAtlas', 'B')): shutil.copy2(os.path.join(A, c, n + '.png'), os.path.join(O, n + v + '.png'))
subprocess.run([sys.executable, os.path.join(A, 'paso', 'gen_malla.py'), O], check=True); print(O)
