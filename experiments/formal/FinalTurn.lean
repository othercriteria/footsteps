import Route

namespace Footsteps.FinalTurn

-- START/marker and EXIT already occupy cells. Write-once extensions may even
-- fill many other cells at once. Neither endpoint can gain or lose a port.
theorem exitEdgeInvariant {b c : Board} {p g : Cell} {src dst : Face}
    (ext : Extends b c) (hp : b p = some src) (hg : b g = some dst) :
    RealEdge c p g ↔ RealEdge b p g := by
  have pc := ext p src hp
  have gc := ext g dst hg
  constructor
  · rintro ⟨d, f, h, loc, atP, atG, outPort, inPort⟩
    exact ⟨d, f, h, loc, hp.trans (pc.symm.trans atP),
      hg.trans (gc.symm.trans atG), outPort, inPort⟩
  · rintro ⟨d, f, h, loc, atP, atG, outPort, inPort⟩
    exact ⟨d, f, h, loc, ext p f atP, ext g h atG, outPort, inPort⟩

def Old (c : Board) (p q : Cell) := q = p ∨ RealEdge c p q
-- At a blocked EXIT, p represents the forced Red outcome, with no decision.
def Final (b : Board) (p g q : Cell) := q = p ∨ (q = g ∧ RealEdge b p g)
def Blue (p g q : Cell) (carried : Prop) :=
  (carried ∧ q = g) ∨ (¬ carried ∧ p = g)

-- One projection works for *all* ballot outcomes, without seeing a ballot.
theorem project {b c : Board} {p g q : Cell} {f h : Face}
    (ext : Extends b c) (hp : b p = some f) (hg : b g = some h)
    (live : p ≠ g) (legal : Old c p q) :
    ∃ q', Final b p g q' ∧ ∀ vote : Prop, Blue p g q vote ↔ Blue p g q' vote := by
  by_cases atExit : q = g
  · subst q
    have edge : RealEdge c p g := legal.resolve_left (Ne.symm live)
    exact ⟨g, Or.inr ⟨rfl, (exitEdgeInvariant ext hp hg).mp edge⟩, fun _ => Iff.rfl⟩
  · exact ⟨p, Or.inl rfl, fun _ => by simp [Blue, atExit, live]⟩

theorem lift {b c : Board} {p g q : Cell} {f h : Face}
    (ext : Extends b c) (hp : b p = some f) (hg : b g = some h)
    (legal : Final b p g q) : Old c p q := by
  rcases legal with stay | ⟨rfl, edge⟩
  · exact Or.inl stay
  · exact Or.inr ((exitEdgeInvariant ext hp hg).mpr edge)

-- List order within a team is immaterial to the count. The proposer's ballot
-- is separate. False includes missing ballots, which are publicly distinct.
def yes : List Bool → Nat
  | [] => 0
  | v :: vs => v.toNat + yes vs

theorem yesBound (vs : List Bool) : yes vs ≤ vs.length := by
  induction vs with
  | nil => simp [yes]
  | cons v vs ih => cases v <;> simp [yes, Bool.toNat] <;> omega

@[simp] theorem yesRepeat (v : Bool) (n : Nat) : yes (List.replicate n v) = n * v.toNat := by
  induction n with
  | zero => simp [yes]
  | succ n ih => simp [List.replicate_succ, yes, ih, Nat.succ_mul, Nat.add_comm]

def Carried (chair : Bool) (own opp : List Bool) :=
  let twice := 2 * (chair.toNat + yes own + yes opp)
  let living := 1 + own.length + opp.length
  living < twice ∨ (living = twice ∧ chair = true)

-- When Blue owns the proposal, can it choose one landing and one set of
-- allied ballots that wins against *every* set of Red ballots?
def Secure (offers : Cell → Prop) (p g : Cell) (allies reds : Nat) :=
  ∃ q, offers q ∧ ∃ chair own, own.length = allies ∧
    ∀ opp : List Bool, opp.length = reds → Blue p g q (Carried chair own opp)

theorem secureIff (offers : Cell → Prop) {p g : Cell} (live : p ≠ g) (allies reds : Nat) :
    Secure offers p g allies reds ↔ offers g ∧ reds ≤ allies + 1 := by
  constructor
  · rintro ⟨q, offered, chair, own, size, strategy⟩
    have outcome := strategy (List.replicate reds false) (by simp)
    obtain ⟨passed, rfl⟩ := outcome.resolve_right (fun h => live h.2)
    refine ⟨offered, ?_⟩
    have bound := yesBound own
    cases chair <;> simp [Carried, size, Bool.toNat] at passed <;> omega
  · rintro ⟨offered, enough⟩
    refine ⟨g, offered, true, List.replicate allies true, by simp, ?_⟩
    intro opp size
    apply Or.inl
    refine ⟨?_, rfl⟩
    simp [Carried, size, Bool.toNat]
    omega

-- Old and new have exactly the same Blue coalition guarantee, for every
-- completed last placement and arbitrary finite team sizes (including zero Reds).
theorem sameGuarantee {b c : Board} {p g : Cell} {f h : Face}
    (ext : Extends b c) (hp : b p = some f) (hg : b g = some h)
    (live : p ≠ g) (allies reds : Nat) :
    Secure (Old c p) p g allies reds ↔ Secure (Final b p g) p g allies reds := by
  rw [secureIff _ live, secureIff _ live]
  simp [Old, Final, Ne.symm live, exitEdgeInvariant ext hp hg]

-- For a Red proposer, staying denies Blue against any votes in either game.
theorem redCanStay (b c : Board) {p g : Cell} (live : p ≠ g) :
    Old c p p ∧ Final b p g p ∧ ∀ vote : Prop, ¬ Blue p g p vote := by
  exact ⟨Or.inl rfl, Or.inl rfl, fun _ => by simp [Blue, live]⟩

end Footsteps.FinalTurn
