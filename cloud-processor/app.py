import asyncio
import json
from nats.aio.client import Client as NATS

NATS_SERVER = "nats://nats:4222"
SUBJECT = "cv.inference"

async def main():
    nc = NATS()
    await nc.connect(servers=[NATS_SERVER])

    async def handler(msg):
        data = json.loads(msg.data.decode())
        print(f"[CLOUD] Received CV event: {data}")

    await nc.subscribe(SUBJECT, cb=handler)

    print("[CLOUD] Waiting for messages...")
    while True:
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())
