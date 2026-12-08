(fn PasoSubSube ()
  (Utilities|IsValid (Variables|Default|GetVoz)
    (:"Is Valid"
      (Transformation|SetActorRelativeLocation :self (Variables|Default|GetVoz) :NewRelativeLocation (Math|Vector|MakeVector 0.0 0.0 1.3) :bSweep false :bTeleport true))))
