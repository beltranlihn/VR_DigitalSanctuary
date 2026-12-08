(fn VueloPega ()
  (Variables|Default|SetPegado true)
  (Transformation|AttachComponentToComponent :self (Variables|Default|GetVuelo) :Parent (Class|BPZemHud3SC|GetCunaD (Variables|Default|GetHud)) :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld" :bWeldSimulatedBodies false))
