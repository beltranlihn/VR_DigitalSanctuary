;; BP_ZemHud3_SC. El HUD se cuelga de la CAMARA del pawn en el primer cuadro, con la pose y la escala del HUD de Barcelona (constantes): a 34 cm de los ojos, 11,3 cm de ancho.
;; Antes se calculaba con la camara del momento (a 75 cm y 25,6 cm de ancho) y quedaba corrido si la cabeza se estaba moviendo. Variable nueva: Oculto (bool).
;; HudEstado: la condicion para aparecer es (Shown o ShowNow): en las experiencias se ve desde el primer cuadro, sin esperar al kit.
(fn HudPoner ()
  (if (not (Variables|Default|GetListo))
    (CallFunction|HudCuelga)
    (elif (and (not (Variables|Default|GetOculto)) (Class|BPDemoHudKitSC|GetSetup (Variables|Default|GetKit)))
      (Variables|Default|SetOculto true)
      (CallFunction|HudOculta)
      (CallFunction|HudMide))))
