from messageRouting import *

@ws_limit(maxCalls=12, window=60)
async def handleSetAdmin(
    websocket: WebSocket, 
    id: str, 
    message:dict,
    supabase,
    group: int,
    groupData,
    groups
):

    async def confirm(ok: bool):
        await sendToUser(websocket, {
            "type": "confirm",
            "requestId": message.get("requestId"),
            "content": ok
        })

    members = groupData[group]["members"] or []
    caller = next((m for m in members if m.get("id") == id), None)

    if not caller or not caller.get("isAdmin", False):
        return await confirm(False)

    content = message.get("content") or {}
    target = next((m for m in members if m.get("id") == content.get("id")), None)
    isAdmin = content.get("isAdmin")

    if not target or not isinstance(isAdmin, bool):
        return await confirm(False)

    otherAdmins = any(m.get("isAdmin") for m in members if m is not target)
    if not isAdmin and not otherAdmins:
        return await confirm(False)

    try:
        supabase.rpc("set_admin", {
            "p_group_id": group,
            "p_id": target["id"],
            "p_is_admin": isAdmin,
        }).execute()
    except Exception as e:
        print(f"set_admin failed: {e}")
        return await confirm(False)

    target["isAdmin"] = isAdmin

    await sendToGroup(
        groups,
        group,
        {"type": "setAdmin", "content": {"id": target["id"], "isAdmin": isAdmin}},
        exclude=websocket
    )
    await confirm(True)
