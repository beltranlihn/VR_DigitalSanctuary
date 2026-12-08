(fn PasoHudN ()
  (Utilities|IsValid (Variables|Default|GetHud)
    (:"Is Valid"
      (Rendering|SetTranslucentSortPriority (Class|BPZemHud3SC|GetPieza (Variables|Default|GetHud)) 60)
      (if (Variables|Default|GetConCalibracion)
        (Rendering|SetVisibility (Class|BPZemHud3SC|GetCunaD (Variables|Default|GetHud)) false false)
        (CallFunction|VueloEmpieza)
        (else
          (Variables|Default|SetLlego true))))))
