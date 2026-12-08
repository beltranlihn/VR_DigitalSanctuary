(fn ZMarcaPon ()
  (if (== (Variables|Default|GetZMarca) 0.0)
    (Variables|Default|SetZMarca (Math|Conversions|ToFloat(Integer) (Math|Random|RandomIntegerinRange 1 1000000))))
  (Utilities|Array|Add (Variables|Z-Estado|GetStF) (Variables|Default|GetZMarca)))
