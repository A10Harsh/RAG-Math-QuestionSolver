import React, { useState } from 'react';
import { Send, ShieldCheck } from 'lucide-react';

const InputArea = ({ onSend, onVerify, loading, showVerifyBtn, model, setModel }) => {
  const [input, setInput] = useState('');
  const [autoVerify, setAutoVerify] = useState(false);
  const [enableGraph, setEnableGraph] = useState(true);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!input.trim()) return;
    onSend(input, { model, autoVerify, enableGraph });
    setInput('');
  };

  return (
    <div className="input-area" style={{ padding: '1.2rem', background: 'rgba(255,255,255,0.8)', borderTop: '1px solid var(--border)', backdropFilter: 'blur(5px)' }}>
      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
        <div style={{ display: 'flex', gap: '10px' }}>
          <input
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            placeholder="Ask a math question..."
            disabled={loading}
            style={{ flex: 1, padding: '12px', borderRadius: '10px', border: '1px solid #e2e8f0', fontFamily: 'Inter' }}
          />
          <button type="submit" disabled={loading} style={{ background: '#4f46e5', color: 'white', border: 'none', borderRadius: '10px', padding: '0 20px', cursor: 'pointer', opacity: loading ? 0.7 : 1 }}>
            <Send size={18} />
          </button>
        </div>

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.85rem', color: '#64748b' }}>
          <div style={{ display: 'flex', gap: '15px' }}>
            <label style={{ display: 'flex', alignItems: 'center', gap: '6px', cursor: 'pointer' }}>
              <input type="checkbox" checked={autoVerify} onChange={e => setAutoVerify(e.target.checked)} /> Auto-Verify
            </label>
          </div>

          <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
            {showVerifyBtn && (
              <button type="button" onClick={onVerify} disabled={loading} style={{ display: 'flex', alignItems: 'center', gap: '4px', background: 'white', border: '1px solid #cbd5e1', padding: '4px 10px', borderRadius: '6px', cursor: 'pointer', fontSize: '0.85rem', color: '#475569', fontWeight: '500' }}>
                <ShieldCheck size={14} /> Verify
              </button>
            )}
            <select value={model} onChange={e => setModel(e.target.value)} style={{ padding: '4px', borderRadius: '6px', border: '1px solid #cbd5e1' }}>
             <option value="gpt-mini">GPT-5 Mini</option>
                        <option value="gpt-nano">GPT-5 Nano</option>
                        <option value="gemini">Gemini 2.5</option>
            </select>
          </div>
        </div>
      </form>
    </div>
  );
};

export default InputArea;