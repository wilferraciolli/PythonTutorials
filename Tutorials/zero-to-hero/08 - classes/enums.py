from enum import Enum

# index type enum
class DayOfWeek(Enum):
    SUNDAY=0
    MONDAY=1
    TUESDAY=2
    WEDNESDAY=3
    THURSDAY=4
    FRIDAY=5
    SATURDAY=6

# key value
class DayOfWeekType(Enum):
    SUNDAY='Sunday'
    MONDAY='Monday'
    TUESDAY='Tuesday'
    WEDNESDAY='Wednesday'
    THURSDAY='Thursday'
    FRIDAY='Friday'
    SATURDAY='Saturday'

# tuple type enum
class DayOfWeekTuple(Enum):
    SUNDAY=(0, 'Sun', True)
    MONDAY=(1, 'Monday', False)
    TUESDAY=(2, 'Tuesday', False)
    WEDNESDAY=(3, 'Wednesday', False)
    THURSDAY=(4, 'Thursday', False)
    FRIDAY=(5, 'Friday', False)
    SATURDAY=(6, 'Saturday', True)

    # to make properties on the enum, we need to define a constructor and assign each value
    def __new__(cls, down_index, abbreviation, is_weekend):
        obj = object.__new__(cls)
        obj._value_ = down_index
        obj.down_index = down_index
        obj.abbreviation = abbreviation
        obj.is_weekend = is_weekend

        return obj

    # define a method to make Monday the zdro index
    @property
    def monday_first_down_index(self):
        return (self.down_index - 1) %7

for day in DayOfWeek:
    print(day)

for day in DayOfWeekType:
    print(f'Name: {day.name}, value: {day.value}')


my_day: DayOfWeekTuple = DayOfWeekTuple.SUNDAY
print(my_day.name)
print(my_day.value)
print(my_day.down_index)
print(my_day.abbreviation)
print(my_day.is_weekend)
print(my_day.monday_first_down_index)