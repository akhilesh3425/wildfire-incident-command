def grade_task2(env_state: dict) -> float:
    grid = env_state["grid"]
    assets = env_state["assets"]
    from env.grid import BURNING, BURNT

    total_cells = 20 * 20
    burnt = sum(grid[r][c] in (BURNING, BURNT) for r in range(20) for c in range(20))
    containment_ratio = 1.0 - burnt / total_cells

    assets_saved = sum(1 for a in assets if a["status"] == "safe")
    asset_ratio = assets_saved / 3

    return round(containment_ratio * asset_ratio, 4)