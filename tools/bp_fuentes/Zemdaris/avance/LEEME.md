# Avance hacia la ventana (2026-12-08)
`avance_1.json` = lo que cambia en `BP_ZemMenuArte_SC`: variables `Av*`, funciones `ZArtAvance`, `ZArtDeFrente`, `ZArtMueve`, y `ZArtPaso`.
- Fase 6: se disuelve la figura; a 1,45 s ventana y haz se apagan. A oscuras el lugar gira 28,17° y baja 65 cm alrededor de los ojos: la ventana queda centrada al frente. Vuelve a abrir en 0,8 s.
- Desde 3 s el lugar viene hacia la persona (el pawn no se toca): `AvObj` cm/s, arranque de 7 cm/s². En la fase 8 la velocidad se calcula para cruzar el plano de luz 2,5 s después de empezar el portal.
- `AvTope` (cm, en la instancia): hasta dónde avanza. Sin el portal, 470.
- Volver: `BP_ZemMenuArte_SC` del commit 251ec13.
