(fn VueloPuntas ()
  (Variables|Default|SetVa (- (Math|Transform|TransformLocation (Transformation|GetActorTransform) (Math|Vector|MakeVector 150.0 0.0 12.43)) (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))))
  (Variables|Default|SetVb (- (Transformation|GetWorldLocation (Class|BPZemHud3SC|GetCunaD (Variables|Default|GetHud))) (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)))))
