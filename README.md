# AI-First CRM HCP Module – Log Interaction Screen

This project is a high-fidelity replica and implementation of the **Log HCP Interaction Screen**, featuring a split-screen layout. The left side displays the **Interaction Details form**, while the right side houses the **AI Assistant Chat panel**. 

Following the "AI-first" paradigm, the form is designed to be controlled dynamically by the AI Assistant on the right through conversational natural language prompts, invoking LangGraph tools to populate and update fields instead of manual text inputs.

---

## 🛠️ Technology Stack

- **Frontend**: React (Vite-based), Redux Toolkit (for global state management), Vanilla CSS, and Lucide React (for UI icons). Styled strictly with the **Google Inter** font.
- **Backend**: Python 3.14 + FastAPI + Uvicorn server.
- **AI Agent Framework**: LangGraph (StateGraph) for managing stateful conversational routing.
- **LLM Engine**: Groq's `gemma2-9b-it` model (with an integrated high-fidelity local simulator fallback for out-of-the-box usage when no API key is specified).

---

## 📐 Project Structure

```
hcp-crm-module/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI endpoints, middleware & server
│   │   ├── agent.py           # LangGraph StateGraph, agent/fallback nodes, and routing
│   │   ├── tools.py           # Implementation of the 5 LangGraph tools
│   │   ├── models.py          # Pydantic schemas (form state, chat records, APIs)
│   │   └── database.py        # Mock database for HCP lookup and compliance checks
│   ├── requirements.txt       # Python backend dependencies
│   ├── run.py                 # Startup script for Uvicorn
│   └── test_api.py            # Automated API integration test script
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatPanel.jsx       # AI Assistant chat log, prompts, and key settings
│   │   │   ├── FormPanel.jsx       # Left-side form with searchable details
│   │   │   └── ComplianceAlert.jsx # Floating alerts displaying safety warnings
│   │   ├── store/
│   │   │   ├── index.js            # Redux store configuration
│   │   │   └── formSlice.js        # Form values, messages, and configurations
│   │   ├── App.jsx                 # Coordinating layout
│   │   ├── App.css                 # Custom premium CSS styling (Inter, glassmorphism)
│   │   └── main.jsx                # React root mount point
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
└── README.md
```

---

## 🤖 The 5 LangGraph Tools

We have implemented the following tools under `app/tools.py` using LangChain `@tool` decorators:

1. **`log_interaction`** (Mandatory): Takes extracted conversation details (HCP name, date, topic discussed, sentiment, materials/samples) and populates the form state. Auto-resolves "today" to current system date and checks database matches.
2. **`edit_interaction`** (Mandatory): Target-modifies specific form fields based on corrections (e.g. sentiment mistake, spelling errors) while preserving all other field data intact.
3. **`retrieve_hcp_info`**: Queries the CRM database to check if the doctor is active, matches their workplace location, lists their aligned products, and automatically populates details.
4. **`check_compliance_guidelines`**: Assesses compliance safety. Alerts on off-label topic discussion (e.g. pediatric claims for adult drugs), restricted doctor sample suspensions, or sample limits (PhRMA code check).
5. **`generate_follow_up_tasks`**: Suggests calendar follow-ups based on discussion (e.g., sending safety brochures or inviting physicians to cardiology events) which populate clickable suggestions.

---

## 🚀 Running the Application

### Prerequisites
- Node.js & NPM
- Python 3.10+

### Step 1: Start Python Backend
1. Open a terminal, go to the `backend` folder:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the FastAPI server:
   ```bash
   python run.py
   ```
   *The backend starts at `http://127.0.0.1:8000`.*

### Step 2: Start React Frontend
1. Open a new terminal, go to the `frontend` folder:
   ```bash
   cd frontend
   ```
2. Install npm packages:
   ```bash
   npm install
   ```
3. Start the dev server:
   ```bash
   npm run dev -- --port 3000
   ```
   *Open your browser and navigate to `http://localhost:3000` to view the screen.*

---

## 🧪 Interactive Testing Scenarios

Once the app is running in your browser:

### Scenario A: Log a New Interaction
1. Type this prompt into the assistant chat input bar:
   > *"Today I met with Dr. Smith and discussed Product X efficiency. The sentiment was positive, and I shared the brochures."*
2. Click **Log**.
3. **Observation**: The left form is automatically populated. The HCP Name is set to `Dr. Smith`, the Date becomes today's date, Sentiment is set to `Positive`, and `OncoBoost Phase III Brochure` is added to Materials Shared. The assistant suggests follow-up actions below the form.

### Scenario B: Update/Edit the Fields
1. In the same chat, type a correction:
   > *"Sorry, the name was actually Dr. John, and the sentiment was negative."*
2. Click **Log**.
3. **Observation**: The form's HCP Name changes to `Dr. John` and the sentiment radio selector toggles to `Negative`. Other fields (topics, date, materials shared) **remain exactly as they were**.

### Scenario C: Toggle Follow-up Actions
1. At the bottom of the left form, look at the **AI Suggested Follow-ups** section.
2. Click on **"+ Send OncoBoost Phase III PDF"**.
3. **Observation**: The suggestion's tag changes to **"–"** and it automatically appends to the "Follow-up Actions" textarea. Clicking it again removes it.
