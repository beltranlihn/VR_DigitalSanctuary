;; Tinta clara en la ventana SOLO en SURROUNDING (Mode 2), dentro del nivel y con el velo hueso ya abierto: en el menu y sobre el velo sigue oscura.
;; -ZemOpacos (solo para fotos) alterna el fondo de la ventana entre 0,20 y 0,35 cada 1,5 s. Se llama desde HudDatos.
(fn HudClaro ()
  (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetPieza) "Claro" (select (and (Class|BPDemoHudKitSC|GetShowNow (Variables|Default|GetKit)) (== (Class|BPDemoHudKitSC|GetMode (Variables|Default|GetKit)) 2)) (Math|Float|MapRangeClamped (Variables|Default|GetT) 1.6 3.0 0.0 1.0) 0.0))
  (if (Utilities|HasLaunchOption "ZemOpacos")
    (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetPieza) "Opaco" (select (> (Math|Trig|Sin(Radians) (* 2.0944 (Variables|Default|GetT))) 0.0) 0.2 0.35))))
