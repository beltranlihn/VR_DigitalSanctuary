# ZEMDARIS VR · voces y sonidos para Unreal (2026-12-08)

🔴 **2026-12-09: los sonidos de aparecer y desaparecer se quitaron todos** (orden de Beltrán; `../sin_sonido_aparicion/LEEME.md`). En esta tabla ya no suenan:
`SND_Zem_Senal`, `SND_Zem_Indice`, `SND_Zem_Titulo`, `SND_Demo_InOut`, `SND_Demo_HudIn`, `SND_Demo_HudOut` ni los de la paleta.

Generado con `python tools/zemdaris/audio/preparar_audio.py` (textos: `vo_unreal.json`). **Importados el 12-08 a las 02:53; nadie los ha escuchado todavía.** Volúmenes y mezcla: `MEZCLA.md`.

| Destino | Qué hay | Archivos |
|---|---|---|
| `/Game/Zemdaris/Audio/VO/VO_<id>` | 14 voces en inglés | `wav/VO/` |
| `/Game/Zemdaris/Audio/VO_ES/VO_<id>_ES` | las mismas 14 en español | `wav/VO_ES/` |
| `/Game/Zemdaris/Audio/SFX/SND_Zem_*` | 7 efectos nuevos | `wav/SFX/` |

🔴 El nombre del asset **es** la clave del subtítulo (`Say` la busca así): no renombrar. Se llama siempre `Say(<clip en inglés>)`; el español lo cambia solo por `VoEN`/`VoES`.

## 1. Recorrido: evento → voz → sonido
"IC" = `/Game/InnerCanvas/Audio/SFX/` · "Mix" = `/Game/SoulCharger/Demo/Audio/Mix/` · "Zem" = `/Game/Zemdaris/Audio/SFX/`. Volumen 1 salvo que se diga. Lo marcado *nuevo* es lo único que se importa.

| Evento | Voz (nueva) | Sonido |
|---|---|---|
| Menú, música | — | Mix `SND_Demo_AmbIntro` (bucle) |
| Aparecen las opciones de idioma, de mano y las tres figuras | idioma: pista `HINT_START` (bilingüe, ya existe) · mano: pista `HINT_HAND` (nueva, sin audio) | IC `SND_IC_SpawnButtonIdioma`, **una vez por grupo** |
| Apuntar / dejar de apuntar | — | Mix `SND_Demo_HoverOn` / `SND_Demo_HoverOut` |
| Elegir (idioma, mano, figura, Terminar) | — | IC `SND_IC_SelectButtonIdioma` |
| Las tres figuras ya se ven | `VO_Z01` 3,16 s · `VO_Z01_ES` 4,37 s | — |
| Nadie elige | pista `HINT_POINT` (nueva, sin audio) | — |
| La figura elegida se va en luz | — | Zem `SND_Zem_FiguraLuz` *nuevo* |
| Avance, música | — | Mix `SND_Demo_AmbStart` (bucle) |
| Avance, a los 3 s: bienvenida ENTERING | `VO_Z02b` 10,59 s · `VO_Z02b_ES` 14,91 s | — |
| … RECOGNIZING | `VO_Z02h` 13,0 s · `VO_Z02h_ES` 16,81 s | — |
| … SURROUNDING | `VO_Z02d` 12,49 s · `VO_Z02d_ES` 13,19 s | — |
| Calibración: aparecen las señales | `VO_Z03` 6,83 s · `VO_Z03_ES` 8,5 s | Zem `SND_Zem_Senal` *nuevo*, una por lectura (4) |
| Calibración: se juntan en el índice | `VO_Z04` 4,27 s · `VO_Z04_ES` 4,5 s | Zem `SND_Zem_Indice` *nuevo* |
| Calibración: el índice encaja en el HUD | `VO_Z05` 4,13 s · `VO_Z05_ES` 5,06 s | IC `SND_IC_SpawnHUD` |
| Se atraviesa el portal | — | Zem `SND_Zem_Portal` *nuevo* (6 s) |
| Título sobre el blanco | — | Zem `SND_Zem_Titulo` *nuevo* (4 s) |
| El objeto se forma en la mano | — | IC `SND_IC_PaletteIn`, una sola vez aunque sean mando y paleta |
| Abrir / cerrar el panel (instrucciones y resultados) | — | Mix `SND_Demo_InOut` en los dos |
| Instrucción ENTERING | `VO_ZB1` 3,25 s · `VO_ZB1_ES` 3,99 s | — |
| Instrucción RECOGNIZING | `VO_ZH1` 4,18 s · `VO_ZH1_ES` 6,41 s | — |
| Instrucción SURROUNDING, tres frases seguidas | `VO_ZD1` 2,28 s · `VO_ZD1_ES` 2,69 s<br>`VO_ZD2` 3,07 s · `VO_ZD2_ES` 3,72 s<br>`VO_ZD3` 4,04 s · `VO_ZD3_ES` 4,69 s | — |
| El sensor queda bien apoyado | — | Zem `SND_Zem_Contacto` *nuevo* (una vez, al entrar en la zona) |
| Solo ENTERING: 4 s cerca con la cara hacia afuera | `VO_ZC1` 3,81 s · `VO_ZC1_ES` 4,32 s | — |
| 12 s sin hacer la acción | se repite `VO_ZB1` / `VO_ZH1` (única repetición, a propósito) | — |
| Latido | — | `/Game/SoulCharger/Core/Audio/Sounds/HeartBeat`, el de hoy |
| Paleta: pasar por una tecla / elegir color, pincel o borrador | — | IC `SND_IC_HoverTecla` a 0,2 / `SND_IC_SelectTecla` a 0,5 (volúmenes que dejó Beltrán) |
| Borrar un trazo | — | Zem `SND_Zem_Borra` *nuevo* (respaldo: el que usa hoy UNDO) |
| El dibujo se presenta / se va | — | IC `SND_IC_DrawIn` / `SND_IC_DrawOut` |
| El HUD se va | — | Mix `SND_Demo_HudOut` |
| Resultados: cierre | **original**: `VO_DB3`, `VO_DH3`, `VO_DD2` | panel: Mix `SND_Demo_InOut` |
| Resultados: al terminar | `VO_Z09` 1,49 s · `VO_Z09_ES` 1,76 s | — |

