; BP_ZemMirrorLink_SC : ZUiFlow (2026-12-08). En el robot, con menu o con Breath en la fase 5, los clics los decide el estado remoto y el gatillo
; no se inyecta. Con -ZemPiloto (tools/zemdaris/piloto.py) no hay estado remoto: el gatillo entra siempre. Sin el argumento, igual que antes.
(fn ZUiFlow ()
  (CallFunction|ZFind)
  (bind _f (Variables|Default|GetZFlow))
  (if (not (Utilities|String|Contains (Utilities|GetCommandLine) "-ZemPiloto"))
    (Utilities|IsValid (Variables|Default|GetZMenu)
      (:"Is Valid"
        (Variables|Z-Estado|SetUiActive true))
      (:"Is Not Valid"
        (Utilities|IsValid _f
          (:"Is Valid"
            (Variables|Z-Estado|SetUiActive (and (== (Class|BPZemFlowSC|GetExp _f) 0) (== (Class|BPZemFlowSC|GetPhase _f) 5)))))))))
