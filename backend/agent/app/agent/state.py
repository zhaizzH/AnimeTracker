from typing import Any, TypedDict

from langgraph.graph import MessagesState

from app.chat.user import UserInfo
from app.chat.pending_action import PendingAction

class RoutingState(TypedDict):
    route_target: str

class AgentState(MessagesState, total=False):
    user: UserInfo
    routing: RoutingState
    current_question: str
    history_messages: list[Any]
    result: str
    session_id: str
    pending_action: PendingAction | None
    pending_preview_id: str | None
    navigation_intent: dict | None
    write_confirmed: bool
    route_source: str
