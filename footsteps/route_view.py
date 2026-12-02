"""Public floor facts for a private comparison of two movement outcomes."""

from .board import moves, neighbors, optimistic_length
from .game import moves_after_settlement
from .seat_tools import tile

OPTIMISTIC_ASSUMPTION = (
    "All empty squares are treated as traversable in every direction. "
    "A route under that assumption may still require unavailable tiles or player cooperation."
)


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
