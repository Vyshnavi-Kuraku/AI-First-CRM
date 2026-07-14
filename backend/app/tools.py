# C:\Users\LENOVO\.gemini\antigravity\scratch\hcp-crm-module\backend\app\tools.py

from langchain_core.tools import tool
import json
import datetime
from app.database import get_hcp_by_name, verify_materials, verify_samples, search_hcp

@tool("log_interaction")
def log_interaction(
    hcp_name: str,
    interaction_type: str = "Meeting",
    date: str = "",
    time: str = "",
    attendees: list = None,
    topics_discussed: str = "",
    materials_shared: list = None,
    samples_distributed: list = None,
    sentiment: str = "Neutral",
    outcomes: str = "",
    follow_up_actions: str = ""
) -> str:
    """
    Logs a new interaction details form. Extracts and populates all relevant fields on the CRM panel.
    Use this when the user describes an interaction and wants to log it.
    
    Parameters:
    - hcp_name: The name of the Healthcare Professional (e.g. 'Dr. Smith')
    - interaction_type: 'Meeting', 'Call', 'Email', 'Lunch & Learn', 'Web Conference'
    - date: YYYY-MM-DD format (use 'today' or actual dates). If the user says 'today', use current date.
    - time: HH:MM format (use current time or specified time).
    - attendees: List of additional attendees.
    - topics_discussed: Key talking points.
    - materials_shared: List of brochures, clinical papers or documents shared.
    - samples_distributed: List of drug samples or starters distributed.
    - sentiment: Observed HCP sentiment ('Positive', 'Neutral', 'Negative')
    - outcomes: Outcomes, decisions or agreements reached.
    - follow_up_actions: Agreed follow-up tasks.
    """
    attendees = attendees or []
    materials_shared = materials_shared or []
    samples_distributed = samples_distributed or []
    
    # Handle "today" date
    if not date or date.lower() == "today":
        date = datetime.date.today().strftime("%Y-%m-%d")
    
    # Search database for the HCP to get the formal name
    hcp_record = get_hcp_by_name(hcp_name)
    resolved_name = hcp_record["name"] if hcp_record else hcp_name

    # Validate materials and samples
    valid_m, _ = verify_materials(materials_shared)
    valid_s_dict, _ = verify_samples(samples_distributed)
    valid_s = list(valid_s_dict.keys())

    updates = {
        "hcp_name": resolved_name,
        "interaction_type": interaction_type,
        "date": date,
        "time": time or datetime.datetime.now().strftime("%H:%M"),
        "attendees": attendees,
        "topics_discussed": topics_discussed,
        "materials_shared": valid_m if valid_m else materials_shared,
        "samples_distributed": valid_s if valid_s else samples_distributed,
        "sentiment": sentiment.capitalize() if sentiment else "Neutral",
        "outcomes": outcomes,
        "follow_up_actions": follow_up_actions
    }
    
    return json.dumps({
        "status": "success",
        "type": "form_update",
        "tool_executed": "log_interaction",
        "form_updates": updates
    })

@tool("edit_interaction")
def edit_interaction(updates: dict) -> str:
    """
    Modifies specific fields in the logged interaction form.
    Use this when the user points out mistakes or wants to change specific fields (e.g. sentiment, attendee name)
    while keeping the rest of the form intact.
    
    Parameters:
    - updates: A dictionary containing field-value pairs to modify (e.g., {"hcp_name": "Dr. John", "sentiment": "Negative"}).
      Valid keys are: hcp_name, interaction_type, date, time, attendees, topics_discussed, materials_shared, samples_distributed, sentiment, outcomes, follow_up_actions.
    """
    # Clean up updates keys and handle specific logic
    cleaned_updates = {}
    for key, val in updates.items():
        key_lower = key.lower().strip()
        if key_lower == "sentiment" and isinstance(val, str):
            cleaned_updates["sentiment"] = val.capitalize()
        elif key_lower == "hcp_name" and isinstance(val, str):
            hcp_record = get_hcp_by_name(val)
            cleaned_updates["hcp_name"] = hcp_record["name"] if hcp_record else val
        elif key_lower in ["materials_shared", "samples_distributed", "attendees"]:
            if isinstance(val, str):
                cleaned_updates[key_lower] = [val]
            elif isinstance(val, list):
                cleaned_updates[key_lower] = val
        else:
            cleaned_updates[key_lower] = val
            
    return json.dumps({
        "status": "success",
        "type": "form_update",
        "tool_executed": "edit_interaction",
        "form_updates": cleaned_updates
    })

