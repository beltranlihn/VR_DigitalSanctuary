# ZEMDARIS VR · mezcla y volumen (2026-12-08)

Calculado sin editor con `python mezcla.py` (tabla completa por nivel y archivo: `MEZCLA_tabla.md`). **Aplicado en el editor y guardado (03:09). Las cifras siguen siendo cálculo: nadie ha escuchado la mezcla ni se ha medido en las gafas.** Valores en un solo lugar: `mezcla.json`.

## Qué se cambia
| Qué | Dónde | Valor |
|---|---|---|
| Ganancia general + limitador | `/Game/Zemdaris/Audio/FX_ZemLimite_Quest`, lo pone `BP_ZemMezcla_SC` al empezar cada nivel | +11 dB, umbral −3,2 dB (pico real calculado: máximo −1,2 dB) |
| Voces nuevas (mono) | volumen de cada SoundWave, para igualarlas a las originales | 1,38 a 2,09 |
| Música | `Volume` de `DemoMusic`, solo en los `L_Zem_*` | Menú 0,85 · Breath 0,62 · Heart 0,38 · Draw 1,6 |
| Pads y plucks del pacer | `SfxVolume` del pacer de `L_Zem_Breath` | 0,62 (igual que la música) |

No cambian: voces originales, latido, pinceles, efectos, ni ningún ajuste del proyecto. Ninguna otra app hereda nada.

## Por qué
- **Android baja todo 6 dB** (`PlatformHeadroomDB=-6` en el `AndroidEngine.ini` del motor; Windows, 3). Cambiarlo en el proyecto lo heredarían todas las apps que salen de él (demo de Barcelona, Inner Canvas, Soul Charger): por eso la ganancia va en el limitador.
- Voz menos música en los originales: menú +4 a +8, Breath +3, **Heart −1 (la música iba más fuerte que la voz)**, Draw +10. Con la propuesta queda entre +5 y +9 en todos, en los dos idiomas.
- El limitador va después de la suma y **antes** del fundido de salida (`SetSubmixOutputVolume`), así los fundidos de los niveles siguen igual.
- `AttackTimeMsec` es 0 a propósito. Con 1 ms (el mínimo que deja el panel del editor) los golpes cortos se pasan y saturan en el cálculo. No abrir y volver a guardar ese valor a mano.

## Turno del editor (sin PIE)
✅ Los cuatro pasos están hechos.

1. `importar.ps1`: además de los WAV crea los 2 limitadores. Esperado: `limitadores: 2 de 2`.
2. `ue_1_assets.py`, `ue_2_voz.py` (ver `TABLA.md`). `ue_2` crea `BP_ZemVoz_SC`, hija de `BP_DemoVoice_SC`, porque el director y el menú buscan la voz por ese tipo. `ue_1` deja las voces en volumen 1: `ue_3` va siempre después.
3. `ue_3_mezcla.py`: volúmenes, `BP_ZemMezcla_SC` y `BP_ZemGrabar_SC`. Si un nodo se llama distinto, se detiene y lo dice.
4. Con cada `L_Zem_*` abierto: `ue_4_nivel.py`: música, los dos actores y el cambio de la voz por su hija (`GUARDAR = True` para guardar; `VOLVER = True` deshace).

Para ajustar: cambiar `mezcla.json`, `python mezcla.py`, `python mezcla_ue.py`, y repetir el paso que toque (limitador: 1; voces: 3; música: 4).
**Plan B** si el limitador no funciona en las gafas: quitar `BP_ZemMezcla_SC`. Sin él el volumen baja unos 9 dB; subir por volúmenes de assets no permite pasar de unos +3 dB sin saturar.

## Música y anillos bajan mientras habla Alma (`BP_ZemMezcla_SC`)
✅ Aplicado en el editor el 12-08 a las 13:30 (solo toca ese Blueprint).

