# visions_geom\types\screen_type.py

from enum import Enum

class ScreenType(str, Enum):
    MAILBOX = "mailbox"
    COMPARISON = "comparison"
    BATTLE_RECORDS = "battle_records"
    UNKNOWN = "unknown"
