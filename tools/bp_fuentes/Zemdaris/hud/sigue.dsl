;; El robot de Windows mira por una camara suavizada (SpecCam de BP_ZemMirrorLink_SC) y cuelga de ella el HUD viejo: el nuevo va con el.
;; En las gafas el HUD viejo cuelga del pawn, igual que el nuevo: no hace nada. Se llama desde HudDatos, despues de HudVelo.
(fn HudSigue ()
  (bind _h (Class|BPDemoHudKitSC|GetHud (Variables|Default|GetKit)))
  (Utilities|IsValid _h
    (:"Is Valid"
      (bind _p (Actor|GetAttachParentActor _h))
      (Utilities|IsValid _p
        (:"Is Valid"
          (if (!= _p (Actor|GetAttachParentActor self))
            (bind _c (Actor|GetComponentbyClass _p "/Script/Engine.CameraComponent"))
            (Utilities|IsValid _c
              (:"Is Valid"
                (Transformation|AttachActorToComponent :Parent _c :LocationRule "SnapToTarget" :RotationRule "SnapToTarget" :ScaleRule "KeepWorld" :bWeldSimulatedBodies false)
                (Transformation|SetActorRelativeLocation :NewRelativeLocation (Math|Vector|MakeVector 29.85 -0.13 -16.2) :bSweep false :bTeleport true)
                (Transformation|SetActorRelativeRotation :NewRelativeRotation (Math|Rotator|MakeRotfromZY (Math|Vector|MakeVector -0.8695 0.0 0.4939) (Math|Vector|MakeVector -0.4939 0.0 -0.8695)) :bSweep false :bTeleport true)
                (Development|PrintString "ZEMHUD: cambia de camara" :bPrintToScreen false)))))))))
