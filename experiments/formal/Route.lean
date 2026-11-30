-- Base-1 faces have independent outgoing and incoming ports. A placed face
-- already includes its rotation. Coordinates and the move allowance are unbounded.
namespace Footsteps

abbrev Cell := Int × Int
inductive Dir where | north | east | south | west

def advance (p : Cell) : Dir → Cell
  | .north => (p.1, p.2 + 1)
  | .east  => (p.1 + 1, p.2)
  | .south => (p.1, p.2 - 1)
  | .west  => (p.1 - 1, p.2)

def opposite : Dir → Dir
  | .north => .south
  | .east => .west
  | .south => .north
  | .west => .east

structure Face where
  sends : Dir → Prop
  admits : Dir → Prop

abbrev Board := Cell → Option Face
def Extends (b c : Board) : Prop := ∀ p f, b p = some f → c p = some f

def RealEdge (b : Board) (p q : Cell) : Prop :=
  ∃ d f g, q = advance p d ∧ b p = some f ∧ b q = some g ∧ f.sends d ∧ g.admits (opposite d)

-- At an empty cell these universal tests hold for every direction.
def OpenEdge (b : Board) (p q : Cell) : Prop :=
  ∃ d, q = advance p d ∧ (∀ f, b p = some f → f.sends d)
                        ∧ (∀ g, b q = some g → g.admits (opposite d))

theorem real_is_open {b p q} (edge : RealEdge b p q) : OpenEdge b p q := by
  obtain ⟨d, f, g, loc, src, dst, outPort, inPort⟩ := edge
  exact ⟨d, loc, by simpa [src] using outPort, by simpa [dst] using inPort⟩

theorem open_before_build {b c p q} (ext : Extends b c) (edge : OpenEdge c p q) :
    OpenEdge b p q := by
  obtain ⟨d, loc, src, dst⟩ := edge
  exact ⟨d, loc, fun f h => src f (ext p f h), fun g h => dst g (ext q g h)⟩

-- Reach within an allowance includes short paths and unused opportunities.
inductive Within (edge : Cell → Cell → Prop) (goal : Cell) : Cell → Nat → Prop where
  | arrived (n) : Within edge goal goal n
  | wait {p n} : Within edge goal p n → Within edge goal p (n + 1)
  | step {p q n} : edge p q → Within edge goal q n → Within edge goal p (n + 1)

theorem Within.weaken {e f : Cell → Cell → Prop} {g p n}
    (h : Within e g p n) (sub : ∀ x y, e x y → f x y) : Within f g p n := by
  induction h with
  | arrived => exact .arrived _
  | wait _ ih => exact .wait ih
  | step edge _ ih => exact .step (sub _ _ edge) ih

-- More generous than base-1: even an arbitrary write-once extension costs
-- zero movement opportunities. Rejected proposals and stays consume one.
inductive CanArrive (goal : Cell) : Board → Cell → Nat → Prop where
  | arrived (b n) : CanArrive goal b goal n
  | build {b c p n} : Extends b c → CanArrive goal c p n → CanArrive goal b p n
  | wait {b p n} : CanArrive goal b p n → CanArrive goal b p (n + 1)
  | step {b p q n} : RealEdge b p q → CanArrive goal b q n → CanArrive goal b p (n + 1)

theorem route_sound {g b p n} (run : CanArrive g b p n) : Within (OpenEdge b) g p n := by
  induction run with
  | arrived => exact .arrived _
  | build ext _ ih => exact ih.weaken (fun _ _ h => open_before_build ext h)
  | wait _ ih => exact .wait ih
  | step edge _ ih => exact .step (real_is_open edge) ih

theorem certified_loss {g b p n} (blocked : ¬ Within (OpenEdge b) g p n) :
    ¬ CanArrive g b p n := fun run => blocked (route_sound run)

-- Once placement is committed, only the current legal landings can be
-- offered. A pending move ballot restricts this set to stay or the proposal.
theorem no_timely_landing {g b n} {allowed : Cell → Prop}
    (blocked : ∀ q, allowed q → ¬ Within (OpenEdge b) g q n) :
    ¬ ∃ q, allowed q ∧ CanArrive g b q n := by
  rintro ⟨q, permitted, run⟩
  exact blocked q permitted (route_sound run)

-- A closed component excluding EXIT gives a certificate for every allowance.
theorem closed_component {edge : Cell → Cell → Prop} {g p n} {inside : Cell → Prop}
    (closed : ∀ x y, inside x → edge x y → inside y)
    (path : Within edge g p n) : inside p → inside g := by
  induction path with
  | arrived => exact id
  | wait _ ih => exact ih
  | step edge _ ih => exact fun h => ih (closed _ _ h edge)

-- A paper witness circles occupied squares. Trace every outgoing bar on
-- each circled tile. It must face an occupied neighbor, and if the facing
-- entrance is open, that neighbor must itself be circled.
def SealedRegion (b : Board) (inside : Cell → Prop) :=
  ∀ p, inside p → ∃ f, b p = some f ∧ ∀ d, f.sends d →
    ∃ h, b (advance p d) = some h ∧ (h.admits (opposite d) → inside (advance p d))

theorem sealed_region_loss {b p g n} {inside : Cell → Prop}
    (witness : SealedRegion b inside) (marker : inside p) (exitOutside : ¬ inside g) :
    ¬ CanArrive g b p n := by
  apply certified_loss
  intro path
  apply exitOutside
  apply closed_component (edge := OpenEdge b) (inside := inside) _ path marker
  intro x y hx e
  obtain ⟨d, rfl, sends, admits⟩ := e
  obtain ⟨f, placed, check⟩ := witness x hx
  obtain ⟨h, neighbor, within⟩ := check d (sends f placed)
  exact within (admits h neighbor)

-- Bag is the currently visible count. Distinguish a one- from a two-tile draw.
inductive Phase where | draw | placeOne | placeTwo | discard | propose | vote | nominate | removeVote

def allowance (bag : Nat) : Phase → Nat
  | .draw | .nominate | .removeVote => bag
  | .placeOne | .propose | .vote => bag + 1
  | .placeTwo | .discard => bag + 2

-- Each transition before movement (and nominations before the next builder)
-- preserves the allowance. Settlement consumes exactly the current opportunity.
theorem budget_transitions (b : Nat) :
    allowance 1 .draw = allowance 0 .placeOne ∧
    allowance (b+2) .draw = allowance b .placeTwo ∧
    allowance 0 .placeOne = allowance 0 .propose ∧
    allowance b .placeTwo = allowance b .discard ∧
    allowance b .discard = allowance (b+1) .propose ∧
    allowance b .propose = allowance b .vote ∧
    allowance b .vote = allowance b .nominate + 1 ∧
    allowance b .nominate = allowance b .removeVote ∧
    allowance b .nominate = allowance b .draw := by
  simp [allowance]

end Footsteps
