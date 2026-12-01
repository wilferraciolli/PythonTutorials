def countdown( start):
    print(f'Starting countdown at {start}')
    while start > 0:
        yield start
        start -=1

    print('Finished')

print('Before assigning to a variable')
# assigning a function to a variable will not run the function
counter = countdown(3)
print('After assigning to a variable')

print(next(counter))
print('After calling next - 1')

print(next(counter))
print('After calling next - 2')

