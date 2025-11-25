import React from 'react';
import { BrainCircuit, AlertTriangle, LogOut } from 'lucide-react';

const Header = ({ isOffline, onReset }) => (
  <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'var(--card-bg)', padding: '0.8rem 1.5rem', borderRadius: '16px', boxShadow: 'var(--shadow-sm)' }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
      <div style={{ background: 'linear-gradient(135deg, #4f46e5, #ec4899)', padding: '8px', borderRadius: '12px', color: 'white' }}>
        <BrainCircuit size={24} />
      </div>
      <h2 style={{ margin: 0, fontSize: '1.25rem', fontWeight: '700', color: '#1e293b' }}>MathQA Tutor</h2>
    </div>

    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
      {isOffline && (
        <div style={{ background: '#fee2e2', color: '#b91c1c', padding: '4px 10px', borderRadius: '20px', fontSize: '0.75rem', fontWeight: '600', display: 'flex', gap: '4px', alignItems: 'center' }}>
          <AlertTriangle size={12} /> Demo Mode
        </div>
      )}
      <button onClick={onReset} style={{ border: 'none', background: '#fee2e2', color: '#ef4444', padding: '8px', borderRadius: '8px', cursor: 'pointer' }} title="Reset">
        <LogOut size={16} />
      </button>
    </div>
  </header>
);

export default Header;