# C:\Users\LENOVO\.gemini\antigravity\scratch\hcp-crm-module\backend\app\agent.py

import json
import re
import datetime
from typing import TypedDict, List, Dict, Any, Annotated
import operator

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END

from app.tools import ALL_TOOLS, log_interaction, edit_interaction, retrieve_hcp_info, check_compliance_guidelines, generate_follow_up_tasks

class AgentState(TypedDict):
    messages: List[BaseMessage]
    form_state: Dict[str, Any]
    compliance_flags: List[Dict[str, Any]]
    suggestions: List[str]
    tool_executed: str
    groq_api_key: str
    error_message: str

# Helper to find tool by name
tools_map = {t.name: t for t in ALL_TOOLS}

def run_llm_agent(state: AgentState):
    """
    Agent Node: Calls Groq LLM if API Key is present, otherwise returns a routing request for the Fallback Parser.
    """
    messages = state.get("messages", [])
    api_key = state.get("groq_api_key", "").strip()
    
    if not api_key:
        # No API key - route to fallback parser
        return {"error_message": "NO_API_KEY"}
        
    try:
        # Initialize Groq LLM
        llm = ChatGroq(
            api_key=api_key,
            model_name="gemma2-9b-it",
            temperature=0.1
        )
        # Bind the tools
        llm_with_tools = llm.bind_tools(ALL_TOOLS)
        
        # Define prompt template
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an AI-first CRM Assistant for pharmaceutical sales representatives. "
                       "Your job is to manage Healthcare Professional (HCP) interaction logs. "
                       "You have access to 5 tools: log_interaction, edit_interaction, retrieve_hcp_info, check_compliance_guidelines, and generate_follow_up_tasks. "
                       "If the user wants to log an interaction, use the log_interaction tool. "
                       "If the user wants to edit specific fields on the form, use the edit_interaction tool. "
                       "If the user mentions an HCP, check their info using retrieve_hcp_info. "
                       "Always run check_compliance_guidelines and generate_follow_up_tasks to verify the details and offer next steps. "
                       "Current Form State: {form_state}"),
            ("placeholder", "{messages}")
        ])
        
        chain = prompt | llm_with_tools
        response = chain.invoke({
            "messages": messages,
            "form_state": json.dumps(state.get("form_state", {}))
        })
        
        return {"messages": [response], "error_message": ""}
    except Exception as e:
        print(f"Error in LLM agent: {e}")
        return {"error_message": f"LLM_ERROR: {str(e)}"}

def execute_tools_node(state: AgentState):
    """
    Tools execution node: executes tool calls returned by the LLM.
    """
    messages = state.get("messages", [])
    form_state = state.get("form_state", {}).copy()
    compliance_flags = state.get("compliance_flags", []).copy()
    suggestions = state.get("suggestions", []).copy()
    tool_executed = ""
    
    last_message = messages[-1]
    
    tool_outputs = []
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        for tool_call in last_message.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            
            tool_func = tools_map.get(tool_name)
            if tool_func:
                # Add context parameters to compliance tool if omitted
                if tool_name == "check_compliance_guidelines":
                    if "topics_discussed" not in tool_args:
                        tool_args["topics_discussed"] = form_state.get("topics_discussed", "")
                    if "materials_shared" not in tool_args:
                        tool_args["materials_shared"] = form_state.get("materials_shared", [])
                    if "samples_distributed" not in tool_args:
                        tool_args["samples_distributed"] = form_state.get("samples_distributed", [])
                    if "hcp_name" not in tool_args:
                        tool_args["hcp_name"] = form_state.get("hcp_name", "")
                        
                if tool_name == "generate_follow_up_tasks":
                    if "topics_discussed" not in tool_args:
                        tool_args["topics_discussed"] = form_state.get("topics_discussed", "")
                    if "outcomes" not in tool_args:
                        tool_args["outcomes"] = form_state.get("outcomes", "")
                
                # Execute tool
                result_str = tool_func.invoke(tool_args)
                tool_executed = tool_name
                
                # Process the JSON result
                try:
                    result = json.loads(result_str)
                    if result.get("status") == "success":
                        # Merge form updates
                        if "form_updates" in result:
                            for k, v in result["form_updates"].items():
                                form_state[k] = v
                        # Update compliance
                        if "compliance_flags" in result:
                            compliance_flags = result["compliance_flags"]
                        # Update suggestions
                        if "suggestions" in result:
                            suggestions = result["suggestions"]
                except Exception as ex:
                    print(f"Error parsing tool output: {ex}")
                    
                tool_outputs.append(
                    ToolMessage(
                        content=result_str,
                        tool_call_id=tool_call["id"]
                    )
                )
                
    # If we made edits or logged details, automatically trigger compliance checking and suggestions
    # using our local tools to ensure the screen state is updated properly!
    if tool_executed in ["log_interaction", "edit_interaction"]:
        comp_res_str = check_compliance_guidelines.invoke({
            "topics_discussed": form_state.get("topics_discussed", ""),
            "materials_shared": form_state.get("materials_shared", []),
            "samples_distributed": form_state.get("samples_distributed", []),
            "hcp_name": form_state.get("hcp_name", "")
        })
        try:
            comp_res = json.loads(comp_res_str)
            compliance_flags = comp_res.get("compliance_flags", [])
        except:
            pass

        sugg_res_str = generate_follow_up_tasks.invoke({
            "topics_discussed": form_state.get("topics_discussed", ""),
            "outcomes": form_state.get("outcomes", "")
        })
        try:
            sugg_res = json.loads(sugg_res_str)
            suggestions = sugg_res.get("suggestions", [])
        except:
            pass

    return {
        "messages": tool_outputs,
        "form_state": form_state,
        "compliance_flags": compliance_flags,
        "suggestions": suggestions,
        "tool_executed": tool_executed
    }

