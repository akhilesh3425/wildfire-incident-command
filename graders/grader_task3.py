from env.grid import BURNING, DIVISION_ZONES

def grade_task3(env_state: dict) -> float:
    grid = env_state["grid"]
    assets = env_state["assets"]
    timestep = env_state["timestep"]

    div_scores = []
    for div_id, (r0, r1, c0, c1) in DIVISION_ZONES.items():
        if div_id == "D":
            continue   # Task 3 uses A, B, C only
        total = (r1-r0) * (c1-c0)
        burning = sum(grid[r][c] == BURNING for r in range(r0,r1) for c in range(c0,c1))
        div_scores.append(1.0 - burning / total)

    containment_avg = sum(div_scores) / len(div_scores)
    assets_saved = sum(1 for a in assets if a["status"] == "safe")
    asset_factor = assets_saved / max(len(assets), 1)
    speed_factor = max(0.0, (75 - timestep) / 75)

    return round(containment_avg * speed_factor * asset_factor, 4)