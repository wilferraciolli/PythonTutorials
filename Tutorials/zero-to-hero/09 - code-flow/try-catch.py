def get_positive_integer() -> int:
    while True:
        try:
            user_input = int(input('Enter a number: '))
            if user_input <= 0:
                raise ValueError('Input must be a positive integer')
            return user_input
        except ValueError as e:
            print(f'Invalid input {e} try again')
        except Exception as e:
            print(f'Unexpected exception {e} try again')
            raise
        finally:
            # finally always run, either exception or not, it will always run
            print('Moving one')

# Get positive Integer
number: int = get_positive_integer()
print(number)


# Get decimals between 0 and 1
def get_number_between_zero_and_one() -> float:
    while True:
        try:
            user_input = float(input('Enter a number between zero and one: '))
            if not (0 <= user_input <= 1):
                raise ValueError('The number is not within 0.0 and 1.0')
            return user_input
        except ValueError as e:
            print(f'Invalid input {e} try again')
        except Exception as e:
            print(f'Unexpected exception {e} try again')
            raise
        finally:
            # finally always run, either exception or not, it will always run
            print('Moving one')


float: float = get_number_between_zero_and_one()
print(float)

