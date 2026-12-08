(fn ZStMenu ()
  (CallFunction|ZFind)
  (CallFunction|ZMarcaPon)
  (bind _m (Variables|Default|GetZMenu))
  (bind _ph (Class|BPZemMenuSC|GetPhase _m))
  (Utilities|IsValid _m
    (:"Is Valid"
      (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetStF) 0 (Math|Conversions|ToFloat(Integer) (select (< _ph 0) (+ _ph 14) _ph)))
      (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetStF) 1 (Math|Conversions|ToFloat(Integer) (Class|BPZemMenuSC|GetChoice _m)))
      (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetStF) 6 (Math|Conversions|ToFloat(Integer) (+ (select (Class|BPDemoVoiceSC|GetLangES (Class|BPZemMenuSC|GetVoice _m)) 1 0) (select (Actor|ActorHasTag _m "zem_left") 2 0)))))))
