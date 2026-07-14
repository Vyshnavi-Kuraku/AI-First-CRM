from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class FormState(BaseModel):
    hcp_name: str = Field(default="", description="The name of the Healthcare Professional")
    interaction_type: str = Field(default="Meeting", description="Type of interaction: Meeting, Call, Email, Lunch & Learn, Web Conference")
    date: str = Field(default="", description="Date of the interaction (YYYY-MM-DD)")
    time: str = Field(default="", description="Time of the interaction (HH:MM)")
    attendees: List[str] = Field(default_factory=list, description="List of attendees present")
    topics_discussed: str = Field(default="", description="Key discussion topics or summary")
    materials_shared: List[str] = Field(default_factory=list, description="Scientific or marketing materials shared (e.g. brochures, studies)")
    samples_distributed: List[str] = Field(default_factory=list, description="Product samples distributed to the HCP")
    sentiment: str = Field(default="Neutral", description="Observed or inferred HCP sentiment: Positive, Neutral, Negative")
    outcomes: str = Field(default="", description="Key outcomes or agreements from the interaction")
    follow_up_actions: str = Field(default="", description="Next steps, actions, or tasks agreed upon")

class ChatMessage(BaseModel):
    role: str = Field(..., description="Role of the speaker: user or assistant")
    content: str = Field(..., description="Content of the message")
    timestamp: Optional[str] = None

class ChatRequest(BaseModel):
    message: str = Field(..., description="The user's chat input")
    history: List[ChatMessage] = Field(default_factory=list, description="Previous messages in the chat history")
    form_state: FormState = Field(..., description="The current state of the left form")
    groq_api_key: Optional[str] = Field(None, description="Groq API Key passed from the frontend client")

class ComplianceFlag(BaseModel):
    severity: str = Field(..., description="Severity of compliance issue: warning, info, danger")
    message: str = Field(..., description="Compliance feedback description")
    field: str = Field(..., description="The field this compliance flag applies to")

class ChatResponse(BaseModel):
    response_message: str = Field(..., description="Assistant's chat response")
    form_state: FormState = Field(..., description="Updated CRM form state after tool execution")
    compliance_flags: List[ComplianceFlag] = Field(default_factory=list, description="Compliance feedback triggered by the interaction state")
    suggestions: List[str] = Field(default_factory=list, description="AI suggested follow-ups")
    tool_executed: Optional[str] = Field(None, description="Name of the tool executed, if any")
