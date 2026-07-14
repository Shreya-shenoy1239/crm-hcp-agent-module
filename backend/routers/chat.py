from fastapi import APIRouter, HTTPException
from models.schemas import ChatMessage, ChatResponse
from agent.graph import run_agent
from typing import Optional, List
import traceback

router = APIRouter()

# In-memory session storage (use Redis in production)
sessions: dict = {}


@router.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """Main chat endpoint - processes user messages through LangGraph agent."""
    try:
        session_id = message.session_id or "default"
        history = sessions.get(session_id, [])

        result = await run_agent(
            user_message=message.message,
            session_id=session_id,
            hcp_id=message.hcp_id,
            message_history=history,
        )

        # Update session history
        history.append({"role": "user", "content": message.message})
        history.append({"role": "assistant", "content": result["reply"]})

        # Keep last 20 messages
        if len(history) > 20:
            history = history[-20:]
        sessions[session_id] = history

        return ChatResponse(
            reply=result["reply"],
            tool_used=result.get("tool_used"),
            extracted_data=result.get("extracted_data"),
            interaction_id=result.get("interaction_id"),
        )

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Agent error: {str(e)}")


@router.delete("/chat/{session_id}")
async def clear_session(session_id: str):
    """Clear chat session history."""
    if session_id in sessions:
        del sessions[session_id]
    return {"message": f"Session '{session_id}' cleared"}


@router.get("/chat/{session_id}/history")
async def get_session_history(session_id: str):
    """Get chat history for a session."""
    return {"session_id": session_id, "history": sessions.get(session_id, [])}
