import Init
set_option maxHeartbeats 4000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
theorem orbit_inclusion_exclusion (x0 x1 x2 x3 : Nat → Int)
    (h0 : ∀ t, x0 (t+1) = (-1 : Int) * (x0 t))
    (h1 : ∀ t, x1 (t+1) = (-1 : Int) * (x1 t) + (1 : Int) * (x3 t))
    (h2 : ∀ t, x2 (t+1) = (1 : Int) * (x1 t) + (-1 : Int) * (x2 t))
    (h3 : ∀ t, x3 (t+1) = (1 : Int) * (x2 t) + (-1 : Int) * (x3 t))
    (n : Nat) :
    (3 : Int) * ((1 : Int) * (x0 (n+1)) + (-1 : Int) * (x1 (n+1))) + (6 : Int) * ((1 : Int) * (x0 (n+2)) + (-1 : Int) * (x1 (n+2))) + (4 : Int) * ((1 : Int) * (x0 (n+3)) + (-1 : Int) * (x1 (n+3))) + (1 : Int) * ((1 : Int) * (x0 (n+4)) + (-1 : Int) * (x1 (n+4))) = 0 := by
  let f0 := fun t : Nat => (1 : Int) * (x0 t) + (-1 : Int) * (x1 t)
  let f1 := fun t : Nat => (-1 : Int) * (x0 t) + (1 : Int) * (x1 t) + (-1 : Int) * (x3 t)
  let f2 := fun t : Nat => (1 : Int) * (x0 t) + (-1 : Int) * (x1 t) + (-1 : Int) * (x2 t) + (2 : Int) * (x3 t)
  let f3 := fun t : Nat => (-1 : Int) * (x0 t) + (3 : Int) * (x2 t) + (-3 : Int) * (x3 t)
  let f4 := fun t : Nat => (1 : Int) * (x0 t) + (3 : Int) * (x1 t) + (-6 : Int) * (x2 t) + (3 : Int) * (x3 t)
  change (3 : Int) * (f0 (n+1)) + (6 : Int) * (f0 (n+2)) + (4 : Int) * (f0 (n+3)) + (1 : Int) * (f0 (n+4)) = 0
  have e0 (t : Nat) : f0 (t+1) = f1 t := by
    dsimp only [f0, f1]
    simp only [h0, h1, h2, h3]
    omega
  have e1 (t : Nat) : f1 (t+1) = f2 t := by
    dsimp only [f1, f2]
    simp only [h0, h1, h2, h3]
    omega
  have e2 (t : Nat) : f2 (t+1) = f3 t := by
    dsimp only [f2, f3]
    simp only [h0, h1, h2, h3]
    omega
  have e3 (t : Nat) : f3 (t+1) = f4 t := by
    dsimp only [f3, f4]
    simp only [h0, h1, h2, h3]
    omega
  rw [e0 (n+0)]
  rw [e0 (n+1), e1 (n+0)]
  rw [e0 (n+2), e1 (n+1), e2 (n+0)]
  rw [e0 (n+3), e1 (n+2), e2 (n+1), e3 (n+0)]
  dsimp only [f1, f2, f3, f4]
  omega
#print axioms orbit_inclusion_exclusion
theorem orbit_inclusion_exclusion_shifted (x0 x1 x2 : Nat → Int)
    (h0 : ∀ t, x0 (t+1) = (-1 : Int) * (x0 t))
    (h1 : ∀ t, x1 (t+1) = (-2 : Int) * (x1 t) + (-1 : Int) * (x2 t))
    (h2 : ∀ t, x2 (t+1) = (1 : Int) * (x1 t) + (-1 : Int) * (x2 t))
    (n : Nat) :
    (3 : Int) * ((1 : Int) * (x0 (n+0)) + (-1 : Int) * (x1 (n+0))) + (6 : Int) * ((1 : Int) * (x0 (n+1)) + (-1 : Int) * (x1 (n+1))) + (4 : Int) * ((1 : Int) * (x0 (n+2)) + (-1 : Int) * (x1 (n+2))) + (1 : Int) * ((1 : Int) * (x0 (n+3)) + (-1 : Int) * (x1 (n+3))) = 0 := by
  let f0 := fun t : Nat => (1 : Int) * (x0 t) + (-1 : Int) * (x1 t)
  let f1 := fun t : Nat => (-1 : Int) * (x0 t) + (2 : Int) * (x1 t) + (1 : Int) * (x2 t)
  let f2 := fun t : Nat => (1 : Int) * (x0 t) + (-3 : Int) * (x1 t) + (-3 : Int) * (x2 t)
  let f3 := fun t : Nat => (-1 : Int) * (x0 t) + (3 : Int) * (x1 t) + (6 : Int) * (x2 t)
  change (3 : Int) * (f0 (n+0)) + (6 : Int) * (f0 (n+1)) + (4 : Int) * (f0 (n+2)) + (1 : Int) * (f0 (n+3)) = 0
  have e0 (t : Nat) : f0 (t+1) = f1 t := by
    dsimp only [f0, f1]
    simp only [h0, h1, h2]
    omega
  have e1 (t : Nat) : f1 (t+1) = f2 t := by
    dsimp only [f1, f2]
    simp only [h0, h1, h2]
    omega
  have e2 (t : Nat) : f2 (t+1) = f3 t := by
    dsimp only [f2, f3]
    simp only [h0, h1, h2]
    omega
  rw [e0 (n+0)]
  rw [e0 (n+1), e1 (n+0)]
  rw [e0 (n+2), e1 (n+1), e2 (n+0)]
  dsimp only [f0, f1, f2, f3]
  omega
