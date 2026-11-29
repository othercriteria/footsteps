------------------------------ MODULE Sealed ------------------------------
EXTENDS Naturals, FiniteSets
CONSTANTS SeatCount, LeakCount
Seats == 0..(SeatCount-1)
Peer == 1
Observer == 0
VARIABLES left, right, tick, kind
vars == <<left, right, tick, kind>>
Init == /\ kind \in {"move_vote", "eliminate_vote"} /\ tick = 0
        /\ left = [s \in Seats |-> "pending"] /\ right = left

Count(b) == Cardinality({s \in Seats : b[s] # "pending"})
Open(b) == tick < 2 /\ Count(b) < SeatCount

Cast(b, s, v) == [b EXCEPT ![s] = v]
Input(s, v) ==
    /\ v \in {"yes", "no"} /\ UNCHANGED <<tick, kind>>
    /\ IF s = Peer THEN
          \/ (/\ left[s] = "pending" /\ left' = Cast(left,s,v) /\ right' = right)
          \/ (/\ right[s] = "pending" /\ right' = Cast(right,s,v) /\ left' = left)
       ELSE /\ left[s] = "pending" /\ right[s] = "pending"
            /\ left' = Cast(left,s,v) /\ right' = Cast(right,s,v)

Next == IF Open(left) /\ Open(right) THEN
            \/ (\E s \in Seats, v \in {"yes", "no"} : Input(s,v))
            \/ (/\ tick' = tick + 1 /\ UNCHANGED <<left, right, kind>>)
        ELSE UNCHANGED vars

\* The preceding public transcript, private hand/role and revision are fixed.
\* At a fixed open revision only time and the observer's own receipt can change.
Projection(b) == [ballot |-> kind, remaining |-> 2-tick,
                  voted |-> b[Observer] # "pending", offered |-> b[Observer] = "pending",
                  cursor |-> IF b[Observer] = "pending" THEN 0 ELSE 1,
                  submittedCount |-> IF LeakCount THEN Count(b) ELSE 0]
Indistinguishable == (Open(left) /\ Open(right)) => Projection(left) = Projection(right)
=============================================================================
