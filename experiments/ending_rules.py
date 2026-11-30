"""Apply candidate base-1 endings to archived public prefixes, counting the recorded tail."""

import json
from collections import Counter
from pathlib import Path

from experiments.formal.route_audit import certificate
from experiments.nomination_publicity import majority_witness
from footsteps.board import distance, moves
from footsteps.record import read, starting_game
from footsteps.solo import sealed

ROOT = Path(__file__).resolve().parents[1]


def settles(event):
    return event["kind"] == "move_vote" or (event["kind"] == "propose" and event["to"] is None)


def review(record):
    game = starting_game(record)
    marks = {}
    decisions = rounds = checkpoints = 0
    flags = Counter()
    final_exit_open = None
    for event in record["events"]:
        view = game.view()
        if "continuous" not in marks and certificate(view):
            marks["continuous"] = (decisions, rounds)
        stage = game.stage
        if stage == "draw" and view["store_count"] == 1:
            final_exit_open = game.goal in moves(game.board, game.marker)
            final_start_decisions = decisions
            flags["last builds"] += 1
            flags["open EXIT before last build"] += final_exit_open
        if stage == "propose" and final_exit_open is not None:
            assert (game.goal in moves(game.board, game.marker)) == final_exit_open
            if event["to"] is None:
                flags["final stays"] += 1
            elif tuple(event["to"]) == game.goal:
                flags["final EXIT proposals"] += 1
            else:
                flags["final other proposals"] += 1
        if stage == "propose":
            flags["proposals"] += 1
            if not moves(game.board, game.marker):
                assert event["to"] is None
                flags["forced stay"] += 1
                if "distance" not in marks:
                    flags["forced stay before distance ending"] += 1
                flags["forced stay timeout"] += bool(event.get("timeout"))
        if stage == "discard":
            flags["returns"] += 1
            # Same face means the same referee command, even across identical copies.
            if len(set(game.view(game.actor)["hand"])) == 1:
                flags["single-face return"] += 1
        if stage == "move_vote" and len(game.alive) == 2:
            votes = event["votes"]
            builder = votes[game.alive.index(game.actor)]
            flags["two-seat movement ballots"] += 1
            flags["split two-seat movement ballots"] += (votes[0] is True) != (votes[1] is True)
            flags["builder voted No"] += builder is False
            flags["builder timed out"] += builder is None
        game.apply(event)
        decisions += len(event["votes"]) if "votes" in event else int(stage != "draw")
        if not settles(event):
            continue
        rounds += 1
        if final_exit_open is not None:
            assert game.winner in ("blue", "red")
            assert game.winner != "blue" or final_exit_open
            flags["final arrivals"] += game.winner == "blue"
            if final_exit_open:
                # Only the build is redundant when EXIT is available; keep the
                # choice to stay or propose it and the ballot on that proposal.
                flags["last-attempt slots omitted"] += 1
            else:
                flags["last-attempt slots omitted"] += decisions - final_start_decisions
        if game.winner:
            continue
        checkpoints += 1
        view = game.view()
        board = dict(view["board"])
        marker, goal = view["marker"], view["goal"]
        too_far = distance(marker, goal) > view["store_count"]
        trapped = sealed(board, marker, goal)
        for name, reached in [
            ("distance", too_far),
            ("distance or exitless tile", too_far or board[marker] >> 4 == 0),
            ("seal", trapped),
            ("distance or seal", too_far or trapped),
            ("full at settlement", certificate(view) is not None),
        ]:
            if reached:
                marks.setdefault(name, (decisions, rounds))
    if not game.winner:
        return None
    if marks and game.winner != "red":
        raise AssertionError(f"Early Red call on a Blue win: {marks}")
    return {
        "setup": json.dumps(record["setup"], sort_keys=True),
        "winner": game.winner,
        "seats": len(game.roles),
        "tail": {name: (decisions - d, rounds - r) for name, (d, r) in marks.items()},
        "decisions": decisions,
        "rounds": rounds,
        "checkpoints": checkpoints,
        "flags": flags,
    }


def main():
    for approve, expected in [(False, "red"), (True, "blue")]:
        fork = review(majority_witness(approve))
        assert fork["winner"] == expected and not fork["tail"]
        assert fork["flags"]["open EXIT before last build"] == 1
    paths = [ROOT / "examples/crossing.json", *sorted((ROOT / "experiments").rglob("game.json"))]
    games = {p: result for p in paths if (result := review(read(p))) is not None}
    print(
        len(games),
        "complete;",
        len(paths) - len(games),
        "incomplete;",
        len({g["setup"] for g in games.values()}),
        "setups",
    )
    print("Winners", dict(Counter(g["winner"] for g in games.values())))
    for name in (
        "distance",
        "distance or exitless tile",
        "seal",
        "distance or seal",
        "full at settlement",
        "continuous",
    ):
        hits = [g for g in games.values() if name in g["tail"]]
        tails = [g["tail"][name] for g in hits]
        print(
            name,
            len(hits),
            "games;",
            sum(d for d, _ in tails),
            "decisions;",
            sum(r for _, r in tails),
            "rounds",
        )
    flags = Counter()
    for game in games.values():
        flags.update(game["flags"])
    print(
        "Original totals:",
        {k: sum(g[k] for g in games.values()) for k in ("decisions", "rounds", "checkpoints")},
    )
    print(dict(flags))
    social = [g for g in games.values() if g["seats"] > 1]
    print(
        "Multiplayer:",
        len(social),
        "games;",
        sum(g["decisions"] for g in social),
        "decision slots;",
        sum(g["tail"].get("distance", (0, 0))[0] for g in social),
        "omitted by distance",
    )

    for suffix in (
        "ballots/named-23/game.json",
        "ballot-polling/four/game.json",
        "nomination-publicity/14102/game.json",
    ):
        print(suffix, games[ROOT / "experiments" / suffix]["tail"])


if __name__ == "__main__":
    main()
