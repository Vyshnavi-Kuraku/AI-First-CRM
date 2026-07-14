# C:\Users\LENOVO\.gemini\antigravity\scratch\hcp-crm-module\backend\test_api.py

import requests
import json

BASE_URL = "http://127.0.0.1:8000/api/chat"

def print_result(step, title, data):
    print(f"\n==================== STEP {step}: {title} ====================")
    print(f"Assistant Response: {data.get('response_message')}")
    print(f"Tool Executed: {data.get('tool_executed')}")
    print("Form State:")
    print(json.dumps(data.get('form_state'), indent=2))
    print("Compliance Flags:")
    print(json.dumps(data.get('compliance_flags'), indent=2))
    print("AI Suggestions:")
    print(json.dumps(data.get('suggestions'), indent=2))

def run_tests():
    # Initial state
    history = []
    form_state = {
        "hcp_name": "",
        "interaction_type": "Meeting",
        "date": "",
        "time": "",
        "attendees": [],
        "topics_discussed": "",
        "materials_shared": [],
        "samples_distributed": [],
        "sentiment": "Neutral",
        "outcomes": "",
        "follow_up_actions": ""
    }

    # Step 1: Log interaction
    prompt_1 = "Today I met with Dr. Smith and discussed Product X efficiency. The sentiment was positive, and I shared the brochures."
    print(f"\nSending Prompt 1: '{prompt_1}'")
    
    payload_1 = {
        "message": prompt_1,
        "history": history,
        "form_state": form_state,
        "groq_api_key": None  # Using high-fidelity fallback simulator
    }
    
    response = requests.post(BASE_URL, json=payload_1)
    if response.status_code != 200:
        print(f"Error: {response.text}")
        return
        
    res_data_1 = response.json()
    print_result(1, "Log Interaction (Dr. Smith)", res_data_1)

    # Update history and form state for next turn
    history.append({"role": "user", "content": prompt_1})
    history.append({"role": "assistant", "content": res_data_1.get("response_message")})
    current_form_state = res_data_1.get("form_state")

    # Step 2: Edit interaction
    prompt_2 = "Sorry, the name was actually Dr. John, and the sentiment was negative."
    print(f"\nSending Prompt 2: '{prompt_2}'")
    
    payload_2 = {
        "message": prompt_2,
        "history": history,
        "form_state": current_form_state,
        "groq_api_key": None
    }
    
    response = requests.post(BASE_URL, json=payload_2)
    if response.status_code != 200:
        print(f"Error: {response.text}")
        return
        
    res_data_2 = response.json()
    print_result(2, "Edit Interaction (Dr. John, Sentiment Negative)", res_data_2)

if __name__ == "__main__":
    run_tests()
