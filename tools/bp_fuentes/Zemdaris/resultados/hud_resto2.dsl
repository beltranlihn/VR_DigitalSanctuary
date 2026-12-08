(fn HudResto2 ()
  (Variables|Default|SetFalta (Math|Float|Max(Float) (Math|Float|Min(Float) (Variables|Default|GetFalta) (- (Class|BPZemFlowSC|GetTopeS (Variables|Default|GetFlow)) (Class|BPZemFlowSC|GetStageT (Variables|Default|GetFlow)))) 0.0))
  (if (or (< (Variables|Default|GetSeg) 0.0) (< (Class|BPHeartManagerSC|GetBeatCount (Class|BPZemFlowSC|GetHM (Variables|Default|GetFlow))) 1))
    (Variables|Default|SetSeg (Variables|Default|GetFalta))
    (Variables|Default|SetSeg0 (Math|Float|Max(Float) (Variables|Default|GetFalta) 1.0))
    (else
      (Variables|Default|SetSeg (Math|Float|Max(Float) (- (Variables|Default|GetSeg) (* (Math|Float|Max(Float) (- (Class|BPZemFlowSC|GetStageT (Variables|Default|GetFlow)) (Variables|Default|GetUltSt)) 0.0) (Math|Float|Min(Float) (/ (Variables|Default|GetSeg) (Math|Float|Max(Float) (Variables|Default|GetFalta) 0.05)) 4.0))) 0.0)))))
