; BP_ZemMenuArte_SC (2026-12-08). VO_Z01 al aparecer las figuras, una vez por persona (el nivel se recarga entre personas); la pista HINT_PICK entra
; cuando termina la voz; si eligen antes, la voz se apaga en 0,3 s.
; ZArtSub: mientras estan las figuras el subtitulo queda FIJO en el menu, sobre el titulo (SubSitio, cm desde los ojos), de cara a la persona;
; despues Attached=false y el propio BP_DemoVoice_SC lo vuelve a colgar del HUD. Atado a la cabeza tapaba las figuras o el titulo.
; ZArtCalla (por cirugia, FadeOut esta duplicado en el DSL): AudioComponent.FadeOut(0,3 s, 0) sobre Menu.Voice.Voice
(fn ZArtSub ()
  (bind _v (Class|BPZemMenuSC|GetVoice (Variables|Default|GetMenu)))
  (if (or (== (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) 4) (or (and (== (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) 3) (> (Class|BPZemMenuSC|GetPT (Variables|Default|GetMenu)) 0.5)) (and (or (== (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) 5) (== (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) 6)) (< (Class|BPZemMenuSC|GetPT (Variables|Default|GetMenu)) 0.6))))
    (if (and (not (Variables|Default|GetSubFuera)) (Class|BPDemoVoiceSC|GetAttached _v))
      (Variables|Default|SetSubFuera true)
      (Variables|Default|SetSubEsc (Transformation|GetActorScale3D _v))
      (Transformation|SetActorScale3D _v (* (Transformation|GetActorScale3D _v) (/ (* 1.15 (Math|Vector|VectorLength (Variables|Default|GetSubSitio))) (Math|Float|Max(Float) (Math|Vector|Distance(Vector) (Transformation|GetActorLocation _v) (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) 10.0))))
      (Transformation|AttachActorToActor :self _v :ParentActor self :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld" :bWeldSimulatedBodies false)
      (Transformation|SetActorLocationAndRotation _v (Math|Transform|TransformLocation (Transformation|GetActorTransform) (Variables|Default|GetSubSitio)) (select (> (Math|Vector|DotProduct (Transformation|GetActorForwardVector _v) (- (Transformation|GetActorLocation _v) (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)))) 0.0) (Math|Rotator|FindLookatRotation (Transformation|GetActorLocation) (Math|Transform|TransformLocation (Transformation|GetActorTransform) (Variables|Default|GetSubSitio))) (Math|Rotator|FindLookatRotation (Math|Transform|TransformLocation (Transformation|GetActorTransform) (Variables|Default|GetSubSitio)) (Transformation|GetActorLocation))) false true))
    (elif (Variables|Default|GetSubFuera)
      (Variables|Default|SetSubFuera false)
      (Transformation|SetActorScale3D _v (Variables|Default|GetSubEsc))
      (Class|BPDemoVoiceSC|SetAttached :self _v :bAttached false))))

(fn ZArtVoz ()
  (bind _v (Class|BPZemMenuSC|GetVoice (Variables|Default|GetMenu)))
  (bind _p (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)))
  (bind _pt (Class|BPZemMenuSC|GetPT (Variables|Default|GetMenu)))
  (CallFunction|ZArtSub)
  (if (and (== _p 4) (not (Variables|Default|GetZ01Dicha)))
    (Variables|Default|SetZ01Dicha true)
    (Class|BPDemoVoiceSC|Say :self _v :Clip "/Game/Zemdaris/Audio/VO/VO_Z01.VO_Z01")
    (elif (and (== _p 4) (and (not (Variables|Default|GetZ01Pista)) (and (> _pt 1.0) (not (Class|BPDemoVoiceSC|GetSpeaking _v)))))
      (Variables|Default|SetZ01Pista true)
      (Class|BPDemoVoiceSC|ShowHint :self _v :Id (Class|BPZemMenuSC|GetHintPick (Variables|Default|GetMenu)))
      (elif (and (Variables|Default|GetZ01Dicha) (and (not (Variables|Default|GetZ01Corta)) (or (== _p 5) (== _p 6))))
        (Variables|Default|SetZ01Corta true)
        (Variables|Default|SetZ01Pista true)
        (if (Class|BPDemoVoiceSC|GetSpeaking _v)
          (CallFunction|ZArtCalla)
          (Class|BPDemoVoiceSC|SetSpeaking :self _v :bSpeaking false))))))

(fn ZArtTick (Dt)
  (Utilities|IsValid (Variables|Default|GetMenu)
    (:"Is Valid"
      (if (!= (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) 0)
        (CallFunction|ZArtPrimera)
        (CallFunction|ZArtPaso :Dt (Math|Float|Min(Float) Dt 0.0333))
        (CallFunction|ZArtVoz)))))