Dentro de las experiencias, todo lo demás (música, pads, plucks, metaball, pinceles, `VO_DB*`, `VO_B*`, `VO_DH*`, `VO_DD*`) queda como está. No se usan `VO_D01*`, `VO_D02`, `VO_D03` ni `VO_I*` (las instrucciones viejas dicen "toma el sensor"); siguen en los arreglos por si una pieza vuelve a su respaldo.

## 2. Voces del lab que NO entran
`ZB2`–`ZB7` (anuladas: manda el pacing original) · `ZB9`, `ZH9`, `ZD9` (el cierre es el original) · `ZH5`–`ZH7` (la sesión es la original) · `ZD8` (`VO_DD1` ya dice "The space is yours now").

**Una frase distinta a la web, `Z02h`** (generada hoy, misma voz y ajustes). La de la web cerraba con la frase que `VO_DH4` repite un minuto después. Solo cambia el final:
- EN: "Welcome to Recognizing. For the next three minutes, you'll be still and follow a heartbeat made of light. There is no pace to keep. Just stay with each beat."
- ES: "Te damos la bienvenida a Recognizing. Durante tres minutos, vas a seguir, en calma, un latido hecho de luz. No tienes que llevar el ritmo. Solo acompaña cada latido."

## 3. Si una pieza se queda en su respaldo, su voz no suena
| No se construyó | No usar | En su lugar |
|---|---|---|
| Calibración | `Z03`, `Z04`, `Z05` | nada: de la bienvenida al portal o velo. No `VO_D03` (habla de "índice de calma") |
| Borrador que borra al tocar | `ZD3` | terminar en `ZD2` |
| Aviso de orientación | `ZC1` | nada (en RECOGNIZING nunca: ese umbral no mide orientación) |

⚠ Los subtítulos se cuelgan de `BP_SoulHUD3D_SC` (`SubAttach`, `GetActorOfClass`). Si el HUD3 lo reemplaza, hay que apuntar `SubAttach` al actor nuevo o los subtítulos quedan sin ancla.

