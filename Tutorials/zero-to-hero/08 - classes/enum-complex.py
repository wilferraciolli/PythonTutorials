from enum import Enum

from typing_extensions import Self


# Implement an enum for ColorTheme
# that has the values LIGHT, DARK, DRACULA, and HIGH_CONTRAST.
# Loop through the four values
# Then set a color_theme variable to DRACULA


class ColorTheme(Enum):
    LIGHT = ('Light', True)
    DARK = ('Dark', False)
    DRACULA = ('Dracula', False)
    HIGH_CONTRAST = ('High contrast', False)

    def __new__(cls, value: str, is_default: bool) -> Self:
        obj = object.__new__(cls)
        obj._value = value
        obj.is_default = is_default

        return obj

for color in ColorTheme:
    print(color)
    print(color.name)
    print(color.value)
    print(color.is_default)
    print('\n')

class ColorThemeSimplified(Enum):
    LIGHT = ('Light', True)
    DARK = ('Dark', False)
    DRACULA = ('Dracula', False)
    HIGH_CONTRAST = ('High contrast', False)

    @property
    def theme(self) -> str | bool:
        return self.value[0]

    @property
    def is_default(self) -> str | bool:
        return self.value[1]

for color in ColorThemeSimplified:
    print(color)
    print(color.name)
    print(color.value)
    print(color.theme)
    print(color.is_default)
    print('\n')