#print axioms orbit_inclusion_exclusion_shifted
theorem orbit_pure_triple_count (x0 x1 x2 x3 : Nat → Int)
    (h0 : ∀ t, x0 (t+1) = (4 : Int) * (x0 t))
    (h1 : ∀ t, x1 (t+1) = (3 : Int) * (x1 t))
    (h2 : ∀ t, x2 (t+1) = (1 : Int) * (x1 t) + (3 : Int) * (x2 t))
    (h3 : ∀ t, x3 (t+1) = (1 : Int) * (x2 t) + (3 : Int) * (x3 t))
    (n : Nat) :
    (108 : Int) * ((1 : Int) * (x0 (n+0)) + (2 : Int) * (x1 (n+0)) + (-1 : Int) * (x2 (n+0)) + (-1 : Int) * (x3 (n+0))) + (-135 : Int) * ((1 : Int) * (x0 (n+1)) + (2 : Int) * (x1 (n+1)) + (-1 : Int) * (x2 (n+1)) + (-1 : Int) * (x3 (n+1))) + (63 : Int) * ((1 : Int) * (x0 (n+2)) + (2 : Int) * (x1 (n+2)) + (-1 : Int) * (x2 (n+2)) + (-1 : Int) * (x3 (n+2))) + (-13 : Int) * ((1 : Int) * (x0 (n+3)) + (2 : Int) * (x1 (n+3)) + (-1 : Int) * (x2 (n+3)) + (-1 : Int) * (x3 (n+3))) + (1 : Int) * ((1 : Int) * (x0 (n+4)) + (2 : Int) * (x1 (n+4)) + (-1 : Int) * (x2 (n+4)) + (-1 : Int) * (x3 (n+4))) = 0 := by
  let f0 := fun t : Nat => (1 : Int) * (x0 t) + (2 : Int) * (x1 t) + (-1 : Int) * (x2 t) + (-1 : Int) * (x3 t)
  let f1 := fun t : Nat => (4 : Int) * (x0 t) + (5 : Int) * (x1 t) + (-4 : Int) * (x2 t) + (-3 : Int) * (x3 t)
  let f2 := fun t : Nat => (16 : Int) * (x0 t) + (11 : Int) * (x1 t) + (-15 : Int) * (x2 t) + (-9 : Int) * (x3 t)
  let f3 := fun t : Nat => (64 : Int) * (x0 t) + (18 : Int) * (x1 t) + (-54 : Int) * (x2 t) + (-27 : Int) * (x3 t)
  let f4 := fun t : Nat => (256 : Int) * (x0 t) + (-189 : Int) * (x2 t) + (-81 : Int) * (x3 t)
  change (108 : Int) * (f0 (n+0)) + (-135 : Int) * (f0 (n+1)) + (63 : Int) * (f0 (n+2)) + (-13 : Int) * (f0 (n+3)) + (1 : Int) * (f0 (n+4)) = 0
  have e0 (t : Nat) : f0 (t+1) = f1 t := by
    dsimp only [f0, f1]
    simp only [h0, h1, h2, h3]
    omega
  have e1 (t : Nat) : f1 (t+1) = f2 t := by
    dsimp only [f1, f2]
    simp only [h0, h1, h2, h3]
    omega
  have e2 (t : Nat) : f2 (t+1) = f3 t := by
    dsimp only [f2, f3]
    simp only [h0, h1, h2, h3]
    omega
  have e3 (t : Nat) : f3 (t+1) = f4 t := by
    dsimp only [f3, f4]
    simp only [h0, h1, h2, h3]
    omega
  rw [e0 (n+0)]
  rw [e0 (n+1), e1 (n+0)]
  rw [e0 (n+2), e1 (n+1), e2 (n+0)]
  rw [e0 (n+3), e1 (n+2), e2 (n+1), e3 (n+0)]
  dsimp only [f0, f1, f2, f3, f4]
  omega
#print axioms orbit_pure_triple_count

/-- A three-step zero prefix is irrelevant: the proved fourth-order law and c(3)=-1
    force every correction coefficient from index 3 onward to be nonzero modulo 3. -/
theorem correction_nonzero_from_recurrence (c : Nat → Int)
    (hr : ∀ n, 3 * c (n+1) + 6 * c (n+2) + 4 * c (n+3) + c (n+4) = 0)
    (h3 : c 3 = -1) (n : Nat) : c (n+3) ≠ 0 := by
  have hm : ∀ n, c (n+3) % 3 = 1 ∨ c (n+3) % 3 = 2 := by
    intro n
    induction n with
    | zero =>
      have hz : c (0+3) = -1 := h3
      omega
    | succ k ih =>
      have hk := hr k
      have he : k + 1 + 3 = k + 4 := by omega
      change c (k+1+3) % 3 = 1 ∨ c (k+1+3) % 3 = 2
      rw [he]
      omega
  have hn := hm n
  omega
#print axioms correction_nonzero_from_recurrence
