TASK_2_CONFIG = {
    "max_steps": 50,
    "wind": {"direction": "S", "speed_range": [0.5, 0.5]},
    "initial_fire": [(0, c) for c in range(5, 15)],   # 10 cells on north edge
    "assets": [
        {"asset_id": "town",  "name": "Town",         "cell": [15, 10], "status": "safe"},
        {"asset_id": "tower", "name": "Water Tower",  "cell": [12,  5], "status": "safe"},
        {"asset_id": "road",  "name": "Road Junction","cell": [14, 15], "status": "safe"},
    ],
}