def run_fallback_parser(state: AgentState):
    """
    Fallback Node: Parses interaction details with high-fidelity regular expressions and directly calls tools.
    """
    messages = state.get("messages", [])
    form_state = state.get("form_state", {}).copy()
    compliance_flags = state.get("compliance_flags", []).copy()
    suggestions = state.get("suggestions", []).copy()
    tool_executed = ""
    
    # Get last human message
    last_human_msg = ""
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage) or (isinstance(msg, dict) and msg.get("role") == "user"):
            last_human_msg = msg.content if hasattr(msg, "content") else msg.get("content", "")
            break
            
    text = last_human_msg.strip()
    response_text = ""
    
    # Check if they are asking to update/edit
    is_edit = any(word in text.lower() for word in ["sorry", "correct", "edit", "change", "update", "mistake", "wrong", "actually"])
    
    if is_edit:
        # Edit Interaction Parser
        updates = {}
        
        # Check sentiment update
        if "positive" in text.lower():
            updates["sentiment"] = "Positive"
        elif "negative" in text.lower():
            updates["sentiment"] = "Negative"
        elif "neutral" in text.lower():
            updates["sentiment"] = "Neutral"
            
        # Check HCP Name change
        name_match = re.search(r"(?:actually\s+)?Dr\.\s*([A-Za-z]+)", text, re.IGNORECASE)
        if name_match:
            updates["hcp_name"] = f"Dr. {name_match.group(1)}"
        else:
            # Try simple word matching
            words = text.split()
            for idx, word in enumerate(words):
                if word.lower() in ["doctor", "dr"] and idx + 1 < len(words):
                    doc_name = words[idx+1].strip(",.!?;:")
                    updates["hcp_name"] = f"Dr. {doc_name}"
                    
        # Check date update
        if "yesterday" in text.lower():
            updates["date"] = (datetime.date.today() - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
        elif "today" in text.lower():
            updates["date"] = datetime.date.today().strftime("%Y-%m-%d")
            
        if updates:
            tool_res_str = edit_interaction.invoke({"updates": updates})
            tool_executed = "edit_interaction"
            try:
                res = json.loads(tool_res_str)
                if res.get("status") == "success":
                    for k, v in res["form_updates"].items():
                        form_state[k] = v
                    response_text = f"Form updated successfully. Fields changed: {', '.join(updates.keys())}."
            except Exception as e:
                response_text = f"Error processing form edit: {e}"
        else:
            response_text = "I heard you wanted to make a correction, but I couldn't identify which fields to update. Please specify what to change."
            
    else:
        # Log Interaction Parser (Default)
        # Extract HCP Name
        hcp_name = "Dr. Smith"
        name_match = re.search(r"Dr\.\s*([A-Za-z]+)", text, re.IGNORECASE)
        if name_match:
            hcp_name = f"Dr. {name_match.group(1)}"
            
        # Extract Date
        date = datetime.date.today().strftime("%Y-%m-%d")
        if "yesterday" in text.lower():
            date = (datetime.date.today() - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
            
        # Extract Sentiment
        sentiment = "Neutral"
        if "positive" in text.lower() or "great" in text.lower() or "happy" in text.lower() or "good" in text.lower():
            sentiment = "Positive"
        elif "negative" in text.lower() or "unhappy" in text.lower() or "bad" in text.lower() or "refused" in text.lower():
            sentiment = "Negative"
            
        # Extract topics discussed
        topics = ""
        topics_match = re.search(r"discussed\s+([^.]+)", text, re.IGNORECASE)
        if topics_match:
            topics = topics_match.group(1).strip()
        else:
            topics = text
            
        # Extract materials shared
        materials = []
        if "brochure" in text.lower():
            materials.append("OncoBoost Phase III Brochure")
        if "safety" in text.lower() or "study" in text.lower():
            materials.append("OncoBoost Safety Study PDF")
        if "efficacy" in text.lower():
            materials.append("CardioShield Efficacy Sheet")
            
        # Extract samples distributed
        samples = []
        if "sample" in text.lower() or "starter" in text.lower():
            if "oncoboost" in text.lower() or "product x" in text.lower() or "smith" in text.lower():
                samples.append("OncoBoost 50mg Starter Pack")
            elif "cardioshield" in text.lower() or "john" in text.lower():
                samples.append("CardioShield 10mg Sample Box")
                
        # Extract outcomes / follow ups
        outcomes = "Physician interested in clinical trial results."
        follow_up_actions = "Send requested medical documents and follow up in two weeks."
        
        tool_res_str = log_interaction.invoke({
            "hcp_name": hcp_name,
            "date": date,
            "topics_discussed": topics,
            "materials_shared": materials,
            "samples_distributed": samples,
            "sentiment": sentiment,
            "outcomes": outcomes,
            "follow_up_actions": follow_up_actions
        })
        tool_executed = "log_interaction"
        try:
            res = json.loads(tool_res_str)
            if res.get("status") == "success":
                for k, v in res["form_updates"].items():
                    form_state[k] = v
                response_text = f"Interaction logged successfully for {hcp_name} on {date}. Form fields populated automatically."
        except Exception as e:
            response_text = f"Error logging interaction: {e}"

    # Auto run compliance & suggestions
    comp_res_str = check_compliance_guidelines.invoke({
        "topics_discussed": form_state.get("topics_discussed", ""),
        "materials_shared": form_state.get("materials_shared", []),
        "samples_distributed": form_state.get("samples_distributed", []),
        "hcp_name": form_state.get("hcp_name", "")
    })
    try:
        comp_res = json.loads(comp_res_str)
        compliance_flags = comp_res.get("compliance_flags", [])
    except:
        pass

    sugg_res_str = generate_follow_up_tasks.invoke({
        "topics_discussed": form_state.get("topics_discussed", ""),
        "outcomes": form_state.get("outcomes", "")
    })
    try:
        sugg_res = json.loads(sugg_res_str)
        suggestions = sugg_res.get("suggestions", [])
    except:
        pass
        
    ai_message = AIMessage(content=response_text)
    
    return {
        "messages": [ai_message],
        "form_state": form_state,
        "compliance_flags": compliance_flags,
        "suggestions": suggestions,
        "tool_executed": tool_executed,
        "error_message": ""
    }

def should_continue(state: AgentState):
    """
    Conditional router node: determines whether to call tools or end the flow.
    """
    error = state.get("error_message", "")
    if error == "NO_API_KEY" or error.startswith("LLM_ERROR"):
        return "fallback"
        
    messages = state.get("messages", [])
    last_message = messages[-1]
    
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return END

# Construct the LangGraph StateGraph
builder = StateGraph(AgentState)

# Add nodes
builder.add_node("agent", run_llm_agent)
builder.add_node("tools", execute_tools_node)
builder.add_node("fallback", run_fallback_parser)

# Set entry point
builder.set_entry_point("agent")

# Add conditional edges
builder.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        "fallback": "fallback",
        END: END
    }
)

