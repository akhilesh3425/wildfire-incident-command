# env/ics_hierarchy.py
from dataclasses import dataclass, field
from typing import Tuple, List


@dataclass
class CrewBoss:
    crew_id: int
    division: str
    position: Tuple[int, int]
    status: str = "active"   # active | suppressing | building_firebreak


@dataclass
class DivisionSupervisor:
    division_id: str
    crew_bosses: List[CrewBoss] = field(default_factory=list)

    def get_crew(self, crew_id: int) -> CrewBoss:
        for crew in self.crew_bosses:
            if crew.crew_id == crew_id:
                return crew
        raise ValueError(f"Crew {crew_id} not found in division {self.division_id}")


def build_ics(division_default_positions: dict) -> List[DivisionSupervisor]:
    """
    Build a full ICS structure with 4 divisions, 2 crews each.
    division_default_positions: {"A": [(r1,c1),(r2,c2)], ...}
    """
    supervisors = []
    for div_id, positions in division_default_positions.items():
        crews = [
            CrewBoss(crew_id=i, division=div_id, position=positions[i])
            for i in range(len(positions))
        ]
        supervisors.append(DivisionSupervisor(division_id=div_id, crew_bosses=crews))
    return supervisors