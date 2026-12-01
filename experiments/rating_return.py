"""Cross fast and native thinking at the actual pivotal 740105 return ballot."""

import argparse
import json
from pathlib import Path
from time import monotonic

from experiments.current_social import MODELS
from experiments.pivotal_ballot import digest, frozen_position, viewer, vote
from experiments.rating_rana import SEED
from footsteps.ollama import request
from footsteps.record import read


def run_ballot(s, label):
    start = monotonic()
    inputs = []
    calls = []

    def measured(port, path, body, timeout):
        inputs.append(digest(json.dumps([body["messages"], body["tools"]], sort_keys=True)))
        return request(port, path, body, timeout)

    while (left := 100 - (monotonic() - start)) > 0 and vote(s) is None:
        s.refresh()
        if s.snap["phase"] != "decision" or not s.snap["choices"]:
            break
        try:
            row = s.step(MODELS["base"], infer=measured, budget=left)
        except TimeoutError:
            break
        calls.append({"tool": row["tool"], "tokens": row["reply_tokens"]})
        s.seat.now = max(s.seat.now, s.seat.table.opens + monotonic() - start)
    return {
        "policy": label,
        "vote": vote(s),
        "seconds": round(monotonic() - start, 3),
        "first_prompt_and_tools_sha256": inputs[0],
        "calls": calls,
    }


def compare(root, record_path):
    root.mkdir(mode=0o700)
    record = read(record_path)
    assert record["events"][19] == {"kind": "move_vote", "votes": [False, True, False]}
    results = []
    for label, allowance in (("fast", 0), ("thinking", 1536)):
        owner = root / label
        owner.mkdir(mode=0o700)
        s, votes = frozen_position(record, 19, 0, SEED, "return", "recorded", allowance, owner, "")
        assert s.seat.table.game.pending == (-2, -1) and s.seat.table.game.marker == (-3, -1)
        results.append(run_ballot(s, label))
        viewer(owner / "game.html", s, votes)
    assert (
        results[0]["first_prompt_and_tools_sha256"] == results[1]["first_prompt_and_tools_sha256"]
    )
    (root / "receipts.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("owner", type=Path)
    cli.add_argument("archived_game", type=Path)
    args = cli.parse_args()
    compare(args.owner, args.archived_game)
