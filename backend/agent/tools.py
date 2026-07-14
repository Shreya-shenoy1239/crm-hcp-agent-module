import json
import re
from datetime import date, datetime
from typing import Optional, List, Dict, Any
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize Groq LLM
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY", ""),
    temperature=0.1,
)

llm_smart = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY", ""),
    temperature=0.1,
)



def get_db_session():
    """Get database session - imported from database module."""
    from models.database import SessionLocal
    return SessionLocal()


def safe_json_parse(val, default):
    try:
        if isinstance(val, list):
            return val
        return json.loads(val) if val else default
    except Exception:
        return default


# ─────────────────────────────────────────────────────────────────────────────
# TOOL 1: Log Interaction
# ─────────────────────────────────────────────────────────────────────────────

def log_interaction_tool(raw_text: str, hcp_id: Optional[int] = None) -> Dict[str, Any]:
    """
    Tool 1: Log Interaction
    Uses LLM to extract structured data from natural language notes,
    then saves the interaction to the database.
    """
    db = get_db_session()
    try:
        from models.database import Interaction, HCP

        # Use LLM to extract structured data
        extraction_prompt = f"""You are an AI assistant for a pharmaceutical CRM system.
Extract structured interaction data from the following field rep notes.
Return ONLY a valid JSON object with these exact fields:
{{
  "hcp_name": "extracted doctor name or null",
  "location": "location mentioned or null",
  "interaction_type": "in_person/phone/email/virtual",
  "products_discussed": ["list", "of", "products"],
  "discussion_summary": "concise professional summary of 2-3 sentences",
  "sentiment": "positive/neutral/negative based on tone",
  "concerns_raised": "any concerns or objections mentioned or null",
  "samples_provided": ["list of samples given or empty list"],
  "follow_up_date": "YYYY-MM-DD format if mentioned or null",
  "follow_up_notes": "what needs to be done at follow up or null",
  "duration_minutes": null or integer,
  "rep_name": "rep name if mentioned or 'Field Rep'"
}}

Field rep notes:
{raw_text}

Return only the JSON, no explanation:"""

        response = llm.invoke(extraction_prompt)
        raw_response = response.content.strip()

        # Extract JSON from response
        json_match = re.search(r'\{[\s\S]*\}', raw_response)
        if json_match:
            extracted = json.loads(json_match.group())
        else:
            extracted = {}

        # Find HCP by name if not provided
        if not hcp_id and extracted.get("hcp_name"):
            hcp = db.query(HCP).filter(
                HCP.name.ilike(f"%{extracted['hcp_name']}%")
            ).first()
            if hcp:
                hcp_id = hcp.id

        if not hcp_id:
            return {
                "success": False,
                "error": f"Could not find HCP '{extracted.get('hcp_name', 'unknown')}' in database. Please select an HCP first.",
                "tool": "log_interaction",
                "extracted_data": extracted
            }

        # Parse follow-up date
        follow_up_date = None
        if extracted.get("follow_up_date"):
            try:
                follow_up_date = datetime.strptime(extracted["follow_up_date"], "%Y-%m-%d").date()
            except Exception:
                follow_up_date = None

        # Create interaction record
        interaction = Interaction(
            hcp_id=hcp_id,
            rep_name=extracted.get("rep_name", "Field Rep"),
            interaction_type=extracted.get("interaction_type", "in_person"),
            products_discussed=json.dumps(extracted.get("products_discussed", [])),
            discussion_summary=extracted.get("discussion_summary", ""),
            sentiment=extracted.get("sentiment", "neutral"),
            concerns_raised=extracted.get("concerns_raised"),
            samples_provided=json.dumps(extracted.get("samples_provided", [])),
            follow_up_date=follow_up_date,
            follow_up_notes=extracted.get("follow_up_notes"),
            raw_notes=raw_text,
            location=extracted.get("location"),
            duration_minutes=extracted.get("duration_minutes"),
        )

        db.add(interaction)
        db.commit()
        db.refresh(interaction)

        hcp = db.query(HCP).filter(HCP.id == hcp_id).first()

        return {
            "success": True,
            "tool": "log_interaction",
            "interaction_id": interaction.id,
            "message": f"✅ Interaction logged successfully! (ID: {interaction.id})",
            "extracted_data": extracted,
            "hcp_name": hcp.name if hcp else "Unknown",
        }

    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e), "tool": "log_interaction"}
    finally:
        db.close()


# ─────────────────────────────────────────────────────────────────────────────
# TOOL 2: Edit Interaction
# ─────────────────────────────────────────────────────────────────────────────

