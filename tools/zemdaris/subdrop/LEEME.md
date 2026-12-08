# ZEMDARIS · el "subdrop" del inicio y el final (arreglo 6)

Nota de Beltrán: "Cuando inician y terminan las experiencias, hay un audio como de subdrop que es malisimo. Simplemente usar el
sonido de entrada y salida de animacion de los sensores."

🔴 **REEMPLAZADO el 2026-12-09.** Beltrán rechazó también los sonidos que se pusieron acá (`VR_shep_scale_down_02` al terminar y `ProtoSelect` al aparecer:
"es como una sinusoide bajando. Es horrible"). Ya no suena nada al aparecer ni al desaparecer: ver [`../sin_sonido_aparicion/`](../sin_sonido_aparicion/LEEME.md).
La sección 4 **no se vuelve a aplicar**; las demás sirven para saber dónde estaba cada clip.

**Estado (2026-12-08, 15:02): APLICADO (A, B, C y D), leído de vuelta y guardado. No se ha oído en el juego.** En `L_Zem_Draw`, D1 quedó en None y no en `VR_shep_scale_down_02`: ese clip ya suena al guardar el dibujo.

Los segundos son los de la grabación de la pasada A0 (`zem_breath_1..4.wav`). **Solo existe grabación de ENTERING.** Lo de RECOGNIZING y
SURROUNDING sale de los grafos, los logs y los nombres guardados en los niveles: es deducido, no oído ni medido.

## 1. Qué clip es

| | Clip | Segundo | Prueba | Certeza |
|---|---|---|---|---|
| **Inicio** | `VR_shep_scale_up_01` | 19,30 | correlación 0,75 a 0,79, ganancia ~0,8; el mejor entre 253 sonidos del proyecto. 56 % de su energía está entre 20 y 120 Hz (pico en 100 Hz, dura 2,8 s). En la grabación la banda grave llega a −12 dB | **firme** |
| **Final** | `SND_Demo_InOut`, dos copias en el mismo cuadro | 179,60 | correlación 0,55, ganancia 2,1 (1,5 con un filtro corto). 52 % de su energía entre 20 y 120 Hz (pico en 99 Hz, 2,4 s). El log pone la caja de resultados y FINISH en ese instante | **probable, no concluyente** |
| Final, antes | `SND_Demo_HudOut` | 178,91 | correlación 0,2 a 0,4; el instante coincide con el log `HUDKIT: plop`. Es casi el mismo material que InOut (0,83 entre los dos) | por log y grafo; el audio solo no alcanza |

**Lo que no cierra:**
- El golpe grave de 179,6 mide unos −19 dB e InOut explica cerca del 30 % de esa energía. El ambiente se reinicia hacia 177,3 y se cruza
  consigo mismo; no se pudo restar limpio. `final3.py` lo intentó, explica solo el 16 % y queda **descartado**: no usar sus números.
- Beltrán habla de "las experiencias", en plural. `VR_shep_scale_up_01` al inicio suena **solo en ENTERING**. Lo común a las tres es la familia
  `SND_Demo_HudIn` / `HudOut` / `InOut`. `HudIn` tiene 84 % de graves (pico en 22 Hz) y suena en el menú, unos 10 s antes de entrar.

**Grabaciones que faltan para decidir del todo:** el menú desde que se instala el HUD hasta el cambio de nivel (segundos 44 a 56
aprox.), y el inicio y el final de RECOGNIZING y de SURROUNDING.

## 2. Dónde suena

| Experiencia | Momento | Clip | Blueprint y lugar |
|---|---|---|---|
| Las tres, antes de entrar | se instala el HUD en el menú | `SND_Demo_HudIn` | `BP_DemoHudKit_SC` en `L_Zem_Menu`, variable `ShowSound` (`HudShow`) |
| ENTERING, inicio | Flow fase 7 → 8, `StageIntro`, nace la metaball | `VR_shep_scale_up_01` | `BP_BreathStage_SC` en `L_Zem_Breath`, `BlobInSound` |
| RECOGNIZING, inicio | — | ninguno de estos | no tiene `BP_BreathStage_SC` |
| SURROUNDING, inicio | aparece la paleta | `PaletteIn_SC` | `BP_DrawPaletteV7_SC`. `VR_shep_scale_up_01` está en `BP_TBDirector_NC` como `ChargeSound`: solo suena si se carga algo |
| Las tres, final | 0,9 s después de `HudPlop` (fase 15; en SURROUNDING, al entrar a la fase 6) | `SND_Demo_HudOut` | `BP_DemoHudKit_SC` de cada nivel, variable `PlopSound` (`KitPlop`) |
| Las tres, final | `Results.ResShow`, caja vieja de resultados (está oculta pero suena) | `SND_Demo_InOut` | `BP_ZemRes_SC` de cada nivel, componente `AppearLuz`, `AppearSound` |
| Las tres, final | `FinShow`, botón FINISH, **mismo cuadro** que la anterior | `SND_Demo_InOut` | `BP_ZemFlow_SC.FinSpawn`, pin `SetAppearSound` |
| Las tres, al cerrar resultados | `ResHide` | `SND_Demo_InOut` | `BP_ZemRes_SC`, `AppearLuz`, `VanishSound` |
| Las tres, al cerrar resultados | `Fin.Vanish`, solo si no se apretó FINISH | `SND_Demo_InOut` | `BP_ZemFlow_SC.FinSpawn`, pin `SetVanishSound` |
| SURROUNDING, final | se guarda el dibujo | `VR_shep_scale_down_02` y `VR_shep_scale_up_02` | `HideSound` / `ShowSound` del sistema de dibujo; además `PaletteOut_SC` |

