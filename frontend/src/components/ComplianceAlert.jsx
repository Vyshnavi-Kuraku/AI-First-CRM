// C:\Users\LENOVO\.gemini\antigravity\scratch\hcp-crm-module\frontend\src\components\ComplianceAlert.jsx

import React from 'react';
import { useSelector } from 'react-redux';
import { ShieldAlert, ShieldCheck, ShieldQuestion } from 'lucide-react';

const ComplianceAlert = () => {
  const complianceFlags = useSelector((state) => state.form.complianceFlags);

  if (!complianceFlags || complianceFlags.length === 0) {
    return (
      <div className="compliance-container safe">
        <div className="compliance-header">
          <ShieldCheck size={18} className="icon-success" />
          <span>Regulatory Compliance Verification</span>
        </div>
        <p className="compliance-desc">No compliance infractions detected. Form details comply with PhRMA guidelines and standard sampling protocols.</p>
      </div>
    );
  }

  return (
    <div className="compliance-container flagged">
      <div className="compliance-header">
        <ShieldAlert size={18} className="icon-warning" />
        <span>Compliance Review Required ({complianceFlags.length})</span>
      </div>
      <div className="compliance-list">
        {complianceFlags.map((flag, idx) => (
          <div key={idx} className={`compliance-item ${flag.severity}`}>
            <span className="bullet"></span>
            <div className="compliance-item-body">
              <strong>{flag.field.replace('_', ' ').toUpperCase()}:</strong> {flag.message}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ComplianceAlert;
