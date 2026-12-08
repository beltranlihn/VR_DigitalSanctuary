(fn VueloAvance ()
  (Variables|Default|SetFl (Math|Float|MapRangeClamped (Variables|Default|GetT) (select (Variables|Default|GetEnEsp) 15.70 12.94) (select (Variables|Default|GetEnEsp) 17.20 14.44) 0.0 1.0))
  (Variables|Default|SetFl (* (* (Variables|Default|GetFl) (Variables|Default|GetFl)) (- 3.0 (* 2.0 (Variables|Default|GetFl))))))