def edit_interaction_tool(interaction_id: int, update_instruction: str) -> Dict[str, Any]:
    """
    Tool 2: Edit Interaction
    Uses LLM to understand what needs to be changed and updates the record.
    """
    db = get_db_session()
    try:
        from models.database import Interaction

        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return {"success": False, "error": f"Interaction ID {interaction_id} not found.", "tool": "edit_interaction"}

        current_data = {
            "interaction_type": interaction.interaction_type,
            "products_discussed": safe_json_parse(interaction.products_discussed, []),
            "discussion_summary": interaction.discussion_summary,
            "sentiment": interaction.sentiment,
            "concerns_raised": interaction.concerns_raised,
            "samples_provided": safe_json_parse(interaction.samples_provided, []),
            "follow_up_date": str(interaction.follow_up_date) if interaction.follow_up_date else None,
            "follow_up_notes": interaction.follow_up_notes,
            "location": interaction.location,
            "duration_minutes": interaction.duration_minutes,
        }

        edit_prompt = f"""You are an AI assistant for a pharmaceutical CRM.
Given the current interaction data and an edit instruction, return ONLY a JSON object with the fields that need to be changed.

Current interaction data:
{json.dumps(current_data, indent=2)}

Edit instruction: "{update_instruction}"

Return only the fields that need to be updated, as a JSON object.
For dates use YYYY-MM-DD format.
For lists use JSON arrays.
Return only JSON, no explanation:"""

        response = llm.invoke(edit_prompt)
        raw_response = response.content.strip()

        json_match = re.search(r'\{[\s\S]*\}', raw_response)
        updates = json.loads(json_match.group()) if json_match else {}

        # Apply updates
        for field, value in updates.items():
            if field == "follow_up_date" and value:
                try:
                    value = datetime.strptime(value, "%Y-%m-%d").date()
                except Exception:
                    value = None
            if field in ["products_discussed", "samples_provided"] and isinstance(value, list):
                value = json.dumps(value)
            if hasattr(interaction, field):
                setattr(interaction, field, value)

        db.commit()
        db.refresh(interaction)

        return {
            "success": True,
            "tool": "edit_interaction",
            "interaction_id": interaction_id,
            "message": f"✅ Interaction #{interaction_id} updated successfully!",
            "changes": updates,
        }

    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e), "tool": "edit_interaction"}
    finally:
        db.close()


# ─────────────────────────────────────────────────────────────────────────────
# TOOL 3: Search HCP Profile
# ─────────────────────────────────────────────────────────────────────────────

def search_hcp_profile_tool(query: str) -> Dict[str, Any]:
    """
    Tool 3: Search HCP Profile
    Searches for HCP details and returns their profile + interaction history.
    """
    db = get_db_session()
    try:
        from models.database import HCP, Interaction

        # Search by name or hospital
        hcps = db.query(HCP).filter(
            (HCP.name.ilike(f"%{query}%")) |
            (HCP.hospital.ilike(f"%{query}%")) |
            (HCP.specialization.ilike(f"%{query}%")) |
            (HCP.city.ilike(f"%{query}%"))
        ).limit(5).all()

        if not hcps:
            return {
                "success": False,
                "error": f"No HCP found matching '{query}'.",
                "tool": "search_hcp_profile"
            }

        results = []
        for hcp in hcps:
            interactions = db.query(Interaction).filter(
                Interaction.hcp_id == hcp.id
            ).order_by(Interaction.created_at.desc()).limit(5).all()

            interaction_summaries = []
            for inter in interactions:
                interaction_summaries.append({
                    "id": inter.id,
                    "date": str(inter.created_at.date()) if inter.created_at else None,
                    "type": inter.interaction_type,
                    "summary": inter.discussion_summary,
                    "sentiment": inter.sentiment,
                    "products": safe_json_parse(inter.products_discussed, []),
                    "follow_up": str(inter.follow_up_date) if inter.follow_up_date else None,
                })

            results.append({
                "id": hcp.id,
                "name": hcp.name,
                "specialization": hcp.specialization,
                "hospital": hcp.hospital,
                "city": hcp.city,
                "email": hcp.email,
                "phone": hcp.phone,
                "prescribing_level": hcp.prescribing_level,
                "total_interactions": len(interactions),
                "recent_interactions": interaction_summaries,
            })

        return {
            "success": True,
            "tool": "search_hcp_profile",
            "results": results,
            "message": f"Found {len(results)} HCP(s) matching '{query}'",
        }

    except Exception as e:
        return {"success": False, "error": str(e), "tool": "search_hcp_profile"}
    finally:
        db.close()


