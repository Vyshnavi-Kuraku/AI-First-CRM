// C:\Users\LENOVO\.gemini\antigravity\scratch\hcp-crm-module\frontend\src\components\ChatPanel.jsx

import React, { useState, useRef, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { addMessage, setFormState, setComplianceFlags, setSuggestions, setThinking, setToolExecuted, setGroqApiKey } from '../store/formSlice';
import { MessageSquare, Send, Key, Sparkles, CheckCircle, RefreshCw, HelpCircle } from 'lucide-react';

const ChatPanel = () => {
  const chatHistory = useSelector((state) => state.form.chatHistory);
  const formState = useSelector((state) => state.form.formState);
  const isThinking = useSelector((state) => state.form.isThinking);
  const groqApiKey = useSelector((state) => state.form.groqApiKey);
  
  const dispatch = useDispatch();
  const [inputText, setInputText] = useState('');
  const [showKeyInput, setShowKeyInput] = useState(false);
  const [tempKey, setTempKey] = useState(groqApiKey);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory, isThinking]);

  const handleSaveKey = () => {
    dispatch(setGroqApiKey(tempKey));
    setShowKeyInput(false);
    dispatch(addMessage({
      role: 'assistant',
      content: tempKey.trim() 
        ? "API Key saved successfully! I am now using Groq's gemma2-9b-it model to parse and control the form." 
        : "API Key cleared. I will run in Fallback Mode using local parsing rules to populate the form."
    }));
  };

  const handleSend = async (e) => {
    if (e) e.preventDefault();
    if (!inputText.trim()) return;

    const userPrompt = inputText.trim();
    setInputText('');

    // Add user message to history
    dispatch(addMessage({ role: 'user', content: userPrompt }));
    dispatch(setThinking(true));
    dispatch(setToolExecuted(null));

    try {
      // Build request body matching ChatRequest model
      const historyPayload = chatHistory.map(msg => ({
        role: msg.role,
        content: msg.content
      }));

      const response = await fetch('http://127.0.0.1:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: userPrompt,
          history: historyPayload,
          form_state: formState,
          groq_api_key: groqApiKey || null
        }),
      });

      if (!response.ok) {
        throw new Error(`Server returned status ${response.status}`);
      }

      const data = await response.json();
      
      // Update form state
      dispatch(setFormState(data.form_state));
      // Update compliance
      dispatch(setComplianceFlags(data.compliance_flags));
      // Update suggestions
      dispatch(setSuggestions(data.suggestions));
      // Update active tool executed
      if (data.tool_executed) {
        dispatch(setToolExecuted(data.tool_executed));
      }
      
      // Add assistant response to history
      dispatch(addMessage({ role: 'assistant', content: data.response_message }));

    } catch (error) {
      console.error("Error communicating with AI Assistant", error);
      dispatch(addMessage({
        role: 'assistant',
        content: `Error: Could not process request. Ensure the backend FastAPI server is running. (${error.message})`
      }));
    } finally {
      dispatch(setThinking(false));
    }
  };

  // Helper to pre-populate chat with prompt examples
  const handleUseExample = (text) => {
    setInputText(text);
  };

  return (
    <div className="chat-panel">
      {/* Header */}
      <div className="chat-header">
        <div className="chat-header-info">
          <div className="avatar">
            <Sparkles size={16} className="sparkle-icon" />
          </div>
          <div>
            <h3>AI Assistant</h3>
            <p>Log interaction via chat</p>
          </div>
        </div>
        <button 
          className={`key-toggle-btn ${groqApiKey ? 'active' : ''}`}
          onClick={() => setShowKeyInput(!showKeyInput)}
          title="Configure API Key"
        >
          <Key size={16} />
        </button>
      </div>

      {/* Key input card */}
      {showKeyInput && (
        <div className="key-input-card">
          <label>Groq API Key (Optional)</label>
          <p className="key-help">Provide a key to use the gemma2-9b-it model. If left blank, local agent simulation is used.</p>
          <div className="key-input-row">
            <input
              type="password"
              placeholder="Paste Groq API Key..."
              value={tempKey}
              onChange={(e) => setTempKey(e.target.value)}
              className="key-input"
            />
            <button className="save-key-btn" onClick={handleSaveKey}>Save</button>
          </div>
        </div>
      )}

      {/* Chat Messages */}
      <div className="chat-history">
        {/* Help Bubble (matching screenshot) */}
        <div className="chat-card-help">
          <HelpCircle size={16} className="help-icon" />
          <p>
            Log interaction details here (e.g., 
            <span className="clickable-prompt" onClick={() => handleUseExample("Today I met with Dr. Smith and discussed Product X efficiency. The sentiment was positive, and I shared the brochures.")}> "Met with Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure"</span>) or ask for help.
          </p>
        </div>

        {chatHistory.map((msg, idx) => (
          <div key={idx} className={`chat-message ${msg.role}`}>
            <div className="message-bubble">
              <p>{msg.content}</p>
              <span className="timestamp">{msg.timestamp}</span>
            </div>
          </div>
        ))}

        {isThinking && (
          <div className="chat-message assistant thinking">
            <div className="message-bubble">
              <div className="typing-dots">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      {/* Input section */}
      <form onSubmit={handleSend} className="chat-input-form">
        <input
          type="text"
          placeholder="Describe Interaction..."
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          disabled={isThinking}
          className="chat-input-text"
        />
        <button type="submit" className="chat-submit-btn" disabled={isThinking || !inputText.trim()}>
          {isThinking ? <RefreshCw size={14} className="spin" /> : <Send size={14} />}
          <span>Log</span>
        </button>
      </form>
    </div>
  );
};

export default ChatPanel;
