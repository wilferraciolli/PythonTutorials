class Employee:
    def __init__(self, employee_id, name, salary):
        self.employee_id = employee_id
        self.name = name
        self.salary = salary

    # ToString method to represent this object as human readable
    def __str__(self) -> str:
        return f'Employee: {self.name} (Id: {self.employee_id})'

    # Representation method, this is what dictionaries developpers will use to print an object Eg debug
    def __repr__(self) -> str:
        return f'Employee: {self.name=} {self.employee_id=} {self.salary=})'

    # Equals method to be used to check for equality
    def __eq__(self, other) -> bool:
        return self.employee_id == other.employee_id

    # Less Than, used for sorting
    def __lt__(self, other) -> bool:
        return self.salary < other.salary


# Manager that is an Employee
class Manager(Employee):
    def __init__(self, employee_id, name, salary, team_size):
        super().__init__(employee_id, name, salary)
        self.team_size = team_size

    def __str__(self) -> str:
        base_str = super().__str__()
        return f'{base_str} Manager Team of {self.team_size}'


emp1 = Employee('id1', 'Wiliam', 90_000)
emp3 = Employee('id3', 'Athina', 60_000)
emp2 = Employee('id2', 'George', 70_000)
manager1 = Manager('id5', 'George', 50_000, 10)

staff = [emp1, emp3, emp2, manager1]
for person in staff:
    # print(person.__repr__())
    print(person)

print('\n Equality')
# Check equality
print(f'employee 1 is same as employee 2: {emp1 == emp2}')

print('\n Sorting by Salary low to high')
# sort by salary
for person in sorted(staff):
    print(person)