# ─────────────────────────────────────────────────────────────────────────────
# TOOL 4: Summarize Interaction Notes
# ─────────────────────────────────────────────────────────────────────────────

def summarize_notes_tool(raw_notes: str, context: Optional[str] = None) -> Dict[str, Any]:
    """
    Tool 4: Summarize Interaction Notes
    Takes raw, messy notes and produces a clean professional summary using Groq LLM.
    """
    try:
        summary_prompt = f"""You are an expert pharmaceutical CRM assistant helping field reps write professional interaction notes.

Transform the following raw, informal notes into a structured, professional summary suitable for a CRM record.

Raw notes:
{raw_notes}

{f'Additional context: {context}' if context else ''}

Provide a JSON response with:
{{
  "professional_summary": "2-3 sentence professional summary of the interaction",
  "key_points": ["list", "of", "key", "discussion", "points"],
  "action_items": ["list", "of", "action", "items"],
  "hcp_engagement_level": "high/medium/low",
  "product_interest": {{"product_name": "interest_level (high/medium/low)"}},
  "recommended_followup": "specific recommendation for next steps"
}}

Return only JSON:"""

        response = llm_smart.invoke(summary_prompt)
        raw_response = response.content.strip()

        json_match = re.search(r'\{[\s\S]*\}', raw_response)
        summary_data = json.loads(json_match.group()) if json_match else {}

        return {
            "success": True,
            "tool": "summarize_notes",
            "message": "✅ Notes summarized successfully!",
            "summary": summary_data,
            "professional_summary": summary_data.get("professional_summary", ""),
        }

    except Exception as e:
        return {"success": False, "error": str(e), "tool": "summarize_notes"}


# ─────────────────────────────────────────────────────────────────────────────
# TOOL 5: Suggest Next Best Action
# ─────────────────────────────────────────────────────────────────────────────

def suggest_next_action_tool(hcp_id: int) -> Dict[str, Any]:
    """
    Tool 5: Suggest Next Best Action
    Analyzes HCP interaction history and recommends the optimal next sales action.
    """
    db = get_db_session()
    try:
        from models.database import HCP, Interaction

        hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
        if not hcp:
            return {"success": False, "error": f"HCP ID {hcp_id} not found.", "tool": "suggest_next_action"}

        interactions = db.query(Interaction).filter(
            Interaction.hcp_id == hcp_id
        ).order_by(Interaction.created_at.desc()).limit(10).all()

        interaction_history = []
        for inter in interactions:
            interaction_history.append({
                "date": str(inter.created_at.date()) if inter.created_at else None,
                "type": inter.interaction_type,
                "products": safe_json_parse(inter.products_discussed, []),
                "sentiment": inter.sentiment,
                "concerns": inter.concerns_raised,
                "summary": inter.discussion_summary,
                "follow_up_date": str(inter.follow_up_date) if inter.follow_up_date else None,
            })

        nba_prompt = f"""You are an AI sales strategist for a pharmaceutical company.
Analyze this HCP's profile and interaction history, then recommend the next best sales action.

HCP Profile:
- Name: {hcp.name}
- Specialization: {hcp.specialization}
- Hospital: {hcp.hospital}
- Prescribing Level: {hcp.prescribing_level}

Recent Interaction History:
{json.dumps(interaction_history, indent=2)}

Provide your recommendation as JSON:
{{
  "recommended_action": "specific action to take (e.g., 'Schedule in-person visit to present clinical data')",
  "priority": "high/medium/low",
  "reasoning": "brief explanation of why this action is recommended",
  "talking_points": ["list", "of", "suggested", "talking", "points"],
  "materials_to_bring": ["list", "of", "materials", "or", "samples"],
  "suggested_timing": "when to do this (e.g., 'Within 3 days', 'Next week')",
  "engagement_strategy": "brief strategy note"
}}

Return only JSON:"""

        response = llm_smart.invoke(nba_prompt)
        raw_response = response.content.strip()

        json_match = re.search(r'\{[\s\S]*\}', raw_response)
        nba_data = json.loads(json_match.group()) if json_match else {}

        return {
            "success": True,
            "tool": "suggest_next_action",
            "hcp_name": hcp.name,
            "message": f"✅ Next Best Action generated for {hcp.name}",
            "recommendation": nba_data,
        }

    except Exception as e:
        return {"success": False, "error": str(e), "tool": "suggest_next_action"}
    finally:
        db.close()
