from redis.exceptions import ConnectionError as RedisConnectionError
from redis.exceptions import TimeoutError as RedisTimeoutError
import time
import asyncio
import httpx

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

async def run_with_httpx_retry(
    func, *args, max_attempts=3, delay=0.5, **kwargs
    ):
    for attempt in range(max_attempts):
        try:
            # TODO 1：执行异步函数并返回结果
            return await func(*args, **kwargs)

        except httpx.TimeoutException:
            # TODO 2：如果已经是最后一次尝试，就抛出异常
            if attempt == max_attempts - 1:
                raise

            # TODO 3：否则异步等待 delay 秒
            await asyncio.sleep(delay)