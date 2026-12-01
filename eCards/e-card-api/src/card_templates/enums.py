from enum import Enum


class Occasion(str, Enum):
    CHRISTMAS = "CHRISTMAS"


class TemplateCategory(str, Enum):
    CLASSIC = "CLASSIC"
    FUN = "FUN"
    ELEGANT = "ELEGANT"
    KIDS = "KIDS"
