------------------------------ MODULE LastStep ------------------------------
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS SeatCount, Fault
ASSUME /\ SeatCount \in {2, 3}
       /\ Fault \in {"none", "strict-tie", "late-history", "bag-first"}

Seats == 0 .. (SeatCount - 1)
Builder == 0
VARIABLES phase, accepted, visible, ballots, marker, winner
vars == <<phase, accepted, visible, ballots, marker, winner>>

Init == /\ phase = "discuss"
        /\ accepted = <<>> /\ visible = <<>>
        /\ ballots = [s \in Seats |-> "pending"]
        /\ marker = "start" /\ winner = "undecided"

Speak(s) ==
    /\ phase = "discuss"
    /\ \A i \in 1..Len(accepted) : accepted[i] # s
    /\ accepted' = Append(accepted, s)
    /\ LET last == Len(accepted') = SeatCount IN
       /\ phase' = IF last THEN "vote" ELSE "discuss"
       /\ visible' = IF last /\ Fault = "late-history" THEN visible ELSE accepted'
    /\ UNCHANGED <<ballots, marker, winner>>

DiscussionExpires ==
    /\ phase = "discuss" /\ phase' = "vote"
    /\ UNCHANGED <<accepted, visible, ballots, marker, winner>>

PublishDelayed ==
    /\ visible # accepted /\ visible' = accepted
    /\ UNCHANGED <<phase, accepted, ballots, marker, winner>>

YesCount(b) == Cardinality({s \in Seats : b[s] = "yes"})
Resolve(b) ==
    LET marginYes == 2 * YesCount(b)
        step == marginYes > SeatCount \/
                (marginYes = SeatCount /\ Fault # "strict-tie" /\ b[Builder] = "yes")
    IN /\ phase' = "over"
       /\ marker' = IF step THEN "exit" ELSE "start"
       /\ winner' = IF step /\ Fault # "bag-first" THEN "blue" ELSE "red"

Cast(s, v) ==
    /\ phase = "vote" /\ ballots[s] = "pending"
    /\ ballots' = [ballots EXCEPT ![s] = v]
    /\ IF \A i \in Seats : ballots'[i] # "pending"
       THEN Resolve(ballots')
       ELSE UNCHANGED <<phase, marker, winner>>
    /\ UNCHANGED <<accepted, visible>>

VoteExpires ==
    /\ phase = "vote"
    /\ ballots' = [s \in Seats |-> IF ballots[s] = "pending" THEN "timeout" ELSE ballots[s]]
    /\ Resolve(ballots')
    /\ UNCHANGED <<accepted, visible>>

Next == (\E s \in Seats : Speak(s))
        \/ DiscussionExpires \/ PublishDelayed
        \/ (\E s \in Seats, v \in {"yes", "no"} : Cast(s, v))
        \/ VoteExpires
        \/ (phase = "over" /\ UNCHANGED vars)

\* An offered ballot snapshot contains every accepted remark, in order.
InformedOffer == phase = "vote" => visible = accepted

\* Independent oracle for these sizes: two seats give the builder the
\* deciding vote in every split; three need a pair of distinct Yes voters.
ExpectedStep == IF SeatCount = 2 THEN ballots[Builder] = "yes"
                ELSE \E i, j \in Seats : i # j /\ ballots[i] = "yes" /\ ballots[j] = "yes"
FinalStep == phase = "over" =>
             /\ (marker = "exit") = ExpectedStep
             /\ winner = (IF ExpectedStep THEN "blue" ELSE "red")
=============================================================================
