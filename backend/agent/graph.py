import json
import re
import os
from typing import Dict, Any, Optional
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

from agent.state import AgentState
from agent.tools import (
    log_interaction_tool,
    edit_interaction_tool,
    search_hcp_profile_tool,
    summarize_notes_tool,
    suggest_next_action_tool,
)

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Initialize LLM for routing/orchestration
router_llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=GROQ_API_KEY,
    temperature=0.0,
)

SYSTEM_PROMPT = """You are an intelligent AI assistant for a pharmaceutical CRM system, helping field representatives manage their interactions with Healthcare Professionals (HCPs).

You have access to the following tools:
1. **log_interaction** - Log a new interaction with an HCP (captures visit/call/email details)
2. **edit_interaction** - Edit/update an existing logged interaction
3. **search_hcp_profile** - Search for HCP profiles and view interaction history  
4. **summarize_notes** - Transform raw, informal notes into professional CRM-ready summaries
5. **suggest_next_action** - Get AI-powered recommendations for the next best sales action

Based on the user's message, determine which tool to use and respond helpfully.
Always be professional, concise, and helpful. Focus on helping field reps be more effective.

When you identify which tool to use, respond with a JSON action like:
{"tool": "tool_name", "params": {...}}

If no tool is needed (e.g., general question), respond normally without JSON."""


def route_and_execute(state: AgentState) -> AgentState:
    """Main node: routes user message to appropriate tool and generates response."""
    messages = state["messages"]
    hcp_id = state.get("hcp_id")
    session_id = state.get("session_id", "default")

    # Build conversation history for context
    chat_history = []
    for msg in messages[:-1]:  # All but the last (current) message
        if isinstance(msg, HumanMessage):
            chat_history.append(f"User: {msg.content}")
        elif isinstance(msg, AIMessage):
            chat_history.append(f"Assistant: {msg.content}")

    history_context = "\n".join(chat_history[-6:]) if chat_history else ""  # Last 3 exchanges
    current_message = messages[-1].content if messages else ""

    routing_prompt = f"""{SYSTEM_PROMPT}

{"Previous conversation:" + chr(10) + history_context if history_context else ""}

Current HCP context: {f"HCP ID {hcp_id}" if hcp_id else "No specific HCP selected"}

User message: "{current_message}"

Determine the appropriate action. If a tool should be used, respond with:
{{"tool": "tool_name", "params": {{...}}, "user_message": "friendly message to show user"}}

Tools and their required params:
- log_interaction: {{"raw_text": "the full notes text", "hcp_id": {hcp_id or 'null'}}}
- edit_interaction: {{"interaction_id": <number>, "update_instruction": "what to change"}}
- search_hcp_profile: {{"query": "doctor name or hospital"}}
- summarize_notes: {{"raw_notes": "the raw text to summarize"}}
- suggest_next_action: {{"hcp_id": {hcp_id or '<number>'}}}

If no tool needed, respond with: {{"tool": "none", "response": "your helpful response"}}

Return only JSON:"""

    try:
        response = router_llm.invoke(routing_prompt)
        raw = response.content.strip()

        # Extract JSON from response
        json_match = re.search(r'\{[\s\S]*\}', raw)
        if not json_match:
            return {
                **state,
                "messages": list(messages) + [AIMessage(content=raw)],
                "current_tool": "none",
            }

        action = json.loads(json_match.group())
        tool_name = action.get("tool", "none")
        params = action.get("params", {})

        tool_result = None
        ai_response = ""

        # Execute the appropriate tool
        if tool_name == "log_interaction":
            raw_text = params.get("raw_text", current_message)
            result_hcp_id = params.get("hcp_id") or hcp_id
            tool_result = log_interaction_tool(raw_text, result_hcp_id)

            if tool_result.get("success"):
                extracted = tool_result.get("extracted_data", {}) or {}
                inter_type = str(extracted.get('interaction_type') or 'N/A').replace('_', ' ').title()
                products = ', '.join(extracted.get('products_discussed') or []) or 'None'
                sentiment = str(extracted.get('sentiment') or 'N/A').title()
                summary = extracted.get('discussion_summary') or 'N/A'
                follow_up = extracted.get('follow_up_date') or 'Not scheduled'

                ai_response = f"""✅ **Interaction Logged Successfully!**

📋 **Interaction ID:** #{tool_result['interaction_id']}
👨‍⚕️ **HCP:** {tool_result.get('hcp_name', 'N/A')}
📅 **Type:** {inter_type}
💊 **Products Discussed:** {products}
😊 **Sentiment:** {sentiment}
📝 **Summary:** {summary}
🔄 **Follow-up:** {follow_up}

The interaction has been saved to the database."""
            else:
                ai_response = f"❌ Could not log interaction: {tool_result.get('error', 'Unknown error')}"

        elif tool_name == "edit_interaction":
            interaction_id = params.get("interaction_id")
            instruction = params.get("update_instruction", current_message)
            if interaction_id:
                tool_result = edit_interaction_tool(int(interaction_id), instruction)
                if tool_result.get("success"):
                    changes = tool_result.get("changes", {})
                    changes_str = "\n".join([f"• **{k}:** {v}" for k, v in changes.items()])
                    ai_response = f"""✅ **Interaction #{interaction_id} Updated!**

Changes made:
{changes_str}

The record has been saved successfully."""
                else:
                    ai_response = f"❌ Could not edit interaction: {tool_result.get('error', 'Unknown error')}"
            else:
                ai_response = "⚠️ Please specify which interaction ID you'd like to edit. (e.g., 'Edit interaction #5')"

        elif tool_name == "search_hcp_profile":
            query = params.get("query", current_message)
            tool_result = search_hcp_profile_tool(query)

            if tool_result.get("success"):
                results = tool_result.get("results", [])
                if results:
                    hcp = results[0]
                    interactions_text = ""
                    for inter in hcp.get("recent_interactions", [])[:3]:
                        interactions_text += f"\n  • {inter['date']} ({inter['type']}): {inter['summary'] or 'No summary'} [{inter['sentiment']}]"

                    ai_response = f"""🔍 **HCP Profile Found**

👨‍⚕️ **{hcp['name']}**
🏥 **Hospital:** {hcp.get('hospital', 'N/A')}
🎓 **Specialization:** {hcp.get('specialization', 'N/A')}
📍 **City:** {hcp.get('city', 'N/A')}
📧 **Email:** {hcp.get('email', 'N/A')}
💊 **Prescribing Level:** {hcp.get('prescribing_level', 'N/A').title()}
📊 **Total Interactions:** {hcp.get('total_interactions', 0)}

**Recent Interactions:**{interactions_text if interactions_text else ' No interactions yet'}"""
                else:
                    ai_response = f"❌ No HCP found matching '{query}'. Try a different name or hospital."
            else:
                ai_response = f"❌ Search failed: {tool_result.get('error', 'Unknown error')}"

        elif tool_name == "summarize_notes":
            raw_notes = params.get("raw_notes", current_message)
            tool_result = summarize_notes_tool(raw_notes)

            if tool_result.get("success"):
                summary = tool_result.get("summary", {})
                key_points = "\n".join([f"  • {pt}" for pt in summary.get("key_points", [])])
                action_items = "\n".join([f"  • {item}" for item in summary.get("action_items", [])])

                ai_response = f"""📝 **Professional Summary Generated**

**Summary:**
{summary.get('professional_summary', 'N/A')}

**Key Discussion Points:**
{key_points or '  • None identified'}

**Action Items:**
{action_items or '  • None identified'}

**HCP Engagement Level:** {summary.get('hcp_engagement_level', 'N/A').title()}
**Recommended Follow-up:** {summary.get('recommended_followup', 'N/A')}"""
            else:
                ai_response = f"❌ Could not summarize notes: {tool_result.get('error', 'Unknown error')}"

        elif tool_name == "suggest_next_action":
            result_hcp_id = params.get("hcp_id") or hcp_id
            if result_hcp_id:
                tool_result = suggest_next_action_tool(int(result_hcp_id))

                if tool_result.get("success"):
                    rec = tool_result.get("recommendation", {})
                    talking_points = "\n".join([f"  • {pt}" for pt in rec.get("talking_points", [])])
                    materials = "\n".join([f"  • {m}" for m in rec.get("materials_to_bring", [])])

                    ai_response = f"""🎯 **Next Best Action for {tool_result.get('hcp_name', 'HCP')}**

**Recommended Action:** {rec.get('recommended_action', 'N/A')}
**Priority:** {rec.get('priority', 'N/A').upper()}
**When:** {rec.get('suggested_timing', 'N/A')}

**Why:** {rec.get('reasoning', 'N/A')}

**Talking Points:**
{talking_points or '  • None'}

**Materials to Bring:**
{materials or '  • None'}

**Strategy:** {rec.get('engagement_strategy', 'N/A')}"""
                else:
                    ai_response = f"❌ Could not generate recommendation: {tool_result.get('error', 'Unknown error')}"
            else:
                ai_response = "⚠️ Please select an HCP first, or specify which HCP you'd like the next best action for."

        else:
            # No tool needed - general response
            ai_response = action.get("response", raw)

        return {
            **state,
            "messages": list(messages) + [AIMessage(content=ai_response)],
            "current_tool": tool_name,
            "extracted_data": tool_result.get("extracted_data") if tool_result else None,
            "interaction_id": tool_result.get("interaction_id") if tool_result else state.get("interaction_id"),
        }

    except Exception as e:
        error_msg = f"I encountered an error: {str(e)}. Please try again."
        return {
            **state,
            "messages": list(messages) + [AIMessage(content=error_msg)],
            "current_tool": "error",
            "error": str(e),
        }


