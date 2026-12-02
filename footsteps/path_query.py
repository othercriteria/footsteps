"""A private geometry query on the seat's visible floor and one optional preview."""

from collections import deque

from .action_tools import function, xy
from .board import moves
from .game import require

FIND_PATH = function(
    "find_path",
    "Find a shortest path over connected floor tiles. With no arguments search from the marker to EXIT. "
    "Pass preview_id from preview_placement to search with that exact tile added. "
    "To change endpoints give both from_x and from_y, or both to_x and to_y. A path stops at EXIT.",
    {
        "preview_id": "string",
        "from_x": "integer",
        "from_y": "integer",
        "to_x": "integer",
        "to_y": "integer",
    },
)
FIND_PATH["function"]["parameters"]["required"] = []


def find_path(state, args, previews):
    board = {tuple(p): face for p, face in state["board"]}
    scope = {}
    if "preview_id" in args:
        key = args["preview_id"]
        require(
            key in previews, "Use a preview_id from a successful preview at the current revision."
        )
        at, oriented_face = previews[key]
        board[at] = oriented_face
        scope["preview_id"] = key

    def endpoint(prefix, default):
        x, y = prefix + "_x", prefix + "_y"
        require((x in args) == (y in args), f"Give both {x} and {y}.")
        point = (args[x], args[y]) if x in args else tuple(default)
        require(point in board, f"The {prefix} square {point} has no tile on this floor.")
        return point

    source = endpoint("from", state["marker"])
    goal = tuple(state["goal"])
    target = endpoint("to", goal)
    result = {"from": xy(source), "to": xy(target), **scope}
    queue = deque([source])
    parent = {source: None}
    while queue:
        point = queue.popleft()
        if point == target:
            path = []
            while point is not None:
                path.append(xy(point))
                point = parent[point]
            return {**result, "steps": len(path) - 1, "path": path[::-1]}
        if point != goal:
            for neighbor in moves(board, point):
                if neighbor not in parent:
                    parent[neighbor] = point
                    queue.append(neighbor)
    return {**result, "steps": None, "path": [], "result": "No path on this floor."}
