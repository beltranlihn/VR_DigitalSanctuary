(fn HudResto3 ()
  (Variables|Default|SetUltSt (Class|BPZemFlowSC|GetStageT (Variables|Default|GetFlow)))
  (Variables|Default|SetAvance (Math|Float|Clamp(Float) (- 1.0 (/ (Variables|Default|GetSeg) (Math|Float|Max(Float) (Variables|Default|GetSeg0) 1.0))) 0.0 1.0)))
