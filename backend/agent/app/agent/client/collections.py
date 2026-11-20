from typing import Annotated

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from app.agent.middleware import tool_call_status
from app.adapters.business_envelope import is_error, payload, result_payload
from app.agent.ports import BusinessGateway
from app.agent.client.actions.collection_state import require_user as _require_user
from app.chat.user import UserInfo


# 收藏类型映射（与后端 /api/client/collections 返回的 type 数字一致）
_TYPE_LABELS = {0: "全部", 1: "想看", 2: "看过", 3: "在看", 4: "搁置", 5: "抛弃"}


def _compact(item: dict) -> dict:
    sub = item.get("subject") or {}
    return {
        "name": sub.get("name") or sub.get("nameCn") or "",
        "subject_type": sub.get("type"),
        "score": sub.get("score"),
        "eps": sub.get("eps"),
        "my_progress": item.get("epStatus"),
        "collection_type": item.get("type"),
        "collection_type_label": _TYPE_LABELS.get(item.get("type"), "未知"),
    }


def build_collection_read_tools(business: BusinessGateway):
    @tool
    @tool_call_status(display_name="查看我的追番列表", retryable_read=True)
    def get_my_collections(type: int = 0, page: int = 1, size: int = 20,
                           user: Annotated[UserInfo | None, InjectedState("user")] = None) -> dict:
        """查看当前用户的追番收藏列表。type: 0=全部 1=想看 2=看过 3=在看 4=搁置 5=抛弃；page: 页码；size: 每页数量"""
        err = _require_user(user)
        if err:
            return err
        params = {"page": page, "size": size}
        if type:
            params["type"] = type
        # 凭据在边界处绑定一次；下面的调用不再逐传 token。
        api = business.for_user(user.token)
        return result_payload(api.request("GET", "/api/client/collections", params=params))

    @tool
    @tool_call_status(display_name="查看我的单部追番", retryable_read=True)
    def get_my_collection(subject_id: int,
                          user: Annotated[UserInfo | None, InjectedState("user")] = None) -> dict:
        """查看当前用户对某部番的收藏状态与进度。subject_id: 番剧 ID"""
        err = _require_user(user)
        if err:
            return err
        return result_payload(
            business.for_user(user.token).request("GET", f"/api/client/collections/{subject_id}")
        )

    @tool
    @tool_call_status(display_name="查看我的收藏统计", retryable_read=True)
    def get_my_stats(user: Annotated[UserInfo | None, InjectedState("user")] = None) -> dict:
        """查看当前用户各类收藏数量统计（1=想看 2=看过 3=在看 4=搁置 5=抛弃）"""
        err = _require_user(user)
        if err:
            return err
        return result_payload(
            business.for_user(user.token).request("GET", "/api/client/collections/counts")
        )

    @tool
    @tool_call_status(display_name="获取我的观看画像", retryable_read=True)
    def get_my_watch_profile(cap: int = 50,
                             user: Annotated[UserInfo | None, InjectedState("user")] = None) -> list:
        """获取当前用户观看历史压缩画像，供个性化推荐。cap: 最多取前 N 部"""
        err = _require_user(user)
        if err:
            return err
        response = business.for_user(user.token).request(
            "GET", "/api/client/collections", params={"page": 1, "size": cap}
        )
        if is_error(response):
            return result_payload(response)
        data = payload(response)
        items = data.get("content") if isinstance(data, dict) else []
        return [_compact(item) for item in items][:cap]

    return [get_my_collections, get_my_collection, get_my_stats, get_my_watch_profile]
