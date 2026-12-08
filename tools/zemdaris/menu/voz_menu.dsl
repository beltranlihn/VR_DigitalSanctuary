; BP_ZemMenuArte_SC (2026-12-08). VO_Z01 al aparecer las figuras, una vez por persona (el nivel se recarga entre personas); la pista HINT_PICK entra
; cuando termina la voz; si eligen antes, la voz se apaga en 0,3 s. Mientras estan las figuras el subtitulo va SubAlto mas arriba: no las tapa.
; ZArtCalla (por cirugia, FadeOut esta duplicado en el DSL): AudioComponent.FadeOut(0,3 s, 0) sobre Menu.Voice.Voice
(fn ZArtVoz ()
  (bind _v (Class|BPZemMenuSC|GetVoice (Variables|Default|GetMenu)))
  (bind _p (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)))
  (bind _pt (Class|BPZemMenuSC|GetPT (Variables|Default|GetMenu)))
  (Transformation|SetActorRelativeLocation _v (+ (Class|BPDemoVoiceSC|GetOffset _v) (Math|Vector|MakeVector 0.0 0.0 (select (or (== _p 4) (or (and (== _p 3) (> _pt 0.5)) (and (or (== _p 5) (== _p 6)) (< _pt 0.6)))) (Variables|Default|GetSubAlto) 0.0))) false false)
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
