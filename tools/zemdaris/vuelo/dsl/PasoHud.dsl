(fn PasoHud ()
  (Variables|Default|SetKit (Actor|GetActorOfClass "/Game/SoulCharger/Demo/Blueprints/BP_DemoHudKit_SC.BP_DemoHudKit_SC_C"))
  (Variables|Default|SetHud (Actor|GetActorOfClass "/Game/Zemdaris/Blueprints/BP_ZemHud3_SC.BP_ZemHud3_SC_C"))
  (CallFunction|PasoSubSube)
  (Utilities|IsValid (Variables|Default|GetKit)
    (:"Is Valid"
      (Class|BPDemoHudKitSC|HudInstall (Variables|Default|GetKit))
      (CallFunction|PasoHudN))))
