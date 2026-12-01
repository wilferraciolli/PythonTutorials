def calculate_average(numbers) -> float:
    total = 0
    for num in numbers:
        total += num

    average = total / (len(numbers) + 1)

    return average


print(calculate_average([10, 20, 30]))
