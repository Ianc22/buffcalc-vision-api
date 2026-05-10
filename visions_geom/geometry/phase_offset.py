from dataclasses import dataclass


@dataclass
class Offset:
    left: int = 0
    top: int = 0
    right: int = 0
    bottom: int = 0