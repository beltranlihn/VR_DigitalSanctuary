# Avance hacia la ventana (2026-12-08)
`avance_1.json` = lo que cambia en `BP_ZemMenuArte_SC`: variables `Av*`, funciones `ZArtAvance`, `ZArtDeFrente`, `ZArtMueve`, y `ZArtPaso`.
- Fase 6: se disuelve la figura; a 1,45 s ventana y haz se apagan. A oscuras el lugar gira 28,17° y baja 65 cm alrededor de los ojos: la ventana queda centrada al frente. Vuelve a abrir en 0,8 s.
- Desde 3 s el lugar viene hacia la persona (el pawn no se toca): `AvObj` cm/s, arranque de 7 cm/s². En la fase 8 la velocidad se calcula para cruzar el plano de luz 2,5 s después de empezar el portal.
- `AvTope` (cm, en la instancia): hasta dónde avanza. Sin el portal, 470.
- Volver: `BP_ZemMenuArte_SC` del commit 251ec13.

## Parte 2 y 3: gráficas, cruce y blanco
`avance_2.json` = lo que se agrega a `BP_ZemMenuArte_SC`: `ZArtCruce`, `ZArtCen`, `Paso`, `AvLejos`, y cambian `ZArtDeFrente` y `ZArtMueve`. El shader, los tiempos y el Blueprint `BP_ZemPaso_SC` salen de `tools/zemdaris/paso/`.
- Una sola ventana: la esfera del Paso se recorta con el disco de luz real del muro, visto desde cada ojo. `ZArtCen` le pasa el centro (`Cen`) en cada cuadro. Arranca con el mismo color de la ventana y aclara en 3 s; el haz se apaga a la vez.
- A menos de 2,5 m el disco opaco del muro se corre 15 m hacia atrás (`Fondo`, en `M_ZemVentana_SC`): si no, taparía la esfera al acercarse.
- El plano de luz se cruza 2,5 s después de empezar el portal. 1,3 s más tarde el lugar se esconde (ya todo es luz).
- Perillas en la instancia de `BP_ZemMenuArte_SC`: `AvObj` = velocidad durante la bienvenida (cm/s, 17); `AvLejos` = cuánto más lejos empieza la ventana (cm, 0). Desde las gráficas la velocidad se calcula sola para cruzar a tiempo: para ir más rápido, subir `AvLejos`.
- Perillas en `BP_ZemPaso_SC`: `DestinoX` y `DestinoY` = dónde aterriza el índice (m, sobre un plano a 1,5 m); `ConCalibracion`, `ConTitulo`.
- `BP_ZemFlow_SC` de los tres niveles: velo color hueso, sin título propio, abre a los 0,5 s (Draw 1,2). Valores de antes en `tools/zemdaris/paso/ue_titulo.py`.
- Volver: borrar `Zem_Paso` y `Zem_HUD3` de `L_Zem_Menu` y reponer los tres niveles, `BP_ZemMenuArte_SC` y `M_ZemVentana_SC` del commit f4dfcde.

## Calibración: las gráficas crecen con la ventana (2026-12-08, 13:20)
- `ZemPasoPS_body.hlsl`: las gráficas miden siempre lo mismo (`ESC` 0,90, unos 36 grados) y la apertura no las corta: la tinta se junta aparte y va encima de la luz. Es oscura sobre lo celeste y clara sobre el muro; el cambio se calcula desde el centro de la cabeza (`Cab`, `PasoCabeza`), igual para los dos ojos.
- Las cuatro lecturas entran juntas 0,5 s antes de nombrar la primera, a media tinta; cada una toma su tinta y su color al nombrarla. Se van en `UN` (`tiempos.py`), ya empezada la frase Z04. Los tiempos de las voces no cambian.
- `ZArtRitmo` (`ritmo.dsl`), llamada al final de `ZArtDeFrente`: en inglés la bienvenida avanza 1,28 veces más rápido, porque dura menos. En la instancia de `L_Zem_Menu`: `AvObj` 25, `AvLejos` 110 (la ventana empieza la calibración a unos 2,75 m: las gráficas quedan enteras sobre lo celeste con la cabeza 20 cm corrida). En `ZArtCruce` el disco del muro retrocede a 1,7 m (392,4).
- `ZArtApaga` (`apaga.dsl`), última del Tick: el haz y la mancha del piso se apagan juntos entre 0,3 y 2,1 s de la calibración. El haz parte de 0,36, el valor del material: antes saltaba a 0,6 al empezar.
- Volver: `M_ZemPaso` y `BP_ZemMenuArte_SC` del commit 1472a6a.

## Calibración: registro de EEG, filas y dos materiales (2026-12-09)
- El relato: seis canales de EEG y uno de ECG se escriben de izquierda a derecha; cuando la voz nombra una medida, un barrido de su color separa esa banda en una fila (nombre, escala de 25 marcas, señal con su energía, cifra); las cuatro ondas se aquietan, se juntan en un cordón y el cordón se cierra en el anillo de la Armonía. Los tiempos de las voces no cambian.
- `BP_ZemPaso_SC.Esfera` usa `SM_ZemPasoMalla_SC` (`tools/zemdaris/paso/gen_malla.py`): ranura 0 = la esfera, `M_ZemPaso` (`paso_comun` + `paso_luz`); ranura 1 = el recorte del frente, `M_ZemPasoTinta` (`paso_comun` + `paso_tinta`). Los grafos no cambiaron: los parámetros se ponen "onMaterials" y llegan a las dos ranuras.
- Por qué dos: en un solo shader toda la vista pagaba las gráficas. Medido en el Quest 3: de 17,8 ms, 56 fps y 140 cuadros repetidos a 11,8 ms, 72 fps y 8-10 (dos pasadas). Las ondas van horneadas en el atlas (`gen_registro.py`, tiras `R_B0..R_B2` = la misma función `banda()` del shader), antes se calculaban con 9 evaluaciones por píxel.
- Atlas: `T_ZemPasoAtlasD` (también lo lee `M_ZemVuelo`: las piezas de arriba no se pueden mover). Orden: `gen_atlas.py`, `gen_registro.py`, `gen_malla.py`, y `tools/zemdaris/poner_2026_12_09.py` deja todo para el editor. Ver sin Unreal: `python tools/zemdaris/paso/ver.py 2.2,4.4,7.4 0`.
- Resultados (`M_ZemResultados`, `T_ZemResultadosAtlasB`): las cuatro filas llevan la señal de su banda en el color de la calibración, más ancha, y la cifra más grande; la actividad cerebral es un EEG realista (`canal()` en `zem_atlas.py`). HUD (`T_ZemHudAtlasB`): el mismo tipo de EEG en la ventana.
- Volver: los `.uasset` del commit 9289ff9.
