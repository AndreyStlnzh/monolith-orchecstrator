import asyncio


lock = asyncio.Lock()

async def task(name):
    async with lock:  # ждёт, пока lock освободится
        print(f"{name} начал работу")
        await asyncio.sleep(2)
        print(f"{name} закончил работу")

async def main():
    await asyncio.gather(task("A"), task("B"))

asyncio.run(main())
