from enum import Enum


class Meridiem(Enum):
    AM = "am"
    PM = "pm"

class PartyState(str, Enum):
    OPEN = "open"
    CLOSE = "close"
    DISBANDED = "disbanded"