- 🔴 **El nodo de volumen se crea a mano.** `Class|AudioComponent|SetVolumeMultiplier` escribe la propiedad y no cambia lo que ya suena. El bueno es la función `Audio|Components|Audio|SetVolumeMultiplier`, creada con `create_node` y `declaring_class` = `/Script/Engine.AudioComponent` (entrada `NewVolumeMultiplier`). `mezcla_ue.py` todavía escribe el primero: si se vuelve a pasar `ue_5_duck.py`, hay que reemplazarlo en `BajaMusica` y `BajaAnillos`.

- Mira `Speaking` de la voz, sin tocarla. Baja `DuckDb` (6 dB) en `DuckBaja` (0,3 s) y vuelve en `DuckSube` (0,8 s). Las tres perillas están en `mezcla.json` y en el actor. `DuckDb` = 0 lo apaga.
- Solo toca los sonidos de `BP_DemoAmb_SC` (música) y `BP_Pacer_SC` (anillos). Latidos, trazos y efectos quedan igual. En los niveles sin anillos baja solo la música.
- Ningún nivel bajaba la música por su cuenta al hablar; los fundidos de cambio de etapa siguen aparte.
- Por qué 6 y no 4: `python duck_calc.py` (frase contra música + anillo). La medición real del visor da cerca de 1 dB menos que el cálculo en las frases flojas; con 4 dB `VO_BE2` quedaría en +4,7 o menos.
- Log: `ZEM duck=baja t=` y `ZEM duck=vuelve sonidos= gan= t=` (`gan` tiene que terminar en 1).
- **Plan B**, sin bajada: `musica_vol` y `pacer_sfx_vol` de Breath de 0,62 a 0,44 y `ue_4_nivel.py` en `L_Zem_Breath`. Son 3 dB fijos: `VO_BE2` quedaría en unos +3,7, sin llegar a +5.

## Grabación (`BP_ZemGrabar_SC`)
- Se activa con `-ZemGrabar` o con `bGrabar` en la instancia. Sin eso no hay Tick ni temporizador.
- Corta cada 60 s (`Corte`): `zem_breath_1.wav`, `zem_breath_2.wav`… y cierra el último en EndPlay. La escritura va en otro hilo con su propia copia, así que el cambio de nivel no la corta; si se mata la app se pierde solo el último tramo. Entre tramos puede faltar un instante.
- **El WAV incluye la ganancia y el limitador**, y no incluye el fundido de salida (se aplica después). Está en 16 bit con tope en ±1: una muestra pasada aparece pegada al máximo.
- 🔴 Al volver al menú, la numeración empieza de nuevo y **pisa** `zem_menu_1.wav`. Para medir el menú, copiar su WAV antes de volver.
- PIE: `VR_Test/Saved/BouncedWavFiles/Zem/`. Gafas: `/sdcard/Android/data/<paquete>/files/UnrealGame/VR_Test/VR_Test/Saved/BouncedWavFiles/Zem/`.
- Bandera en las gafas: `-ZemGrabar` en `UECommandLine.txt`, como ya se hace con `-MirrorIP`. Borrarla al terminar.
- 🔴 **En PIE, Unreal tiene que estar al frente.** Sin foco, el editor pone el volumen en 0 **antes** del punto de grabación (`bAllowBackgroundAudio=False`) y el WAV sale en silencio. El silencio del mezclador de Windows, en cambio, va después y no afecta.
- El PC tiene 3 dB menos de recorte que Android: en PIE se usa `FX_ZemLimite_PC` (+8 dB) para que los dos WAV sean comparables.

Log (las frases las anota este actor mirando la voz, solo mientras graba): `ZEM graba=<archivo> t=`, `ZEM grabado=<archivo> t=`, `ZEM voz=<clip> dur= t=`, `ZEM mezcla=limitador <plataforma>`. Todas usan el mismo reloj (segundos reales desde que empezó el nivel): el segundo dentro de un WAV es `t` de la voz menos `t` de su `graba`.
