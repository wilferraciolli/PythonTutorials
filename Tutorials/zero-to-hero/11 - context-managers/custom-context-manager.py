"""
Key Topics:
- Context Manager Protocol: The and exit _ methods. enter
- Resource Management Pattern: Guarantees cleanup, even with exceptions.
- RAII Principle: Resource Acquisition Is Initialization .
- Versatility: Useful for databases, locks, temporary state, and more .

Key Terms:
- Context Manager Protocol
- Resource acquisition and cleanup
- Exception propagation in exit
- Context expression vs. context variable
"""

import time
from datetime import datetime, timedelta
from types import TracebackType


# Simulate an API that has rate limits
class MockAPI:
    calls_made = []

    @classmethod
    def make_request(cls, endpoint):
        """Simulate API call that may fail due to rate limits"""
        cls.calls_made.append(datetime.now())

        # Check if we 've made more than 4 calls in the last 10 seconds
        recent_calls = [t for t in cls.calls_made
                        if t > datetime.now() - timedelta(seconds=10)]

        if len(recent_calls) > 4:
            raise Exception("429: Rate limit, exceeded")

        return {"status": "success", "data": f"Response from {endpoint} "}


class RateLimitHandler:
    """Context manager that handles rate limit delays. it does not process rety logic, just handling errors """

    def __init__(self, max_retries=3, initial_delay=0.5):
        self.max_retries = max_retries
        self.initial_delay = initial_delay
        self.attempt = 0

    def __enter__(self):
        return self

    def __exit__(self,
                 exc_type: type[BaseException] | None,
                 exc_val: BaseException | None,
                 exc_tb: TracebackType | None
                 ) -> bool:
        if exc_type is None:
            return False  # Normal exit; nothing to suppress

        #  check whether we have got a 429, and that we are within the max retry limit
        if exc_val is not None and '429' in str(exc_val) and self.attempt < self.max_retries:
            # bump up delay exponentialy based on the attempt count
            delay = self.initial_delay * (2 ** self.attempt)
            print(f"Rate limit exceeded **** retrying in {delay:.1f} seconds... "
                  f'(attempt {self.attempt + 1}/{self.max_retries})")')

            # force pause to try and avoid rate limit
            time.sleep(delay)

            return True  # Returning true to tell the caller that we handled it

        return False  # Do not suppress any other exception


print("Testing rate limiter with bulk API calls:")
print()

MockAPI.calls_made = []  # Reset API state
successful_calls = 0
endpoints = [f'/users/{i}' for i in range(8)]

# TODO implement retry loop using your rate limit handler to call the api for all 8 endpoints
for endpoint in endpoints:
    for attempt in range(4):  # initial call + 3 retries
        try:
            with RateLimitHandler(max_retries=3, initial_delay=0.5) as handler:
                handler.attempt = attempt
                response = MockAPI.make_request(endpoint)
                print(f'Success = {endpoint}: {response['status']}')
                successful_calls += 1
                break
        except Exception as e:
            if '429' not in str(e) or attempt == 3:
                print(f'Failed = {endpoint}: {str(e)}')
                break

print()
print(f'Results : {successful_calls}/{len(endpoints)} successful')
