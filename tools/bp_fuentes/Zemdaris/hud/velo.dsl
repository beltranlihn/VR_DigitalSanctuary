;; El fundido FINAL a negro si tapa el HUD: vuelve a su profundidad real (Cerca 1: 34 cm) y a un orden menor que el velo. Variable nueva: Bajo (bool). Se llama desde HudResto/HudTick.
(fn HudVelo ()
  (if (and (Variables|Default|GetListo) (not (Variables|Default|GetBajo)))
    (Utilities|IsValid (Variables|Default|GetFlow)
      (:"Is Valid"
        (if (>= (Class|BPZemFlowSC|GetPhase (Variables|Default|GetFlow)) 18)
          (Variables|Default|SetBajo true)
          (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetPieza) "Cerca" 1.0)
          (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetCunaI) "Cerca" 1.0)
          (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetCunaD) "Cerca" 1.0)
          (Rendering|SetTranslucentSortPriority (Variables|Default|GetPieza) 60)
          (Rendering|SetTranslucentSortPriority (Variables|Default|GetCunaI) 62)
          (Rendering|SetTranslucentSortPriority (Variables|Default|GetCunaD) 62))))))
