; BP_ZemMenu_SC : MenuRobot (2026-12-08). Con -ZemPiloto en la linea de comandos el menu NO se comporta como robot aunque el espejo sea
; receptor: abre la experiencia el mismo, como en las gafas. Es para tools/zemdaris/piloto.py. Sin el argumento, igual que antes.
(fn MenuRobot ()
  (Variables|Default|SetRobotM false)
  (bind _ml (Actor|GetActorOfClass "/Game/SoulCharger/Demo/Blueprints/BP_MirrorLink_SC.BP_MirrorLink_SC_C"))
  (Utilities|IsValid _ml
    (:"Is Valid"
      (if (and (== (Class|BPMirrorLinkSC|GetMode _ml) 2) (not (Utilities|String|Contains (Utilities|GetCommandLine) "-ZemPiloto")))
        (Variables|Default|SetRobotM true)))))
