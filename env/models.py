# env/models.py
from pydantic import BaseModel
from typing import List, Tuple
from enum import Enum


class Zone(BaseModel):
    zone_id: str
    row_start: int
    row_end: int
    col_start: int
    col_end: int


class Crew(BaseModel):
    crew_id: int
    division: str
    position: Tuple[int, int]
    status: str


class WindVector(BaseModel):
    direction: str   # N / S / E / W
    speed: float     # 0.0 – 1.0


class Asset(BaseModel):
    asset_id: str
    name: str
    cell: Tuple[int, int]
    status: str      # safe / burned


class Observation(BaseModel):
    grid: List[List[int]]
    division_zones: List[Zone]
    crew_positions: List[Crew]
    wind: WindVector
    assets_at_risk: List[Asset]
    timestep: int
    containment_pct: float


class ActionType(str, Enum):
    SUPPRESS   = "SUPPRESS"
    FIREBREAK  = "FIREBREAK"
    MOVE       = "MOVE"
    HOLD       = "HOLD"


class Action(BaseModel):
    division_id: int          # 0=A, 1=B, 2=C, 3=D
    crew_id: int
    action_type: ActionType
    target_cell: Tuple[int, int]


class Reward(BaseModel):
    value: float
    containment_delta: float
    asset_penalty: float
    efficiency_bonus: float
    idle_penalty: float