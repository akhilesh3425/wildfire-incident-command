from env.grid import BURNING, DIVISION_ZONES

def grade_task1(env_state: dict) -> float:
    grid = env_state["grid"]
    timestep = env_state["timestep"]

    r0, r1, c0, c1 = DIVISION_ZONES["A"]
    total_burning = sum(grid[r][c] == BURNING for r in range(20) for c in range(20))
    burning_in_a  = sum(grid[r][c] == BURNING for r in range(r0, r1) for c in range(c0, c1))

    if total_burning == 0:
        containment_ratio = 1.0
    else:
        containment_ratio = burning_in_a / total_burning

    speed_bonus = max(0.0, (30 - timestep) / 30) * 0.2
    return round(min(containment_ratio + speed_bonus, 1.0), 4)