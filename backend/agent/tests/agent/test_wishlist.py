from datetime import datetime, timedelta, timezone
from app.adapters.business_http import HttpBusinessGateway
from app.agent.client.actions.wishlist import build_wishlist_tools
from app.chat.pending_events import (
    get_pending_action_event,
    reset_pending_action_collector,
    set_pending_action_collector,
)
from app.chat.user import UserInfo

_USER = UserInfo(user_id=2, username="tester", role="USER", token="token")


class _Business(HttpBusinessGateway):
    """拦 ``request`` 的替身；``for_user`` 走真实网关。"""

    def __init__(self) -> None:
        super().__init__("http://test")

    def request(self, method, path, *, token=None, params=None, json_body=None):
        assert method == "GET"
        assert path.endswith("/collections/84")
        return None


def test_empty_collection_response_creates_pending_item() -> None:
    preview = build_wishlist_tools(_Business())[0]
    user = UserInfo(user_id=2, username="tester", role="USER", token="token")
    collector_token = set_pending_action_collector()
    try:
        result = preview.func(subjects=[{"subjectId": 84, "subjectName": "测试动画"}], user=user)
        pending = get_pending_action_event()
    finally:
        reset_pending_action_collector(collector_token)

    assert result["pendingItems"] == [{"subjectId": 84, "subjectName": "测试动画"}]
    assert result["skippedItems"] == []
    assert pending is not None
    assert pending.action is not None
    assert [item.subject_id for item in pending.action.items] == [84]


def test_indeterminate_write_reconciles_instead_of_retrying() -> None:
    """超时的写可能已生效：读一次收藏状态，已收藏即算成功，绝不直接重试。"""
    from app.adapters.business_envelope import classify
    from app.adapters.business_http import HttpBusinessGateway
    from app.agent.client.actions.wishlist import WishlistPreviewable
    from app.chat.pending_action import WishlistPendingAction, WishlistPendingItem

    class _TimeoutBusiness(HttpBusinessGateway):
        def __init__(self) -> None:
            super().__init__("http://test")
            self.posts = 0

        def request(self, method, path, *, token=None, params=None, json_body=None):
            if method == "POST":
                self.posts += 1
                return classify({"error": True, "message": "后端服务超时"}, timed_out=True)
            return {"type": 3}  # GET：已收藏（在看）

    business = _TimeoutBusiness()
    action = WishlistPreviewable(business)
    pending = WishlistPendingAction(
        type="ADD_TO_WISHLIST",
        user_id=2,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
        items=[WishlistPendingItem(subject_id=84, subject_name="测试动画")],
    )
    succeeded, skipped, failed, infra_error = action.do_execute(pending=pending, user=_USER)

    assert business.posts == 1, "对账不得重发写请求"
    assert succeeded == [{"subjectId": 84, "subjectName": "测试动画"}]
    assert failed == [] and skipped == []
    assert infra_error is False
