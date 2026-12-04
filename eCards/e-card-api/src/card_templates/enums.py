from enum import Enum


class Occasion(str, Enum):
    CHRISTMAS = "CHRISTMAS"
    NEW_YEAR = "NEW_YEAR"


class TemplateCategory(str, Enum):
    CLASSIC = "CLASSIC"
    FUN = "FUN"
    ELEGANT = "ELEGANT"
    KIDS = "KIDS"
    BANTER = "BANTER"  # cheeky, rude-but-loving


class FrontArt(str, Enum):
    """The animated artworks the UI can draw on a cover (see the UI's card-art.ts)."""
    TREE = "tree"
    SNOWMAN = "snowman"
    BAUBLE = "bauble"
    REINDEER = "reindeer"
    STAR = "star"
    WREATH = "wreath"
    GIFT = "gift"
    CABIN = "cabin"
    FIREWORKS = "fireworks"
    CHAMPAGNE = "champagne"
    CLOCK = "clock"
    BALLOONS = "balloons"
    GRUMPY_CLOUD = "grumpy_cloud"
    RACCOON = "raccoon"
    NAUGHTY_LIST = "naughty_list"
    SOCKS = "socks"
    RESOLUTIONS = "resolutions"
    SLEEPY_MOON = "sleepy_moon"
