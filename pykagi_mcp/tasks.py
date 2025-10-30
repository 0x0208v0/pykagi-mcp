# https://github.com/agronholm/apscheduler/blob/3.x/examples/schedulers/asyncio_.py


from __future__ import annotations

import asyncio
import os

from apscheduler.schedulers.asyncio import AsyncIOScheduler


async def foo():
    pass


async def bar():
    pass


async def main():
    scheduler = AsyncIOScheduler()

    # foo 任务，每10秒执行一次
    scheduler.add_job(foo, 'interval', seconds=10, kwargs={})

    # bar 抓取任务，每10秒执行一次
    scheduler.add_job(bar, 'interval', seconds=10, kwargs={})

    scheduler.start()

    print('Press Ctrl+{} to exit'.format('Break' if os.name == 'nt' else 'C'), flush=True)
    while True:
        await asyncio.sleep(9.876543210)


if __name__ == '__main__':
    asyncio.run(main())
