import asyncio, json, websockets
from supabase import create_client
from dotenv import load_dotenv
import os
load_dotenv()
sb = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_PUBLISHABLE_KEY"))
token = sb.auth.sign_in_with_password(
    {"email": "admin@example.com", "password": "Your Password"}
).session.access_token

async def main():
    async with websockets.connect(f"ws://localhost:8000/ws?token={token}") as ws:
        members = json.loads(await ws.recv())["data"]["members"]
        target = next(m for m in members if m["email"] == "Target Email")
        await ws.send(json.dumps({"type": "setAdmin", "requestId": "1",
            "content": {"id": target["id"], "isAdmin": True}}))
        print(await ws.recv())

asyncio.run(main())