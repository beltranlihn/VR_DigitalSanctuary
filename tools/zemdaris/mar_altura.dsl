;; BP_ZemFlow_SC / MarAltura, llamada en ZemStep entre ZemAimFin y el Branch. Variables: ZMarD (float), ZMarOk (int).
;; RECOGNIZING: el mar y el polvo (en el nivel a z -20, para ojos a 1,20 m) se corren lo mismo que la cabeza, tope 45 cm,
;; solo mientras tapa el blanco del titulo (RT < 0,65). Despues quedan fijos.
(fn MarAltura ()
  (bind _d (Math|Float|Clamp(Float) (- (.z (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) (+ (.z (Variables|Default|GetPStart)) (Variables|Default|GetEyeRef))) -45.0 45.0))
  (if (and (== (Variables|Default|GetExp) 2) (== (Variables|Default|GetZMarOk) 0))
    (bind _mar (Actor|GetActorOfClass "/Game/SoulCharger/Mechanics/Heart/Blueprints/BP_HeartScape_SC.BP_HeartScape_SC_C"))
    (bind _polvo (Actor|GetActorOfClass "/Game/SoulCharger/Mechanics/Heart/Blueprints/BP_HeartDust_SC.BP_HeartDust_SC_C"))
    (if (< (Variables|Default|GetRT) 0.65)
      (Transformation|SetActorLocation _mar (+ (Transformation|GetActorLocation _mar) (Math|Vector|MakeVector 0.0 0.0 (- _d (Variables|Default|GetZMarD)))) false true)
      (Transformation|SetActorLocation _polvo (+ (Transformation|GetActorLocation _polvo) (Math|Vector|MakeVector 0.0 0.0 (- _d (Variables|Default|GetZMarD)))) false true)
      (Variables|Default|SetZMarD _d)
      (else
        (Variables|Default|SetZMarOk 1)
        (Development|PrintString (Utilities|String|Append "ZEMFLOW: el mar queda corrido " (Utilities|String|ToString(Float) (Variables|Default|GetZMarD))) false)))))
