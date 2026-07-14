from typing import TypedDict, Annotated, Sequence, Optional, List
from langchain_core.messages import BaseMessage
import operator


class AgentState(TypedDict):
    """State schema for the LangGraph HCP agent."""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    session_id: str
    hcp_id: Optional[int]
    current_tool: Optional[str]
    extracted_data: Optional[dict]
    interaction_id: Optional[int]
    error: Optional[str]
