from redis.exceptions import ConnectionError as RedisConnectionError
from redis.exceptions import TimeoutError as RedisTimeoutError
import time

from redis.exceptions import ConnectionError as RedisConnectionError
from redis.exceptions import TimeoutError as RedisTimeoutError


def run_with_redis_retry(
    func, *args, max_attempts=3, delay=0.5, **kwargs
    ):
    for attempt in range(max_attempts):
        try:
            return func(*args, **kwargs)

        except (RedisConnectionError, RedisTimeoutError):
            if attempt == max_attempts - 1:
                raise

            time.sleep(delay)