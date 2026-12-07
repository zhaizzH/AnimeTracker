
from app.agent.client.actions.collection_progress import build_collection_progress_tools
from app.agent.client.actions.wishlist import build_wishlist_tools
from app.agent.ports import BusinessGateway

def build_action_tools(business: BusinessGateway):
    return [*build_collection_progress_tools(business), *build_wishlist_tools(business)]
