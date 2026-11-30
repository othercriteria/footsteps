"""Compare a movement-only final attempt with distance-adjudicated recorded choices."""

from collections import Counter
from pathlib import Path

from experiments.nomination_publicity import majority_witness
from experiments.offsets import trial
from footsteps.board import moves
from footsteps.game import FINAL_ATTEMPT_RULES, Game
from footsteps.record import read, replay

ROOT = Path(__file__).resolve().parents[1]


def compare(record):
    """Replay the original prefix under base-2; map only the final turn's choices."""
    original = replay(record)
    if not original.winner:
        return None
    base = Game(record["setup"], rules="base-2")
    trial = Game(record["setup"], rules=FINAL_ATTEMPT_RULES)
    builders = set()
    tally = Counter(games=1)
    final = False
    for event in record["events"]:
        if base.winner:
            break
        if trial.stage == "final_attempt":
            final = True
            tally["final attempts"] += 1
            tally["would be actor's first build"] += base.actor not in builders
            tally["open EXIT"] += base.goal in moves(base.board, base.marker)
            trial.apply({"kind": "final_attempt"})
        kind = event["kind"]
        if kind == "place":
            builders.add(base.actor)
        if final:
            slots = len(event["votes"]) if kind == "move_vote" else int(kind != "draw")
            tally["base final slots"] += slots
            if kind == "propose" and not trial.winner:
                # An ordinary proposal elsewhere cannot reach EXIT under either vote.
                to = event["to"] if event["to"] == list(base.goal) else None
                trial.apply({**event, "to": to})
                tally["trial final slots"] += 1
            elif kind == "move_vote" and not trial.winner:
                trial.apply(event)
                tally["trial final slots"] += slots
        else:
            trial.apply(event)
        base.apply(event)
    assert base.winner == trial.winner == original.winner
    tally[base.winner] += 1
    return tally


def report(name, records):
    total = Counter()
    for record in records:
        found = compare(record)
        if found:
            total.update(found)
    print(name, dict(total), "slots saved", total["base final slots"] - total["trial final slots"])


if __name__ == "__main__":
    for approve in (False, True):
        assert compare(majority_witness(approve))["blue" if approve else "red"] == 1
    archive = [ROOT / "examples/crossing.json", *sorted((ROOT / "experiments").rglob("game.json"))]
    report("historical panel", (read(path) for path in archive))
    controls = sorted((ROOT / "experiments/distance-seats").glob("*/record.json"))
    report("base-2 agent controls", (read(path) for path in controls))
    for policy in ("exits", "route"):
        report(f"paper kit {policy}", (trial((4, 2), seed, policy)[1] for seed in range(200)))
