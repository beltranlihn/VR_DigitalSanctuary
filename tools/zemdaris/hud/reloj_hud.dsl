;; BP_ZemHud3_SC / HudConReloj, llamada en HudDatos despues de poner "Seg" en Pieza. Variable: ConReloj (float).
;; M_ZemHudVentana: el parametro ConReloj entra al Custom por la entrada que se llama Indice ("float ConReloj = Indice;" al inicio del codigo).
(fn HudConReloj ()
  (if (>= (Variables|Default|GetSeg) 0.0)
    (Variables|Default|SetConReloj (Math|Interpolation|FInterpTo (Variables|Default|GetConReloj) 1.0 (Utilities|Time|GetWorldDeltaSeconds) 5.0))
    (else
      (Variables|Default|SetConReloj (Math|Interpolation|FInterpTo (Variables|Default|GetConReloj) 0.0 (Utilities|Time|GetWorldDeltaSeconds) 5.0))))
  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetPieza) "ConReloj" (Variables|Default|GetConReloj)))
