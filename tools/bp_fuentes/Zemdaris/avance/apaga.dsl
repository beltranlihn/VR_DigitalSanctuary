(fn ZArtApaga ()
  (Utilities|IsValid (Variables|Default|GetPaso)
    (:"Is Valid"
      (bind _k (Math|Float|MapRangeClamped (Class|BPZemPasoSC|GetT (Variables|Default|GetPaso)) 0.3 2.1 1.0 0.0))
      (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetHaz) "Fuerza" (* 0.36 (* _k _k)))
      (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetSuelo) "Abre" (* (Variables|Default|GetAbre) (+ 0.5 (* 0.5 _k)))))))
