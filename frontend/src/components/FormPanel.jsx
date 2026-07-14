// C:\Users\LENOVO\.gemini\antigravity\scratch\hcp-crm-module\frontend\src\components\FormPanel.jsx

import React, { useState, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { updateFormField, resetForm } from '../store/formSlice';
import { Calendar, Clock, Users, FileText, Gift, Plus, Search, Trash2, Smile, Meh, Frown, Sparkles } from 'lucide-react';
import ComplianceAlert from './ComplianceAlert';

const FormPanel = () => {
  const formState = useSelector((state) => state.form.formState);
  const toolExecuted = useSelector((state) => state.form.toolExecuted);
  const suggestions = useSelector((state) => state.form.suggestions);
  const dispatch = useDispatch();

  const handleSuggestionClick = (suggestion) => {
    const current = formState.follow_up_actions.trim();
    if (current.includes(suggestion)) {
      // Remove the suggestion
      const updated = current
        .split('\n')
        .filter(line => !line.trim().replace(/^[-*+]\s*/, '').includes(suggestion))
        .join('\n');
      dispatch(updateFormField({ field: 'follow_up_actions', value: updated }));
    } else {
      // Add the suggestion
      const updated = current ? `${current}\n- ${suggestion}` : `- ${suggestion}`;
      dispatch(updateFormField({ field: 'follow_up_actions', value: updated }));
    }
  };

  const [hcpSearch, setHcpSearch] = useState('');
  const [hcpList, setHcpList] = useState([]);
  const [showHcpDropdown, setShowHcpDropdown] = useState(false);
  const [newAttendee, setNewAttendee] = useState('');
  
  // Available interaction types
  const interactionTypes = ['Meeting', 'Call', 'Email', 'Lunch & Learn', 'Web Conference'];

  // Available pre-registered materials and samples for search
  const availableMaterials = [
    "OncoBoost Phase III Brochure",
    "OncoBoost Safety Study PDF",
    "CardioShield Efficacy Sheet",
    "DiabeCare Patient Guidelines",
    "NeuroFlow Trial Summary"
  ];
  
  const availableSamples = [
    "OncoBoost 50mg Starter Pack",
    "CardioShield 10mg Sample Box",
    "DiabeCare Test Kits",
    "NeuroFlow 20mg Sample"
  ];

  const [showMaterialsDropdown, setShowMaterialsDropdown] = useState(false);
  const [showSamplesDropdown, setShowSamplesDropdown] = useState(false);

  // Fetch HCPs from API for autocomplete
  useEffect(() => {
    fetch('http://127.0.0.1:8000/api/hcp/all')
      .then(res => res.json())
      .then(data => setHcpList(data))
      .catch(err => console.error("Error loading HCPs", err));
  }, []);

  const handleFieldChange = (field, value) => {
    // Standard dispatch for React-Redux
    dispatch(updateFormField({ field, value }));
  };

  const handleAddAttendee = (e) => {
    if (e.key === 'Enter' && newAttendee.trim()) {
      const updated = [...formState.attendees, newAttendee.trim()];
      handleFieldChange('attendees', updated);
      setNewAttendee('');
    }
  };

  const handleRemoveAttendee = (index) => {
    const updated = formState.attendees.filter((_, idx) => idx !== index);
    handleFieldChange('attendees', updated);
  };

  const handleSelectHcp = (hcp) => {
    handleFieldChange('hcp_name', hcp.name);
    setShowHcpDropdown(false);
    setHcpSearch('');
  };

  const handleAddMaterial = (material) => {
    if (!formState.materials_shared.includes(material)) {
      handleFieldChange('materials_shared', [...formState.materials_shared, material]);
    }
    setShowMaterialsDropdown(false);
  };

  const handleRemoveMaterial = (material) => {
    const updated = formState.materials_shared.filter(m => m !== material);
    handleFieldChange('materials_shared', updated);
  };

  const handleAddSample = (sample) => {
    if (!formState.samples_distributed.includes(sample)) {
      handleFieldChange('samples_distributed', [...formState.samples_distributed, sample]);
    }
    setShowSamplesDropdown(false);
  };

  const handleRemoveSample = (sample) => {
    const updated = formState.samples_distributed.filter(s => s !== sample);
    handleFieldChange('samples_distributed', updated);
  };

  return (
    <div className="form-panel">
      <div className="panel-header">
        <h2>Interaction Details</h2>
        {toolExecuted && (
          <div className="tool-badge">
            <Sparkles size={12} />
            <span>AI Tool: {toolExecuted}</span>
          </div>
        )}
      </div>

      <div className="form-grid">
        {/* HCP Name */}
        <div className="form-group full-width">
          <label>HCP Name</label>
          <div className="search-input-wrapper">
            <Search size={16} className="search-icon" />
            <input
              type="text"
              placeholder="Search or select HCP..."
              value={formState.hcp_name || hcpSearch}
              onChange={(e) => {
                setHcpSearch(e.target.value);
                setShowHcpDropdown(true);
                handleFieldChange('hcp_name', e.target.value);
              }}
              onFocus={() => setShowHcpDropdown(true)}
              className="form-control text-input"
            />
            {showHcpDropdown && (
              <div className="autocomplete-dropdown">
                {hcpList
                  .filter(h => h.name.toLowerCase().includes((formState.hcp_name || hcpSearch || '').toLowerCase()))
                  .map(h => (
                    <div key={h.id} className="dropdown-item" onClick={() => handleSelectHcp(h)}>
                      <div className="item-title">{h.name}</div>
                      <div className="item-sub">{h.specialty} • {h.workplace}</div>
                    </div>
                  ))}
                {hcpList.filter(h => h.name.toLowerCase().includes((formState.hcp_name || hcpSearch || '').toLowerCase())).length === 0 && (
                  <div className="dropdown-no-results">No registered HCP found. Will log as typed.</div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Interaction Type */}
        <div className="form-group">
          <label>Interaction Type</label>
          <select
            value={formState.interaction_type}
            onChange={(e) => handleFieldChange('interaction_type', e.target.value)}
            className="form-control select-input"
          >
            {interactionTypes.map(t => (
              <option key={t} value={t}>{t}</option>
            ))}
          </select>
        </div>

        {/* Date */}
        <div className="form-group">
          <label>Date</label>
          <div className="input-with-icon">
            <Calendar size={16} className="input-icon" />
            <input
              type="date"
              value={formState.date}
              onChange={(e) => handleFieldChange('date', e.target.value)}
              className="form-control date-input"
            />
          </div>
        </div>

        {/* Time */}
        <div className="form-group">
          <label>Time</label>
          <div className="input-with-icon">
            <Clock size={16} className="input-icon" />
            <input
              type="time"
              value={formState.time}
              onChange={(e) => handleFieldChange('time', e.target.value)}
              className="form-control time-input"
            />
          </div>
        </div>

        {/* Attendees */}
        <div className="form-group full-width">
          <label>Attendees</label>
          <div className="pill-input-container">
            <Users size={16} className="container-icon" />
            <div className="pills-wrapper">
              {formState.attendees.map((attendee, idx) => (
                <span key={idx} className="pill">
                  {attendee}
                  <button type="button" onClick={() => handleRemoveAttendee(idx)}>×</button>
                </span>
              ))}
              <input
                type="text"
                placeholder={formState.attendees.length === 0 ? "Enter names or search..." : "Add more..."}
                value={newAttendee}
                onChange={(e) => setNewAttendee(e.target.value)}
                onKeyDown={handleAddAttendee}
                className="pill-input"
              />
            </div>
          </div>
        </div>

        {/* Topics Discussed */}
        <div className="form-group full-width">
          <label>Topics Discussed</label>
          <textarea
            placeholder="Enter key discussion points..."
            value={formState.topics_discussed}
            onChange={(e) => handleFieldChange('topics_discussed', e.target.value)}
            className="form-control textarea-input"
            rows={3}
          />
          <button type="button" className="action-btn voice-note-btn">
            <Sparkles size={14} />
            <span>Summarize from Voice Note (Requires Consent)</span>
          </button>
        </div>

        {/* Materials Shared / Samples Distributed */}
        <div className="form-group full-width materials-samples-section">
          <span className="section-title">Materials Shared / Samples Distributed</span>
          
          <div className="sub-section">
            <div className="sub-section-header">
              <span>Materials Shared</span>
              <div className="dropdown-trigger-wrapper">
                <button type="button" className="btn-small" onClick={() => setShowMaterialsDropdown(!showMaterialsDropdown)}>
                  <Search size={12} />
                  Search/Add
                </button>
                {showMaterialsDropdown && (
                  <div className="sub-dropdown">
                    {availableMaterials.map((m, i) => (
                      <div key={i} className="sub-dropdown-item" onClick={() => handleAddMaterial(m)}>
                        {m}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
            <div className="items-list">
              {formState.materials_shared.length === 0 ? (
                <div className="empty-text">No materials added.</div>
              ) : (
                formState.materials_shared.map((m, idx) => (
                  <div key={idx} className="item-row">
                    <span className="item-name">{m}</span>
                    <button type="button" className="delete-item-btn" onClick={() => handleRemoveMaterial(m)}>
                      <Trash2 size={12} />
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>

          <div className="sub-section">
            <div className="sub-section-header">
              <span>Samples Distributed</span>
              <div className="dropdown-trigger-wrapper">
                <button type="button" className="btn-small" onClick={() => setShowSamplesDropdown(!showSamplesDropdown)}>
                  <Plus size={12} />
                  Add Sample
                </button>
                {showSamplesDropdown && (
                  <div className="sub-dropdown">
                    {availableSamples.map((s, i) => (
                      <div key={i} className="sub-dropdown-item" onClick={() => handleAddSample(s)}>
                        {s}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
            <div className="items-list">
              {formState.samples_distributed.length === 0 ? (
                <div className="empty-text">No samples added.</div>
              ) : (
                formState.samples_distributed.map((s, idx) => (
                  <div key={idx} className="item-row">
                    <span className="item-name">{s}</span>
                    <button type="button" className="delete-item-btn" onClick={() => handleRemoveSample(s)}>
                      <Trash2 size={12} />
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Sentiment */}
        <div className="form-group full-width">
          <label>Observed/Inferred HCP Sentiment</label>
          <div className="sentiment-radio-group">
            <label className={`sentiment-label ${formState.sentiment === 'Positive' ? 'active positive' : ''}`}>
              <input
                type="radio"
                name="sentiment"
                value="Positive"
                checked={formState.sentiment === 'Positive'}
                onChange={() => handleFieldChange('sentiment', 'Positive')}
              />
              <Smile size={16} />
              <span>Positive</span>
            </label>
            <label className={`sentiment-label ${formState.sentiment === 'Neutral' ? 'active neutral' : ''}`}>
              <input
                type="radio"
                name="sentiment"
                value="Neutral"
                checked={formState.sentiment === 'Neutral'}
                onChange={() => handleFieldChange('sentiment', 'Neutral')}
              />
              <Meh size={16} />
              <span>Neutral</span>
            </label>
            <label className={`sentiment-label ${formState.sentiment === 'Negative' ? 'active negative' : ''}`}>
              <input
                type="radio"
                name="sentiment"
                value="Negative"
                checked={formState.sentiment === 'Negative'}
                onChange={() => handleFieldChange('sentiment', 'Negative')}
              />
              <Frown size={16} />
              <span>Negative</span>
            </label>
          </div>
        </div>

        {/* Outcomes */}
        <div className="form-group full-width">
          <label>Outcomes</label>
          <textarea
            placeholder="Key outcomes or agreements..."
            value={formState.outcomes}
            onChange={(e) => handleFieldChange('outcomes', e.target.value)}
            className="form-control textarea-input"
            rows={2}
          />
        </div>

        {/* Follow-up Actions */}
        <div className="form-group full-width">
          <label>Follow-up Actions</label>
          <textarea
            placeholder="Enter next steps or tasks..."
            value={formState.follow_up_actions}
            onChange={(e) => handleFieldChange('follow_up_actions', e.target.value)}
            className="form-control textarea-input"
            rows={2}
          />

          {suggestions && suggestions.length > 0 && (
            <div className="ai-suggested-followups">
              <span className="suggestions-title">AI Suggested Follow-ups:</span>
              <ul className="suggestions-list">
                {suggestions.map((sugg, idx) => {
                  const isAdded = formState.follow_up_actions.includes(sugg);
                  return (
                    <li 
                      key={idx} 
                      className={`suggestion-item ${isAdded ? 'added' : 'not-added'}`}
                      onClick={() => handleSuggestionClick(sugg)}
                    >
                      <span className="suggestion-action-icon">{isAdded ? '–' : '+'}</span>
                      <span className="suggestion-text">{sugg}</span>
                    </li>
                  );
                })}
              </ul>
            </div>
          )}
        </div>
      </div>

      {/* Compliance Box */}
      <ComplianceAlert />

      <div className="form-actions-footer">
        <button type="button" className="reset-btn" onClick={() => dispatch(resetForm())}>Reset Form</button>
      </div>
    </div>
  );
};

export default FormPanel;
