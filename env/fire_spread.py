# env/fire_spread.py
import random
from typing import Tuple
from env.grid import Grid, BURNING, BURNT, CLEAR, FIREBREAK, GRID_SIZE

WIND_OFFSETS = {
    "N": (-1, 0),
    "S": (1,  0),
    "E": (0,  1),
    "W": (0, -1),
}

BASE_SPREAD_PROB = 0.3


def spread_fire(grid: Grid, wind_direction: str, wind_speed: float):
    """
    Spread fire to neighboring cells based on wind direction and speed.
    Wind direction is where wind blows TOWARD (fire spreads that way more).
    """
    burning_cells = grid.get_burning_cells()
    new_burning = []

    wind_dr, wind_dc = WIND_OFFSETS.get(wind_direction, (0, 0))

    for (row, col) in burning_cells:
        # Mark current burning cell as burnt after spreading
        neighbors = _get_neighbors(row, col)
        for (nr, nc) in neighbors:
            if grid.get_cell(nr, nc) == CLEAR:
                prob = BASE_SPREAD_PROB
                # Boost probability if neighbor is in wind direction
                dr = nr - row
                dc = nc - col
                if dr == wind_dr and dc == wind_dc:
                    prob += wind_speed * 0.5
                if random.random() < prob:
                    new_burning.append((nr, nc))

        # Burn out current cell
        grid.set_cell(row, col, BURNT)

    for (r, c) in new_burning:
        if grid.get_cell(r, c) == CLEAR:
            grid.set_cell(r, c, BURNING)


def _get_neighbors(row: int, col: int):
    neighbors = []
    for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
        nr, nc = row + dr, col + dc
        if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
            neighbors.append((nr, nc))
    return neighbors