## 4. Importar todo (quien tenga el turno del editor, sin PIE ni cocinado)
No hay herramienta MCP para importar WAV, y copiar a `Content/` deja un aviso que alguien tiene que aceptar con el mouse (`bPromptBeforeAutoImporting=True`; así quedó sin importar `VO_SCAN`).

1. `powershell -ExecutionPolicy Bypass -File tools/zemdaris/audio/importar.ps1` — proceso aparte, con `importar.json`. Esperado: `VO : 14 de 14`, `VO_ES : 14 de 14`, `SFX : 7 de 7`.
2. `ProgrammaticToolset.execute_tool_script` con el contenido de `VR_Test/Saved/ClaudeScripts/Zemdaris/audio/ue_1_assets.py`. Esperado: `faltan` vacío, `bien` 35, `distintos` vacío.
3. Lo mismo con `ue_2_voz.py`: crea `/Game/Zemdaris/Blueprints/BP_ZemVoz_SC` (hija de `BP_DemoVoice_SC`) y carga en su CDO los subtítulos y pares de voz. Esperado: `mal` vacío y 11 en `bien` (`VoIds 108/108`, `VoEN 50/50`…). Si falta un asset no escribe nada.
4. `ue_3_mezcla.py` y `ue_4_nivel.py` (ver `MEZCLA.md`); en PIE buscar en el log `VOZ: VO_Z01` / `VOZ: VO_Z01_ES`.

✅ El paso 1 funcionó (35 de 35). 🟡 Los demás no se han corrido.
Si el paso 1 falla: copiar las tres carpetas de `wav/` a `VR_Test/Content/Zemdaris/Audio/`, poner Unreal al frente y aceptar "Import" en el aviso. Después **no borrar** esos WAV de `Content/` (abre un diálogo que bloquea el MCP).

## 5. Niveles medidos (no se corrigió nada)
LUFS integrado, medido en mono = (L + R) / 2. Por archivo: `niveles.json`.

| | Nuevas (media; rango) | Originales de la demo | Diferencia en el archivo |
|---|---|---|---|
| EN | −16,7 (−17,7 a −15,0) | −18,2 (−19,8 a −17,1) | **+1,5 dB** |
| ES | −16,6 (−18,6 a −15,2) | −17,9 (−19,3 a −17,0) | **+1,3 dB** |

🔴 **En las gafas probablemente suenen más BAJO que las originales, unos 4,5 dB.** Las originales son estéreo (L = R) y las nuevas, mono. Unreal reparte un sonido mono 2D a 0,5 por lado (−6 dB) con `MonoChannelUpmixMethod` en Linear, que es el valor por defecto y el proyecto no lo cambia. Leído en el código del motor, sin medir.
Si al escucharlas quedan bajas: `VOL_VO` en `ue_1_assets.py` (volumen del asset, no toca el audio). 1,7 las iguala a las originales en promedio; 2,0 compensa justo el reparto. Lo decide quien escuche.

Efectos nuevos: `Titulo` (−14,3) y `FiguraLuz` (−14,5) quedan unos 19 dB sobre `SND_Demo_InOut` (−33,6) y unos 5 dB sobre `SND_IC_PaletteIn` (−20,1). `Indice` es muy bajo (−28,3). `Titulo.mp3` ya venía 0,3 dB por encima del máximo: el WAV recorta esos picos.

Formato: voces 48 kHz, mono, PCM 16 bit (ElevenLabs entrega 24 kHz: solo se convirtió); efectos 48 kHz, estéreo, 16 bit, como los `SND_IC_*`. Las originales son 48 kHz, **estéreo, 24 bit**.

## 6. Frases ORIGINALES que chocan con las reglas nuevas (no se tocaron)
- `VO_DH1`: "Can you hear **your heartbeat**?" / "¿Puedes oír **tu latido**?" (la señal es simulada). `VO_DH2` también habla de "your heartbeat".
- `VO_DB2`: "a breath to **calm your nervous system**" / "calmar tu sistema nervioso" (suena a promesa de salud).
- `VO_DB3`, `VO_DH3`, `VO_DD2`: "what your body / your heart **shared with us**", antes de un panel que dice "Datos de demostración".
- `VO_DD1`: "until the time **or the ink** runs out": necesita el medidor de tinta a la vista para entenderse.
