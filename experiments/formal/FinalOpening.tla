-------------------------- MODULE FinalOpening --------------------------
EXTENDS Integers, FiniteSets
CONSTANT Fault
Seats == {0, 1, 2}
\* The preceding builder is 0. The circular order from that seat is 1,2,0.
First(S) == IF 1 \in S THEN 1 ELSE IF 2 \in S THEN 2 ELSE 0
VARIABLES phase, living, blue, heard, open, proposer, pending, result
vars == <<phase, living, blue, heard, open, proposer, pending, result>>
Init == /\ phase = "noms" /\ living = Seats /\ heard = {}
        /\ blue \in (SUBSET Seats) \ {{}} /\ open \in BOOLEAN
        /\ proposer = -1 /\ pending = -1 /\ result = "none"
Todo == living \ heard
Nominate ==
    /\ phase = "noms" /\ Todo # {} /\ Cardinality(living) > 1
    /\ LET s == First(Todo) IN
       /\ heard' = heard \cup {s}
       /\ \/ /\ pending' = -1 /\ phase' = "noms"
          \/ /\ pending' \in living \ {s} /\ phase' = "removal"
    /\ UNCHANGED <<living, blue, open, proposer, result>>
Remove ==
    /\ phase = "removal"
    /\ living' \in {living, living \ {pending}}
    /\ pending' = -1
    /\ IF living' \cap blue = {} THEN /\ phase' = "over" /\ result' = "red"
       ELSE /\ phase' = "noms" /\ result' = "none"
    /\ UNCHANGED <<blue, heard, open, proposer>>
Begin ==
    /\ phase = "noms"
    /\ Todo = {} \/ Cardinality(living) = 1 \/ (Fault = "premature" /\ ~open)
    /\ proposer' = IF Fault = "stale" THEN 1 ELSE First(living)
    /\ IF open THEN /\ phase' = "offer" /\ result' = "none"
       ELSE /\ phase' = "over" /\ result' = "red"
    /\ UNCHANGED <<living, blue, heard, open, pending>>
Choose ==
    /\ phase = "offer"
    /\ \/ /\ phase' = "vote" /\ result' = "none"
       \/ /\ phase' = "over" /\ result' = "red"  \* stay or proposal timeout
    /\ UNCHANGED <<living, blue, heard, open, proposer, pending>>
Ballot ==
    /\ phase = "vote"
    /\ \/ /\ phase' = "over" /\ result' \in {"blue", "red"}
       \/ /\ Fault = "reoffer" /\ phase' = "offer" /\ result' = "none"
    /\ UNCHANGED <<living, blue, heard, open, proposer, pending>>
Next == Nominate \/ Remove \/ Begin \/ Choose \/ Ballot
Spec == Init /\ [][Next]_vars /\ WF_vars(Next)
\* A game that ended by eliminating the last Blue has no final proposer.
Order == proposer # -1 =>
    /\ proposer = First(living) /\ proposer \in living
    /\ (Cardinality(living) = 1 \/ living \subseteq heard)
NoClosedOffer == phase \in {"offer", "vote"} => open
Finish == <>(phase = "over")
=========================================================================
