; BP_ZemFlow_SC, se llama al principio de FVeil. Los fundidos A negro van parejos (Variant 3 de M_TourVeil_SC). El velo de color de la entrada sigue con Variant 0.
(fn VeloParejo ()
  (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetVeil) "Variant" (Math|Float|SelectFloat 3.0 0.0 (>= (Variables|Default|GetPhase) 18))))
; BP_ZemMenu_SC, se llama al principio de VeilFx (el velo del menu siempre es negro)
(fn VeloParejo ()
  (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetVeil) "Variant" 3.0))
