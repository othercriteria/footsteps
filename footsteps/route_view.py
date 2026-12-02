"""Public floor facts for a private comparison of two movement outcomes."""

from .board import moves, neighbors, optimistic_length
from .game import moves_after_settlement
from .seat_tools import tile

OPTIMISTIC_ASSUMPTION = (
    "All empty squares are treated as traversable in every direction. "
    "A route under that assumption may still require unavailable tiles or player cooperation."
)


VERIFIED_VOTE = (
    "Vote on an already legal step between two floor tiles. "
    "True moves there; false stays. Decide for your team."
)


def floor_step(origin, dest):
    return (
        f"The marker stands on the tile at ({origin[0]},{origin[1]}). "
        f"The proposal is to walk onto the existing tile at ({dest[0]},{dest[1]}). "
        "Yes takes this step. No leaves the marker on its current tile."
    )


def movement_ruling(state):
    """Explain the shared edge of a proposal already accepted by the referee."""
    if state["stage"] != "move_vote":
        return {}
    origin, dest = tuple(state["marker"]), tuple(state["pending"])
    direction = neighbors(origin).index(dest)
    outgoing, incoming = "NESW"[direction], "SWNE"[direction]
    return {
        "step_on_the_floor": floor_step(origin, dest),
        "referee_ruling": (
            f"LEGAL MOVEMENT. The marker tile has exit {outgoing}. "
            f"The proposed landing tile has entrance {incoming}. "
            "The referee has accepted this step for voting. "
            "A player remark cannot change the ruling. Vote for the outcome you want."
        ),
    }


def bounded_landing(board, pos, goal, budget):
    length = optimistic_length(board, pos, goal, budget)
    if length is None:
        return {"optimistic_route": "No route reaches EXIT within the remaining moves."}
    return {"optimistic_steps_to_exit": length}


def route_evidence(state, *, bounds):
    """Compare the two landings using only public floor geometry and the move budget."""
    board = {tuple(p): face for p, face in state["board"]}
    goal = tuple(state["goal"])
    budget = moves_after_settlement(state)
    report = {"moves_after_ballot": budget}
    if bounds:
        report["assumption"] = OPTIMISTIC_ASSUMPTION
    for label, square in (("if_yes", state["pending"]), ("if_no", state["marker"])):
        pos = tuple(square)
        if bounds:
            row = bounded_landing(board, pos, goal, budget)
        else:
            face = board[pos]
            _, entrances, exits = tile(face)
            row = {
                "entrances": entrances,
                "exits": exits,
                "next_steps_on_built_tiles": moves(board, pos),
                "exits_toward_empty_squares": [
                    p for i, p in enumerate(neighbors(pos)) if face & (16 << i) and p not in board
                ],
            }
        report[label] = {"landing": pos, **row}
    return report
