import asyncio
import json
import random
from datetime import datetime
from nats.aio.client import Client as NATS

NATS_SERVER = "nats://nats:4222"
SUBJECT = "cv.inference"

async def main():
    nc = NATS()
    await nc.connect(servers=[NATS_SERVER])

    while True:
        event = {
            "camera_id": "plant-12-line-3",
            "timestamp": datetime.utcnow().isoformat(),
            "defect": random.choice([True, False]),
            "confidence": round(random.uniform(0.7, 0.99), 2)
        }

        await nc.publish(SUBJECT, json.dumps(event).encode())
        print(f"[EDGE] Sent event: {event}")

        await asyncio.sleep(2)

if __name__ == "__main__":
    asyncio.run(main())
