(fn HudCuelga ()
  (bind _c (Actor|GetComponentbyClass (Game|GetPlayerPawn 0) "/Script/Engine.CameraComponent"))
  (Utilities|IsValid _c
    (:"Is Valid"
      (Variables|Default|SetListo true)
      (Transformation|AttachActorToComponent :Parent _c :LocationRule "SnapToTarget" :RotationRule "SnapToTarget" :ScaleRule "KeepWorld" :bWeldSimulatedBodies false)
      (Transformation|SetActorRelativeLocation :NewRelativeLocation (Math|Vector|MakeVector 29.85 -0.13 -16.2) :bSweep false :bTeleport true)
      (Transformation|SetActorRelativeRotation :NewRelativeRotation (Math|Rotator|MakeRotfromZY (Math|Vector|MakeVector -0.8695 0.0 0.4939) (Math|Vector|MakeVector -0.4939 0.0 -0.8695)) :bSweep false :bTeleport true)
      (Transformation|SetActorScale3D :NewScale3D (Math|Vector|MakeVector 0.44 0.44 0.44))
      (if (Class|BPDemoHudKitSC|GetShowNow (Variables|Default|GetKit))
        (Rendering|SetTranslucentSortPriority (Variables|Default|GetPieza) 32650)
        (Rendering|SetTranslucentSortPriority (Variables|Default|GetCunaI) 32660)
        (Rendering|SetTranslucentSortPriority (Variables|Default|GetCunaD) 32660)))))
