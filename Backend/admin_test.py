import asyncio, json, websockets
from supabase import create_client
from dotenv import load_dotenv
import os
load_dotenv()
sb = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_PUBLISHABLE_KEY"))
token = sb.auth.sign_in_with_password(
    {"email": "admin@test.com", "password": "admin123"}
).session.access_token

async def main():
    async with websockets.connect(f"ws://localhost:8000/ws?token={token}") as ws:
        members = json.loads(await ws.recv())["data"]["members"]
        print([(m["email"], m["isAdmin"]) for m in members])
        target = next(m for m in members if m["email"] == "second@test.com")
        await ws.send(json.dumps({"type": "setAdmin", "requestId": "1",
            "content": {"id": target["id"], "isAdmin": True}}))
        print(await ws.recv())

asyncio.run(main())