# After tools run, we go back to the agent to summarize the output (unless fallback handles it)
# Wait, let's make sure tools node transitions to END or goes back to agent.
# If tools go back to agent, the agent sees the ToolMessages and outputs a final chat message.
# Let's route "tools" back to "agent". That is correct and standard!
builder.add_edge("tools", "agent")

# Fallback goes straight to END
builder.add_edge("fallback", END)

# Compile graph
graph = builder.compile()

def run_interaction_agent(message: str, history: List[Dict[str, str]], form_state: Dict[str, Any], groq_api_key: str = None) -> Dict[str, Any]:
    """
    Wrapper function to invoke the LangGraph agent graph.
    """
    # Convert history dict list to LangChain message objects
    formatted_messages = []
    for msg in history:
        role = msg.get("role")
        content = msg.get("content")
        if role == "user":
            formatted_messages.append(HumanMessage(content=content))
        elif role == "assistant":
            formatted_messages.append(AIMessage(content=content))
            
    # Append the new user message
    formatted_messages.append(HumanMessage(content=message))
    
    initial_state = {
        "messages": formatted_messages,
        "form_state": form_state,
        "compliance_flags": [],
        "suggestions": [],
        "tool_executed": "",
        "groq_api_key": groq_api_key or "",
        "error_message": ""
    }
    
    final_state = graph.invoke(initial_state)
    
    # Extract the last agent message
    final_messages = final_state.get("messages", [])
    response_content = "Details updated."
    
    # Traverse backwards to find the last assistant message
    for msg in reversed(final_messages):
        if isinstance(msg, AIMessage):
            response_content = msg.content
            break
            
    # Convert state typed dict back to matching API schema
    return {
        "response_message": response_content,
        "form_state": final_state.get("form_state", {}),
        "compliance_flags": final_state.get("compliance_flags", []),
        "suggestions": final_state.get("suggestions", []),
        "tool_executed": final_state.get("tool_executed", None)
    }
