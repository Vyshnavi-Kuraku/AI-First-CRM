# C:\Users\LENOVO\.gemini\antigravity\scratch\hcp-crm-module\backend\app\main.py

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List

from app.models import ChatRequest, ChatResponse, FormState
from app.agent import run_interaction_agent
from app.database import MOCK_HCPS, MOCK_MATERIALS, MOCK_SAMPLES, search_hcp

app = FastAPI(title="AI-First CRM HCP Module Backend")

# Enable CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "HCP CRM Interaction API is running"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        # Convert request history to a list of dicts for agent usage
        history_dicts = [{"role": msg.role, "content": msg.content} for msg in request.history]
        
        # Convert Pydantic FormState to dictionary
        form_dict = request.form_state.dict()
        
        # Run the LangGraph workflow
        result = run_interaction_agent(
            message=request.message,
            history=history_dicts,
            form_state=form_dict,
            groq_api_key=request.groq_api_key
        )
        
        # Build Response
        response = ChatResponse(
            response_message=result["response_message"],
            form_state=FormState(**result["form_state"]),
            compliance_flags=result["compliance_flags"],
            suggestions=result["suggestions"],
            tool_executed=result.get("tool_executed")
        )
        return response
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/hcp/search")
async def search_hcp_endpoint(q: str = ""):
    results = search_hcp(q)
    return results

@app.get("/api/hcp/all")
async def get_all_hcps():
    return MOCK_HCPS

@app.get("/api/materials")
async def get_materials():
    return MOCK_MATERIALS

@app.get("/api/samples")
async def get_samples():
    return MOCK_SAMPLES
