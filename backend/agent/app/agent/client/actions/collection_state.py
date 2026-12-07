
from __future__ import annotations

from app.adapters.business_envelope import classify, is_error, payload, result_payload
from app.agent.ports import BusinessGateway
from app.chat.user import UserInfo

def require_user(user: UserInfo | None) -> dict | None:
    if user is None:
        return {"error": True, "message": "用户上下文不可用"}
    return None

def check_collection_state(subject_id: int, user: UserInfo, business: BusinessGateway) -> dict:
    response = business.for_user(user.token).request("GET", f"/api/client/collections/{subject_id}")
    if is_error(response):
        if classify(response).code == 404:
            return {"collected": False, "type": None}
        return {"error": True, "data": result_payload(response)}
    data = payload(response)
    collected = isinstance(data, dict)
    return {"collected": collected, "type": data.get("type") if collected else None}
