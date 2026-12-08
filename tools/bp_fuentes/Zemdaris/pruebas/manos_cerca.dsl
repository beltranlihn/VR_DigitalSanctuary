; BP_ZemManos_SC (2026-12-08). Solo en un PC SIN visor (robot o emisor de prueba): una mano a menos de 20 cm de la camara se achica a 0,001.
; Sin mandos, el emisor manda las manos en la cabeza y en el robot se veia su interior como una forma blanca enorme. En las gafas no corre.
(fn ManosCerca ()
  (bind _cam (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)))
  (bind _p (Game|GetPlayerPawn 0))
  (if (not (Input|HeadMountedDisplay|IsHeadMountedDisplayEnabled))
    (Utilities|IsValid _p
      (:"Is Valid"
        (for _c (Actor|GetComponentsByClass _p "/Script/Engine.SkeletalMeshComponent")
          (if (Utilities|String|Contains (Utilities|GetObjectName _c) "Hand")
            (bind _s (select (< (Math|Vector|Distance(Vector) (Transformation|GetWorldLocation _c) _cam) 20.0) 0.001 0.9))
            (Transformation|SetRelativeScale3D _c (Math|Vector|MakeVector _s _s _s))))))))
; EnsureHands (corre en cada cuadro) llama primero a ManosCerca y sigue igual.
