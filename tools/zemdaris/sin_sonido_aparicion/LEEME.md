# ZEMDARIS · sin sonidos de aparecer ni desaparecer (2026-12-09)

Orden de Beltrán: "Eliminar el sonido que hacen las experiencias cuando se acaba el tiempo. Que es como una sinusoide bajando. Es horrible.
Lo mismo con ese sonido cuando aparecen cosas. Son muy feos". 🔴 **Se quitan, no se reemplazan por otros.**

| Qué sonaba | Clip | Dónde se quitó |
|---|---|---|
| Final de cada experiencia ("sinusoide bajando"), salida del sensor y de la esfera | `VR_shep_scale_down_02` | instancias de los tres niveles + `BP_ZemFlow_SC.FinSpawn` |
| Aparecen el sensor, la esfera, el HUD y FINISH | `ProtoSelect` y otros | instancias de los cuatro niveles + `FinSpawn` |
| Paleta de SURROUNDING | `PaletteIn_SC`, `PaletteOut_SC` | `BP_ZemDibujo.ZDibArte` |
| Calibración: señales, índice y título | `SND_Zem_Senal`, `SND_Zem_Indice`, `SND_Zem_Titulo` | `BP_ZemPaso_SC` |
| Se enciende y se apaga el láser (menú y resultados) | `ProtoSelect`, `SBubbleHoverOut` | `ZHazMudo` en `BP_ZemMenu_SC` y `BP_ZemFlow_SC`, en vez de `BP_SeqRig_SC.ResultsBeam` |

**Se quedan:** voces, ambientes, paso del portal, apuntar y elegir botones, pincel, borrador, latido y guía de respiración.
Ningún original de `/Game/SoulCharger` ni de `SC_*` se editó.

- `1_niveles.py`, `2_bps.py` y `3_haz.py`: los cambios, para `execute_tool_script` (se pega el texto: ahí no existe `exec`).
  `.TBTool` se salta: `BP_TBDirector_NC.PushExtras` le copia los sonidos de la instancia al arrancar.
- `lista.py LOG`: cada sonido que arranca, con nivel, fase y segundos. El log sale de correr el juego con
  `-LogCmds="LogAudio VeryVerbose, LogAudioMixer Verbose"`. Es la prueba: buscar nodos por título no alcanza
  (`find_nodes` busca `PlaySound`, sin espacio; con "Play Sound" devuelve vacío sin avisar).
