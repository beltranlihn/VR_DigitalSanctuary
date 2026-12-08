(fn VueloTick ()
  (if (not (Variables|Default|GetLlego))
    (Utilities|IsValid (Variables|Default|GetHud)
      (:"Is Valid"
        (if (>= (Variables|Default|GetT) (select (Variables|Default|GetEnEsp) 17.30 14.54))
          (CallFunction|VueloLlega)
          (else
            (CallFunction|VueloPone)))))))
