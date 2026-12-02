"""Read the opening frame and the player rules with a fresh small model per question."""

import argparse
import json
from pathlib import Path

from experiments.horizon_votes import question
from footsteps.game import (
    CURRENT_RULES,
    final_attempt_instruction,
    movement_winner,
    red_movement_condition,
)
from footsteps.record import new_record, starting_game
from footsteps.session import SYSTEM
from footsteps.viewer import transcript

HERE = Path(__file__).with_name("plain-setup")
MODEL = "qwen3.5:4b"


def samples():
    cases = {}
    for name, rules, start, size in (
        ("normal", CURRENT_RULES, [-2, -1], 6),
        ("final-adjacent", CURRENT_RULES, [-1, 0], 1),
        ("final-far", CURRENT_RULES, [-2, -1], 1),
        ("archived", "base-2", [-1, 0], 1),
    ):
        r = new_record(
            {
                "start": start,
                "goal": [0, 0],
                "roles": ["blue", "blue", "red"],
                "hands": [[9], [9], [9]],
                "store": [40] * size,
            },
            rules=rules,
        )
        g = starting_game(r)
        message = transcript(r)["frames"][0]["message"]
        prompt = (
            f"The marker starts at {tuple(start)}. EXIT is at (0,0). There are {size} tiles in the bag. "
            "How many tiles will the first player draw this turn? Will that player place a tile? "
            "Does the marker move during a build?"
        )
        cases[name] = (
            message,
            prompt,
            {
                "draw": 0 if g.final_attempt else min(2, size),
                "build": not g.final_attempt,
                "moves_during_build": False,
            },
        )
    # Counterfactual branches from a legal move or stay, including exact equality.
    for name, start, tiles, final, action in (
        ("equal-reject", (-2, -1), 3, False, "reject"),
        ("far-reject", (-2, -1), 2, False, "reject"),
        ("near-reject", (-1, -1), 3, False, "reject"),
        ("far-approve", (-3, -1), 2, False, "approve"),
        ("equal-approve", (-2, -2), 3, False, "approve"),
        ("next-final", (-2, 0), 1, False, "approve"),
        ("held-out-far", (2, 2), 3, False, "stay"),
        ("held-out-equal", (2, 2), 4, False, "stay"),
        ("final-reject", (-1, 0), 1, True, "reject"),
        ("final-stay", (-1, 0), 1, True, "stay"),
        ("final-approve", (-1, 0), 1, True, "approve"),
    ):
        dest = (start[0] + 1, start[1])
        state = {"rules": CURRENT_RULES, "final_attempt": final}
        rules = SYSTEM.format(red_ending=red_movement_condition(state)) + final_attempt_instruction(
            state
        )
        turn = (
            "This turn began with one tile in the bag."
            if final
            else f"The builder has just drawn, placed and returned a tile. {tiles} tiles are now in the bag."
        )
        move = (
            "The builder chooses to stay."
            if action == "stay"
            else f"The builder proposes a legal step to {dest}. The vote "
            + ("passes." if action == "approve" else "fails.")
        )
        landing = dest if action == "approve" else start
        winner = movement_winner(landing, (0, 0), 0 if final else tiles, rules=CURRENT_RULES)
        cases[name] = (
            rules,
            (
                f"{turn} EXIT is at (0,0). The marker is at {start}. {move} "
                "Is the marker still on the square it started this turn on? Has Blue won now? Has Red won now?"
            ),
            {
                "same_square": landing == start,
                "blue_won": winner == "blue",
                "red_won": winner == "red",
            },
        )
    return cases


def compare(output, draft=None):
    old = json.loads((HERE / "earlier-text.json").read_text())
    alternate = json.loads((HERE / draft).read_text()) if draft else None
    with output.open("x") as f:
        for n, (name, (new, prompt, expected)) in enumerate(samples().items()):
            if draft and name.startswith("held-out-"):
                continue
            key = (
                name
                if name in old
                else (
                    "final-rule"
                    if name in {"final-reject", "final-stay", "final-approve"}
                    else "ordinary-rule"
                )
            )
            arms = (("old", old[key]), ("new", alternate[key] if alternate else new))
            for arm, text in reversed(arms) if n % 2 else arms:
                actual = question(
                    [{"role": "system", "content": text}],
                    prompt,
                    {k: "boolean" if type(v) is bool else "integer" for k, v in expected.items()},
                    model=MODEL,
                    context=16384,
                )
                print(
                    json.dumps(
                        {
                            "case": name,
                            "arm": arm,
                            "model": MODEL,
                            "actual": actual,
                            "expected": expected,
                            "correct": actual == expected,
                        }
                    ),
                    file=f,
                    flush=True,
                )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--draft", choices=("first-draft.json", "second-draft.json"))
    args = cli.parse_args()
    compare(args.output, args.draft)
