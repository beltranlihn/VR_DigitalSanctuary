(fn HudRelojF ()
  (Utilities|IsValid (Variables|Default|GetFlow)
    (:"Is Valid"
      (if (and (== (Class|BPDemoHudKitSC|GetMode (Variables|Default|GetKit)) 1) (== (Class|BPZemFlowSC|GetPhase (Variables|Default|GetFlow)) 9))
      (Variables|Default|SetSeg (Math|Float|Max(Float) (- (Variables|Default|GetDurBreath) (Class|BPZemFlowSC|GetStageT (Variables|Default|GetFlow))) 0.0))
      (Variables|Default|SetAvance (Math|Float|Clamp(Float) (/ (Class|BPZemFlowSC|GetStageT (Variables|Default|GetFlow)) (Math|Float|Max(Float) (Variables|Default|GetDurBreath) 1.0)) 0.0 1.0))
      (elif (and (== (Class|BPDemoHudKitSC|GetMode (Variables|Default|GetKit)) 3) (== (Class|BPZemFlowSC|GetPhase (Variables|Default|GetFlow)) 6))
      (Variables|Default|SetSeg (Math|Float|Max(Float) (- (Variables|Default|GetDurHeart) (Class|BPZemFlowSC|GetStageT (Variables|Default|GetFlow))) 0.0))
      (Variables|Default|SetAvance (Math|Float|Clamp(Float) (/ (Class|BPZemFlowSC|GetStageT (Variables|Default|GetFlow)) (Math|Float|Max(Float) (Variables|Default|GetDurHeart) 1.0)) 0.0 1.0))
      (else
        (Variables|Default|SetSeg -1.0)
        (if (or (and (== (Class|BPDemoHudKitSC|GetMode (Variables|Default|GetKit)) 1) (>= (Class|BPZemFlowSC|GetPhase (Variables|Default|GetFlow)) 10)) (and (== (Class|BPDemoHudKitSC|GetMode (Variables|Default|GetKit)) 3) (>= (Class|BPZemFlowSC|GetPhase (Variables|Default|GetFlow)) 7)))
          (Variables|Default|SetAvance 1.0))))))))
