(fn PasoCabeza ()
  (Rendering|Material|SetVectorParameterValueonMaterials (Variables|Default|GetEsfera) "Cab" (- (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)) (Transformation|GetActorLocation self))))
