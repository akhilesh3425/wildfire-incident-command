TASK_3_CONFIG = {
    "max_steps": 75,
    "wind": {"direction": None, "speed_range": [0.3, 0.7]},  # randomised in reset()
    "initial_fire": (
        [(4, 4), (4, 5), (5, 4), (5, 5), (6, 4)] +     # Div A
        [(4,14), (4,15), (5,14), (5,15), (6,14)] +      # Div B
        [(14, 4),(14, 5),(15, 4),(15, 5),(16, 4)]        # Div C
    ),
    "assets": [
        {"asset_id": "a1", "name": "Camp A1",    "cell": [2,  2], "status": "safe"},
        {"asset_id": "a2", "name": "Camp A2",    "cell": [8,  8], "status": "safe"},
        {"asset_id": "b1", "name": "Station B1", "cell": [2, 12], "status": "safe"},
        {"asset_id": "b2", "name": "Station B2", "cell": [8, 18], "status": "safe"},
        {"asset_id": "c1", "name": "Village C1", "cell": [12, 2], "status": "safe"},
        {"asset_id": "c2", "name": "Village C2", "cell": [18, 8], "status": "safe"},
    ],
}