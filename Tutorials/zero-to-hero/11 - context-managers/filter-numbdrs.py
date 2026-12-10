# l. Create a class that takes a list Of numbers (ints or floats) as an argument.
# 2. The class should implement three methods: mean, min, max
# 3. When we use this class ina With statement, then it should filter out any non-numbers in the input list.
# 4. When we exit from this class from a With block, then all three Of these methods should be invoked, and their Output should be printed on the screen.
from statistics import mean
from types import TracebackType
from typing import Self


class FilterNumbers:
    def __init__(self, numbers: list[object]) -> None:
        self.numbers: list[object] = numbers
        self.filtered: list[int | float] = []

    def __enter__(self) -> Self:
        self.filtered = [
            value
            for value in self.numbers
            if isinstance(value, int | float) and not isinstance(value, bool)]

        return self

    def __exit__(self, exc_type: type[BaseException] | None,
                 exc_val: BaseException | None,
                 exc_tb: TracebackType | None) -> None:
        print("min:", self.min())
        print("mean:", self.mean())
        print("max:", self.max())

    def min(self) -> int | float:
        return min(self.filtered)

    def mean(self) -> float:
        return mean(self.filtered)

    def max(self) -> int | float:
        return max(self.filtered)


numbers: list[int] = [1, 2, 3, 4, 5, 6, 7, 8, 9]
values: list[object] = [1, "2", 3, "4", 5, "6", 7, "8", 9]

with FilterNumbers(numbers) as stats_numbers:
    print("Inside block (numbers):", stats_numbers.filtered)

print("---")

with FilterNumbers(values) as stats_values:
    print("Inside block (values):", stats_values.filtered)
