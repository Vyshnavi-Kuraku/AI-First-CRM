// C:\Users\LENOVO\.gemini\antigravity\scratch\hcp-crm-module\frontend\src\store\formSlice.js

import { createSlice } from '@reduxjs/toolkit';

const initialFormState = {
  hcp_name: '',
  interaction_type: 'Meeting',
  date: '',
  time: '',
  attendees: [],
  topics_discussed: '',
  materials_shared: [],
  samples_distributed: [],
  sentiment: 'Neutral',
  outcomes: '',
  follow_up_actions: '',
};

const getInitialApiKey = () => {
  try {
    return localStorage.getItem('groq_api_key') || '';
  } catch (e) {
    return '';
  }
};

const formSlice = createSlice({
  name: 'form',
  initialState: {
    formState: initialFormState,
    chatHistory: [
      {
        role: 'assistant',
        content: "Hello! I am your AI CRM Assistant. You can describe your interaction with a Healthcare Professional in natural language, and I will populate the form on the left for you. E.g., 'Met with Dr. Smith today and discussed product efficacy, positive sentiment, shared brochure.'",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }
    ],
    complianceFlags: [],
    suggestions: [
      "Schedule follow-up meeting in 2 weeks",
      "Send OncoBoost Phase III PDF",
      "Add Dr. Sharma to advisory board invite list"
    ],
    isThinking: false,
    toolExecuted: null,
    groqApiKey: getInitialApiKey(),
  },
  reducers: {
    updateFormField: (state, action) => {
      const { field, value } = action.payload;
      state.formState[field] = value;
    },
    addMessage: (state, action) => {
      const { role, content } = action.payload;
      state.chatHistory.push({
        role,
        content,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      });
    },
    setFormState: (state, action) => {
      state.formState = { ...state.formState, ...action.payload };
    },
    setComplianceFlags: (state, action) => {
      state.complianceFlags = action.payload;
    },
    setSuggestions: (state, action) => {
      state.suggestions = action.payload;
    },
    setThinking: (state, action) => {
      state.isThinking = action.payload;
    },
    setToolExecuted: (state, action) => {
      state.toolExecuted = action.payload;
    },
    setGroqApiKey: (state, action) => {
      state.groqApiKey = action.payload;
      try {
        localStorage.setItem('groq_api_key', action.payload);
      } catch (e) {
        console.error("Failed to save API key to localStorage", e);
      }
    },
    resetForm: (state) => {
      state.formState = initialFormState;
      state.complianceFlags = [];
      state.toolExecuted = null;
    }
  }
});

export const {
  updateFormField,
  addMessage,
  setFormState,
  setComplianceFlags,
  setSuggestions,
  setThinking,
  setToolExecuted,
  setGroqApiKey,
  resetForm
} = formSlice.actions;

export default formSlice.reducer;
