# visions/dataclasses/summary.py

from dataclasses import dataclass
from typing import Optional


@dataclass
class TroopStats:
    troop_type: str
    total: int
    losses: int
    gravely_wounded: int
    lightly_wounded: int
    remaining: int
    casualty: int


@dataclass
class SummaryResult:
    attacker: TroopStats
    defender: TroopStats
    casualty_ratio: str
