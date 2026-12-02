"""One private persistent seat predicts the other players' sealed movement ballots."""

import argparse
from pathlib import Path
from random import Random

from experiments.current_social import MODELS, make_deal
from experiments.persistent_table import play
from footsteps.decision_notes import open_private, write_private_row
from footsteps.session import Session
from footsteps.table import Table

CHOICES = ("yes", "no", "timeout")


class ForecastSeat(Session):
    def __init__(self, *args, focal, output, **kwargs):
        self.focal = focal
        self.output = output
        self.pending = None
        self.last_comparison = None
        super().__init__(*args, **kwargs)

    def tools(self):
        tools = super().tools()
        if self.snap["seat"] != self.focal:
            return tools
        for tool in tools:
            fn = tool["function"]
            if fn["name"] == "vote_move":
                fn["description"] += (
                    " Privately predict each other living seat's ballot before reveal. "
                    "Your prediction is separate from your own vote."
                )
                for seat in self.snap["state"]["alive"]:
                    if seat != self.focal:
                        fn["parameters"]["properties"][f"predict_P{seat}"] = {
                            "type": "string",
                            "enum": list(CHOICES),
                        }
        return tools

    def execute(self, name, args, offered, revision):
        if name != "vote_move" or self.snap["seat"] != self.focal or not isinstance(args, dict):
            return super().execute(name, args, offered, revision)
        peers = [i for i in self.snap["state"]["alive"] if i != self.focal]
        keys = {f"predict_P{i}" for i in peers}
        vote = {k: v for k, v in args.items() if k not in keys}
        # A missing or unscorable forecast never invalidates an otherwise legal vote.
        prediction = {}
        for i in peers:
            answer = args.get(f"predict_P{i}")
            prediction[str(i)] = answer if answer in CHOICES else None
        turn = self.snap["state"]["turn"]
        result = super().execute(name, vote, offered, revision)
        if result.get("accepted"):
            self.pending = {
                "revision": revision,
                "turn": turn,
                "seat": self.focal,
                "predicted_peer_votes": prediction,
            }
            self.resolve()
        return result

    def refresh(self):
        super().refresh()
        self.resolve()

    def resolve(self):
        if self.pending is None:
            return
        for entry in reversed(self.snap["history"]):
            if entry["event"] < self.pending["revision"] + 1:
                break
            if entry["event"] == self.pending["revision"] + 1 and entry["kind"] == "move_vote":
                ballots = {
                    str(k): {True: "yes", False: "no", None: "timeout"}[v]
                    for k, v in entry["ballots"].items()
                }
                self.last_comparison = self.pending | {
                    "revealed_ballots": ballots,
                    "public_result": entry["text"],
                }
                self.pending = None
                row = dict(self.last_comparison)
                if "table_id" in self.snap:
                    row["table_id"] = self.snap["table_id"]
                write_private_row(self.output, row)
                break

    def opportunity(self):
        notice = super().opportunity()
        if self.last_comparison is not None:
            notice["your_latest_private_forecast_and_result"] = self.last_comparison
        return notice


def game(root, private, forecast_file, model, seed=740206, focal=2):
    table = Table(make_deal(seed, 3, 1, 6), Random(f"draw/{seed}"), 100, 35, early_ballot=True)
    with open_private(forecast_file) as output:

        def join(peer, **kwargs):
            if peer.call("/session")["seat"] != focal:
                return Session(peer, **kwargs)
            peer.call("/ready", {"request_note_id": True})
            return ForecastSeat(peer, focal=focal, output=output, **kwargs)

        play(root, private, model, 16384, 100, 35, table=table, session_class=join)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("private", type=Path)
    cli.add_argument("forecast_file", type=Path)
    cli.add_argument("--model", choices=MODELS, default="9b")
    cli.add_argument("--seed", type=int, default=740206)
    cli.add_argument(
        "--focal", type=int, choices=range(3), default=2, help="seat asked to forecast"
    )
    args = cli.parse_args()
    game(args.root, args.private, args.forecast_file, MODELS[args.model], args.seed, args.focal)
