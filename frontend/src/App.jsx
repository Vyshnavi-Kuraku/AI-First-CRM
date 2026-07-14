// C:\Users\LENOVO\.gemini\antigravity\scratch\hcp-crm-module\frontend\src\App.jsx

import React from 'react';
import FormPanel from './components/FormPanel';
import ChatPanel from './components/ChatPanel';
import { ShieldAlert, Sparkles, Activity } from 'lucide-react';
import './App.css';

function App() {
  return (
    <div className="app-container">
      {/* App Header */}
      <header className="app-header-bar">
        <div className="brand">
          <Activity className="brand-logo" />
          <h1>AI-First CRM</h1>
          <span className="module-tag">HCP Module</span>
        </div>
        <div className="header-status">
          <Sparkles size={14} className="glow-icon" />
          <span>Active Session: Dr. John & Dr. Smith Alignment</span>
        </div>
      </header>

      {/* Split Screen Layout */}
      <main className="split-screen-layout">
        <section className="left-side">
          <div className="panel-title-container">
            <span className="panel-category">CRM Interface</span>
            <h1>Log HCP Interaction</h1>
          </div>
          <FormPanel />
        </section>
        
        <section className="right-side">
          <ChatPanel />
        </section>
      </main>
    </div>
  );
}

export default App;