Los paneles nuevos (`BP_ZemInstr_SC`, `BP_ZemPanelRes_SC`) no tienen sonido. Al entrar a un nivel con el HUD ya puesto, el kit tampoco suena.

## 3. Los sonidos de los sensores hoy

| Experiencia | Entrada | Salida | Dónde |
|---|---|---|---|
| ENTERING | `/SC_Base/Audio/ProtoSelect` (3,67 s; correlación 1,00) | `/SC_Base/Audio/VR_shep_scale_down_02` (171,30 s; correlación 0,97) | componente `Appear` heredado de `BP_UserTool_SC`, en `BP_UserToolV7_SC`. Salida por `Tool.Release` |
| RECOGNIZING | el mismo | el mismo | igual; salida por `BP_HeartManager_SC.StageOutro` → `SensorRelease` → `Release` (deducido) |
| SURROUNDING | no hay sensor: paleta `PaletteIn_SC` | `PaletteOut_SC` | `/Game/SoulCharger/ObraV7/Audio/Objetos/` (deducido) |

Los dos del sensor casi no tienen graves: `ProtoSelect` está a −54 dB entre 60 y 120 Hz; `VR_shep_scale_down_02` tiene 1 % bajo 120 Hz.
En ENTERING `BlobOutSound` también es `VR_shep_scale_down_02` y suena en el **mismo cuadro** que la salida del sensor.
`BreathSensorIn_SC` / `BreathSensorOut_SC` existen pero no están conectados en ZEMDARIS.

## 4. El cambio mínimo

Una propiedad por llamada y leerla de vuelta: al poner dos sonidos juntos solo se aplica el primero. Anotar el valor anterior.
No se edita ningún original de `/Game/SoulCharger` ni de `SC_*`: son valores de **instancia** en los niveles de ZEMDARIS, salvo el paso C.

| Paso | Nivel | Qué | Antes | Después |
|---|---|---|---|---|
| **A1** | `L_Zem_Breath` | instancia `BP_BreathStage_SC`, `BlobInSound` | `VR_shep_scale_up_01` | `ProtoSelect` |
| **A2** | `L_Zem_Breath` | la misma, `BlobOutSound` | `VR_shep_scale_down_02` | None (ya suena el del sensor) |
| **B1** | Breath, Heart y Draw | instancia `BP_ZemRes_SC`, componente `AppearLuz`, `AppearSound` | `SND_Demo_InOut` | None (caja oculta) |
| **B2** | Breath, Heart y Draw | la misma, `VanishSound` | `SND_Demo_InOut` | None |
| **C1** | — | `BP_ZemFlow_SC.FinSpawn`, valor del pin de `SetAppearSound` | `SND_Demo_InOut` | `ProtoSelect` |
| **C2** | — | la misma función, pin de `SetVanishSound` | `SND_Demo_InOut` | `VR_shep_scale_down_02` |
| **D1** | Breath, Heart y Draw | instancia `BP_DemoHudKit_SC`, `PlopSound` | `SND_Demo_HudOut` | `VR_shep_scale_down_02` |
| **D2** | `L_Zem_Menu` | instancia `BP_DemoHudKit_SC`, `ShowSound` | `SND_Demo_HudIn` | `ProtoSelect` |

Rutas: `/SC_Base/Audio/ProtoSelect` y `/SC_Base/Audio/VR_shep_scale_down_02`.

- **Toca `BP_ZemFlow_SC`: sí, solo el paso C** (dos valores de pin, sin nodos ni cables). No se evita desde la instancia porque el sonido de
  FINISH se escribe al crear el botón. Si se restaura la mezcla de origen que está en pausa, hay que volver a ponerlo.
- **A, B y D no tocan ningún Blueprint.** Sin C queda una copia de InOut al aparecer FINISH, en vez de dos.
- **Verificar antes de D:** que `PlopSound` y `ShowSound` se puedan escribir en la instancia. No está comprobado. Si no se puede, no editar el
  kit original: dejar D sin hacer y avisar.
- **Oír en SURROUNDING después de D1:** al guardar el dibujo ya suena `VR_shep_scale_down_02`. Si cae junto con el HUD, poner `PlopSound` en None
  en ese nivel. El orden exacto no está medido.

Para comprobarlo: grabar otra pasada de ENTERING y correr `graves.py` y `correlar.py`. No debe aparecer `VR_shep_scale_up_01` hacia 19,3 ni
`SND_Demo_InOut` hacia 179,6.

## Scripts de esta carpeta

`nombres.py` (qué sonidos nombra cada nivel o BP) · `correlar.py CARPETA` · `graves.py CARPETA` · `buscar_todos.py CARPETA A B` (un tramo contra
253 sonidos) · `entrada.py CARPETA` · `cierre.py CARPETA` · `final3.py` (**descartado**, ver §1).
