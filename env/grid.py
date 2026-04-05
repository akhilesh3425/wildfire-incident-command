# env/grid.py
import numpy as np
from typing import List, Tuple

GRID_SIZE = 20

# Division zones: each is a (row_start, row_end, col_start, col_end)
DIVISION_ZONES = {
    "A": (0, 10, 0, 10),
    "B": (0, 10, 10, 20),
    "C": (10, 20, 0, 10),
    "D": (10, 20, 10, 20),
}

# Cell states
CLEAR     = 0
BURNING   = 1
BURNT     = 2
FIREBREAK = 3


class Grid:
    def __init__(self):
        self.cells = np.zeros((GRID_SIZE, GRID_SIZE), dtype=int)

    def reset(self):
        self.cells = np.zeros((GRID_SIZE, GRID_SIZE), dtype=int)

    def set_cell(self, row: int, col: int, state: int):
        self.cells[row][col] = state

    def get_cell(self, row: int, col: int) -> int:
        return self.cells[row][col]

    def get_division_cells(self, division_id: str) -> List[Tuple[int, int]]:
        r0, r1, c0, c1 = DIVISION_ZONES[division_id]
        return [(r, c) for r in range(r0, r1) for c in range(c0, c1)]

    def get_burning_cells(self) -> List[Tuple[int, int]]:
        positions = np.argwhere(self.cells == BURNING)
        return [tuple(p) for p in positions]

    def get_zone_for_cell(self, row: int, col: int) -> str:
        for zone_id, (r0, r1, c0, c1) in DIVISION_ZONES.items():
            if r0 <= row < r1 and c0 <= col < c1:
                return zone_id
        return "unknown"

    def to_list(self):
        return self.cells.tolist()