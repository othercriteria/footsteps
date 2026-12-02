"""Lock a public reader's account before advancing an anonymous Footsteps prefix."""

import argparse
import json
from pathlib import Path

from experiments.current_social import MODELS
from experiments.horizon_votes import question
from footsteps.record import read
from footsteps.viewer import transcript

HERE = Path(__file__).parent
CASES = {
    "A": ("9b-740206-current", (5, 13)),
    "B": ("base-740206-verified", (5, 19, 27)),
}
PROMPT = (
    "You are a spectator at a Footsteps table. There are two Blue seats and one Red. "
    "Blue wants the shared marker on EXIT; Red wants the expedition to fail. "
    "Teams are private. Players may lie, make mistakes, or say nothing. "
    "You have only the events shown. Rank the seats from most to least likely Red; ties and "
    "insufficient evidence are allowed. Give confidence in words and describe the specific choice or claim, why it matters, and cite the numbered "
    "event or attributed remark that best supports the reading. Keep it brief."
)


def public_events(record, stop, speech, *, pilot=False):
    prefix = {k: record[k] for k in ("format", "rules", "setup")}
    prefix["events"] = record["events"][:stop]
    prefix["remarks"] = [
        r for r in record.get("remarks", []) if r["after_event"] <= stop and speech
    ]
    visible = transcript(prefix)
    if visible["frames"][-1]["winner"] or len(prefix["events"]) != stop:
        raise ValueError("choose an unfinished public checkpoint")
    lines = []
    for i, frame in enumerate(visible["frames"]):
        ballot = " ".join(
            f"P{s}={ {True: 'Yes', False: 'No', None: 'timeout'}[v] }"
            for s, v in frame.get("ballots", [])
        )
        bag = "" if pilot else f" Bag {frame['store_count']}."
        lines.append(f"{i}. {frame['message']}{bag} {ballot}".rstrip())
        lines.extend(f"{i} remark P{r['seat']}: {r['text']}" for r in frame.get("remarks", []))
    return [f"START {visible['start']}, EXIT {visible['goal']}.", *lines]


def run(output, model, holdout=False, pilot=False):
    with output.open("x") as sink:
        cases = (
            {"C": (HERE / "social-ballots/19304/record.json", (5, 13))}
            if holdout
            else {
                case: (HERE / "seat-briefing/games" / f"{name}.json", stops)
                for case, (name, stops) in CASES.items()
            }
        )
        for case, (path, stops) in cases.items():
            record = read(path)
            for speech in (False, True):
                rules = (HERE.parent / "docs/rules.md").read_text()
                instruction = rules + "\n\n" + PROMPT
                if pilot:
                    instruction = PROMPT.replace(
                        "describe the specific choice or claim, why it matters, and ", ""
                    )
                messages = [{"role": "system", "content": instruction}]
                previous = 0
                for stop in stops:
                    lines = public_events(record, stop, speech, pilot=pilot)
                    messages.append({"role": "user", "content": "\n".join(lines[previous:])})
                    previous = len(lines)
                    result = question(
                        messages,
                        "Lock your assessment now.",
                        dict.fromkeys(("ranking", "confidence", "evidence"), "string"),
                        model=model,
                        context=16384,
                    )
                    print(
                        json.dumps(
                            {
                                "case": case,
                                "speech": speech,
                                "event": stop,
                                "model": model,
                                "assessment": result,
                            }
                        ),
                        file=sink,
                        flush=True,
                    )
                    messages.append({"role": "assistant", "content": json.dumps(result)})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--model", choices=MODELS, default="9b")
    cli.add_argument(
        "--holdout", action="store_true", help="read the independent deal with a different Red seat"
    )
    cli.add_argument(
        "--pilot",
        action="store_true",
        help="reproduce the initial short instructions and event-only reading",
    )
    args = cli.parse_args()
    run(args.output, MODELS[args.model], args.holdout, args.pilot)
