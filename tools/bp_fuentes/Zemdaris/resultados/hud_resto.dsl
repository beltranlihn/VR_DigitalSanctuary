(fn HudResto ()
  (bind _hm (Class|BPZemFlowSC|GetHM (Variables|Default|GetFlow)))
  (Utilities|IsValid (Class|BPHeartManagerSC|GetScapeRef _hm)
    (:"Is Valid"
      (Variables|Default|SetFalta (* (- 1.0 (Math|Float|Min(Float) (Class|BPHeartScapeSC|GetOrbitT (Class|BPHeartManagerSC|GetScapeRef _hm)) 1.0)) (Class|BPHeartScapeSC|GetOrbitTime (Class|BPHeartManagerSC|GetScapeRef _hm)))))
    (:"Is Not Valid"
      (Variables|Default|SetFalta (+ (Variables|Default|GetDurVuelta) (* (Math|Conversions|ToFloat(Integer) (- (Class|BPHeartManagerSC|GetOrbitAtBeat _hm) (Math|Integer|Max(Integer) (Class|BPHeartManagerSC|GetBeatCount _hm) 1))) (/ (* 60.0 (Class|BPHeartManagerSC|GetBeatDiv _hm)) (Math|Float|SelectFloat (Class|BPHeartManagerSC|GetHeartBPM _hm) 62.0 (> (Class|BPHeartManagerSC|GetHeartBPM _hm) 40.0)))))))))