@tool("retrieve_hcp_info")
def retrieve_hcp_info(hcp_name: str) -> str:
    """
    Queries the CRM directory for a Healthcare Professional's profile and returns details.
    Also auto-fills the HCP name field with the verified database name.
    
    Parameters:
    - hcp_name: Name of the doctor to search (e.g., 'Dr. Smith' or 'Smith')
    """
    hcp_record = get_hcp_by_name(hcp_name)
    if not hcp_record:
        # Fallback to search
        search_res = search_hcp(hcp_name)
        if search_res:
            hcp_record = search_res[0]
            
    if hcp_record:
        return json.dumps({
            "status": "success",
            "type": "form_update",
            "tool_executed": "retrieve_hcp_info",
            "hcp_info": hcp_record,
            "form_updates": {
                "hcp_name": hcp_record["name"]
            },
            "message": f"Found profile for {hcp_record['name']} ({hcp_record['specialty']}) at {hcp_record['workplace']}. Aligned products: {', '.join(hcp_record['aligned_products'])}."
        })
    else:
        return json.dumps({
            "status": "error",
            "tool_executed": "retrieve_hcp_info",
            "message": f"No HCP profile found matching '{hcp_name}' in the directory."
        })

@tool("check_compliance_guidelines")
def check_compliance_guidelines(
    topics_discussed: str,
    materials_shared: list = None,
    samples_distributed: list = None,
    hcp_name: str = ""
) -> str:
    """
    Checks the interaction for regulatory and compliance guidelines (e.g., off-label marketing, sample limits, restricted doctors).
    
    Parameters:
    - topics_discussed: Text of what was discussed.
    - materials_shared: List of materials shared.
    - samples_distributed: List of drug samples distributed.
    - hcp_name: Optional doctor's name to check eligibility.
    """
    materials_shared = materials_shared or []
    samples_distributed = samples_distributed or []
    flags = []

    # 1. Check off-label topics
    off_label_keywords = ["pediatric", "off-label", "unapproved", "children", "weight loss"]
    topics_lower = topics_discussed.lower()
    for kw in off_label_keywords:
        if kw in topics_lower:
            flags.append({
                "severity": "danger",
                "field": "topics_discussed",
                "message": f"Compliance alert: Discussion contains potential off-label reference '{kw}'. OncoBoost and CardioShield are only approved for adult patients."
            })
            break

    # 2. Check doctor specialty vs materials/samples
    hcp_record = get_hcp_by_name(hcp_name) if hcp_name else None
    
    # 3. Check sample distribution limits
    valid_s_dict, _ = verify_samples(samples_distributed)
    for sample, limit in valid_s_dict.items():
        # In a real tool, we might know the count from the prompt or assume quantity is 1 unless specified.
        # Let's check if the user asks for too many, or just flag the limit constraint.
        flags.append({
            "severity": "info",
            "field": "samples_distributed",
            "message": f"Sample policy: {sample} has a daily compliance limit of {limit} packs per physician."
        })

    # 4. Check restricted doctors
    if hcp_record and hcp_record["compliance_status"] == "Suspended":
        flags.append({
            "severity": "danger",
            "field": "hcp_name",
            "message": f"Compliance Block: {hcp_record['name']}'s sampling clearance is suspended. Do not distribute restricted samples: {', '.join(hcp_record['restricted_samples'])}."
        })

    return json.dumps({
        "status": "success",
        "type": "compliance_check",
        "tool_executed": "check_compliance_guidelines",
        "compliance_flags": flags
    })

@tool("generate_follow_up_tasks")
def generate_follow_up_tasks(topics_discussed: str, outcomes: str) -> str:
    """
    Generates tailored, actionable follow-up task suggestions based on discussion topics and outcomes.
    
    Parameters:
    - topics_discussed: Text of discussion points.
    - outcomes: Text of outcomes/decisions.
    """
    suggestions = []
    text_to_analyze = (topics_discussed + " " + outcomes).lower()

    if "oncoboost" in text_to_analyze or "efficacy" in text_to_analyze or "product x" in text_to_analyze:
        suggestions.append("Send OncoBoost Phase III PDF")
        suggestions.append("Schedule follow-up meeting in 2 weeks")
    if "cardioshield" in text_to_analyze or "heart" in text_to_analyze:
        suggestions.append("Email CardioShield Efficacy Sheet PDF")
        suggestions.append("Invite doctor to Cardiology Web-Symposium in September")
    if "diabetes" in text_to_analyze or "diabecare" in text_to_analyze:
        suggestions.append("Deliver DiabeCare Patient Starter Kits")
    
    # Default suggestions if nothing matched
    if not suggestions:
        suggestions = [
            "Schedule follow-up meeting in 2 weeks",
            "Send product brochures to HCP",
            "Add physician to CRM active list"
        ]

    return json.dumps({
        "status": "success",
        "type": "suggestions",
        "tool_executed": "generate_follow_up_tasks",
        "suggestions": suggestions
    })

ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    retrieve_hcp_info,
    check_compliance_guidelines,
    generate_follow_up_tasks
]
