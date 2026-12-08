# seco.py - prueba en seco de p1..p9 (dos pasadas) con el editor simulado de ../seco.py
import os
A = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(A, '..', 'seco.py'), encoding='utf-8').read(); __file__ = os.path.join(A, '..', 'seco.py')
exec(compile(s[:s.index('for vuelta in')].replace("'Zemdaris', 'resultados')", "'Zemdaris', 'paso')").replace("'BP_DemoHudKit_SC_C_1', 'BP_DemoResults_SC_C_1'", "'BP_DemoHudKit_SC_C_1', 'BP_DemoVoice_SC_C_1'"), 'seco', 'exec'))
NEU = ed.niv
for v in (1, 2):
    print('--- pasada', v); ed.niv = NEU
    for f in fs(r"p[1-5]"): corre(f)
    ed.niv = '/Game/Zemdaris/Maps/L_Zem_Menu'; corre('p6_colocar.py'); corre('p7_guardar_nivel.py'); assert len(ed.act) == 3, ed.act
corre('p9_quitar.py'); assert len(ed.act) == 2
# el titulo del nivel: poner, repetir, volver; y que se niegue si alguien cambio los valores
ed.act.append('BP_ZemFlow_SC_C_0'); col = lambda *v: dict(zip('rgba', v + (1.0,)))
for n, v0, pa, f2 in (('Breath', 0.5, 2.7, 1.8), ('Heart', 0.5, 2.7, 1.8), ('Draw', 1.2, 3.0, 1.5)):
    ed.niv = '/Game/Zemdaris/Maps/L_Zem_' + n; I = ed.niv + '.L:PersistentLevel.BP_ZemFlow_SC_C_0'; V0 = {'VeilA0': 3.0, 'VeilA1': 6.0, 'PanelAt': 9.8, 'TitleHide': 9.4, 'CTop': col(0.16, 0.22, 0.4), 'CHor': col(0.3, 0.4, 0.62)}; ed.p[I] = dict(V0)
    corre('p8_titulo.py'); q = ed.p[I]; assert (q['VeilA0'], q['VeilA1'], q['PanelAt'], q['TitleHide'], q['CTop']['r']) == (v0, 3.5, pa, 0.0, 0.86), q
    assert pa + 1.0 > q['VeilA1'] and abs(pa + 1.0 + f2 - 5.5) < 1e-6; corre('p8_titulo.py'); corre('p8_titulo_volver.py'); assert ed.p[I] == V0, ed.p[I]
ed.p[I]['TitleHide'] = 5.0; g = {'execute_tool': ed}; exec(open(os.path.join(O, 'p8_titulo.py'), encoding='utf-8').read(), g); assert 'PARAR' in g['run']() and ed.p[I]['TitleHide'] == 5.0; print('titulo: pone, vuelve y se niega bien')
t = s[s.index("hist = ''"):].replace("('codes_panel.json', 'codes_hud.json', 'codes_fin.json')", "('codes_paso.json',)").replace("('res', 'hud')", "('paso',)")
exec(compile(t, 'ids', 'exec'))
