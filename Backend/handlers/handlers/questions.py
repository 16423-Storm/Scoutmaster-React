from messageRouting import *

@ws_limit(maxCalls=30, window=60)
async def handleAddQuestion(
    websocket: WebSocket,
    id: str,
    message: dict,
    supabase,
    group: int,
    groupData,
    groups
):
    members = groupData[group]["members"] or []

    member = next(
        (
            member
            for member in members
            if member.get("id") == id
        ),
        None
    )

    if not member:
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    isAdmin = member.get("isAdmin", False)

    if not isAdmin:
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    if len(groupData[group]["prescout"]["structure"]) >= 30:
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    section = ""
    question = ""

    try:
        result = supabase.rpc(
            "add_question",
            {
                "p_group_id": group,
            }
        ).execute()

        section = str(result.data["sId"])
        question = str(result.data["id"])
        
    except Exception as e:
        print(f"addQuestion failed: {e}")
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    groupData[group]["prescout"]["sections"][section]["questions"].append(question)
    groupData[group]["prescout"]["structure"][question] = {
        "type": "sn",
        "title": "New Question"
    }

    await sendToGroup(
        groups,
        group,
        {
            "type": "addQuestion",
            "content": {
                "sId": section,
                "id": question
            }
        }
    )

    await sendToUser(
        websocket,
        {
            "type": "confirm",
            "requestId": message.get("requestId"),
            "content": True
        }
    )

@ws_limit(maxCalls=60, window=60)
async def handleDeleteQuestion(
    websocket: WebSocket,
    id: str,
    message: dict,
    supabase,
    group: int,
    groupData,
    groups
):
    members = groupData[group]["members"] or []

    member = next(
        (
            member
            for member in members
            if member.get("id") == id
        ),
        None
    )

    if not member:
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    isAdmin = member.get("isAdmin", False)

    if not isAdmin:
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    question = str(
        message.get("content", {}).get("id", "")
    )

    if not question:
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    try:
        supabase.rpc(
            "delete_question",
            {
                "p_group_id": group,
                "p_question_id": question
            }
        ).execute()
        
    except Exception as e:
        print(f"deleteQuestion failed: {e}")
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    groupData[group]["prescout"]["structure"].pop(
        question,
        None
    )

    for section in groupData[group]["prescout"]["sections"].values():
        section["questions"] = [
            questionId
            for questionId in section.get("questions", [])
            if questionId != question
        ]

    await sendToGroup(
        groups,
        group,
        {
            "type": "deleteQuestion",
            "content": {
                "id": question
            }
        },
        exclude=websocket
    )

    await sendToUser(
        websocket,
        {
            "type": "confirm",
            "requestId": message.get("requestId"),
            "content": True
        }
    )

@ws_limit(maxCalls=60, window=60)
async def handleUpdateQuestion(
    websocket: WebSocket,
    id: str,
    message: dict,
    supabase,
    group: int,
    groupData,
    groups
):
    members = groupData[group]["members"] or []

    member = next(
        (
            member
            for member in members
            if member.get("id") == id
        ),
        None
    )

    if not member:
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    isAdmin = member.get("isAdmin", False)

    if not isAdmin:
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    content = message.get("content") or {}

    if not content.get("id") or not content.get("changes"):
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    try:
        supabase.rpc(
            "update_question",
            {
                "p_group_id": group,
                "p_question_id": content.get("id"),
                "p_changes": content.get("changes")
            }
        ).execute()

    except Exception as e:
        print(f"updateQuestion failed: {e}")
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    questionId = str(content.get("id"))
    changes = {k: v for k, v in (content.get("changes") or {}).items() if v is not None}
    questionData = groupData[group]["prescout"]["structure"].get(content.get("id"))
    
    if questionData is not None:
        oldType = questionData.get("type")
        questionData.update(changes)

        if questionData.get("type") != "r":
            questionData.pop("minmax", None)

        if questionData.get("type") != "st":
            questionData.pop("stars", None)

        if questionData.get("type") not in ("mc", "sc"):
            questionData.pop("opt", None)

        if "type" in changes and changes["type"] != old_type:
            for team in groupData[group]["prescout"].get("teams", {}).values():
                team.get("data", {}).pop(questionId, None)

    for team in groupData[group]["prescout"].get("teams", {}).values():
        team.get("data", {}).pop(content.get("id"), None)

    await sendToGroup(
        groups,
        group,
        {
            "type": "updateQuestion",
            "content": {
                "id": questionId,
                "changes": changes
            }
        },
        exclude=websocket
    )

    await sendToUser(
        websocket,
        {
            "type": "confirm",
            "requestId": message.get("requestId"),
            "content": True
        }
    )

@ws_limit(maxCalls=120, window=60)
async def handleMoveQuestion(
    websocket: WebSocket,
    id: str,
    message: dict,
    supabase,
    group: int,
    groupData,
    groups
):
    members = groupData[group]["members"] or []

    member = next(
        (
            member
            for member in members
            if member.get("id") == id
        ),
        None
    )

    if not member or not member.get("isAdmin", False):
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    content = message.get("content")

    if not content or len(content) != 4:
        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    sectionId, targetSectionId, sourceQuestions, targetQuestions = content

    try:
        supabase.rpc(
            "move_question",
            {
                "p_group_id": group,
                "p_section_id": str(sectionId),
                "p_target_section_id": str(targetSectionId),
                "p_source_questions": sourceQuestions,
                "p_target_questions": targetQuestions
            }
        ).execute()

    except Exception as e:
        print(f"moveQuestion failed: {e}")

        await sendToUser(
            websocket,
            {
                "type": "confirm",
                "requestId": message.get("requestId"),
                "content": False
            }
        )
        return

    sections = groupData[group]["prescout"]["sections"]

    sections[str(sectionId)]["questions"] = sourceQuestions

    if str(sectionId) != str(targetSectionId):
        sections[str(targetSectionId)]["questions"] = targetQuestions

    await sendToGroup(
        groups,
        group,
        {
            "type": "moveQuestion",
            "content": content
        },
        exclude=websocket
    )

    await sendToUser(
        websocket,
        {
            "type": "confirm",
            "requestId": message.get("requestId"),
            "content": True
        }
    )
