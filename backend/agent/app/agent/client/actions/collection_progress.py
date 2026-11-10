from typing import Annotated

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from app.agent.middleware import tool_call_status
from app.adapters.business_envelope import result_payload
from app.agent.ports import BusinessGateway
from app.chat.pending_events import emit_pending_action_set
from app.chat.user import UserInfo
from app.chat.pending_action import CollectionProgressPendingAction
from app.agent.client.actions.previewable import Clear, Keep, PreviewableAction, Replace
from app.agent.client.actions.collection_state import require_user as _require_user



def _preview_data_to_pending_action(data: dict, user: UserInfo) -> CollectionProgressPendingAction:
    return CollectionProgressPendingAction(
        type="COLLECTION_PROGRESS_UPDATE",
        preview_id=data["previewId"],
        user_id=user.user_id,
        expires_at=data["expiresAt"],
        items=data.get("items", []),
    )


class CollectionProgressPreviewable(PreviewableAction[CollectionProgressPendingAction]):
    """追番进度写链路的 execute 差异点：PREVIEW_CHANGED 时 REPLACE，其他按 state/错误码分类。"""

    pending_type = "COLLECTION_PROGRESS_UPDATE"

    def __init__(self, business: BusinessGateway):
        self._business = business

    def do_execute(self, *, pending: CollectionProgressPendingAction, user: UserInfo):
        return result_payload(
            self._business.for_user(user.token).request(
                "POST",
                f"/api/client/collections/progress-preview/{pending.preview_id}/execute",
            )
        )

    def classify_result(self, *, result, pending: CollectionProgressPendingAction, user: UserInfo):
        if not isinstance(result, dict):
            # 无响应体即无状态可依据：保留动作，原样返回供上层判断。
            return Keep(), result
        if result.get("error"):
            if result.get("code") == 404 or (
                    result.get("code") == 409 and "重新生成" in result.get("message", "")):
                return Clear(), result
            return Keep(), result
        state = result.get("state")
        if state == "COMPLETED":
            return Clear(), result
        if state == "PREVIEW_CHANGED":
            preview = result.get("preview") or {}
            if preview.get("previewId"):
                return Replace(_preview_data_to_pending_action(preview, user)), result
            return Keep(), result
        return Keep(), result


def build_collection_progress_tools(business: BusinessGateway):
    action = CollectionProgressPreviewable(business)

    @tool
    @tool_call_status(display_name="预览本周追番进度")
    def preview_weekly_collection_progress(
            user: Annotated[UserInfo | None, InjectedState("user")] = None) -> dict:
        """预览本周周一至昨日已播出的在看追番进度更新。调用后必须向用户展示明细并询问是否确认。"""
        err = _require_user(user)
        if err:
            return err
        data = result_payload(
            business.for_user(user.token).request("POST", "/api/client/collections/progress-preview")
        )
        # 网关对空成功信封返回 None（business_http.py:68），非 dict 即无可用预览。
        if isinstance(data, dict) and not data.get("error") and data.get("previewId"):
            emit_pending_action_set(_preview_data_to_pending_action(data, user))
        return data

    @tool
    @tool_call_status(display_name="确认本周追番进度更新")
    def execute_weekly_collection_progress(
            preview_id: Annotated[str, InjectedState("pending_preview_id")],
            user: Annotated[UserInfo | None, InjectedState("user")] = None,
            pending: Annotated[CollectionProgressPendingAction | None, InjectedState("pending_action")] = None,
            write_confirmed: Annotated[bool, InjectedState("write_confirmed")] = False) -> dict:
        """确认并执行已预览的追番进度更新。preview_id 由系统从待确认动作注入，不要自行编造；
        仅当用户在当前回合明确确认（服务端 write_confirmed 标志）时才写入，否则拒绝。
        说明：preview_id 参数仅为保持 LangGraph state 注入契约；实际写入以 pending.preview_id 为准。"""
        return action.execute(pending=pending, user=user, write_confirmed=write_confirmed)

    @tool
    @tool_call_status(display_name="取消追番进度更新")
    def cancel_weekly_collection_progress() -> dict:
        """取消当前待确认的追番进度更新，只清理本地待确认状态，不修改后端数据。"""
        return action.cancel()

    return [
        preview_weekly_collection_progress,
        execute_weekly_collection_progress,
        cancel_weekly_collection_progress,
    ]
