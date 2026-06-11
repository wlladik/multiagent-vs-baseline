from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    # add_messages автоматично додає нові повідомлення в кінець списку, а не перезаписує їх
    messages: Annotated[Sequence[BaseMessage], add_messages]
    next_node: str
    raw_data: str