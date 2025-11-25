import React, { useState } from 'react';
import { Network, List, Share2, ArrowRight, AlertTriangle, BookOpen } from 'lucide-react';

const EvidencePanel = ({ graphData, graphFile, contextData }) => {
  const [graphView, setGraphView] = useState('list');


  return (
    <div className="panel">
      <div className="panel-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Network size={20} color="#4f46e5" />
          <h3 style={{ margin: 0, fontSize: '1.1rem', color: '#334155' }}>Evidence Graph</h3>
        </div>
        <div className="toggle-container">
          <button className={`toggle-btn ${graphView === 'list' ? 'active' : ''}`} onClick={() => setGraphView('list')}><List size={16} /> List</button>
          <button className={`toggle-btn ${graphView === 'visual' ? 'active' : ''}`} onClick={() => setGraphView('visual')} disabled={!graphFile}><Share2 size={16} /> Visual</button>
        </div>
      </div>




      <div className="evidence-scroll">


        {/* Graph  */}
        {graphView === 'list' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {graphData.length > 0 ? graphData.map((t, i) => (
              <div key={i} className="triplet-card animate-fade-in" style={{ animationDelay: `${i * 0.05}s`, background: 'white', border: '1px solid #e2e8f0', padding: '12px 16px', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <span className="node-pill" style={{ background: '#f1f5f9', padding: '4px 10px', borderRadius: '20px', fontWeight: '600', fontSize: '0.85rem', color: '#334155', border: '1px solid #cbd5e1' }}>{t[0]}</span>
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '2px' }}>
                  <span className="edge-label" style={{ fontSize: '0.75rem', color: 'var(--primary)', fontWeight: '500', background: '#eef2ff', padding: '2px 8px', borderRadius: '4px' }}>{t[1]}</span>
                  <ArrowRight size={14} color="#94a3b8" />
                </div>
                <span className="node-pill" style={{ background: '#f1f5f9', padding: '4px 10px', borderRadius: '20px', fontWeight: '600', fontSize: '0.85rem', color: '#334155', border: '1px solid #cbd5e1' }}>{t[2]}</span>
              </div>
            )) : (
              <div style={{ textAlign: 'center', padding: '2rem', color: '#94a3b8', border: '2px dashed #e2e8f0', borderRadius: '12px' }}>
                <Network size={32} style={{ opacity: 0.3, marginBottom: '10px' }} />
                <p>No graph data extracted yet.</p>
              </div>
            )}
          </div>
        )}

        {graphView === 'visual' && (
           <div className="animate-fade-in">
             {graphFile ? (
               <iframe src={`http://127.0.0.1:5000/graphs/${graphFile}`} style={{ width: '100%', height: '500px', border: '1px solid #e2e8f0', borderRadius: '12px', background: '#fafafa' }} title="Graph" />
             ) : (
               <div style={{ textAlign: 'center', padding: '3rem', color: '#94a3b8' }}><AlertTriangle size={32} /><p>No visualization available.</p></div>
             )}
           </div>
        )}

        <hr style={{ margin: '24px 0', border: 0, borderTop: '1px dashed #cbd5e1' }} />
        
   
        <div style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '8px', color: '#ea580c', fontWeight: '600', fontSize: '0.95rem' }}>
          <BookOpen size={16} /> Retrieved Similar Problems
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {contextData.length > 0 ? contextData.map((txt, i) => (
            <div key={i} style={{ background: '#fff7ed', border: '1px solid #fed7aa', padding: '12px', borderRadius: '10px', fontSize: '0.9rem', color: '#9a3412' }}>
              <strong>Source {i + 1}:</strong> {txt.substring(0, 150)}...
            </div>
          )) : <div style={{ color: '#94a3b8', fontStyle: 'italic' }}>No context retrieved.</div>}
        </div>
      </div>
    </div>
  );
};


export default EvidencePanel;