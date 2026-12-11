import time
import functools


# high ordered function to wrap another function
def timing_decorator(func):
    @functools.wraps(func) # this is needed to preserve the metadata of the inner fucntion
    def wrapper(*args, **kwargs):
        """The wrapper function that adds the timing logic."""
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()

        print(f"Function {func.__name__} took {end_time - start_time:.4f} seconds")
        return result
    return wrapper


# Function to be decorated and be passed in as a function to the high ordered function, which will wrap this function and execute it
@timing_decorator
def process_payment(amount, payment_method='credit'):
    """Process payment thought an external gateway"""
    time.sleep(0.2)
    return f'Processed {amount} via {payment_method}'


print(process_payment(100))
print(process_payment.__name__) # should print the inner function name and not the wrapper
print(process_payment.__doc__)