def should_continue(state: AgentState) -> str:
    """Determines if the graph should end."""
    return END


def build_agent_graph() -> StateGraph:
    """Build and compile the LangGraph agent."""
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("route_and_execute", route_and_execute)

    # Set entry point
    workflow.set_entry_point("route_and_execute")

    # Add edges
    workflow.add_edge("route_and_execute", END)

    return workflow.compile()


# Singleton agent instance
_agent = None

def get_agent():
    global _agent
    if _agent is None:
        _agent = build_agent_graph()
    return _agent


async def run_agent(
    user_message: str,
    session_id: str = "default",
    hcp_id: Optional[int] = None,
    message_history: list = None,
) -> Dict[str, Any]:
    """Run the agent with a user message and return the response."""
    from langchain_core.messages import HumanMessage, AIMessage

    agent = get_agent()

    # Build message history
    messages = []
    if message_history:
        for msg in message_history:
            if msg.get("role") == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg.get("role") == "assistant":
                messages.append(AIMessage(content=msg["content"]))

    messages.append(HumanMessage(content=user_message))

    initial_state: AgentState = {
        "messages": messages,
        "session_id": session_id,
        "hcp_id": hcp_id,
        "current_tool": None,
        "extracted_data": None,
        "interaction_id": None,
        "error": None,
    }

    result = await agent.ainvoke(initial_state)

    # Extract the last AI message
    ai_messages = [m for m in result["messages"] if isinstance(m, AIMessage)]
    last_response = ai_messages[-1].content if ai_messages else "I couldn't process your request."

    return {
        "reply": last_response,
        "tool_used": result.get("current_tool"),
        "extracted_data": result.get("extracted_data"),
        "interaction_id": result.get("interaction_id"),
        "error": result.get("error"),
    }
