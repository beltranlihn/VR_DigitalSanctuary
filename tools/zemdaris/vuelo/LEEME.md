# El vuelo de Harmony (arreglo 4)

El índice ya no se encoge dentro del dibujo de la esfera hacia un punto fijo. En `tVI` pasa a un plano propio (`Vuelo`, en `BP_ZemPaso_SC`) que viaja 1,5 s y cada cuadro lee dónde está **la cuna derecha del HUD** (`CunaD`). Queda 0,1 s quieto encima, mide el error y cambia de lugar con ella en un solo cuadro.

| | EN | ES |
|---|---|---|
| Se instala el HUD y empieza el vuelo (`tVI`; antes el HUD entraba en `tEN`) | 12,94 | 15,70 |
| Llega | 14,44 | 17,20 |
| Cambio por `CunaD` (el HUD termina de armarse 1,35 s después de instalarse) | 14,54 | 17,30 |
| Portal (no cambia) | 14,63 | 17,46 |

**Estado (2026-12-08, 15:05): integrado en el proyecto.** El subtítulo del menú NO se mueve: el solape de las fotos venía de la cámara retrasada del robot de Windows y lo arregló `HudSigue` en `BP_ZemHud3_SC`.

## Integrar (con `Test_QuestCtrl` abierto, sin PIE)
`python tools/zemdaris/vuelo/gen_vuelo.py` ya escribió los pasos en `VR_Test/Saved/ClaudeScripts/Zemdaris/vuelo/`. Cada uno es un script para `execute_tool_script`, se puede repetir y devuelve `err` vacío si salió bien.
1. `v1_material.py`: crea `Materials/Paso/M_ZemVuelo`. Tiene que decir 6/6 y 2/2 entradas, 3 de 3 salidas.
2. `v2_compila.py`: lo recompila y lo guarda. Buscar `M_ZemVuelo` y `error` en el log.
3. `v3_estructura.py`: variables, funciones vacías y el plano `Vuelo` en `BP_ZemPaso_SC`.
4. `v4_ids.py`: solo lee. `faltan` tiene que salir vacío. Sin antecedente en el repo: `Transformation|GetRightVector` (si se llama distinto, cambiarlo en `gen_vuelo.py` y regenerar).
5. `v5_grafos.py`: escribe 9 funciones nuevas y 4 que cambian. Vacía cada grafo antes de escribir. Si devuelve `faltan`, correr otra vez con esas en `FUNCS`.
6. `v6_esfera.py`: **al final**, cambia tres líneas del nodo `ZemPasoPS` en `M_ZemPaso`. Para si el código vivo no es el esperado.
7. Guardar `M_ZemVuelo`, `BP_ZemPaso_SC`, `M_ZemPaso`. El nivel `L_Zem_Menu` no hace falta tocarlo.
8. (Hecho; desde el 12-09 ese cuerpo son `paso_comun`, `paso_luz` y `paso_tinta.hlsl`, que arma `paso/codigo.py`.) En el repo: copiar `ZemPasoPS_body_nuevo.hlsl` sobre `tools/zemdaris/paso/ZemPasoPS_body.hlsl`. `gen_paso.py` no conoce estas funciones: no volver a correr su `p5_grafos.py`. (`probar_vuelo.py` compara con el cuerpo viejo: después de copiarlo, su asserción salta.)

## Material `M_ZemVuelo` (unlit, translúcido, dos caras)
- Nodo `ZemVueloPS` (`ZemVueloPS_custom.hlsl`, salida Float3 + `Alpha`): `UV`, `Fl` 0, `Idioma` 0, `Indice` 61, `Atlas` = `T_ZemPasoAtlasB`, `AtlasH` = `T_ZemHudAtlas` (objetos de textura, LinearGrayscale).
- Nodo `ZemVueloVS` a World Position Offset: `P` (WorldPosition, CameraRelativeNoOffsets), `Cerca` 0,093.

## Blueprint
Variables: `Fl`, `Lejos` (float) · `Va`, `Vb` (Vector) · `Pegado`, `Llego` (bool) · `Hud` (BP_ZemHud3_SC). Componente `Vuelo`: plano del motor, orden 64 (piezas del HUD 60, cunas 62).

| Función | Antes | Después |
|---|---|---|
| `PasoHud` | instala el kit y pone `Pieza` en 60 | guarda `Hud`, instala y llama a `PasoHudN` |
| `PasoHudN` | — | `Pieza` en 60; con calibración esconde `CunaD` y empieza el vuelo; sin calibración no hay vuelo |
| `PasoPortal` | `PasoHud` en `tEN` (13,84 / 16,60) | en `tVI` (12,94 / 15,70) |
| `PasoTick` | … `PasoPortal` | … `PasoPortal`, `VueloTick` |
| `PasoPrepara` | — | además esconde `Vuelo` al terminar de preparar |

## Comprobado fuera de Unreal (`probar_vuelo.py`, `probar_camino.py`)
- Los dos shaders compilan como HLSL. Vuelo: 321 instrucciones. La esfera baja de 753 a 721.
- **Inicio contra la esfera** (EN y ES, 60 y 61, 780 px): la caja de la tinta difiere en 1 px como mucho; la diferencia media en la tinta es 0,003 (de 1).
- **Llegada contra `ZemHudCunaPS`**: al tamaño de las gafas (48 px) es idéntico; a 400 px, 0,008 como mucho (un nivel de 8 bits).
- El camino sale del anillo de la calibración (lámina a 150 cm; plano a escala 1,47610 y 12,43 cm más arriba) y llega a 33,5 cm y 3,9°. Las medidas las escribe `gen_vuelo.py`.
- Al pasar de la esfera curva al plano, el borde del anillo salta 0,04° por ojo con la cabeza centrada, 0,12° con la cabeza 10 cm corrida y 0,24° con 20 cm.

## Sin comprobar
- Nada se ha corrido en Unreal: ni los scripts, ni los ids, ni el dibujo. En el log hay que buscar `ZEMPASO: harmony llega. error cm … grados … giro … tamano … hud ver …`: los tres primeros cerca de 0, `tamano` y `hud ver` en 1.
- El cambio de colgarlo del mundo a colgarlo del HUD (mitad del vuelo) solo se puede juzgar en las gafas: corrige la pose al dibujar y en Windows eso no existe.
- Con la cabeza muy corrida la tinta de la esfera puede ir clara sobre el muro; el plano la dibuja siempre oscura.
