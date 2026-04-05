# env/wildfire_env.py
import random
from typing import List, Tuple, Dict, Any
from env.grid import Grid, BURNING, BURNT, CLEAR, FIREBREAK, DIVISION_ZONES
from env.fire_spread import spread_fire
from env.ics_hierarchy import build_ics, DivisionSupervisor
from env.models import (
    Observation, Action, ActionType, Reward,
    Zone, Crew, WindVector, Asset
)

DIV_INDEX = {0: "A", 1: "B", 2: "C", 3: "D"}
DIV_CENTERS = {
    "A": [(4, 4),  (4, 6)],
    "B": [(4, 14), (4, 16)],
    "C": [(14, 4), (14, 6)],
    "D": [(14, 14),(14, 16)],
}


class WildfireEnv:
    def __init__(self, task_config: dict):
        self.task_config = task_config
        self.grid = Grid()
        self.supervisors: List[DivisionSupervisor] = []
        self.wind_direction = "E"
        self.wind_speed = 0.3
        self.assets: List[Asset] = []
        self.timestep = 0
        self.max_steps = task_config.get("max_steps", 30)
        self._prev_containment = 0.0

    # ------------------------------------------------------------------
    def reset(self) -> Observation:
        self.grid.reset()
        self.timestep = 0
        self._prev_containment = 0.0

        # Wind
        wind_cfg = self.task_config.get("wind", {})
        direction = wind_cfg.get("direction", None)
        self.wind_direction = direction if direction is not None else random.choice(["N", "S", "E", "W"])
        speed_range = wind_cfg.get("speed_range", [0.3, 0.3])
        self.wind_speed = random.uniform(*speed_range)

        # Initial fire
        for (r, c) in self.task_config.get("initial_fire", []):
            self.grid.set_cell(r, c, BURNING)

        # Assets
        self.assets = [
            Asset(**a) for a in self.task_config.get("assets", [])
        ]

        # ICS structure
        self.supervisors = build_ics(DIV_CENTERS)

        return self._make_observation()

    # ------------------------------------------------------------------
    def step(self, action: Action) -> Tuple[Observation, Reward, bool, dict]:
        self.timestep += 1
        prev_burning = set(self.grid.get_burning_cells())

        # Apply action
        div_label = DIV_INDEX[action.division_id]
        supervisor = self._get_supervisor(div_label)
        crew = supervisor.get_crew(action.crew_id)
        r, c = action.target_cell

        efficiency_triggered = False
        idle_triggered = False

        if action.action_type == ActionType.SUPPRESS:
            if self.grid.get_cell(r, c) == BURNING:
                self.grid.set_cell(r, c, BURNT)
                efficiency_triggered = True
            crew.status = "suppressing"
            crew.position = (r, c)

        elif action.action_type == ActionType.FIREBREAK:
            if self.grid.get_cell(r, c) == CLEAR:
                self.grid.set_cell(r, c, FIREBREAK)
            crew.status = "building_firebreak"
            crew.position = (r, c)

        elif action.action_type == ActionType.MOVE:
            crew.position = (r, c)
            crew.status = "active"

        elif action.action_type == ActionType.HOLD:
            crew.status = "active"
            # Penalise if fire is adjacent
            if self._fire_nearby(crew.position):
                idle_triggered = True

        # Spread fire
        spread_fire(self.grid, self.wind_direction, self.wind_speed)

        # Update assets
        asset_destroyed_count = 0
        for asset in self.assets:
            if asset.status == "safe":
                ar, ac = asset.cell
                if self.grid.get_cell(ar, ac) in (BURNING, BURNT):
                    asset.status = "burned"
                    asset_destroyed_count += 1

        # Containment
        containment = self._calc_containment()
        delta = containment - self._prev_containment
        self._prev_containment = containment

        # Reward
        asset_safety_ratio = sum(1 for a in self.assets if a.status == "safe") / max(len(self.assets), 1)
        reward_value = (
            0.4 * delta
            + 0.3 * asset_safety_ratio
            + (0.2 if efficiency_triggered else 0)
            - (0.1 if idle_triggered else 0)
            - (0.5 * asset_destroyed_count)
        )
        reward = Reward(
            value=reward_value,
            containment_delta=delta,
            asset_penalty=-0.5 * asset_destroyed_count,
            efficiency_bonus=0.2 if efficiency_triggered else 0.0,
            idle_penalty=0.1 if idle_triggered else 0.0,
        )

        done = (self.timestep >= self.max_steps) or (len(self.grid.get_burning_cells()) == 0)
        info = {"containment_pct": containment, "assets_safe": asset_safety_ratio}

        return self._make_observation(), reward, done, info

    # ------------------------------------------------------------------
    def state(self) -> dict:
        return {
            "grid": self.grid.to_list(),
            "timestep": self.timestep,
            "wind": {"direction": self.wind_direction, "speed": self.wind_speed},
            "containment_pct": self._calc_containment(),
            "assets": [a.model_dump() for a in self.assets],
            "crews": [
                {"crew_id": c.crew_id, "division": c.division,
                 "position": c.position, "status": c.status}
                for sup in self.supervisors for c in sup.crew_bosses
            ],
        }

    # ------------------------------------------------------------------  helpers
    def _make_observation(self) -> Observation:
        zones = [
            Zone(zone_id=z, row_start=v[0], row_end=v[1], col_start=v[2], col_end=v[3])
            for z, v in DIVISION_ZONES.items()
        ]
        crews = [
            Crew(crew_id=c.crew_id, division=c.division,
                 position=c.position, status=c.status)
            for sup in self.supervisors for c in sup.crew_bosses
        ]
        return Observation(
            grid=self.grid.to_list(),
            division_zones=zones,
            crew_positions=crews,
            wind=WindVector(direction=self.wind_direction, speed=self.wind_speed),
            assets_at_risk=self.assets,
            timestep=self.timestep,
            containment_pct=self._calc_containment(),
        )

    def _calc_containment(self) -> float:
        burning = len(self.grid.get_burning_cells())
        if burning == 0:
            return 1.0
        total = burning + sum(1 for r in range(20) for c in range(20)
                               if self.grid.get_cell(r, c) == BURNT)
        return round(1.0 - burning / max(total, 1), 4)

    def _get_supervisor(self, div_label: str) -> DivisionSupervisor:
        for sup in self.supervisors:
            if sup.division_id == div_label:
                return sup
        raise ValueError(f"Division {div_label} not found")

    def _fire_nearby(self, position: Tuple[int, int]) -> bool:
        r, c = position
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < 20 and 0 <= nc < 20:
                if self.grid.get_cell(nr, nc) == BURNING:
                    return True
        return False