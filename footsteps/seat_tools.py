"""Read-only queries against a single pending seat view."""

from .board import distance, frontier, moves, neighbors, optimistic_length, rotate
from .game import CURRENT_RULES, LEGACY_RULES, movement_winner, moves_after_settlement
from .solo import sealed


def tile(face):
    return [
        face,
        *(
            "".join(d for bit, d in enumerate("NESW") if mask & (1 << bit)) or "-"
            for mask in (face & 15, face >> 4)
        ),
    ]


def public_board_tiles(board):
    rows = []
    for (x, y), face in board:
        _, entrances, exits = tile(face)
        rows.append({"x": x, "y": y, "oriented_face": face, "entrances": entrances, "exits": exits})
    return rows


def rotations_of(face):
    return {
        "tile": face,
        "rows_quarter_turns_entrances_exits": [
            [turns, *tile(rotate(face, turns))[1:]] for turns in range(4)
        ],
    }


def spec_for(stage, *, rotation_lookup=False):
    if rotation_lookup and stage == "place":
        name = "inspect_rotations"
        desc = "Read all four clockwise orientations of one tile in your own hand. Use its literal face number. Each row gives quarter turns, entrance sides and exit sides."
        fields = {"tile": {"type": "integer"}}
    elif stage == "place":
        name = "preview_placement"
        desc = "Check a literal legal hand face, clockwise rotation and square. Returns possible marker steps after this placement, whether it seals the marker, and any held placement that blocks its last open side."
        fields = {k: {"type": "integer"} for k in ("tile", "rotation", "x", "y")}
    elif stage in ("propose", "move_vote"):
        name = "compare_landings"
        desc = "Show the winner if a landing ends play. For continuing landings, check routes and any blocking tile you could play as next builder."
        fields = {}
    elif stage in ("nominate", "eliminate_vote"):
        name = "check_builder_turns"
        desc = "Check one seat's completed builds, proposed steps and actual marker motion in the public referee history. Supply their numeric seat ID."
        fields = {"builder": {"type": "integer"}}
    else:
        return None
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": desc,
            "parameters": {
                "type": "object",
                "properties": fields,
                "required": list(fields),
                "additionalProperties": False,
            },
        },
    }


def query(snapshot, name, arguments):
    state = snapshot["state"]
    spec = spec_for(state["stage"], rotation_lookup=name == "inspect_rotations")
    if spec is None or name != spec["function"]["name"] or not isinstance(arguments, dict):
        raise ValueError("unknown tool at this stage")
    expected = spec["function"]["parameters"]["properties"]
    if arguments.keys() != expected.keys() or any(type(v) is not int for v in arguments.values()):
        raise ValueError("invalid tool arguments")
    if name == "inspect_rotations":
        face = arguments["tile"]
        if face not in state["hand"]:
            raise ValueError("choose a face in your own hand")
        return rotations_of(face)
    if name == "check_builder_turns":
        builder = arguments["builder"]
        if not 0 <= builder < state["player_count"]:
            raise ValueError("unknown builder seat")
        if "floor_turns" not in snapshot:
            raise ValueError("public floor history unavailable")
        rows = [row for row in snapshot["floor_turns"] if row["builder"] == builder]
        return {"builder": builder, "completed_floor_turns": len(rows), "latest_four": rows[-4:]}
    board = {tuple(p): face for p, face in state["board"]}
    marker, goal = tuple(state["marker"]), tuple(state["goal"])
    if name == "preview_placement":
        opts = snapshot["choices"]
        at = (arguments["x"], arguments["y"])
        face, rotation = arguments["tile"], arguments["rotation"]
        if (
            face not in opts["tile"]
            or rotation not in opts["rotation"]
            or at not in map(tuple, opts["at"])
        ):
            raise ValueError("placement is outside your legal menu")
        block = blocking_tile(board, marker, goal, state["hand"])
        board[at] = rotate(face, rotation)
        return {
            "oriented_face": board[at],
            "own_hand_immediate_block_on_original_floor": block,
            "destinations": moves(board, marker),
            "marker_permanently_sealed": sealed(board, marker, goal),
        }
    options = snapshot["choices"]["to"] if state["stage"] == "propose" else [None, state["pending"]]
    remaining = moves_after_settlement(state)
    horizon = min(16, remaining)
    alive = state.get("alive")
    next_builder = alive[(alive.index(state["actor"]) + 1) % len(alive)] if alive else None
    landings = []
    for dest in options:
        pos = marker if dest is None else tuple(dest)
        winner = movement_winner(pos, goal, remaining, rules=state.get("rules", LEGACY_RULES))
        row = {
            "to": dest,
            "distance": distance(pos, goal),
            "at_exit": pos == goal,
            "winner": winner,
        }
        landings.append(row)
        if winner:
            continue
        row["permanently_sealed"] = sealed(board, pos, goal)
        row["optimistic_steps"] = optimistic_length(board, pos, goal, horizon)
        if next_builder is not None and state.get("rules") == CURRENT_RULES and remaining == 1:
            row["final_proposer_if_all_survive"] = next_builder
        elif next_builder is not None:
            row["next_builder_if_all_survive"] = next_builder
            if next_builder == snapshot["seat"]:
                row["own_hand_immediate_block"] = blocking_tile(board, pos, goal, state["hand"])
    report = {"moves_after_this": remaining, "landings": landings}
    if any(row["winner"] is None for row in landings):
        report["search_horizon"] = horizon
        report["assumption"] = (
            "Assume future tiles connect in every direction. Null optimistic_steps means "
            "no route within the search horizon."
        )
    return report


def blocking_tile(board, pos, goal, hand):
    """Witness for blocking every immediate exit with one held tile at the next build."""
    if moves(board, pos):
        return None
    openings = [
        p for d, p in enumerate(neighbors(pos)) if board[pos] & (16 << d) and p not in board
    ]
    if len(openings) != 1 or openings[0] not in frontier(board, goal):
        return None
    at = openings[0]
    for tile in hand:
        for rotation in range(4):
            if not moves({**board, at: rotate(tile, rotation)}, pos):
                return {"tile": tile, "rotation": rotation, "at": at}
    return None
