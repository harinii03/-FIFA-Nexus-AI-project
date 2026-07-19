import os
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import google.generativeai as genai
import sys
sys.path.append("..")

import models
from database import get_db
from routers.auth import get_current_user

router = APIRouter(prefix="/ai", tags=["ai"])

# Initialize Google Gemini SDK
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# 1. Declare tool schemas for Gemini Function Calling
def deploy_responders(team_type: str, count: int, section: str) -> str:
    """
    Deploy stadium operations personnel to a specific section.
    
    Args:
        team_type: The category of personnel ('security', 'medical', 'volunteer')
        count: The number of responders to dispatch
        section: The target section label (e.g., 'Sector B', 'Stand D')
    """
    return f"Dispatched {count} {team_type} units to {section} successfully."

def redirect_parking(from_lot: str, to_lot: str) -> str:
    """
    Update loop highway signage to redirect incoming vehicles from a full lot to an open lot.
    
    Args:
        from_lot: The congested parking lot name (e.g., 'Parking C')
        to_lot: The alternative parking lot name with capacity (e.g., 'Parking B')
    """
    return f"Signage updated: diversion active from {from_lot} to {to_lot}."

def open_bypass_gate(gate_id: int) -> str:
    """
    Open secondary bypass entry gate to relieve ticket screening queues.
    
    Args:
        gate_id: The ID of the gate to unlock (e.g., 5)
    """
    return f"Bypass Gate {gate_id} unlocked and active."

# Register tools list
stadium_tools = [deploy_responders, redirect_parking, open_bypass_gate]

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    # Enable Gemini to utilize tool calling declarations
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        tools=stadium_tools
    )
else:
    model = None

@router.post("/query")
def query_ai_stadium_copilot(
    prompt: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    telemetry = db.query(models.StadiumTelemetry).order_by(models.StadiumTelemetry.timestamp.desc()).first()
    active_incidents = db.query(models.Incident).filter(models.Incident.status != models.IncidentStatus.RESOLVED).all()
    
    context = ""
    if telemetry:
        context += (
            f"Stadium Capacity Occupied: {telemetry.crowdDensity}%\n"
            f"Parking Lots Full: {telemetry.parkingOccupancy}%\n"
            f"Avg Gate Wait Time: {telemetry.avgEntryGateSeconds} seconds\n"
            f"Avg Food Stall Wait Time: {telemetry.avgFoodQueueSeconds} seconds\n"
            f"Weather: {telemetry.weatherCondition}, {telemetry.temperatureC}°C\n"
        )
    if active_incidents:
        context += "Active incidents reported in the stadium:\n"
        for inc in active_incidents:
            context += f"- Title: {inc.title}, Location: {inc.location}, Severity: {inc.severity}, Status: {inc.status.value}\n"
    else:
        context += "No current incidents, operations are nominal.\n"

    system_role_instruction = (
        f"You are the FIFA World Cup 2026 Stadium Operating System AI (FIFA Nexus OS). "
        f"You are currently assisting a user with the role of '{current_user.role.value}'. "
        f"Generate professional, actionable operational suggestions. Keep the response to 3-5 sentences. "
        f"Focus on mitigating bottlenecks, ensuring safety, and optimizing resources. "
        f"If the situation requires dispatcher deployment, parking redirection, or bypass gate openings, "
        f"you should trigger function calling tools automatically."
    )

    full_prompt = (
        f"{system_role_instruction}\n\n"
        f"CURRENT STADIUM STATE:\n{context}\n\n"
        f"USER REQUEST: {prompt}\n\n"
        f"AI INSIGHT:"
    )

    if model:
        try:
            # Generate content, enabling Gemini to respond with a function call if necessary
            response = model.generate_content(full_prompt)
            
            # Check if Gemini decided to call a function
            function_calls = []
            if response.candidates and response.candidates[0].content.parts:
                for part in response.candidates[0].content.parts:
                    if part.function_call:
                        function_calls.append({
                            "name": part.function_call.name,
                            "args": dict(part.function_call.args)
                        })
            
            return {
                "response": response.text or "Tool call triggered by Gemini.",
                "function_calls": function_calls,
                "powered_by": "Gemini API"
            }
        except Exception as e:
            return {
                "response": generate_local_response(current_user.role.value, prompt, telemetry, active_incidents),
                "powered_by": f"Local Fallback Engine (Gemini request failed: {str(e)})"
            }
    else:
        return {
            "response": generate_local_response(current_user.role.value, prompt, telemetry, active_incidents),
            "function_calls": simulate_local_tool_calling(prompt),
            "powered_by": "Local Expert Rule Engine"
        }

def simulate_local_tool_calling(query: str):
    q = query.lower()
    calls = []
    if "deploy" in q or "squad" in q or "assist" in q or "volunteers" in q:
        calls.append({
            "name": "deploy_responders",
            "args": {"team_type": "volunteer", "count": 5, "section": "Sector B"}
        })
    if "parking" in q or "traffic" in q or "reroute" in q:
        calls.append({
            "name": "redirect_parking",
            "args": {"from_lot": "Parking C", "to_lot": "Parking B"}
        })
    if "gate 5" in q or "open gate" in q:
        calls.append({
            "name": "open_bypass_gate",
            "args": {"gate_id": 5}
        })
    return calls

def generate_local_response(role: str, query: str, telemetry, incidents):
    q = query.lower()
    if "briefing" in q or "status" in q:
        crowd_pct = telemetry.crowdDensity if telemetry else 68.0
        parking_pct = telemetry.parkingOccupancy if telemetry else 74.0
        inc_count = len(incidents) if incidents else 0
        return (
            f"Command Report: Stadium is operating at {crowd_pct}% density. "
            f"Parking lots are {parking_pct}% full. There are {inc_count} active security/medical logs. "
            f"Recommend opening bypass gates and instructing shuttle buses to cycle routes faster."
        )
    elif "crowd" in q or "sector b" in q:
        return (
            f"Crowd Alert: Density around Sector B is peaking. "
            f"Recommendation: Dispatch volunteers to guide arriving crowds to the side turnstiles. "
            f"Broadcast entry suggestions to the fan app to balance crowd distribution."
        )
    elif "incident" in q or "medical" in q:
        if incidents:
            top_inc = incidents[0]
            return (
                f"Incident Summary: We have an active incident '{top_inc.title}' at {top_inc.location}. "
                f"Status: {top_inc.status}. Dispatching emergency support immediately via nearest exit corridor."
            )
        return "Operational status nominal. No medical or security alerts logged in this quad."
    elif "parking" in q or "traffic" in q:
        return (
            "Parking Optimization: Redirect approaching vehicles to Parking Lot B. "
            "Parking Lot C is reaching capacity limit. Signal boards on Loop Road updated."
        )
    else:
        return (
            f"FIFA Nexus OS: Stadium telemetry is operating within acceptable bounds. "
            f"Your active role is {role.upper()}. Recommend keeping standard watch rotations."
        )
